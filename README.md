# RAG Chatbot: ask your documents

A small retrieval-augmented question-answering app. It indexes Markdown files, finds the most relevant passages for a question, and answers with cited sources. It runs fully offline by default and uses Claude for written answers when an API key is available.

**Stack:** Python 3.12, FastAPI, scikit-learn (TF-IDF with word n-grams), optional Anthropic SDK, plain HTML/JS front end, pytest, GitHub Actions.

## How it works
1. **Chunking:** each `.md` file is split by heading, then packed into passages of about 120 words.
2. **Retrieval:** passages are indexed with TF-IDF (unigrams and bigrams, sublinear term frequency). A question is scored by cosine similarity and the top *k* passages are returned.
3. **Answering:**
   - With `ANTHROPIC_API_KEY` set, the passages are sent to Claude with an instruction to answer only from the context and cite `[n]`.
   - Without a key, or if the API call fails, the best passage is returned as an extractive answer. The response `mode` field says which path ran.
4. **Sources:** every response lists the passages it used, with a similarity score.

## Run it
```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app.main:app --port 8000
```
Open http://127.0.0.1:8000. To use your own documents, put `.md` files in `docs/` or set `DOCS_DIR`.

To enable Claude answers, set the key as an environment variable. Never commit it:
```powershell
$env:ANTHROPIC_API_KEY = "<your key>"
```
Optionally set `CLAUDE_MODEL` to choose a model (default `claude-sonnet-5-5`).

## API
- `GET /api/health` returns index size and mode.
- `POST /api/ask` with `{"question": "...", "k": 3}` returns `{answer, mode, sources[]}`.

## Evaluation
`python -m eval.run_eval` checks whether the correct source file appears in the top 3 results for 22 paraphrased questions.

| Metric | Result |
|---|---|
| hit@1 | 100% |
| hit@3 | 100% |
| MRR | 1.000 |

**Read this number with care.** The corpus is 8 short files (34 passages) and I wrote both the documents and the questions, so this is a sanity check on retrieval plumbing, not a claim of general accuracy. It measures retrieval only, not the quality of Claude's written answers, and the Claude path has not been scored. TF-IDF also matches words, not meaning, so it will miss paraphrases that share no vocabulary with the documents.

## Tests and CI
`python -m pytest` runs 8 tests covering chunking, retrieval, fallback behaviour, the API and an evaluation quality gate (hit@3 >= 80%). GitHub Actions runs the tests and the evaluation on every push.

## Ideas for next steps
- Replace TF-IDF with dense embeddings or hybrid (BM25 + embeddings) retrieval and compare scores on the same eval set.
- Score generated answers (faithfulness and citation correctness), not just retrieval.
- Add PDF ingestion and a harder, independently written question set.
