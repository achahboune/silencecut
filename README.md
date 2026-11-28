# audio silence remover

SilenceCut is an **audio silence remover** that works directly in your browser. It automatically detects and cuts silent gaps from recordings, delivering a compact file ready for publishing without any upload or server‑side processing.

## Problem

Podcast creators and online educators spend a lot of time manually trimming dead air, pauses, and unwanted silence from their recordings. Traditional desktop editors require exporting the file, loading it into a separate application, and manually cutting each gap, which slows down production and interrupts the creative flow.

## Solution

SilenceCut is a browser extension that performs real‑time silence detection and removal locally in the browser. By keeping processing on the client side, it preserves privacy, speeds up workflow, and outputs a trimmed audio file that can be saved instantly.

## Who is it for

- **Podcast hosts** who need fast, reliable editing between episodes.
- **Online instructors** preparing lecture recordings for platforms such as Udemy or Coursera.
- **Content creators** looking for a lightweight, browser‑based audio trimming tool that fits into their existing workflow.

## Features

- Real‑time silence detection using a simple amplitude‑threshold algorithm.
- One‑click removal of detected silent gaps.
- Browser‑only processing – no file upload, no server‑side storage.
- Support for common audio formats (MP3, WAV, OGG) via the extension UI.
- Local export of the trimmed file ready for publishing.
- Lightweight FastAPI demo API with:
  - `GET /health` health check endpoint.
  - `POST /cut` endpoint that returns silence‑removal statistics for a WAV file.
- Dockerfile for easy local testing and deployment of the API.

## Use cases

- **Podcast editing:** Remove long intros, pauses between segments, and dead air to keep episodes tight and engaging.
- **Online course production:** Eliminate silent gaps between lecture slides or Q&A sections for smoother learning experiences.
- **Rapid content turnaround:** Publish audio updates quickly without waiting for manual editing.
- **Media compression:** Reduce file size by cutting unnecessary silence, saving bandwidth for listeners.

## Installation and configuration

```bash
pip install -r requirements.txt
uvicorn app:app --reload
```

For Docker users:

```bash
docker build -t silencecut .
docker run -p 8000:8000 silencecut
```

The API will be available at `http://localhost:8000`.

## Usage examples

### Browser extension
1. Install the SilenceCut extension from the Chrome Web Store.
2. Open any audio file in the browser (e.g., a podcast episode or lecture recording).
3. Click the **SilenceCut** button in the toolbar.
4. Review the preview of removed sections and confirm.
5. Download the trimmed file instantly.

### API demo
```bash
curl -X POST http://localhost:8000/cut \
  -F "file=@sample.wav" \
  -o result.json
```
The response contains statistics such as original duration, trimmed duration, and total silence removed.

## Limitations

- The detection algorithm works best with clear silence (below a configurable dB threshold); low‑level background noise may be interpreted as silence.
- Large audio files (>200 MB) may process slower due to browser memory constraints.
- The demo API currently supports only WAV files; other formats are handled by the extension UI but not by the `/cut` endpoint.
