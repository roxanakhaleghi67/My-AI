# AI Assistant API

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE) ![Python](https://img.shields.io/badge/python-3.11-blue) ![FastAPI](https://img.shields.io/badge/FastAPI-0.116-009688)

A small FastAPI service that sends a user message to an OpenAI chat model through LangChain,
keeps a per-session conversation memory, and logs each exchange in SQLite.

**Status:** working prototype with automated tests and CI. The API starts and answers
`GET /health` without a key; a real `POST /chat` needs `OPENAI_API_KEY`.

## Endpoints

| Method | Path | Purpose |
| --- | --- | --- |
| `GET` | `/health` | Liveness probe; returns `{"status": "ok"}` without touching the model |
| `POST` | `/chat` | Sends a message and returns the model reply, using the session memory |
| `GET` | `/docs` | Interactive API documentation (Swagger UI) |

## How it works

- `POST /chat` accepts `message` and an optional `session_id` (default `"default"`).
- `app/agent.py` builds a `ConversationChain` with a `ConversationBufferMemory` **per session**,
  so the model sees the earlier turns of that session.
- The model client is created lazily, so importing the application never requires a key and
  never performs network access.
- Each exchange is stored in SQLite through SQLAlchemy (`app/db.py`).
- `python-dotenv` is used when it is installed; otherwise the process environment is used.

## Configuration

| Variable | Default | Purpose |
| --- | --- | --- |
| `OPENAI_API_KEY` | — | Required for `POST /chat` |
| `OPENAI_MODEL` | `gpt-4o-mini` | Chat model name |
| `OPENAI_TEMPERATURE` | `0.3` | Sampling temperature |

Copy `.env.example` to `.env` and fill in the key, or set the variables in the environment.

## Project structure

```text
app/
  main.py      # FastAPI application: /chat, /health
  agent.py     # lazy model client and per-session conversation memory
  schemas.py   # request and response models
  db.py        # SQLite storage
tests/         # API, agent and storage tests (no network)
Dockerfile
docker-compose.yml
requirements.txt
.env.example
```

## Local development

```bash
python -m venv .venv
.venv/bin/python -m pip install -r requirements.txt   # Windows: .venv\Scripts\python.exe
.venv/bin/python -m uvicorn app.main:app --reload
```

Set the key in the environment or in `.env`, then open <http://127.0.0.1:8000/docs> to try the
endpoints. Requests call an external model service and may incur charges.

## Run the tests

The tests use a stubbed model and never make a network call:

```bash
python -m pytest -q
```

CI runs the same suite (`ruff` lint + `pytest`) on every push.

## Docker

```bash
docker compose up --build
```

or manually:

```bash
docker build -t my-ai .
docker run -p 8000:8000 -e OPENAI_API_KEY="..." my-ai
```

## Request and response

```http
POST /chat
Content-Type: application/json

{"message": "Explain the difference between a list and a tuple in Python.", "session_id": "alice"}
```

```json
{"reply": "Model-generated text"}
```

The reply above only illustrates the schema; it is not a saved model output.

## Request flow

```mermaid
flowchart LR
    A[Client] --> B[FastAPI POST /chat]
    B --> C[ConversationChain]
    C --> M[Session memory]
    C --> D[External model service]
    D --> C
    B --> E[SQLite conversation log]
    B --> A
```

## Known limitations

- Memory lives in the process and is lost on restart. The SQLite table stores the exchanges but
  has no session-id column, so a session cannot be rebuilt from the database yet.
- Internal exception messages are returned to the client, and there is no authentication or rate
  limiting. Both are needed before a shared public deployment.
- Tool use, document retrieval and streaming responses are not implemented.

## License

MIT — see [LICENSE](LICENSE). Built by [Roxana Khaleghi](https://github.com/roxanakhaleghi67).

---

## فارسی

سرویس FastAPI + LangChain + SQLite برای چت با مدل زبانی، با حافظهٔ گفتگو برای هر نشست.

### ویژگی‌ها
- endpoint چت (`POST /chat`) با `message` و `session_id` اختیاری
- حافظهٔ گفتگو برای هر نشست (`ConversationChain` + `ConversationBufferMemory`)
- endpoint سلامت (`GET /health`) که بدون کلید هم پاسخ می‌دهد
- مدل و دما با متغیرهای محیطی `OPENAI_MODEL` و `OPENAI_TEMPERATURE` قابل تنظیم است
- تست‌های خودکار بدون تماس شبکه‌ای (`pytest`)
