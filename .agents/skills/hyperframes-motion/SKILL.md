# hyperframes-motion — Hyperframes Motion Graphics (Cloud)

Use this skill when a video needs HTML/CSS motion graphics rendered with Hyperframes.
Hyperframes is allowed only in cloud/remote environments. It is listed in `package.json`
as `hyperframes` (`^0.10.0`). Do not install or run it on the local low-spec PC.

## When to use

- Kinetic text, ranking cards, charts, counters, and branded overlays.
- 9:16 vertical compositions for Shorts.
- Cloud workers (Gemini Task, Qwen Agent, Antigravity Remote, Claude Free with terminal).

## Basic workflow

1. Install in cloud only: `npm install` (uses `package.json`).
2. Scaffold: `npx hyperframes init my-video`.
3. Edit `index.html` with timed elements and GSAP/CSS animation.
4. Lint: `npx hyperframes lint`.
5. Preview: `npx hyperframes preview`.
6. Render: `npx hyperframes render --output out.mp4`.

## Composition rules for 9:16

- Canvas: 1080x1920.
- Keep text inside safe area: top 200px and bottom 320px empty.
- Use short text: 2-4 words per kinetic block.
- Use one clear focal element per scene.
- Keep animations under 0.4s for pop-in, 0.6s for slide.

## Common overlays

- Ranking card: number + label + short metric.
- Counter: animate from 0 to target in 1.2s.
- Quote card: 1 line, strong outline, center.
- Chart: 3 bars max, label each bar.

## Integration with autoshorts-engine

- Rendered Hyperframes clips can be used as manual clips in `work/clips/manual/`.
- Or use as overlays after main render, then remux with FFmpeg.
- Keep final output h264 + aac, 1080x1920, 30 fps.
- Do not replace the yt-dlp Clip-First pipeline; Hyperframes is an add-on.

## Checks

- Run `npx hyperframes lint` before render.
- Confirm output duration matches target.
- Confirm no watermark or stock domain in source media.
- Keep `node_modules/` out of Git.