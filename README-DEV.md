# Subizer Dev Starter

This is a minimal dev environment for a web app that:
- uploads a lecture video in English
- extracts audio server-side with FFmpeg
- transcribes to English (Whisper via `faster-whisper`)
- translates to Vietnamese with poker-aware glossary + TM hooks
- returns SRT for download

## Option A — Docker (recommended)

Prereqs: Docker Desktop 4.x+

```bash
docker compose up --build
```
- Backend (FastAPI): http://localhost:8000/docs
- Frontend (Vite dev): http://localhost:5173/

## Option B — Native (no Docker)

### 1) Backend
Prereqs: Python 3.11+, FFmpeg in PATH.

- Linux/macOS: `sudo apt-get install ffmpeg` or `brew install ffmpeg`
- Windows: `choco install ffmpeg` or use WSL (recommended)

```bash
cd backend
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Backend will be at http://localhost:8000/docs

### 2) Frontend
Prereqs: Node 20+

```bash
cd frontend
npm i
npm run dev
```
Frontend will be at http://localhost:5173/

Vite dev server is configured to proxy `/upload` and `/download_srt` to the backend.
If you run the frontend in Docker, the proxy targets the `backend` service via `BACKEND_URL` env.

## Notes
- Glossary seed is in `backend/app/glossary.csv`. Edit to teach poker terminology.
- Translation Memory (TM) hook is stubbed; wire it to a DB later.
- For GPU ASR: install NVIDIA drivers + CUDA + `nvidia-container-toolkit`, change Docker compose to add GPU access and pick a larger Whisper model.