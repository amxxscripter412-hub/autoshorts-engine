# GEMINI_TASK_PACK.md — Gemini Task Mode

Use this guide in a Gemini Task Mode chat for `autoshorts-engine`.

## Setup

```bash
npm install
pip install -r requirements.txt
```

## Read first

1. `AGENTS.md`
2. Every `SKILL.md` in `.agents/skills/`
3. `config/schedule.json`
4. `config/styles.json`
5. `docs/publishing_setup.md`

## Work rules

- Use yt-dlp Clip-First only. Never use Pexels, Pixabay, Wikimedia Commons.
- Keep output `MANUAL_REVIEW / PRIVATE`.
- Do not auto-publish.
- Keep `topics_done/` append-only.
- Follow the worker and style assignment in `config/schedule.json`.

## Pacing

- Match 2-3 reference clips for timing and cut rhythm.
- Keep clips 3-10 seconds.
- Reject static/slideshow clips.

## Output

- Run `python scripts/lint_script.py work/<script>.json`.
- Run `python scripts/run_pipeline.py --script work/<script>.json --slug <slug>`.
- Report the `X/X` skill evidence from `AGENTS.md` section 6.