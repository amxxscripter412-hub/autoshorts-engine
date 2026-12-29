import argparse
import json
import re
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
W, H = 1080, 1920
ZOOM_MAX = 1.13
DEFAULT_GRADE = "eq=contrast=1.06:saturation=1.12:brightness=0.01"
TARGET_LUFS = -14.0
TRUE_PEAK = -1.5
LRA = 11.0
FPS = 30


def get_duration(path: Path) -> float:
    out = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(path),
    ]).decode().strip()
    return float(out)


def drawtext_font_prefix() -> str:
    for candidate in (
        Path("assets/fonts/Montserrat-ExtraBold.ttf"),
        Path("assets/fonts/Montserrat-Bold.ttf"),
        Path("C:/Windows/Fonts/arialbd.ttf"),
        Path("C:/Windows/Fonts/arial.ttf"),
    ):
        if candidate.exists():
            escaped = str(candidate.resolve()).replace("\\", "/").replace(":", "\\:")
            return f"fontfile='{escaped}':"
    return ""


def resolve_bgm(value: str):
    """Terima nama mood ('thriller.mp3') atau path. Kembalikan (Path|None, nama)."""
    if not value:
        return None, ""
    name = Path(value).name
    p = Path(value)
    if p.is_file():
        return p.resolve(), name
    candidate = ROOT / "assets" / "bgm" / name
    if candidate.is_file():
        return candidate.resolve(), name
    return None, name


def zoompan_filter(index: int, dur: float) -> str:
    frames = max(1, int(round(dur * FPS)))
    inc = (ZOOM_MAX - 1.0) / frames
    span = ZOOM_MAX - 1.0
    z = f"min(zoom+{inc:.6f},{ZOOM_MAX})"
    variant = index % 4
    if variant == 0:
        x, y = "iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)"
    elif variant == 1:
        x, y = f"(iw-iw/zoom)*min(1,(zoom-1)/{span:.4f})", "ih/2-(ih/zoom/2)"
    elif variant == 2:
        x, y = f"(iw-iw/zoom)*(1-min(1,(zoom-1)/{span:.4f}))", "ih/2-(ih/zoom/2)"
    else:
        x, y = "iw/2-(iw/zoom/2)", f"(ih-ih/zoom)*min(1,(zoom-1)/{span:.4f})"
    return f"zoompan=z='{z}':x='{x}':y='{y}':d=1:s={W}x{H}:fps={FPS}"


_CROP_CACHE = {}


def detect_inner_crop(src: Path) -> str:
    """Deteksi area konten (buang black bar) dengan ffmpeg cropdetect. Kembalikan filter crop=w:h:x:y."""
    key = str(Path(src).resolve())
    if key in _CROP_CACHE:
        return _CROP_CACHE[key]
    crop = None
    try:
        res = subprocess.run(
            ["ffmpeg", "-hide_banner", "-nostats", "-i", str(src), "-t", "2",
             "-vf", "cropdetect=24:16:0", "-f", "null", "-"],
            capture_output=True, text=True, timeout=60,
        )
        matches = re.findall(r"crop=\d+:\d+:\d+:\d+", res.stderr or "")
        if matches:
            crop = matches[-1].split("=", 1)[1]
    except Exception:
        crop = None
    if not crop:
        crop = "iw:ih:0:0"
    _CROP_CACHE[key] = crop
    return crop


def prepare_clip(src: Path, dest: Path, target_dur: float, credit: str, preset: str,
                 variant: int = 0, grade: str = DEFAULT_GRADE):
    safe_credit = re.sub(r"([\\:'%])", r"\\\1", credit)
    font_prefix = drawtext_font_prefix()
    inner_crop = detect_inner_crop(src)
    vf = (
        f"fps={FPS},"
        f"crop={inner_crop},"
        "scale=1224:2176:force_original_aspect_ratio=increase,"
        "crop=1224:2176,"
        "setpts=0.96*PTS,"
        f"{zoompan_filter(variant, target_dur)},"
        f"{grade},"
        f"drawtext={font_prefix}text='Sumber\\: {safe_credit}':expansion=none:"
        "fontcolor=white@0.5:fontsize=26:x=w-tw-28:y=56:"
        "shadowcolor=black@0.4:shadowx=2:shadowy=2"
    )
    subprocess.run([
        "ffmpeg", "-y", "-stream_loop", "-1", "-i", str(src),
        "-t", f"{target_dur:.2f}", "-an", "-vf", vf,
        "-r", str(FPS), "-c:v", "libx264", "-preset", preset, "-crf", "23",
        "-pix_fmt", "yuv420p", str(dest),
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def mix_audio(audio_path: Path, bgm_path: Path, total_dur: float, out_wav: Path) -> Path:
    """Campur narasi + BGM dengan sidechain ducking (BGM turun saat narasi bicara)."""
    filter_complex = (
        "[1:a]volume=0.26,highpass=f=80,lowpass=f=12000[bg];"
        "[bg][0:a]sidechaincompress=threshold=0.02:ratio=8:attack=20:release=400:makeup=1[duck];"
        "[0:a][duck]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[mix]"
    )
    subprocess.run([
        "ffmpeg", "-y", "-i", str(audio_path), "-stream_loop", "-1", "-i", str(bgm_path),
        "-filter_complex", filter_complex, "-map", "[mix]",
        "-t", f"{total_dur:.3f}", "-ar", "48000", "-c:a", "pcm_s16le", str(out_wav),
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return out_wav


def measure_loudnorm(src: Path):
    cmd = [
        "ffmpeg", "-hide_banner", "-nostats", "-i", str(src),
        "-af", f"loudnorm=I={TARGET_LUFS}:TP={TRUE_PEAK}:LRA={LRA}:print_format=json",
        "-f", "null", "-",
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    m = re.search(r"\{\s*\"input_i\".*?\}", res.stderr, re.S)
    if not m:
        return None
    try:
        data = json.loads(m.group(0))
        values = {k: float(data[k]) for k in ("input_i", "input_tp", "input_lra", "input_thresh", "target_offset")}
    except Exception:
        return None
    if values["input_i"] < -60:
        return None
    return values


def loudnorm_filter(measured) -> str:
    base = f"loudnorm=I={TARGET_LUFS}:TP={TRUE_PEAK}:LRA={LRA}"
    if not measured:
        return base
    return (
        f"{base}:measured_I={measured['input_i']}:measured_TP={measured['input_tp']}:"
        f"measured_LRA={measured['input_lra']}:measured_thresh={measured['input_thresh']}:"
        f"offset={measured['target_offset']}:linear=true"
    )


def main():
    parser = argparse.ArgumentParser(description="Render Shorts 9:16: zoom dinamis, subtitle ASS, BGM ducking, loudnorm -14 LUFS")
    parser.add_argument("--clips", default="work/clips")
    parser.add_argument("--audio", default="work/audio/narration.mp3")
    parser.add_argument("--bgm", default="", help="Nama mood di assets/bgm (mis. thriller.mp3) atau path lengkap")
    parser.add_argument("--ass", default="work/audio/subtitles.ass")
    parser.add_argument("--out", default="output/yt_shorts/latest.mp4")
    parser.add_argument("--preset", default="ultrafast")
    parser.add_argument("--grade", default=DEFAULT_GRADE, help="Filter color grade ringan FFmpeg")
    parser.add_argument("--min-cut", type=float, default=2.0)
    parser.add_argument("--max-cut", type=float, default=4.5)
    parser.add_argument("--fast-preview", action="store_true",
                        help="Render preview cepat (preset ultrafast)")
    args = parser.parse_args()
    if args.fast_preview:
        args.preset = "ultrafast"

    clips_dir = Path(args.clips)
    audio_path = Path(args.audio).resolve()
    out_path = Path(args.out).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    if not audio_path.exists():
        raise SystemExit(f"Audio narasi tidak ditemukan: {audio_path}")

    ass_path = Path(args.ass).resolve() if args.ass else None
    if ass_path is not None and not ass_path.exists():
        print(f"[WARN] Subtitle ASS tidak ditemukan: {args.ass}; render tanpa subtitle.")
        ass_path = None

    bgm_path, bgm_name = resolve_bgm(args.bgm)
    if args.bgm and bgm_path is None:
        print(
            f"[WARN] BGM tidak ditemukan: assets/bgm/{bgm_name} (file belum ditaruh). "
            "Render lanjut TANPA BGM; narasi tetap dinormalisasi -14 LUFS."
        )

    credits_file = clips_dir / "credits.json"
    credits = json.loads(credits_file.read_text(encoding="utf-8")) if credits_file.exists() else {}
    raw_clips = sorted(clips_dir.glob("clip_*.mp4"))
    if not raw_clips:
        raise RuntimeError("Tidak ada klip di work/clips!")

    total_dur = get_duration(audio_path)
    max_cut = max(1.5, float(args.max_cut))
    min_cut = max(1.0, min(float(args.min_cut), max_cut))
    per_clip = max(min_cut, min(max_cut, total_dur / len(raw_clips)))

    prep_dir = clips_dir / "prep"
    if prep_dir.exists():
        shutil.rmtree(prep_dir)
    prep_dir.mkdir(parents=True, exist_ok=True)
    prep_files = []
    elapsed = 0.0
    idx = 0

    while elapsed < total_dur:
        src = raw_clips[idx % len(raw_clips)]
        dur = min(per_clip, total_dur - elapsed)
        dest = prep_dir / f"p_{idx:03d}.mp4"
        credit_text = credits.get(src.name, "Archive")
        prepare_clip(src, dest, dur, credit_text, args.preset, idx, args.grade)
        prep_files.append(dest)
        elapsed += dur
        idx += 1

    concat_txt = prep_dir / "list.txt"
    concat_txt.write_text("\n".join(f"file '{p.name}'" for p in prep_files), encoding="utf-8")

    silent_merged = prep_dir / "merged_video.mp4"
    subprocess.run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0",
        "-i", str(concat_txt), "-c", "copy", str(silent_merged),
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    silent_merged = silent_merged.resolve()

    # 1) Audio: narasi (+ BGM ducking bila ada)
    if bgm_path is not None:
        final_audio = mix_audio(audio_path, bgm_path, total_dur, prep_dir / "mix.wav").resolve()
        print(f"[OK] BGM dicampur: {bgm_name} (ducking sidechain, bed ~0.26, turun saat narasi)")
    else:
        final_audio = audio_path

    # 2) Loudness: two-pass loudnorm ke -14 LUFS
    measured = measure_loudnorm(final_audio)
    if measured:
        mode = "dua-pass"
    else:
        mode = "satu-pass (fallback)"
    af = loudnorm_filter(measured)

    filter_complex = None
    ff_cwd = None
    if ass_path is not None:
        vf_ass = f"ass={ass_path.name}"
        ff_cwd = str(ass_path.parent)
        if bgm_path is not None or measured:
            filter_complex = f"[0:v]{vf_ass}[vout]"
        vf = vf_ass
    else:
        vf = None

    cmd = ["ffmpeg", "-y", "-i", str(silent_merged), "-i", str(final_audio)]
    if filter_complex:
        cmd += ["-filter_complex", filter_complex, "-map", "[vout]", "-map", "1:a"]
    else:
        cmd += ["-map", "0:v", "-map", "1:a"]
    if vf:
        cmd += ["-vf", vf] if not filter_complex else []
        cmd += ["-c:v", "libx264", "-preset", args.preset, "-crf", "23", "-pix_fmt", "yuv420p"]
    else:
        cmd += ["-c:v", "copy"]
    cmd += ["-af", af, "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-t", f"{total_dur:.3f}", str(out_path)]

    subprocess.run(cmd, check=True, cwd=ff_cwd)

    if not out_path.exists() or out_path.stat().st_size == 0:
        raise SystemExit(f"[GAGAL] Output render kosong: {out_path}")

    notes = []
    if vf:
        notes.append("subtitle ASS")
    if bgm_path is not None:
        notes.append(f"BGM {bgm_name} (ducked)")
    else:
        notes.append("tanpa BGM")
    notes.append(f"loudnorm -14 LUFS {mode}")
    measured_note = f", terukur {measured['input_i']:.1f} LUFS sebelum normalisasi" if measured else ""
    print(f"[DONE] Render selesai -> {out_path} ({total_dur:.1f} dtk; {', '.join(notes)}{measured_note})")


if __name__ == "__main__":
    main()
