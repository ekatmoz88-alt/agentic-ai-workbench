# Backend

## Run locally

From the repository root:

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open the interactive API docs at `http://127.0.0.1:8000/docs`.

## Test

```bash
cd backend
PYTHONPATH=. pytest
```

The current agent registry is a mock. It confirms the API shape only; it does not yet execute agent workflows or call an LLM.
