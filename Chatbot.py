import json
from hashlib import sha256
from time import perf_counter
from uuid import uuid4

import httpx
import streamlit as st

from config.settings import (
    CLOUD,
    DEFAULT_MODEL,
    DEFAULT_SYSTEM_PROMPT,
    PAGE_TITLE,
    SAMPLE,
    SEARCH,
)
from src import chain, store, ui
from src.retrieval import EMBED_MODEL, Index, SemanticIndex, passages

st.set_page_config(page_title=PAGE_TITLE, page_icon="✳", layout="wide")
ui.style()
state = st.session_state


def reset():
    state.cid = uuid4().hex
    state.turns = []
    state.replacing = False
    state.failed = None


def reopen(cid, scope):
    reset()
    state.cid = cid
    state.turns = store.load(cid, scope)


def clear():
    store.remove(state.cid, state.scope)
    reset()


with st.sidebar:
    st.header("✳  " + PAGE_TITLE)
    available = chain.models()
    has_embed = any(x.split(":")[0] == EMBED_MODEL for x in available or [])
    if available:
        available = [x for x in available if "embed" not in x.lower()]
    ready = available is not None
    st.caption(
        "Ollama reachable" if ready else "Ollama unavailable · search works offline"
    )
    st.button("Refresh models", icon=":material/refresh:")
    options = list(dict.fromkeys([DEFAULT_MODEL, *(available or []), CLOUD, SEARCH]))
    if state.get("engine") not in options:
        state.engine = next((x for x in available or [] if not chain.cloud(x)), SEARCH)
    model = st.selectbox("Engine", options, key="engine")
    search = model == SEARCH
    allowed = True
    if chain.cloud(model):
        st.warning(
            "Cloud inference sends your question, instructions and recent chat to a remote provider. Documents are disabled."
        )
        allowed = st.checkbox("Allow cloud chat", key="allow_" + model)
    elif not search and model not in (available or []):
        st.info("Start Ollama and install this model, then refresh.")
        st.code("ollama pull " + model)
        allowed = False
    if not search:
        with st.expander("Response settings"):
            temp = st.slider("Temperature", 0.0, 1.0, 0.7, 0.05)
            persona = st.text_area(
                "System instructions", DEFAULT_SYSTEM_PROMPT, max_chars=2500
            )
    modes = (
        ["Sample notes", "Upload file"]
        if search
        else (
            ["No document"]
            if chain.cloud(model)
            else ["No document", "Sample notes", "Upload file"]
        )
    )
    source = st.radio("Reference", modes)
    data = None
    name = ""
    if source == "Sample notes":
        name = "evaluation.md"
        data = SAMPLE.encode()
    elif source == "Upload file":
        file = st.file_uploader("PDF, TXT or Markdown", type=["pdf", "txt", "md"])
        if file:
            name, data = file.name, file.getvalue()
        else:
            allowed = False
    semantic = False
    if data is not None:
        semantic = st.toggle(
            "Semantic search", disabled=not has_embed, key="semantic_" + str(has_embed)
        )
        if not has_embed:
            st.caption("Optional local embeddings")
            st.code("ollama pull nomic-embed-text")
    scope = json.dumps([model, source, name, sha256(data or b"").hexdigest(), semantic])

    if state.get("scope") != scope:
        reset()
        state.index_obj = None
        state.scope = scope
        if data is not None:
            try:
                with st.spinner("Indexing passages…"):
                    state.index_obj = (SemanticIndex if semantic else Index)(
                        passages(name, data)
                    )
            except Exception:
                state.index_obj = None
    idx = state.index_obj
    if data is not None and idx is None:
        if semantic:
            st.warning(
                "Check the embedding model or turn off semantic search to retry."
            )
        st.error(
            "Use readable UTF-8 text or an unlocked text PDF up to 60 pages, 200,000 characters and 1,200 passages."
        )
        allowed = False
    if idx:
        st.caption(f"{name} · {len(idx.rows)} passages")
    st.divider()
    st.button("New chat", icon=":material/add:", width="stretch", on_click=reset)
    saved = store.recent(scope)
    with st.expander(f"Saved chats ({len(saved)})"):
        st.caption(
            "For this engine, reference and search mode. Reattach the same file to reopen its chats."
        )
        for cid, title in saved:
            st.button(
                title,
                key="open_" + cid,
                on_click=reopen,
                args=(cid, scope),
                disabled=cid == state.cid,
                width="stretch",
            )
    st.caption(
        "Chats and cited passages are saved on this computer. Clear chat deletes the current conversation."
    )
    st.download_button(
        "Export Markdown",
        ui.export(state.turns),
        "chat.md",
        "text/markdown",
        disabled=not state.turns,
        width="stretch",
    )
    st.button("Clear chat", on_click=clear, width="stretch")

    with st.expander("Voice & appearance"):
        st.caption(
            "Browser speech services may process audio or text online. Use only with non-sensitive content."
        )
        voice = st.checkbox("Enable dictation")
        lang = st.selectbox("Speech language", ["en-IN", "ta-IN", "en-US", "en-GB"])
        st.caption(
            "For light or dark mode, open the top-right menu → Settings → Theme."
        )

st.caption(f"{model}   /   {len(state.turns)} completed turns")
for i, turn in enumerate(state.turns):
    ui.render(turn, f"answer_{state.cid}_{i}", lang)
suggestion = None
if not state.turns and allowed:
    suggestion = ui.welcome(source == "Sample notes", idx)
if search and idx:
    st.caption("Search returns matching excerpts without AI generation.")
if not allowed:
    st.info(
        "Complete the setup in the sidebar or select Search only with Sample notes."
    )
replace = False
if state.turns and not search and allowed and not state.failed:
    if st.button("Regenerate last answer", icon=":material/refresh:"):
        suggestion = state.turns[-1]["question"]
        replace = True
if state.pop("clear_voice", False):
    state.pop("draft_" + state.cid, None)
if voice and allowed:
    result = ui.controls(
        data={"voice": True, "lang": lang},
        key="mic_" + state.cid,
        on_draft_change=lambda: None,
    )
    if result.draft:
        state["draft_" + state.cid] = result.draft[:3000]
    if state.get("draft_" + state.cid):
        draft = st.text_input(
            "Review dictation", key="draft_" + state.cid, max_chars=3000
        )
        if st.button("Send dictation") and draft.strip():
            suggestion = draft
            state.sending_voice = True
if state.failed:
    st.warning(state.get("failure_reason", "No reply received. Please retry."))
    st.text(state.failed)
    if st.button("Retry", disabled=not allowed):
        suggestion = state.failed
        replace = state.replacing
query = (
    st.chat_input(
        "Search your notes…" if search else "Ask a question…",
        max_chars=3000,
        disabled=not allowed,
    )
    or suggestion
    or ""
).strip()
if query and allowed:
    start = perf_counter()
    stats = {}
    replace = replace and query == suggestion
    previous = state.turns[:-1] if replace else state.turns
    try:
        hits = idx.search(query) if idx else []
    except Exception:
        st.error("Retrieval failed. Check Ollama or switch to keyword search.")
        st.stop()
    if idx and not hits:
        answer = "No matching passages. Try a keyword from the document."
    elif search:
        answer = f"Found {len(hits)} matching passage(s)."
    else:
        with st.chat_message("user"):
            st.text(query)
        with st.chat_message("assistant", avatar=":material/auto_awesome:"):
            try:
                answer = st.write_stream(
                    chain.stream(
                        model, temp, persona, previous, query, hits, stats=stats
                    )
                )
                if not isinstance(answer, str) or not answer.strip():
                    raise ValueError("Empty response")
            except Exception as exc:
                if isinstance(exc, httpx.TimeoutException):
                    reason = "Ollama timed out. Retry once the model has loaded."
                elif isinstance(exc, (ConnectionError, httpx.ConnectError)):
                    reason = "Cannot connect to Ollama. Start Ollama, refresh models and retry."
                elif isinstance(exc, ValueError) and str(exc) == "Empty response":
                    reason = "Ollama returned no answer text. The model may have reached its output limit. Retry or switch models."
                else:
                    reason = f"Reply failed ({type(exc).__name__}). Check the terminal for details."
                    import traceback

                    traceback.print_exc()
                state.failure_reason = reason
                state.replacing = replace
                state.failed = query
                st.rerun()
    stats["seconds"] = perf_counter() - start
    turns = previous + [
        dict(
            question=query,
            answer=answer,
            model=model,
            hits=hits,
            search=search,
            stats=stats,
        )
    ]
    store.save(state.cid, scope, turns)
    state.failed = None
    state.turns = turns
    if state.pop("sending_voice", False):
        state.clear_voice = True
    st.rerun()
