# Inbox → Tasks Agent (Free, No API Keys Needed)

Turn messy notes/emails (`.txt`, `.md`, `.eml`) into **actionable tasks** and a **calendar .ics** file.

- **Input:** a folder of notes/emails
- **Output:** `output/tasks.json`, `output/tasks.ics`, and `state/processed.json` memory
- **Modes:** one-shot (`once`) or continuous watch (`run`—simple polling, no extra libs)
- **LLM:** *Optional*. Defaults to deterministic heuristics. If `OPENAI_API_KEY` is set, JSON-mode extraction is used.

## Quick Start (3 min)

> Use Python **3.11.8** (recommended)

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS/Linux
# source .venv/bin/activate

pip install -r requirements.txt

# Run once on sample files
python -m src.agent once --inbox ./examples

# Or watch continuously (Ctrl+C to stop)
python -m src.agent run --inbox ./examples
```

Outputs appear in `output/` and `state/`.

## Folder Anatomy

```
src/
  agent.py               # CLI + workflow loop (once / run)
  models/llm.py          # Heuristics + optional OpenAI JSON-mode
  tools/calendar.py      # Minimal .ics export (VEVENT @ 09:00 IST)
  memory/store.py        # JSON memory (processed hashes + tasks)
examples/                # 3 sample inputs
output/                  # tasks.json, tasks.ics
state/                   # processed.json
```

## No-Cost Defaults

- Uses **free** heuristics (regex + simple rules) to extract tasks.
- **No API key needed.** If you set `OPENAI_API_KEY`, the agent can produce cleaner summaries and date parsing.

## Task Format (JSON)

```json
{
  "id": "task-uuid-or-hash",
  "title": "Follow up with Carbon Restro on banquet rates",
  "due_date": "2025-09-06T09:00:00+05:30",
  "priority": "medium",
  "source_file": "examples/client_update.txt",
  "summary": "One-line context summary"
}
```

## Extending (next steps)

- Gmail → Inbox: fetch label `Action` and drop `.eml/.txt` here
- Google Calendar API: create real events w/ reminders
- Slack Daily Digest: post top tasks every morning 9 AM IST

  ## OUTPUT
  -when you connect it with your gmail outlook

 ##laptop view
  <img width="1920" height="1080" alt="image" src="https://github.com/user-attachments/assets/9daa860e-3994-4106-a280-5a8782f24290" />
  
  ##mobile
    <img width="100" height="200" alt="image" src="https://github.com/user-attachments/assets/ae42d9f7-f029-4a52-9da6-a450b593eb9e"/>

