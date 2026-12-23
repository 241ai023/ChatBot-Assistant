import json
import os
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from tempfile import TemporaryDirectory
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

from config.settings import CLOUD, DEFAULT_MODEL, SAMPLE
from src import chain, store, ui
from src.retrieval import Index, SemanticIndex, passages


class Project(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        env = patch.dict(
            os.environ, {"SHAFAN_CHAT_DB": os.path.join(tmp.name, "test.db")}
        )
        env.start()
        self.addCleanup(env.stop)

    def test_storage(self):
        sample = [{"question": "Name?", "answer": "Alex"}]
        store.save("first", "alpha", sample)
        store.save("second", "beta", sample)
        self.assertEqual(store.load("first", "alpha"), sample)
        self.assertFalse(store.load("first", "beta"))
        store.remove("first", "alpha")
        self.assertFalse(store.recent("alpha"))
        self.assertEqual(len(store.recent("beta")), 1)

    @patch("src.chain.models", return_value=None)
    def test_reopen(self, _):
        a = self.app()
        a.button[0].click().run()
        next(b for b in a.button if b.label == "New chat").click().run()
        self.assertFalse(a.session_state.turns)
        b = self.app()
        next(x for x in b.button if x.label == "What is precision?").click().run()
        self.assertIn("80%", ui.export(b.session_state.turns))

    @patch("src.chain.models", return_value=[DEFAULT_MODEL])
    def test_regeneration(self, _):
        a = self.app()
        with patch(
            "src.chain.stream",
            side_effect=[iter(["one"]), iter(["two"]), iter(["new"])],
        ) as stream:
            a.chat_input[0].set_value("First").run()
            a.chat_input[0].set_value("Second").run()
            next(
                b for b in a.button if b.label == "Regenerate last answer"
            ).click().run()
            self.assertEqual(len(stream.call_args.args[3]), 1)
        self.assertEqual([x["answer"] for x in a.session_state.turns], ["one", "new"])
        with patch("src.chain.stream", side_effect=ConnectionError):
            next(
                b for b in a.button if b.label == "Regenerate last answer"
            ).click().run()
        self.assertEqual(a.session_state.turns[-1]["answer"], "new")

    @patch("src.retrieval.embed", side_effect=[[[1, 0], [0, 1]], [[0, 1]], [[-1, 0]]])
    def test_semantic(self, _):
        idx = SemanticIndex([("a", "transport"), ("b", "plants")])
        self.assertEqual(idx.search("trees"), [("b", "plants")])
        self.assertFalse(idx.search("unrelated"))

    def test_rank(self):
        idx = Index(passages("sample.md", SAMPLE.encode()))
        for word in ("recall", "overfitting", "precision", "leakage"):
            self.assertIn(word, idx.search(word)[0][1].lower())
        self.assertFalse(idx.search("astronomy"))

    def test_limits(self):
        for data in (b"", b"a" * 200001, b"\xff"):
            with self.assertRaises(ValueError):
                passages("x.txt", data)

    def test_chunking(self):
        a, b = passages("file.txt", b"hello " * 170)
        self.assertEqual(len(a[1].split()), 130)
        self.assertEqual(len(b[1].split()), 60)

    def test_memory(self):
        self.assertEqual(len(chain.history([dict(question="Q", answer="A")] * 8)), 12)
        self.assertFalse(chain.history([dict(question="Q", answer="a" * 8000)]))

    def app(self):
        return AppTest.from_file("../Chatbot.py", default_timeout=12).run()

    @patch("src.chain.models", return_value=None)
    def test_offline(self, _):
        a = self.app()
        a.button[0].click().run()
        self.assertFalse(a.exception)
        self.assertIn("80%", ui.export(a.session_state.turns))
        a.radio[0].set_value("Upload file").run()
        self.assertFalse(a.session_state.turns)
        self.assertTrue(a.chat_input[0].disabled)

    @patch("src.chain.models", return_value=[DEFAULT_MODEL])
    def test_cloud(self, _):
        a = self.app()
        a.selectbox[0].select(CLOUD).run()
        self.assertTrue(a.chat_input[0].disabled)
        self.assertEqual(a.radio[0].options, ["No document"])

    @patch("src.chain.models", return_value=[DEFAULT_MODEL])
    def test_retry(self, _):
        a = self.app()
        with patch("src.chain.stream", side_effect=ConnectionError):
            a.chat_input[0].set_value("hello").run()
        self.assertFalse(a.session_state.turns)
        with patch("src.chain.stream", return_value=iter(["hi"])):
            next(b for b in a.button if b.label == "Retry").click().run()
        self.assertEqual(a.session_state.turns[0]["answer"], "hi")
        next(b for b in a.button if b.label == "Clear chat").click().run()
        self.assertFalse(a.session_state.turns)

    @patch("src.chain.models", return_value=[DEFAULT_MODEL])
    def test_empty(self, _):
        a = self.app()
        with patch("src.chain.stream", return_value=iter([])):
            a.chat_input[0].set_value("hello").run()
        self.assertFalse(a.session_state.turns)
        self.assertIn("no answer text", a.warning[0].value)

    def test_stream(self):
        requests = []

        class Server(BaseHTTPRequestHandler):
            def do_POST(self):
                requests.append(
                    json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                )
                self.send_response(200)
                self.send_header("Content-Type", "application/x-ndjson")
                self.end_headers()
                for word in ["Hello", " world"]:
                    row = {
                        "model": DEFAULT_MODEL,
                        "message": {"role": "assistant", "content": word},
                        "done": word == " world",
                        "eval_count": 2,
                        "prompt_eval_count": 10,
                    }
                    self.wfile.write((json.dumps(row) + "\n").encode())

        with HTTPServer(("127.0.0.1", 0), Server) as server:
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                with patch.object(
                    chain, "HOST", f"http://127.0.0.1:{server.server_port}"
                ):
                    stats = {}
                    result = "".join(
                        chain.stream(
                            DEFAULT_MODEL,
                            0.2,
                            "Literal {json}",
                            [],
                            "test",
                            [("S1", "evidence")],
                            stats=stats,
                        )
                    )
            finally:
                server.shutdown()
                thread.join()
        self.assertIs(requests[0]["think"], False)
        self.assertEqual(result, "Hello world")
        self.assertEqual(stats, {"input": 10, "output": 2})
        self.assertIn("{json}", requests[0]["messages"][0]["content"])
        self.assertIn("evidence", requests[0]["messages"][-1]["content"])
