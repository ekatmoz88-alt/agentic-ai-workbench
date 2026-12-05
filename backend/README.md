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

Open the API explorer at `http://127.0.0.1:8000/docs`.

## Agent modes

- **Deterministic demo:** leave `LLM_API_KEY` empty and keep the default remote `LLM_BASE_URL`. No LLM calls are made.
- **Local Ollama:** install Ollama, download a local model, then set the following values in `backend/.env`:

  ```env
  LLM_API_KEY=
  LLM_BASE_URL=http://localhost:11434/v1
  LLM_MODEL=qwen2.5:0.5b
  LLM_TIMEOUT_SECONDS=120
  ```

  The backend supplies a local placeholder token that Ollama ignores. No paid API key is used.
- **Remote API:** set the provider's real API key, base URL, and model. Remote providers may charge for usage.

For local model instructions, see https://ollama.com/download/linux and the Ollama OpenAI compatibility guide.

## Test

```bash
PYTHONPATH=. pytest
```
