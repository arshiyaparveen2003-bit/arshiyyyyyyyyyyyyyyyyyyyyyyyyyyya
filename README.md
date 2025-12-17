# GuppShupp Memory & Personality (Local Dev)

## Prerequisites

- Windows with PowerShell
- Python 3.11+

## 1) Clone and create virtual environment

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
.venv\Scripts\python -m pip install -r requirements.txt
```

## 2) Configure LLM providers (optional)

You can run heuristics only (no LLM). To enable LLM extraction, set one or both keys.

- Groq (recommended default):
  - Create `.env` in project root with:
    ```
    GROQ_API_KEY=YOUR_GROQ_KEY
    ```
  - Default model: `llama-3.1-8b-instant`

- OpenAI (optional):
  - In `.env`:
    ```
    OPENAI_API_KEY=YOUR_OPENAI_KEY
    ```
  - Default model: `gpt-4o-mini`

## 3) Start API servers

Run one or both for convenience.

- Primary server on 8000:
```powershell
.venv\Scripts\uvicorn app.main:app --reload --port 8000
```

- Secondary server on 8001 (optional, useful for testing multiple configs):
```powershell
.venv\Scripts\uvicorn app.main:app --reload --port 8001
```

Health check:
- http://127.0.0.1:8000/health
- http://127.0.0.1:8001/health

## 4) Run the Streamlit tester UI

In a new terminal (venv active):
```powershell
.venv\Scripts\streamlit run streamlit_app.py --server.port 8501
```

Open http://localhost:8501 and set in the sidebar:
- API Base URL: `http://127.0.0.1:8001` (or 8000 if you prefer)
- Provider: `groq` (or `openai`)
- Model: `llama-3.1-8b-instant` (or `gpt-4o-mini`)

Click “Run Extraction”, then “Transform Reply”. Errors from the API are shown with full body and status.

## 5) Example requests (PowerShell)

Extract with Groq:
```powershell
$body = @{
  messages = @(
    @{ role = "user"; content = "I'm a night owl and usually work late. I live in Bangalore." },
    @{ role = "user"; content = "I get frustrated when apps crash again and again." }
  )
  use_llm = $true
  provider = "groq"
  model = "llama-3.1-8b-instant"
} | ConvertTo-Json -Depth 5

Invoke-RestMethod -Uri "http://127.0.0.1:8001/api/extract" -Method POST -ContentType "application/json" -Body $body |
  ConvertTo-Json -Depth 10
```

Transform reply:
```powershell
$transformBody = @{
  base_reply = "Thanks for the details. Here's what we can do next."
  personality = @{ id = "calm_mentor" }
  memories = ($resp.memories)
} | ConvertTo-Json -Depth 15

Invoke-RestMethod -Uri "http://127.0.0.1:8001/api/transform" -Method POST -ContentType "application/json" -Body $transformBody |
  ConvertTo-Json -Depth 10
```

## 6) API reference (JSON)

- POST `/api/extract`
  ```json
  {
    "messages": [{ "role": "user", "content": "I prefer dark mode" }],
    "use_llm": true,
    "provider": "groq",
    "model": "llama-3.1-8b-instant"
  }
  ```

- POST `/api/transform`
  ```json
  {
    "base_reply": "Thanks for the details.",
    "personality": { "id": "calm_mentor" },
    "memories": { "preferences": [], "emotions": [], "facts": [] }
  }
  ```

## 7) Tests

```powershell
.venv\Scripts\python -m pytest -q
```

## 8) Troubleshooting

- 400 from `/api/extract` with LLM: likely provider/model error. Try `llama-3.1-8b-instant` (Groq) or uncheck “Use LLM”.
- Ensure `.env` has `GROQ_API_KEY` or `OPENAI_API_KEY` and that the terminal running uvicorn sees it.
- If Groq errors about httpx proxies: ensure `httpx==0.27.2` (already pinned in requirements).
- Port issues: verify health endpoints on the selected port.

## Project Structure

```
guppshupp/
  app/
    main.py                 # FastAPI app
    schemas.py              # Pydantic models
    memory/heuristics.py    # Heuristic memory extractor
    personality/engine.py   # Personality transformer
    routers/
      extract.py            # POST /api/extract
      transform.py          # POST /api/transform
  streamlit_app.py          # Local testing UI
  tests/test_heuristics.py  # Basic unit tests
  requirements.txt
  README.md
  .env (not committed)
```

## Notes
- Heuristic extraction first; easy to swap in an LLM later.
- Personalities: `calm_mentor`, `witty_friend`, `therapist`.
- LLM extraction requires `OPENAI_API_KEY` or `GROQ_API_KEY`. If LLM output is invalid/empty, the API falls back to heuristics.
- Groq recommended model: `llama-3.1-8b-instant`.
