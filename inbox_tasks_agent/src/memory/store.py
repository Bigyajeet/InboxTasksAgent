
import json
import os
from typing import Dict, Any, List

STATE_FILE = os.path.join("state", "processed.json")

def _ensure_dirs():
    os.makedirs("state", exist_ok=True)
    os.makedirs("output", exist_ok=True)

def load_state() -> Dict[str, Any]:
    _ensure_dirs()
    if not os.path.exists(STATE_FILE):
        return {"hashes": {}, "tasks": []}
    with open(STATE_FILE, "r", encoding="utf-8") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return {"hashes": {}, "tasks": []}

def save_state(state: Dict[str, Any]) -> None:
    _ensure_dirs()
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=2)

def write_tasks(tasks: List[Dict[str, Any]]) -> None:
    _ensure_dirs()
    with open(os.path.join("output", "tasks.json"), "w", encoding="utf-8") as f:
        json.dump(tasks, f, ensure_ascii=False, indent=2)
