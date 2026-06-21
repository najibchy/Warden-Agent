import json
from datetime import datetime
from pathlib import Path

from .config import HISTORY_DIR, ensure_dirs


def new_session_id() -> str:
    return datetime.now().strftime("%Y%m%d_%H%M%S")


def session_path(session_id: str) -> Path:
    ensure_dirs()
    return HISTORY_DIR / f"{session_id}.json"


def save_session(session_id: str, messages: list):
    with open(session_path(session_id), "w") as f:
        json.dump(messages, f, indent=2)


def load_session(session_id: str) -> list:
    with open(session_path(session_id)) as f:
        return json.load(f)


def list_sessions() -> list:
    ensure_dirs()
    files = sorted(HISTORY_DIR.glob("*.json"), reverse=True)
    return [f.stem for f in files]


def latest_session_id():
    sessions = list_sessions()
    return sessions[0] if sessions else None
