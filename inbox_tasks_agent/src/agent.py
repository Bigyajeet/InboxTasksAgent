
import argparse
import hashlib
import os
import sys
import time
from typing import List, Dict, Any

from .memory.store import load_state, save_state, write_tasks
from .models.llm import summarize_text, extract_tasks
from .tools.calendar import write_ics

SUPPORTED_EXT = {".txt", ".md", ".eml"}

def file_hash(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()

def list_inbox_files(inbox: str) -> List[str]:
    files = []
    for root, _, filenames in os.walk(inbox):
        for name in filenames:
            ext = os.path.splitext(name)[1].lower()
            if ext in SUPPORTED_EXT:
                files.append(os.path.join(root, name))
    files.sort()
    return files

def process_once(inbox: str, state: Dict[str, Any]) -> Dict[str, Any]:
    hashes = state.get("hashes", {})
    tasks = state.get("tasks", [])

    files = list_inbox_files(inbox)
    new_any = False

    for path in files:
        try:
            h = file_hash(path)
        except Exception as e:
            print(f"[warn] cannot hash {path}: {e}", file=sys.stderr)
            continue
        if hashes.get(path) == h:
            continue  # already processed

        try:
            with open(path, "r", encoding="utf-8", errors="ignore") as f:
                text = f.read()
        except Exception as e:
            print(f"[warn] cannot read {path}: {e}", file=sys.stderr)
            continue

        # Summarize & extract tasks (heuristics)
        summary = summarize_text(text)
        extracted = extract_tasks(text, source_file=path)

        if extracted:
            print(f"[info] {path}: extracted {len(extracted)} task(s)")
            tasks.extend(extracted)
        else:
            print(f"[info] {path}: no tasks found")

        # mark processed
        hashes[path] = h
        new_any = True

    state["hashes"] = hashes
    state["tasks"] = tasks

    # Write outputs
    write_tasks(tasks)
    write_ics(tasks)

    if new_any:
        print("[ok] Wrote output/tasks.json and output/tasks.ics")
    else:
        print("[ok] Nothing new; outputs unchanged")

    return state

def cmd_once(args):
    state = load_state()
    state = process_once(args.inbox, state)
    save_state(state)

def cmd_run(args):
    state = load_state()
    print(f"[run] Watching '{args.inbox}' every {args.interval}s. Press Ctrl+C to stop.")
    try:
        while True:
            state = process_once(args.inbox, state)
            save_state(state)
            time.sleep(args.interval)
    except KeyboardInterrupt:
        print("\n[run] Stopped.")

def main():
    parser = argparse.ArgumentParser(description="Inbox → Tasks Agent (free, no-key default)")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_once = sub.add_parser("once", help="Process inbox once")
    p_once.add_argument("--inbox", default="./examples", help="Folder to scan for .txt/.md/.eml")
    p_once.set_defaults(func=cmd_once)

    p_run = sub.add_parser("run", help="Watch inbox continuously (simple polling)")
    p_run.add_argument("--inbox", default="./examples", help="Folder to scan for .txt/.md/.eml")
    p_run.add_argument("--interval", type=int, default=5, help="Polling interval (seconds)")
    p_run.set_defaults(func=cmd_run)

    args = parser.parse_args()
    args.func(args)

if __name__ == "__main__":
    main()
