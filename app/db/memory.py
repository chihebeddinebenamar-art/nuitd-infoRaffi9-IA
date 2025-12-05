from __future__ import annotations

import json
import os
from datetime import datetime
from pathlib import Path
from threading import Lock
from typing import Optional, Dict, Any

# ---------- Storage location ----------
PROJECT_ROOT = Path(__file__).resolve().parents[2]  # .../project_root/app/db/memory.py
STATIC_DIR = Path(os.getenv("STATIC_DIR", PROJECT_ROOT / "app/static"))
DB_DIR = STATIC_DIR / "db"
DB_DIR.mkdir(parents=True, exist_ok=True)

DB_PATH: Path = DB_DIR / "db_plant_conversations.json"

# ---------- Concurrency (single-process) ----------
_LOCK = Lock()

# ---------- Helpers ----------
def _now_iso() -> str:
    # ISO 8601 with Z to indicate UTC
    return datetime.utcnow().replace(microsecond=0).isoformat() + "Z"

def _ensure_store_exists() -> None:
    if not DB_PATH.exists():
        with DB_PATH.open("w", encoding="utf-8") as f:
            json.dump({}, f)

def _read_store() -> Dict[str, Any]:
    _ensure_store_exists()
    try:
        with DB_PATH.open("r", encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, dict) else {}
    except json.JSONDecodeError:
        # Reset corrupt file
        with DB_PATH.open("w", encoding="utf-8") as f:
            json.dump({}, f)
        return {}

def _atomic_write(data: Dict[str, Any]) -> None:
    tmp_path = DB_PATH.parent / (DB_PATH.name + ".tmp")
    with tmp_path.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    os.replace(tmp_path, DB_PATH)

# ---------- Public API (same signature/behavior as your Mongo version) ----------

TABLE_NAME = "plant_conversations"  # kept for compatibility

def get_recent_turns(session_id: str, k: int = 8) -> Dict[str, Any]:
    """
    Returns {"summary": str|None, "turns": [{"user": str, "assistant": str, "ts": ...}, ...]}
    Only last k turns are returned.
    """
    with _LOCK:
        store = _read_store()
        doc = store.get(session_id)
        if not doc:
            return {"summary": None, "turns": []}
        turns = doc.get("turns", [])
        return {"summary": doc.get("summary"), "turns": turns[-k:] if k else turns}

def append_turn(
    session_id: str,
    user_id: Optional[str],
    user_text: Optional[str],
    assistant_text: str,
    params: Optional[Dict[str, Any]] = None,
    image_path: Optional[str] = None,
    keep_last: int = 50,
    role: Optional[str] = None,
) -> Dict[str, Any]:
    now = _now_iso()
    turn = {
        "ts": now,
        "user": user_text or "",
        "role": role or "",
        "assistant": assistant_text or "",
        "image_path": image_path,
        "params": params or {},
    }

    with _LOCK:
        store = _read_store()
        doc = store.get(session_id)

        if not doc:
            doc = {
                "_id": session_id,
                "user_id": user_id,
                "created_at": now,
                "updated_at": now,
                "summary": None,
                "turns": [],
            }
            store[session_id] = doc

        # Update existing doc
        doc["updated_at"] = now
        if user_id is not None and not doc.get("user_id"):
            doc["user_id"] = user_id

        # Push and slice to keep last N turns
        turns = doc.get("turns", [])
        turns.append(turn)
        if keep_last and keep_last > 0:
            turns = turns[-keep_last:]
        doc["turns"] = turns

        _atomic_write(store)
        return doc

def set_summary(session_id: str, summary: str) -> None:
    now = _now_iso()
    with _LOCK:
        store = _read_store()
        doc = store.get(session_id)
        if not doc:
            doc = {
                "_id": session_id,
                "user_id": None,
                "created_at": now,
                "updated_at": now,
                "summary": summary,
                "turns": [],
            }
            store[session_id] = doc
        else:
            doc["summary"] = summary
            doc["updated_at"] = now
        _atomic_write(store)
