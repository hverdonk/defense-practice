# Dissertation Defense Practice

This repository provides a small Python-based practice environment for dissertation oral defense sessions. It uses an agent-driven loop to ask questions, capture answers, and generate review feedback.

## Repository structure

- `defense_loop.py` - main script that runs the defense practice session
- `requirements.txt` - Python dependency list
- `dissertation/dissertation_draft.pdf` - expected dissertation file used by the practice loop
- `sessions/` - generated markdown reports are saved here when you choose to save a session

## Prerequisites

- Python 3.11+ (or a compatible Python 3 environment)
- `pip` installed
- `openai-agents` installed from `requirements.txt`

## Setup

1. Open a terminal in the repository root:
   ```bash
   cd /Users/hverdonk/defense-practice
   ```

2. Install the Python requirements:
   ```bash
   python3 -m pip install -r requirements.txt
   ```

3. Make sure the dissertation file exists:
   - `dissertation/dissertation_draft.pdf`

## Running practice

Start the defense practice session with:

```bash
python3 defense_loop.py
```

The script will do the following:

1. Launch an MCP server for the agent system
2. Create a committee member agent to ask a sequence of 5–7 defense-style questions
3. Prompt you to answer each question interactively
4. Use a reviewer agent to evaluate your answers after the Q&A
5. Optionally save the full session report as a markdown file in `sessions/`

## Interactive flow

- The script prints each committee question in turn.
- Type your answer after the `>` prompt.
- After all questions are answered, the reviewer agent provides feedback.
- Choose `y` or `yes` to save the session report, otherwise the session is discarded.

## Session reports

If you save a session, the script creates a file in the `sessions/` folder with a timestamped filename like:

- `sessions/defense_session_YYYYMMDD_HHMMSS.md`

Each report includes:

- date and dissertation filename
- question and answer history
- reviewer feedback and assessment

## Notes

- The script expects the dissertation PDF to be present at `dissertation/dissertation_draft.pdf`.
- If the file is missing, the script will raise a `FileNotFoundError`.
- The `sessions/` directory is created automatically when saving a report.
