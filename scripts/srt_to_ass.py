import argparse
import re
import subprocess
from pathlib import Path

PLAY_RES_X = 1080
PLAY_RES_Y = 1920
FONT_SIZE = 76
OUTLINE = 7
SHADOW = 3
MARGIN_H = 60
MARGIN_V = 500
DEFAULT_WORDS = 3
MAX_CHARS_PER_LINE = 20
DEFAULT_SUBTITLE = "#FFFFFF"
DEFAULT_ACCENT = "#FFD60A"

ASS_HEADER = """[Script Info]
Title: AutoShorts Punch Subtitles
ScriptType: v4.00+
PlayResX: {resx}
PlayResY: {resy}
WrapStyle: 2
ScaledBorderAndShadow: yes
YCbCr Matrix: TV.709

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,{font},{size},{primary},{accent},&H00000000,&H99000000,-1,0,0,0,100,100,1,0,1,{outline},{shadow},2,{margin_h},{margin_h},{margin_v},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""


def ffprobe_duration(path: Path) -> float:
    out = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(path),
    ])
    return float(out.decode().strip())


def pick_font() -> str:
    candidates = [
        Path("assets/fonts/Montserrat-ExtraBold.ttf"),
        Path("assets/fonts/Montserrat-Bold.ttf"),
        Path("C:/Windows/Fonts/Montserrat-ExtraBold.ttf"),
        Path("C:/Windows/Fonts/Montserrat-Bold.ttf"),
    ]
    if any(p.exists() for p in candidates):
        return "Montserrat"
    return "Arial"


def ass_color(value: str, default_hex: str) -> str:
    raw = str(value or "").strip().lstrip("#")
    if len(raw) == 3:
        raw = "".join(ch * 2 for ch in raw)
    if not re.fullmatch(r"[0-9a-fA-F]{6}", raw):
        raw = default_hex.lstrip("#")
    r, g, b = raw[0:2], raw[2:4], raw[4:6]
    return f"&H00{b}{g}{r}".upper()


def parse_srt(path: Path):
    text = path.read_text(encoding="utf-8-sig").replace("\r\n", "\n").replace("\r", "\n")
    cues = []
    for block in re.split(r"\n\s*\n", text.strip()):
        lines = [ln.strip() for ln in block.split("\n") if ln.strip()]
        if len(lines) < 2:
            continue
        time_idx = next((i for i, ln in enumerate(lines) if "-->" in ln), None)
        if time_idx is None:
            continue
        m = re.match(
            r"(\d+):(\d+):(\d+)[,.](\d+)\s*-->\s*(\d+):(\d+):(\d+)[,.](\d+)",
            lines[time_idx],
        )
        if not m:
            continue
        h1, m1, s1, ms1, h2, m2, s2, ms2 = m.groups()
        start = int(h1) * 3600000 + int(m1) * 60000 + int(s1) * 1000 + int(ms1.ljust(3, "0")[:3])
        end = int(h2) * 3600000 + int(m2) * 60000 + int(s2) * 1000 + int(ms2.ljust(3, "0")[:3])
        body = " ".join(lines[time_idx + 1:]).strip()
        body = re.sub(r"<[^>]+>", "", body)
        body = re.sub(r"\{[^}]*\}", "", body)
        if body and end > start:
            cues.append((start, end, body))
    return cues


def ass_time(ms: float) -> str:
    cs = max(0, int(round(ms / 10.0)))
    h = cs // 360000
    cs %= 360000
    m = cs // 6000
    cs %= 6000
    s = cs // 100
    cs %= 100
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def cues_to_words(cues):
    """Ubah cue SRT (1 kata per cue dari WordBoundary, atau kalimat) jadi daftar kata bertimestamp."""
    words = []
    for start, end, body in cues:
        tokens = [re.sub(r"[{}\\]", "", w) for w in body.split() if w.strip()]
        tokens = [w for w in tokens if w]
        if not tokens:
            continue
        dur = max(1.0, float(end - start))
        weights = [max(1, len(t)) for t in tokens]
        total = sum(weights)
        t = float(start)
        for tok, w in zip(tokens, weights):
            d = dur * w / total
            words.append((t, t + d, tok))
            t += d
    return words


def chunk_words(words, max_words: int = DEFAULT_WORDS, max_chars: int = MAX_CHARS_PER_LINE):
    chunks = []
    cur = []

    def cur_len():
        return sum(len(w[2]) for w in cur) + max(0, len(cur) - 1)

    for word in words:
        if cur:
            prev_text = cur[-1][2]
            boundary = prev_text.endswith((".", "!", "?", ",", ";", ":"))
            if boundary or len(cur) >= max_words or cur_len() + 1 + len(word[2]) > max_chars:
                chunks.append(cur)
                cur = []
        cur.append(word)
    if cur:
        chunks.append(cur)
    return chunks


def karaoke_text(chunk, total_cs: int) -> str:
    n = len(chunk)
    total_cs = max(n, total_cs)
    base = max(1, total_cs // n)
    rem = max(0, total_cs - base * n)
    parts = []
    for i, word in enumerate(chunk):
        k = base + (1 if i < rem else 0)
        parts.append("{\\k%d}%s" % (k, word[2].upper()))
    return "{\\fad(30,20)}" + " ".join(parts)


def build_ass(audio_dir: Path, out_path: Path, words_per_popup: int = DEFAULT_WORDS,
              subtitle_color: str = DEFAULT_SUBTITLE, accent_color: str = DEFAULT_ACCENT,
              margin_v: int = MARGIN_V) -> int:
    seg_srts = sorted(audio_dir.glob("seg_*.srt"))
    if not seg_srts:
        raise SystemExit(f"Tidak ada file seg_*.srt di {audio_dir}")

    words_per_popup = max(2, min(3, int(words_per_popup)))
    offset_ms = 0.0
    last_end = 0.0
    events = []

    for srt in seg_srts:
        mp3 = srt.with_suffix(".mp3")
        if not mp3.exists():
            raise SystemExit(f"File audio segmen tidak ditemukan: {mp3}")
        seg_dur_ms = ffprobe_duration(mp3) * 1000.0
        seg_end = offset_ms + seg_dur_ms
        words = cues_to_words(parse_srt(srt))
        chunks = chunk_words(words, words_per_popup, MAX_CHARS_PER_LINE)
        for ci, chunk in enumerate(chunks):
            start_abs = offset_ms + chunk[0][0]
            if start_abs < last_end:
                start_abs = last_end
            next_start = offset_ms + chunks[ci + 1][0][0] if ci + 1 < len(chunks) else seg_end
            end_abs = offset_ms + chunk[-1][1]
            end_abs = min(max(end_abs, start_abs + 250.0), next_start, seg_end)
            if end_abs <= start_abs:
                end_abs = start_abs + 160.0
            text = karaoke_text(chunk, int(round((end_abs - start_abs) / 10.0)))
            events.append((start_abs, end_abs, text))
            last_end = end_abs
        offset_ms = seg_end

    header = ASS_HEADER.format(
        resx=PLAY_RES_X, resy=PLAY_RES_Y, font=pick_font(), size=FONT_SIZE,
        primary=ass_color(subtitle_color, DEFAULT_SUBTITLE),
        accent=ass_color(accent_color, DEFAULT_ACCENT),
        outline=OUTLINE, shadow=SHADOW, margin_h=MARGIN_H, margin_v=margin_v,
    )
    lines = [header]
    for start_abs, end_abs, text in events:
        lines.append(f"Dialogue: 0,{ass_time(start_abs)},{ass_time(end_abs)},Default,,0,0,0,,{text}\n")

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("".join(lines), encoding="utf-8")
    return len(events)


def main():
    parser = argparse.ArgumentParser(description="Gabung seg_*.srt jadi subtitle ASS 1 baris 2-3 kata (1080x1920)")
    parser.add_argument("--audio-dir", default="work/audio")
    parser.add_argument("--out", default="work/audio/subtitles.ass")
    parser.add_argument("--words", type=int, default=DEFAULT_WORDS, help="Kata per pop-up (2-3)")
    parser.add_argument("--subtitle", default=DEFAULT_SUBTITLE, help="Warna teks utama (hex), mis. #FFFFFF")
    parser.add_argument("--accent", default=DEFAULT_ACCENT, help="Warna highlight karaoke (hex), mis. #30D158")
    parser.add_argument("--margin-v", type=int, default=MARGIN_V, help="Jarak aman dari bawah (px)")
    args = parser.parse_args()

    audio_dir = Path(args.audio_dir)
    out_path = Path(args.out)
    total = build_ass(
        audio_dir, out_path, words_per_popup=args.words,
        subtitle_color=args.subtitle, accent_color=args.accent, margin_v=args.margin_v,
    )
    print(
        f"[OK] {out_path} dibuat: {total} pop-up 1 baris ({max(2, min(3, args.words))} kata/pop-up), "
        f"font {pick_font()}, {PLAY_RES_X}x{PLAY_RES_Y}, MarginV {args.margin_v}, "
        f"subtitle {args.subtitle}, accent {args.accent}"
    )


if __name__ == "__main__":
    main()
