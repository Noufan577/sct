# MeetGraph

MeetGraph is a local-first commitment tracking layer for Meetily. It pulls meeting transcripts from Meetily (or transcribes uploaded audio), extracts actionable commitments with verbatim transcript evidence, resolves speaker identities across meetings, and lets you query commitment history and timelines through a web UI and REST API.

## Requirements

- **Python 3.10+** (tested on Python 3.12)
- **Meetily API**: A running Meetily instance (default `http://127.0.0.1:8420`) and API key for fetching meetings and transcripts.
- **Ollama API**: A running Ollama instance (default `http://localhost:11434`) with a local model pulled (e.g. `llama3` or `gemma3:4b`) for commitment extraction, speaker resolution, and Q&A.
- **Optional**:
  - `SARVAM_API_KEY` (or `GEMINI_API_KEY`) for audio transcription via `/transcribe` (falls back to local `wav2vec2` for 16 kHz mono WAV files if `torch` and `transformers` are installed).
  - SMTP credentials (`SMTP_SERVER`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASSWORD`, `SMTP_FROM`) for automated slipped-deadline email alerts.

## Setup

1. Create and activate a virtual environment inside `backend/`:

   ```powershell
   cd backend
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   cd ..
   ```

2. Create a `.env` file in the `meetgraph/` root from `.env.example`:

   ```powershell
   Copy-Item .env.example .env
   ```

   Update `.env` with your Meetily and Ollama settings:

   ```env
   MEETILY_BASE_URL=http://127.0.0.1:8420
   MEETILY_API_KEY=your-meetily-key-here

   OLLAMA_BASE_URL=http://localhost:11434
   OLLAMA_MODEL=gemma3:4b

   DATABASE_URL=sqlite:///./meetgraph.db
   ```

3. Make sure Ollama is running and the configured model is available:

   ```powershell
   ollama pull gemma3:4b
   ```

## Running the App

From the `meetgraph/` root directory (so `.env` and `meetgraph.db` resolve consistently):

1. (Optional) Seed demo data:

   ```powershell
   backend\.venv\Scripts\python scripts\seed_demo.py
   ```

2. Start the FastAPI server:

   ```powershell
   backend\.venv\Scripts\uvicorn app.main:app --app-dir backend --reload --host 127.0.0.1 --port 8000
   ```

3. Open the app in your browser:

   - Web UI: `http://127.0.0.1:8000`
   - API docs: `http://127.0.0.1:8000/docs`
   - Health check: `http://127.0.0.1:8000/health`

## Running Tests

From `meetgraph/backend`:

```powershell
.\.venv\Scripts\pytest
```

## Project Structure

- `backend/app/main.py` - FastAPI entrypoint, background deadline monitor, and static UI serving
- `backend/app/api/routes/` - REST endpoints for meetings, commitments, timeline, graph, Q&A, sync, and transcription
- `backend/app/services/` - Commitment extraction, speaker resolution, cross-meeting linking, Q&A, recap, and transcription logic
- `backend/app/graph/store.py` - In-memory LadybugDB graph builder and Cypher queries
- `backend/app/integrations/` - Clients for Meetily, Ollama, Sarvam, and wav2vec2
- `frontend/index.html` - Single-file web interface
- `scripts/` - Helper scripts for demo seeding, DB checks, and integration testing
