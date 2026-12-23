# Shafan’s Chat Bot

Search lecture notes, inspect the original passages and ask a local language model to explain them. A built-in machine learning example lets you try retrieval before installing a model.

**Python 3.12 · Streamlit · scikit-learn · LangChain · Ollama**

## Quick start on Windows

Extract all files into a fresh folder. Open **ChatBot_Final** and double-click **Start.bat**. The launcher creates a private virtual environment with the Windows Python launcher and Python 3.12, installs packages on first use and runs the app on localhost. The first installation needs internet access. Keep the terminal open. Press Ctrl+C to stop. Use the manual steps below if the launcher fails.

## Manual installation

Extract the archive and open PowerShell in the folder containing Chatbot.py. Run these commands from that folder so Streamlit loads the included configuration.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run Chatbot.py
```

On Linux or macOS use `python3.12 -m venv .venv` and substitute `.venv/bin/python` for the Windows interpreter. Open [the local app](http://127.0.0.1:8501) if the browser does not launch.

## Try it in one minute

1. Choose **Search only → Sample notes**. Click **Precision**. Open the source passage and check why 8 correct flags out of 10 gives 80%.
2. Ask about **recall**. The denominator changes to 20 actual spam messages. The result is 40%.
3. Try **astronomy** to see how missing evidence is handled. Export the chat before changing the engine or reference.
4. Choose **Upload file** to search one PDF, Markdown or TXT document. Use a searchable PDF or UTF-8 text. Limits are 5 MB, 60 PDF pages, 200,000 characters and 1,200 passages. Scanned images need separate OCR.

## Enable generated answers

Install [Ollama](https://ollama.com/download) and start the desktop app. Run the following in another terminal.

```sh
ollama pull qwen3.5:0.8b
ollama list
```

If the service is offline, run `ollama serve` in a separate terminal. Click **Refresh models**, select the downloaded model, then choose **Sample notes** and ask “Compare precision and recall using the numbers in the notes.” Check each citation against **Source passages**. For general chat select **No document**. Response settings control temperature and the system instructions.

The app uses the first listed model without “cloud” in its name, falling back to Search only. It checks the local service at 127.0.0.1:11434. A reachable service can still fail to generate if memory is insufficient or a model is unavailable. Retry after fixing the problem.

## Workspace features

- **New chat** starts fresh. **Saved chats** lists conversations matching the current engine, document and retrieval mode. To reopen an uploaded document chat, select the same settings and attach the same file with its original name. Open the saved chat by its first question. **Clear chat** deletes the active conversation from the app.
- **Regenerate last answer** replaces the last answer after successful generation. Failed attempts preserve the previous reply. The model sees the latest six complete turns within an 8,000-character budget. Qwen 3.5 0.8B has reasoning disabled to leave room for the answer.
- Each reply shows elapsed time including retrieval and streaming. Input and output token counts appear when Ollama supplies them. The app does not estimate missing counts.
- **Copy** uses the browser clipboard. **Read aloud** uses a browser voice. Under **Voice & appearance**, choose a speech language and enable dictation. Click **Start dictation**, allow microphone access, speak, review the transcript and click **Send dictation**. Browser speech services may send audio or text outside your computer. Avoid sensitive content. Voice availability depends on the browser and installed voices.
- Use the top-right Streamlit menu and open **Settings → Theme** to switch between light and dark appearances.

## Optional semantic search

Run `ollama pull nomic-embed-text`, click **Refresh models**, choose a document and enable **Semantic search**. The first index build may take time. Keep it off for plain keyword matching. The toggle changes the saved chat list. Local Ollama embeds documents in batches of 24 and embeds each question separately. Up to three passages with cosine similarity at least 0.45 are returned. This threshold is a starting point and may return weak matches. Try comparing “catching actual spam” with “recall” on the sample notes.

## How it works

- **Chatbot.py** handles session state, model selection and retry. **src/ui.py** renders the conversation and Markdown export. **assets/style.css** and **.streamlit/config.toml** define the layout and theme.
- **src/retrieval.py** splits paragraphs into windows of up to 130 words, overlapping by 20. A TF-IDF index weights terms and two-word phrases. Cosine similarity selects up to three passages with positive scores.
- **src/chain.py** sends the current question, selected passages and recent completed exchanges to Ollama through LangChain. It streams the reply and requests source IDs. Search only skips generation entirely.
- **config/settings.py** holds model names, the default persona and sample text.

## Data and limits

Use trusted files on your own computer. The app uses src/store.py to automatically save questions, answers, matching passages and metrics in an unencrypted SQLite database at `%USERPROFILE%\.shafan-chat\history.sqlite3` on Windows. The app does not save original uploads or audio in SQLite. Indexes are in memory. Exports include matching excerpts. Protect your account and backups, and use a single tab to avoid conflicting updates. To remove all local history, close the app and delete that database only if you no longer need the saved conversations.

Models with “cloud” in their names require opt-in and cannot use document mode. Cloud service availability and authentication depend on your Ollama setup. A custom model alias can conceal remote routing. Verify the actual model before using sensitive data. Search only performs matching inside the application. This demo has no account system or public hosting safeguards.

Lexical search can miss synonyms and vague follow-ups. Mention the topic in each document question. A positive score is not a relevance guarantee. Generated answers may misread text, follow instructions embedded in a document or invent citations. Inspect the original excerpts before relying on an answer.

## Quality checks

Run with your virtual environment active.

```sh
python -m pip install ruff==0.17.8
python -m ruff check .
python -m ruff format --check .
python -m unittest discover -s tests -v
```

[Code review and validation](docs/REVIEW.md) · [Portfolio and interview guide](docs/PORTFOLIO.md)
