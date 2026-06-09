"""Application configuration for the local YouTube AutoStudio app."""

from pathlib import Path

from dotenv import load_dotenv
import os


BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

PEXELS_API_KEY = os.getenv("PEXELS_API_KEY", "").strip()

CLIENT_SECRET_FILE = "client_secret.json"
TOKEN_FILE = "token.json"
SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]

VOICE_DIR = "data/voice"
OUTPUT_DIR = "data/output"
TEMP_DIR = "data/temp"
ASSETS_DIR = "data/assets"

DATA_DIRECTORIES = [ASSETS_DIR, VOICE_DIR, OUTPUT_DIR, TEMP_DIR]


def project_path(relative_path: str) -> Path:
    """Return an absolute path inside the project directory."""
    return BASE_DIR / relative_path


def ensure_directories() -> None:
    """Create all runtime data directories if they do not exist."""
    for directory in DATA_DIRECTORIES:
        project_path(directory).mkdir(parents=True, exist_ok=True)
