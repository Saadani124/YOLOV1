# ScanVD — AI-Powered Video Moment Finder

> Upload a video. Type what you're looking for. Jump straight to that moment.

ScanVD uses [OpenAI Whisper](https://github.com/openai/whisper) to transcribe your video with word-level timestamps, then lets you search the transcript to find the exact second of any spoken word or phrase.

---

## ✨ Features

- 🎥 **Drag-and-drop upload** — MP4, AVI, MOV, MKV, WebM, FLV, WMV, M4V
- 🤖 **AI transcription** — powered by OpenAI Whisper (runs fully offline, on your machine)
- 🔍 **Instant search** — exact match, word-level timestamps, and fuzzy fallback
- ⏱️ **Jump-to-timestamp** — click any result to seek the video player to that moment
- 📄 **Full transcript viewer** — collapsible panel with the complete transcription
- 🌐 **Zero-config frontend** — plain HTML/CSS/JS served directly by the FastAPI backend

---

## 🖼️ Demo

| Upload & Transcribe | Search Results |
|---|---|
| Drag-drop a video → Whisper transcribes it | Type a phrase → jump to the exact second |

---

## 🏗️ Tech Stack

| Layer | Technology |
|---|---|
| **Backend** | Python 3.10+, FastAPI, Uvicorn |
| **AI / STT** | OpenAI Whisper (`base` model by default) |
| **Audio extraction** | ffmpeg (system) or `imageio-ffmpeg` (auto-fallback) |
| **Frontend** | Vanilla HTML, CSS, JavaScript |
| **Fonts** | Inter (Google Fonts) |

---

## 🚀 Quick Start

### 1. Prerequisites

- **Python 3.10+**
- **ffmpeg** — required by Whisper to extract audio from video files

  ```bash
  # Windows (winget)
  winget install --id=Gyan.FFmpeg -e

  # macOS (Homebrew)
  brew install ffmpeg

  # Ubuntu / Debian
  sudo apt install ffmpeg
  ```

  > **Tip:** If you'd rather not install system ffmpeg, the project auto-detects
  > `imageio-ffmpeg` as a fallback. Just `pip install imageio-ffmpeg`.

### 2. Clone & set up

```bash
git clone https://github.com/<your-username>/scanvd.git
cd scanvd

# Create and activate a virtual environment (recommended)
python -m venv venv

# Windows
venv\Scripts\activate
# macOS / Linux
source venv/bin/activate

pip install -r requirements.txt
```

> **First run note:** Whisper will automatically download the `base` model
> (~150 MB) on first startup. Subsequent starts are instant.

### 3. Run

```bash
python run.py
```

Open **http://localhost:8000** in your browser. That's it — the backend serves the frontend automatically.

---

## 📁 Project Structure

```
scanvd/
├── backend/
│   ├── __init__.py
│   ├── app.py              # FastAPI factory — wires routers + static mount
│   ├── config.py           # ffmpeg discovery, constants (UPLOAD_DIR, etc.)
│   ├── whisper_loader.py   # Whisper model load + ffmpeg monkey-patch
│   ├── store.py            # In-memory transcription store
│   ├── models.py           # Pydantic request/response schemas
│   ├── utils.py            # format_time helper
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── upload.py       # POST /api/upload
│   │   ├── search.py       # POST /api/search
│   │   └── video.py        # GET  /api/video/{id}, /api/transcript/{id}
│   └── uploads/            # Temporary video storage (git-ignored)
├── frontend/
│   ├── index.html          # Single-page UI
│   ├── style.css           # All styles
│   └── app.js              # All client-side logic
├── requirements.txt
├── run.py                  # Entry point — starts Uvicorn
└── README.md
```

---

## ⚙️ Configuration

| Setting | Where | Default | Notes |
|---|---|---|---|
| Whisper model | `backend/app.py` line 136 | `base` | Change to `small`, `medium`, or `large` for higher accuracy (slower + more RAM) |
| Server port | `run.py` | `8000` | Change `port=8000` |
| Upload directory | `backend/app.py` | `backend/uploads/` | Cleaned up on each restart |

---

## 🔌 API Reference

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/api/upload` | Upload a video file; returns `video_id` + transcription |
| `POST` | `/api/search` | Search transcript by `video_id` + `query` |
| `GET` | `/api/video/{video_id}` | Stream the raw video file |
| `GET` | `/api/transcript/{video_id}` | Fetch full transcript & segments |

Interactive docs available at **http://localhost:8000/docs** (Swagger UI).

---

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feat/your-feature`
3. Commit your changes: `git commit -m "feat: add your feature"`
4. Push: `git push origin feat/your-feature`
5. Open a Pull Request

---

## 📄 License

MIT — see [LICENSE](LICENSE) for details.
