# Shafan’s Chat Bot | Portfolio guide

**Project summary**  
Students can ask questions about their notes and check the original text behind an answer. Search works on a laptop without a language model. An optional Ollama model explains the selected passages in plain English.

**Résumé bullet**  
Built a Streamlit document assistant with TF-IDF and local embedding retrieval, source excerpts and streamed Ollama responses through LangChain. Added 13 automated tests covering ranking, chat state, error recovery and model integration.

**60-second interview demo**

1. Show the precision and recall examples. Point out the two different denominators.
2. Ask about astronomy and show the missing-evidence message. Explain that this avoids a model call when there are no matching terms.
3. With Ollama installed, ask for a comparison, open the passages and verify the numbers. If demonstrating offline, upload a text PDF and search for a specific term instead.
4. Export the conversation. Explain why changing the document clears previous context.

**Design question**  
Why use TF-IDF? It is fast to fit on a small document, works without downloading an embedding model and makes exact terminology easy to find. It can miss equivalent meanings expressed with different words. A useful next experiment would compare it with embeddings on paraphrased questions.

**Repository description**  
A Python study assistant for searchable PDFs and notes, with offline TF-IDF and local embedding retrieval, source excerpts, optional Ollama chat and automated tests.
