# MeetGraph

MeetGraph is a local-first commitment memory layer for Meetily. It ingests meeting transcripts from Meetily (or transcribes uploaded audio), extracts actionable commitments linked to verbatim transcript quotes, resolves speaker identities across meetings, tracks deadline drift and completion status over time, and exposes a web UI and REST API for querying meeting history.

## How It Works

1. **Ingestion and Transcription**
   - Syncs meetings and transcript segments from a running Meetily instance (`MEETILY_BASE_URL`).
   - Supports standalone audio uploads (`POST /api/transcribe`) with a fallback chain: Sarvam Saaras -> Gemini -> Groq Whisper -> local offline `wav2vec2` (16 kHz mono WAV).

2. **Transcript Normalization and Speaker Resolution**
   - Normalizes Meetily's numeric speaker IDs and timestamps.
   - Resolves speaker names using previously confirmed identities in SQLite, regex self-introduction/greeting patterns, and Ollama LLM inference.

3. **Commitment Extraction**
   - Uses a local Ollama model to extract concrete task assignments (`DELIVERABLE`, `MEETING`, `COMMUNICATION`).
   - Applies a deterministic post-filter to remove conversational filler and verifies that every commitment maps to a real `segment_id` with verbatim quote evidence.

4. **Cross-Meeting Linking and Lifecycle Tracking**
   - Stores meetings, commitments, speaker identities, and an immutable `commitment_status_history` audit trail in SQLite.
   - Links similar tasks by the same person across meetings into chronological timelines and detects completion cues in later meetings.
   - Tracks deadline changes (`original_deadline` vs. current deadline) and runs a background monitor for `SLIPPED` commitments with optional SMTP email alerts.

5. **Graph, Q&A, and Recaps**
   - Builds an in-memory LadybugDB property graph (`Person -> Commitment -> Meeting` and cross-meeting `LINKED` edges) queried via Cypher (`GET /api/graph`).
   - Answers natural-language questions (`POST /api/query`) over retrieved evidence with citation validation, and generates recaps (`POST /api/recap`) in English (`en`), Malayalam (`ml`), or Manglish (`manglish`), falling back to extractive summaries if Ollama is unavailable.

## Requirements

- **Python 3.10+** (tested on Python 3.12)
- **Meetily API**: A running Meetily gateway (default `http://127.0.0.1:8420`) and API key for syncing meetings and transcripts.
- **Ollama API**: A running Ollama instance (default `http://localhost:11434`) with a local model pulled (e.g., `gemma3:4b` or `llama3`) for commitment extraction, speaker resolution, Q&A, recaps, and email drafting.
- **Optional**:
  - `SARVAM_API_KEY`, `GEMINI_API_KEY`, or `GROQ_API_KEY` for cloud audio transcription (or `torch` + `transformers` for offline `wav2vec2` WAV transcription).
  - `SMTP_SERVER`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASSWORD`, `SMTP_FROM` for reminder emails and slipped-deadline alerts.

Note: The app server, database, graph view, and extractive Q&A/recap fallbacks can still run locally without Meetily or Ollama using seeded or uploaded data.

## Setup

1. Create a virtual environment and install backend dependencies:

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

   Configure the values in `.env`:

   ```env
   MEETILY_BASE_URL=http://127.0.0.1:8420
   MEETILY_API_KEY=your-meetily-key-here

   OLLAMA_BASE_URL=http://localhost:11434
   OLLAMA_MODEL=gemma3:4b

   SARVAM_BASE_URL=https://api.sarvam.ai
   SARVAM_API_KEY=your-sarvam-key-here

   DATABASE_URL=sqlite:///./meetgraph.db
   ```

3. Pull the configured Ollama model if you are using local LLM features:

   ```powershell
   ollama pull gemma3:4b
   ```

## Running the Project

Run commands from the `meetgraph/` root directory so `.env` and `meetgraph.db` resolve to the same location:

1. (Optional) Seed the database with the demo multi-meeting dataset:

   ```powershell
   backend\.venv\Scripts\python scripts\seed_demo.py
   ```

2. Start the FastAPI server:

   ```powershell
   backend\.venv\Scripts\uvicorn app.main:app --app-dir backend --reload --host 127.0.0.1 --port 8000
   ```

3. Open the application:

   - Web UI: `http://127.0.0.1:8000`
   - API Documentation (Swagger): `http://127.0.0.1:8000/docs`
   - Health Check: `http://127.0.0.1:8000/health`

## Running Tests

From `meetgraph/backend`:

```powershell
.\.venv\Scripts\pytest -v
```

## Folder Structure

```text
meetgraph/
├── backend/
│   ├── app/
│   │   ├── api/                # FastAPI routes and response schemas
│   │   ├── core/               # Settings, logging, and error handlers
│   │   ├── db/                 # SQLAlchemy engine, session, and ORM models
│   │   ├── graph/              # In-memory LadybugDB graph store and Cypher queries
│   │   ├── integrations/       # Meetily, Ollama, Sarvam, and wav2vec2 clients
│   │   ├── models/             # Pydantic domain and ingestion models
│   │   ├── repositories/       # Database query and persistence repository
│   │   ├── services/           # Extraction, linking, Q&A, recap, STT, and alerts
│   │   └── main.py             # FastAPI app entrypoint and background deadline monitor
│   ├── tests/                  # Pytest unit, integration, and API tests
│   └── requirements.txt        # Backend Python dependencies
├── frontend/
│   └── index.html              # Single-file web UI served by FastAPI
├── scripts/
│   ├── migrate_db.py           # Schema migration helper for existing SQLite DBs
│   └── seed_demo.py            # Demo multi-meeting dataset seeder
├── demo_meeting_1.wav          # Sample audio files for transcription testing
├── demo_meeting_2.wav
├── demo_meeting_3.wav
├── .env.example                # Environment variable template
└── README.md
```
