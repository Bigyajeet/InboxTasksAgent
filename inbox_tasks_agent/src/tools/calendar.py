
from datetime import datetime, timedelta, timezone
import os
import uuid

# Simple IST timezone (UTC+5:30)
IST = timezone(timedelta(hours=5, minutes=30))

def _escape(s: str) -> str:
    return s.replace("\\", "\\\\").replace(",", "\\,").replace(";", "\\;").replace("\n", "\\n")

def tasks_to_ics(tasks, default_hour=9, default_minute=0):
    lines = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:-//InboxTasksAgent//EN",
        "CALSCALE:GREGORIAN",
    ]
    now = datetime.now(IST).strftime("%Y%m%dT%H%M%S")
    for t in tasks:
        due = t.get("due_date")
        title = t.get("title", "Task")
        if not due:
            continue
        try:
            # due is ISO string with offset; normalize to date portion
            due_dt = datetime.fromisoformat(due)
        except Exception:
            continue
        # Create a 30-min event at due date @ 09:00 IST (or given time if present)
        start = due_dt
        if due_dt.hour == 0 and due_dt.minute == 0:
            start = due_dt.replace(hour=default_hour, minute=default_minute)
        end = start + timedelta(minutes=30)

        uid = t.get("id") or str(uuid.uuid4())
        lines += [
            "BEGIN:VEVENT",
            f"UID:{uid}@inbox-tasks-agent",
            f"DTSTAMP:{now}",
            f"DTSTART:{start.strftime('%Y%m%dT%H%M%S')}",
            f"DTEND:{end.strftime('%Y%m%dT%H%M%S')}",
            f"SUMMARY:{_escape(title)}",
            "END:VEVENT",
        ]
    lines.append("END:VCALENDAR")
    return "\n".join(lines)

def write_ics(tasks, path=os.path.join("output", "tasks.ics")):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    ics = tasks_to_ics(tasks)
    with open(path, "w", encoding="utf-8") as f:
        f.write(ics)
