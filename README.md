# សំឡេងខ្មែរ · Khmer Text to Speech

A small, responsive Khmer text-to-speech web app using Microsoft's Edge neural voices through the free `edge-tts` Python package. No API key or user account is required. It includes the two native Khmer voices, Sreymom and Piseth, adjustable speech rate and pitch, and MP3 playback/download.

## Run locally

Requires Python 3.10+ and an internet connection for the upstream speech service.

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
uvicorn app:app --reload
```

Open <http://localhost:8000>.

## Deploy on Render

This repository includes `render.yaml` for a Render Blueprint deployment:

1. Push this repository/branch to GitHub.
2. In Render, choose **New + → Blueprint** and connect the GitHub repository.
3. Review the `khmer-tts` web service and click **Apply**. Render builds from `requirements.txt` and starts the app with the port provided by Render.
4. Once deployed, open the service URL. The health check is at `/api/health`.

The blueprint selects Render's free instance where available. Free instances may sleep when idle and take a short time to wake. The service calls Edge TTS at generation time; it does not save submitted text or generated audio to disk. `edge-tts` is a free community client for Microsoft's online speech service, not a guaranteed Microsoft API/SLA; upstream availability, throttling, and terms may change. Keep text under 5,000 characters per request.

## API

- `GET /api/health` — health check
- `GET /api/voices` — the supported Khmer voice options
- `POST /api/speech` — JSON `{ "text": "...", "voice": "km-KH-SreymomNeural", "rate": 0, "pitch": 0 }`, returns MP3 audio
