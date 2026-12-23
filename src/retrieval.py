"""Session-local lexical retrieval with stable passage identifiers."""

from io import BytesIO

from pypdf import PdfReader
from sklearn.feature_extraction.text import TfidfVectorizer


def passages(name, data):
    if len(data) > 5 * 1024**2:
        raise ValueError("File exceeds 5 MB")
    if name.lower().endswith(".pdf"):
        pdf = PdfReader(BytesIO(data))
        if pdf.is_encrypted or len(pdf.pages) > 60:
            raise ValueError("Use an unlocked PDF of up to 60 pages")
        pages = (page.extract_text() or "" for page in pdf.pages)
    else:
        pages = [data.decode("utf-8-sig")]
    result = []
    total = 0
    for page, body in enumerate(pages, 1):
        total += len(body)
        if total > 200000:
            raise ValueError("Too much text")
        for paragraph in body.replace("\r\n", "\n").split("\n\n"):
            words = paragraph.split()
            while words:
                result.append(
                    (f"S{len(result) + 1} · page {page}", " ".join(words[:130]))
                )
                if len(result) > 1200:
                    raise ValueError("Too many passages")
                if len(words) <= 130:
                    break
                words = words[110:]
    if not result:
        raise ValueError("No readable text")
    return result


class Index:
    def __init__(self, rows):
        self.rows = rows
        self.vectorizer = TfidfVectorizer(
            stop_words="english", ngram_range=(1, 2), sublinear_tf=True
        )
        self.matrix = self.vectorizer.fit_transform(text for _, text in rows)

    def search(self, query, limit=3):
        vector = self.vectorizer.transform([query])
        scores = (self.matrix @ vector.T).toarray().ravel()
        return [self.rows[i] for i in scores.argsort()[::-1][:limit] if scores[i] > 0]


EMBED_MODEL = "nomic-embed-text"


def embed(texts):
    from ollama import Client

    from config.settings import HOST

    return (
        Client(host=HOST, timeout=120, trust_env=False)
        .embed(model=EMBED_MODEL, input=texts)
        .embeddings
    )


class SemanticIndex:
    """Local dense cosine retrieval. Build the passage vectors once per session."""

    def __init__(self, rows):
        from sklearn.preprocessing import normalize

        self.rows = rows
        vectors = []
        for start in range(0, len(rows), 24):
            vectors.extend(
                embed(
                    ["search_document: " + text for _, text in rows[start : start + 24]]
                )
            )
        if len(vectors) != len(rows):
            raise ValueError("Incomplete document embeddings")
        self.matrix = normalize(vectors)

    def search(self, query, limit=3):
        from sklearn.metrics.pairwise import cosine_similarity

        scores = cosine_similarity(embed(["search_query: " + query]), self.matrix)[0]
        return [
            self.rows[i] for i in scores.argsort()[::-1][:limit] if scores[i] >= 0.45
        ]
