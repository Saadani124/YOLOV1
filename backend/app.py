"""
ScanVD — Video Content Scanner Backend
app.py — application factory

Wires together:
 - CORS middleware
 - API routers  (upload / search / video)
 - Static frontend mount
"""

import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

# Import routers (also triggers config + whisper model load on startup)
from backend.routes import upload, search, video

app = FastAPI(title="ScanVD - Video Content Scanner")

# ── CORS ──────────────────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── API routers ───────────────────────────────────────────────────────────────
app.include_router(upload.router, prefix="/api")
app.include_router(search.router, prefix="/api")
app.include_router(video.router, prefix="/api")

# ── Serve frontend static files ───────────────────────────────────────────────
_FRONTEND_DIR = os.path.abspath(
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "frontend")
)
print(f"Frontend directory: {_FRONTEND_DIR}")
if os.path.exists(_FRONTEND_DIR):
    app.mount("/", StaticFiles(directory=_FRONTEND_DIR, html=True), name="frontend")
else:
    print(f"WARNING: Frontend directory not found at {_FRONTEND_DIR}")
