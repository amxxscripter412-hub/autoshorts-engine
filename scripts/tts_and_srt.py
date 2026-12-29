import argparse
import asyncio
import json
import re
import subprocess
from pathlib import Path
import edge_tts

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_VOICE = "id-ID-ArdiNeural"
DEFAULT_RATE = "+10%"
DEFAULT_PITCH = "-2Hz"


def load_style(styles_path: Path, style_id):
    if not styles_path.exists():
        return {}
    try:
        styles = json.loads(styles_path.read_text(encoding="utf-8"))
    except Exception as e:
        print(f"[WARN] Gagal membaca {styles_path}: {e}")
        return {}
    if style_id is not None and str(style_id) in styles:
        return styles[str(style_id)] or {}
    return {}


def resolve_voice_params(seg: dict, style: dict, overrides: dict):
    """Urutan prioritas: segmen > preset (voices/style) > override script > default."""
    voice = seg.get("voice")
    rate = seg.get("rate")
    pitch = seg.get("pitch")
    voices = style.get("voices") if isinstance(style.get("voices"), dict) else None

    if voices and isinstance(voice, str) and voice in voices:
        preset = voices[voice] or {}
        return (
            preset.get("voice", DEFAULT_VOICE),
            rate or preset.get("rate", overrides.get("rate", DEFAULT_RATE)),
            pitch or preset.get("pitch", overrides.get("pitch", DEFAULT_PITCH)),
        )

    base = {}
    if voices:
        first = next((v for v in voices.values() if isinstance(v, dict)), {})
        for key in ("voice", "rate", "pitch"):
            if isinstance(first.get(key), str) and first.get(key):
                base[key] = first[key]
    for key in ("voice", "rate", "pitch"):
        if isinstance(style.get(key), str) and style.get(key):
            base[key] = style[key]
    for key in ("voice", "rate", "pitch"):
        if isinstance(overrides.get(key), str) and overrides.get(key):
            base[key] = overrides[key]

    voice = voice or base.get("voice") or DEFAULT_VOICE
    rate = rate or base.get("rate") or DEFAULT_RATE
    pitch = pitch or base.get("pitch") or DEFAULT_PITCH
    return voice, rate, pitch


def probe_duration_ms(path: Path) -> float:
    try:
        out = subprocess.check_output([
            "ffprobe", "-v", "error", "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1", str(path),
        ], timeout=30)
        return max(0.0, float(out.decode().strip()) * 1000.0)
    except Exception:
        return 0.0


def srt_ts(ms: float) -> str:
    ms = max(0, int(round(ms)))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def events_to_srt(events) -> str:
    """Bangun SRT dari event WordBoundary/SentenceBoundary (offset & duration dalam 100ns)."""
    cues = []
    for offset, duration, text in events:
        text = re.sub(r"\s+", " ", str(text or "")).strip()
        if not text:
            continue
        start = max(0.0, float(offset or 0) / 10000.0)
        end = start + max(60.0, float(duration or 0) / 10000.0)
        cues.append([start, end, text])
    for i in range(len(cues) - 1):
        nxt = cues[i + 1][0]
        if cues[i][1] > nxt:
            cues[i][1] = max(cues[i][0] + 40.0, nxt)
    blocks = []
    for i, (start, end, text) in enumerate(cues, 1):
        blocks.append(f"{i}\n{srt_ts(start)} --> {srt_ts(end)}\n{text}\n")
    return "\n".join(blocks)


def estimate_srt(text: str, total_ms: float) -> str:
    """Fallback terakhir: bagi durasi audio ke kata berdasarkan panjang kata."""
    words = [w for w in re.sub(r"\s+", " ", text).strip().split() if w]
    if not words:
        return ""
    total_ms = max(600.0, total_ms)
    weights = [max(1, len(w)) + 1 for w in words]
    total_w = sum(weights)
    t = 0.0
    blocks = []
    for i, (word, w) in enumerate(zip(words, weights), 1):
        dur = total_ms * w / total_w
        blocks.append(f"{i}\n{srt_ts(t)} --> {srt_ts(t + dur)}\n{word}\n")
        t += dur
    return "\n".join(blocks)


async def synth_segment(text: str, voice: str, rate: str, pitch: str, mp3_path: Path, srt_path: Path):
    last_err = None
    for attempt in range(1, 4):
        try:
            await _synth_once(text, voice, rate, pitch, mp3_path, srt_path)
            return
        except Exception as e:
            last_err = e
            mp3_path.unlink(missing_ok=True)
            if attempt < 3:
                wait = 2.5 * attempt
                print(f"[WARN] TTS gagal (percobaan {attempt}/3): {type(e).__name__}: {e}; ulangi dalam {wait:.0f} dtk")
                await asyncio.sleep(wait)
    raise RuntimeError(f"TTS gagal setelah 3 percobaan: {last_err}")


async def _synth_once(text: str, voice: str, rate: str, pitch: str, mp3_path: Path, srt_path: Path):
    try:
        communicate = edge_tts.Communicate(
            text=text, voice=voice, rate=rate, pitch=pitch, boundary="WordBoundary"
        )
    except TypeError:
        # edge-tts lama tanpa parameter boundary
        communicate = edge_tts.Communicate(text=text, voice=voice, rate=rate, pitch=pitch)

    submaker = edge_tts.SubMaker()
    events = []
    with mp3_path.open("wb") as audio_file:
        async for chunk in communicate.stream():
            ctype = chunk.get("type")
            if ctype == "audio":
                audio_file.write(chunk["data"])
            elif ctype in ("WordBoundary", "SentenceBoundary"):
                events.append((chunk.get("offset", 0), chunk.get("duration", 0), chunk.get("text", "")))
                try:
                    submaker.feed(chunk)
                except Exception:
                    pass

    srt = ""
    try:
        srt = submaker.get_srt() or ""
    except Exception:
        srt = ""
    if "-->" not in srt:
        srt = events_to_srt(events)
    if "-->" not in srt:
        srt = estimate_srt(text, probe_duration_ms(mp3_path))
    if "-->" not in srt:
        raise RuntimeError(f"Gagal membuat SRT untuk segmen: {text[:40]}")
    srt_path.write_text(srt, encoding="utf-8")


async def run_all(script_path: Path, out_dir: Path, styles_path: Path):
    data = json.loads(script_path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or not isinstance(data.get("segments"), list) or not data["segments"]:
        raise SystemExit(f"Script tidak punya segments: {script_path}")

    style = load_style(styles_path, data.get("style_id"))
    overrides = {
        key: data[key] for key in ("voice", "rate", "pitch") if isinstance(data.get(key), str) and data[key]
    }

    out_dir.mkdir(parents=True, exist_ok=True)
    for stale in list(out_dir.glob("seg_*.mp3")) + list(out_dir.glob("seg_*.srt")):
        stale.unlink(missing_ok=True)
    concat_list = []

    for idx, seg in enumerate(data["segments"], start=1):
        if not isinstance(seg, dict) or not str(seg.get("text", "")).strip():
            raise SystemExit(f"segments[{idx}].text kosong")
        mp3 = out_dir / f"seg_{idx:02d}.mp3"
        srt = out_dir / f"seg_{idx:02d}.srt"
        voice, rate, pitch = resolve_voice_params(seg, style, overrides)
        await synth_segment(str(seg["text"]), voice, rate, pitch, mp3, srt)
        concat_list.append(mp3)
        words = len(str(seg["text"]).split())
        print(f"[OK] Segment {idx}: {mp3.name} ({voice}, rate {rate}, pitch {pitch}, {words} kata)")

    list_file = out_dir / "audio_list.txt"
    list_file.write_text("\n".join(f"file '{p.name}'" for p in concat_list), encoding="utf-8")

    narration = out_dir / "narration.mp3"
    subprocess.run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0",
        "-i", str(list_file), "-c", "copy", str(narration),
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print(f"[OK] Narasi: {narration} ({probe_duration_ms(narration) / 1000.0:.2f} dtk)")


def main():
    parser = argparse.ArgumentParser(description="TTS edge-tts + SRT per kata (aman untuk edge-tts v7.x)")
    parser.add_argument("--script", required=True)
    parser.add_argument("--outdir", default="work/audio")
    parser.add_argument("--styles", default="config/styles.json", help="Preset suara (relatif ke root proyek)")
    args = parser.parse_args()

    styles_path = Path(args.styles)
    if not styles_path.is_absolute():
        styles_path = ROOT / styles_path
    asyncio.run(run_all(Path(args.script), Path(args.outdir), styles_path))


if __name__ == "__main__":
    main()
