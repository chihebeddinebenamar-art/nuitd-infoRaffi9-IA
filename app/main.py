from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from starlette.responses import FileResponse
from pathlib import Path
from app.api import chatbot

# ------------------------------------------------------------------------------
# App metadata
# ------------------------------------------------------------------------------
app = FastAPI(
    title="Rafiq-AI – Secrétaire virtuel",
    description="Rafiq-AI, secrétaire virtuel intelligent pour le Défi National Nuit de l'Info 2025, "
                "capable de répondre aux questions à partir d'une base de connaissances (PDF, texte, etc.).",
    version="1.0.0",
)

# If you later add auth:
# app.add_middleware(JWTMiddleware)

# ------------------------------------------------------------------------------
# CORS (for dev: allow all; tighten this in production)
# ------------------------------------------------------------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],      
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ------------------------------------------------------------------------------
# Static files and paths
# ------------------------------------------------------------------------------
# BASE_DIR = .../app
BASE_DIR = Path(__file__).resolve().parent

# We assume you keep `static/index.html` under app/static/
STATIC_DIR = BASE_DIR / "static"
TEMPLATES_DIR = BASE_DIR / "templates"  # kept if you need templates later

# /static -> serve images, JS, CSS
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


# ------------------------------------------------------------------------------
# Routers
# ------------------------------------------------------------------------------
# All Rafiq-AI API endpoints under /api
app.include_router(
    chatbot.router,
    prefix="/api",
    tags=["rafiq_ai"],
)


# ------------------------------------------------------------------------------
# Home page -> serve the Rafiq-AI web interface (index.html)
# ------------------------------------------------------------------------------
@app.get("/", include_in_schema=False)
async def home():
    """
    Serve the main Rafiq-AI web interface.
    This page should contain:
    - file upload (PDF / texte)
    - chat UI to talk with Rafiq-AI
    """
    index_file = STATIC_DIR / "index.html"
    if not index_file.exists():
        raise HTTPException(
            status_code=500,
            detail=f"index.html not found at: {index_file}"
        )
    return FileResponse(index_file, media_type="text/html")
