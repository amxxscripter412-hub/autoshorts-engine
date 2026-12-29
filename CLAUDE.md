# CLAUDE.md

This project is `autoshorts-engine` v2.

Use these rules when editing:
- Keep the low-spec stack: `.venv`, FFmpeg, yt-dlp only.
- Do not add MoviePy, Whisper-large, Remotion/Chromium, Docker, or GPU-heavy tools.
- Use yt-dlp Clip-First for clips. Never use Pexels, Pixabay, Wikimedia Commons, Kaggle, or AI video generators.
- Keep publishing manual/private by default.
- Keep `_vendor_skills/`, `.venv/`, `.env`, `work/`, and `output/` out of Git.
- Style 10 BGM is `thriller.mp3` and requires affiliate disclosure.
- Run the smallest useful check after changes.

Common commands:
- `.venv/Scripts/python.exe scripts/lint_script.py --script work/script.json`
- `.venv/Scripts/python.exe scripts/run_pipeline.py --script work/script.json --slug <slug>`
- `.venv/Scripts/python.exe -m py_compile scripts/*.py`

Before commit or push, check `git status` and ask the user for confirmation.