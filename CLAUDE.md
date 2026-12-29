# CLAUDE.md

This project is `autoshorts-engine` v2.

Primary contract: read and follow `AGENTS.md` first. `AGENTS.md` and all `SKILL.md` files in `.agents/skills/` always win over default habits.

Use these rules when editing:
- Keep the low-spec local stack on this PC: `.venv`, FFmpeg, yt-dlp only.
- Do not install or run locally on this PC: `moviepy`, `remotion`, or `docker`.
- Cloud/remote environments may use `hyperframes` from `package.json`, `openai-whisper` / `large-v3` from `requirements.txt`, and headless Chromium.
- Use yt-dlp Clip-First for clips. Never use Pexels, Pixabay, Wikimedia Commons, Kaggle, or AI video generators.
- Keep publishing manual/private by default (`MANUAL_REVIEW / PRIVATE`).
- Keep `_vendor_skills/`, `.venv/`, `.env`, `work/`, and `output/` out of Git.
- Style 10 BGM is `thriller.mp3` and requires affiliate disclosure.
- Follow the round-robin schedule in `config/schedule.json`.
- For Claude Free Projects, use `docs/CLAUDE_PROJECT_PACK.md` as the full bundle.
- Worker guides: `docs/GEMINI_TASK_PACK.md` and `docs/QWEN_WORKER_PACK.md`.
- Run the smallest useful check after changes.

Common commands:
- `.venv/Scripts/python.exe scripts/lint_script.py work/<nama_script>.json`
- `.venv/Scripts/python.exe scripts/run_pipeline.py --script work/<nama_script>.json --slug <slug>`
- `.venv/Scripts/python.exe -m py_compile scripts/*.py`

Before commit or push, check `git status` and ask the user for confirmation.