# QWEN_WORKER_PACK.md — Qwen Agent Mode (Web)

Use this guide in a Qwen Agent Mode web session for `autoshorts-engine`.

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

## Main tasks

- Research animal topics and collect clean `source_clips` URLs.
- Reject watermarked or stock domains.
- Audit scripts for AI slop.
- Build `script.json` following the assigned schedule slot.

## Work rules

- Use yt-dlp Clip-First only.
- Keep output `MANUAL_REVIEW / PRIVATE`.
- Do not auto-publish.
- Keep `topics_done/` append-only.
- Include `requires_disclosure: true` for Style 10 affiliate scripts.

## Output

- Run `python scripts/lint_script.py work/<script>.json`.
- Report the `X/X` skill evidence from `AGENTS.md` section 6.