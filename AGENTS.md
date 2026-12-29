# AGENTS.md

## Project
`autoshorts-engine` v2: Shorts factory for animal-fact videos.
Stack: Python `.venv` + FFmpeg + yt-dlp. No MoviePy, Whisper-large, Remotion/Chromium, Docker, or local GPU work.

## Layout
- `config/styles.json`: style entries `1` to `10`.
- `presets/`: preset JSON for each style.
- `scripts/`: pipeline scripts.
- `work/`: temporary audio, clips, scripts. Gitignored.
- `output/`: rendered video, slides, posts. Gitignored.
- `topics_done/`: one marker file per finished topic.
- `_vendor_skills/`: cloned reference repos. Gitignored.

## Main commands
- Lint: `.venv/Scripts/python.exe scripts/lint_script.py --script work/script.json`
- Full pipeline: `.venv/Scripts/python.exe scripts/run_pipeline.py --script work/script.json --slug <slug>`
- Render only: `.venv/Scripts/python.exe scripts/render_short.py --clips work/clips --audio work/audio/narration.mp3 --ass work/audio/subtitles.ass --out output/yt_shorts/latest.mp4`

## Hard rules
- No Pexels, Pixabay, Wikimedia Commons, Kaggle, or AI video generators.
- Clip order: manual files, then `source_clips`, then filtered yt-dlp search.
- Default publishing is `MANUAL_REVIEW / PRIVATE`. Do not auto-publish.
- Do not commit `.env`, `_vendor_skills/`, `.venv/`, `work/`, `output/`, or media.
- Style 10 uses `thriller.mp3` and requires affiliate disclosure.
- Avoid AI slop in scripts and Facebook posts. `#Shorts` is not allowed in Facebook posts.

## Validation
- `py_compile` all scripts after edits.
- Keep loudness near -14 LUFS.
- Check `git status` before commit or push.