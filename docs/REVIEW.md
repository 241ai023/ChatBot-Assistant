# Code review and validation

Reviewed the GitHub main branch shown at dcf7567. This archive is a replacement working tree built from the visible source. The original repository and its Git history remain unchanged.

## Original behavior

Chatbot.py configured Streamlit and loaded the sidebar, starter cards and message history. A submitted question triggered conversion of every previous message to LangChain objects. The prompt combined system text, history and the question. ChatOllama streamed the response through a string parser. The sidebar offered model selection, temperature, persona, clearing and export. The original code already supported streaming and multi-turn conversation.

| Priority | Observation | Change |
| --- | --- | --- |
| High | config/settings.py selected nemotron-3-ultra:cloud despite the local-only description. | Prefer a locally named installed model or search. Require consent for recognized cloud names and separate chat state. |
| High | src/ui.py displayed Online unconditionally. | Query Ollama’s model list with a two-second timeout. Report reachability separately from inference. |
| High | Chatbot.py saved the question before a stream completed. Errors left unmatched messages. | Save completed pairs together. Keep a failed prompt separately for retry. |
| Medium | src/chain.py sent the entire history. | Use up to six recent pairs within 8,000 characters. This is a character budget, not a token guarantee. |
| Medium | A configurable system string was treated as a template. Literal JSON braces could become variables. | Pass a literal SystemMessage and test braces. |
| Medium | The sidebar rendered before submission and only starter clicks forced a refresh. | Refresh after every completed turn so exports and counts match. |
| Medium | CSS used a working-directory path and an external font. | Resolve CSS from the module and use system fonts. |
| Medium | README described pinned dependencies, Llama 3 and placeholder clone instructions. The actual file used lower bounds. | Pin direct dependencies, document the real setup and add CI. Transitive dependencies remain unlocked. |

## Validation scope

The unittest suite checks passage ranking and no-match behavior, limits, overlapping windows, memory bounds, document reset and export, cloud gating, retry and clear, and streamed LangChain requests against an HTTP test double. The test double receives the actual serialized chat request and returns two JSON chunks. It does not assess answer quality.

A separate Chromium smoke test started Streamlit, uploaded a generated text PDF, searched for “library” and displayed the sentence “The library opens at noon.” The page width also fit a 390-pixel viewport in that state.

Before a live demonstration, install a model, ask the comparison question in the README, verify both percentages and inspect the cited passages. Repeat with a missing topic and disconnect Ollama to check recovery. No live model, cloud account, Windows installation or hosted CI run was verified here.

## Final build checks

The expanded suite covers 13 cases, including SQLite isolation and reopening, regeneration failure recovery, token metadata, Qwen reasoning settings and semantic ranking with simulated vectors. Browser checks covered clipboard text, Markdown export, PDF search, narrow viewport width and simulated speech input and playback. Physical audio, real embedding quality, live inference on this build and Windows batch execution require a local check.

For a live smoke test, send “My demo name is Alex”, then ask “What name did I give you?” in the same chat. Regenerate, create a new conversation and reopen the first one. Try the sample notes with both search modes and verify the numbers against the source. In a non-sensitive test chat, dictate a short question, review it, send it and play the answer. Switch the theme and verify that the controls remain legible.

## Suggested evaluation

Build a held-out set of questions with expected passage IDs and an additional set of unanswerable questions. Measure the fraction of answerable queries with a correct passage in the top three, the fraction of unsupported queries returning matches and median latency on a named machine. Compare TF-IDF with dense embeddings on the same split. Review generated claims separately. No benchmark scores are claimed.

## Applying the archive

For an existing clone, create a working branch with a clean working tree. Copy the extracted contents including hidden configuration folders into the clone, preserving its .git directory. Review git status and git diff, then run the checks before committing. Do not include your environment or private documents.
