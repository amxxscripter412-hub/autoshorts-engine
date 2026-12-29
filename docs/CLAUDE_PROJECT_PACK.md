# CLAUDE_PROJECT_PACK.md

## Project
`autoshorts-engine` v2 builds animal-fact YouTube Shorts.

## Stack
Python `.venv`, FFmpeg, yt-dlp. Low-spec safe.

## Clip rules
1. Manual files in `work/clips/manual/`.
2. Explicit `source_clips` URLs.
3. Filtered yt-dlp search only.

No Pexels, Pixabay, Wikimedia Commons, Kaggle, or AI video generators.

## Pipeline
`lint_script` -> `fetch_clips` -> `tts_and_srt` -> `srt_to_ass` -> `render_short` -> `make_ig_carousel` -> metadata/FB post -> topic marker -> tracker.

## Output names
- Video: `S{01-10}_{YYYY-MM-DD}_{slug}.mp4`
- Slides: `S{01-10}_{YYYY-MM-DD}_{slug}_slide_{01-07}.png`
- FB post: `S{01-10}_{YYYY-MM-DD}_{slug}_fb.txt`

## Style 10
BGM: `thriller.mp3`. Affiliate disclosure is required. Posting cadence: once per week.

## Git
Never commit `.env`, `_vendor_skills/`, `.venv/`, `work/`, `output/`, or media files. Ask before commit or push.