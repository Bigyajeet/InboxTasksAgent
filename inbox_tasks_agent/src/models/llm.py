
import os
import re
import uuid
from datetime import datetime, timedelta, timezone
from typing import List, Dict, Optional
from dateutil import parser as dateparser

IST = timezone(timedelta(hours=5, minutes=30))

VERB_HINTS = [
    "call", "email", "send", "follow up", "follow-up", "prepare", "draft", "review",
    "update", "post", "shoot", "record", "design", "edit", "publish", "plan",
    "meet", "schedule", "invoice", "collect", "confirm", "book"
]

DUE_PATTERNS = [
    r"\b(?:due|deadline|by)\s*[:\-]?\s*(?P<date>[A-Za-z0-9 ,\-\/]+)",
]

CHECKBOX_PATTERNS = [
    r"^\s*[-*]\s*\[\s*\]\s*(?P<title>.+)$",  # - [ ] task
    r"^\s*[-*]\s+(?P<title>.+)$",            # - task
    r"^\s*\d+\.\s+(?P<title>.+)$",           # 1. task
    r"^\s*(?:TODO|Task)\s*[:\-]\s*(?P<title>.+)$", # TODO: task
]

def summarize_text(text: str, max_len: int = 160) -> str:
    # Simple heuristic: first non-empty line or first sentence
    for line in text.splitlines():
        s = line.strip()
        if s:
            # cut at sentence end
            m = re.split(r'(?<=[.!?])\s+', s)
            first = m[0] if m else s
            return first[:max_len]
    return (text[:max_len] + "...") if len(text) > max_len else text

def _parse_relative_dates(s: str) -> Optional[datetime]:
    s = s.strip().lower()
    now = datetime.now(IST)
    if s in ["today"]:
        return now.replace(hour=0, minute=0, second=0, microsecond=0)
    if s in ["tomorrow", "tmrw"]:
        d = now + timedelta(days=1)
        return d.replace(hour=0, minute=0, second=0, microsecond=0)
    if s in ["next week"]:
        d = now + timedelta(days=7)
        return d.replace(hour=0, minute=0, second=0, microsecond=0)
    return None

def _parse_date_any(s: str) -> Optional[datetime]:
    # Try relative first
    rel = _parse_relative_dates(s)
    if rel:
        return rel
    try:
        dt = dateparser.parse(s, dayfirst=False, fuzzy=True)
        if dt is None:
            return None
        # Assume IST if no tz
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=IST)
        return dt.astimezone(IST)
    except Exception:
        return None

def _has_action_verb(s: str) -> bool:
    sl = s.lower()
    return any(v in sl for v in VERB_HINTS)

def extract_tasks(text: str, source_file: str) -> List[Dict]:
    tasks: List[Dict] = []
    lines = text.splitlines()
    for i, line in enumerate(lines, start=1):
        stripped = line.strip()
        if not stripped:
            continue
        # Match task-like lines
        title = None
        for pat in CHECKBOX_PATTERNS:
            m = re.match(pat, stripped, flags=re.IGNORECASE)
            if m:
                title = m.group("title").strip()
                break
        # If not checkbox style, treat as task if it "looks" like one
        if title is None and _has_action_verb(stripped) and len(stripped) <= 200:
            title = stripped

        if title:
            # Try to find due date on same line
            due_dt = None
            for dp in DUE_PATTERNS:
                dm = re.search(dp, stripped, flags=re.IGNORECASE)
                if dm:
                    due_dt = _parse_date_any(dm.group("date"))
                    break
            # Also search next line for "due:" hint if not found
            if due_dt is None and i < len(lines):
                nxt = lines[i].strip()
                for dp in DUE_PATTERNS:
                    dm = re.search(dp, nxt, flags=re.IGNORECASE)
                    if dm:
                        due_dt = _parse_date_any(dm.group("date"))
                        break

            task = {
                "id": f"task-{uuid.uuid4()}",
                "title": title,
                "due_date": due_dt.isoformat() if due_dt else None,
                "priority": "medium",
                "source_file": source_file,
                "summary": summarize_text(text, max_len=120),
            }
            tasks.append(task)
    return tasks
