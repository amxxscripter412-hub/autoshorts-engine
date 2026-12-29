import argparse
import csv
import json
import re
import shutil
import subprocess
import sys
import time
from datetime import date, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"
VENV_PY = ROOT / ".venv" / ("Scripts/python.exe" if sys.platform == "win32" else "bin/python")
TRACKER_HEADER = (
    "date,style_id,slug,title,engine,status,views_48h,"
    "viewed_vs_swiped_pct,apv_pct,comments,notes"
)
PREDATOR_PET_WORDS = (
    "predator", "pemangsa", "singa", "harimau", "macan", "serigala", "buaya", "ular", "hiu",
    "anjing", "kucing", "peliharaan", "pet", "dog", "cat", "snake", "crocodile", "lion",
    "tiger", "wolf", "shark", "alligator",
)
DISCLOSURE_AFFILIATE = (
    "Postingan ini dapat memuat tautan afiliasi. Jika kamu membeli lewat tautan tersebut, "
    "channel ini dapat menerima komisi tanpa biaya tambahan untukmu."
)


def run_step(name: str, cmd: list, timings: list):
    print(f"\n=== [{name}] {' '.join(str(c) for c in cmd)} ===")
    t0 = time.time()
    code = subprocess.run(cmd, cwd=str(ROOT)).returncode
    elapsed = time.time() - t0
    if code != 0:
        raise SystemExit(f"[GAGAL] {name} (exit {code}, {elapsed:.1f} dtk)")
    print(f"[OK] {name} selesai dalam {elapsed:.1f} dtk")
    timings.append((name, elapsed))


def slugify(value: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")
    return slug or "topik"


def unique_keywords(data: dict) -> list:
    keywords = []
    seen = set()
    for seg in data.get("segments", []):
        if not isinstance(seg, dict):
            continue
        kw = str(seg.get("visual_keyword", "")).strip()
        if kw and kw.lower() not in seen:
            seen.add(kw.lower())
            keywords.append(kw)
    return keywords


def build_hashtags(data: dict, keywords: list, platform: str = "youtube") -> list:
    if platform == "facebook":
        tags = ["#FaktaHewan", "#Edukasi", "#AlamLiar"]
        limit = 5
    else:
        tags = ["#FaktaHewan", "#Shorts", "#Edukasi", "#AlamLiar"]
        limit = 7
    seen = {t.lower() for t in tags}
    for kw in keywords[:3]:
        words = [w for w in re.findall(r"[A-Za-z]+", kw) if len(w) >= 4]
        if not words:
            continue
        tag = "#" + words[0].capitalize()
        if tag.lower() not in seen:
            seen.add(tag.lower())
            tags.append(tag)
    for word in re.findall(r"[A-Za-z]{5,}", str(data.get("title", ""))):
        if len(tags) >= limit:
            break
        tag = "#" + word.capitalize()
        if tag.lower() not in seen:
            seen.add(tag.lower())
            tags.append(tag)
    return tags[:limit]


def build_metadata(data: dict, credits: list, keywords: list, disclosure: bool = False) -> str:
    title = str(data.get("title", "")).strip()
    segments = [s for s in data.get("segments", []) if isinstance(s, dict)]
    hook = str(segments[0].get("text", "")).strip() if segments else title
    hook_title = hook.rstrip(".")
    if len(hook_title) > 65:
        hook_title = hook_title[:65].rsplit(" ", 1)[0].rstrip(",;:-")
    deskripsi = " ".join(str(s.get("text", "")).strip() for s in segments[:2]).strip()

    lines = [
        "=== 3 OPSI JUDUL ===",
        f"1. {title}",
        f"2. {title} #Shorts",
        f"3. {hook_title}",
        "",
        "=== DESKRIPSI ===",
        deskripsi,
        "",
        "=== SUMBER KLIP ===",
    ]
    if credits:
        lines += [f"- {c}" for c in credits]
    else:
        lines.append("- (tidak ada data credits)")

    check_text = " ".join([deskripsi, title] + keywords).lower()
    if any(w in check_text for w in PREDATOR_PET_WORDS):
        lines += [
            "",
            "=== DISCLAIMER ===",
            "Adegan alam liar dapat berbahaya dan tidak boleh ditiru. "
            "Jauhkan hewan peliharaan dan anak-anak dari situasi berisiko.",
        ]

    if disclosure:
        lines += ["", "=== DISCLOSURE (WAJIB) ===", DISCLOSURE_AFFILIATE]

    lines += ["", "=== HASHTAG ===", " ".join(build_hashtags(data, keywords, "youtube")), ""]
    return "\n".join(lines)


def probe_duration(path: Path):
    try:
        out = subprocess.check_output([
            "ffprobe", "-v", "error", "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1", str(path),
        ], timeout=30)
        return float(out.decode().strip())
    except Exception:
        return None


def main():
    parser = argparse.ArgumentParser(description="Pipeline satu perintah AutoShorts v2 (yt-dlp Clip-First)")
    parser.add_argument("--script", default="work/script.json")
    parser.add_argument("--slug", required=True)
    parser.add_argument("--preset", default="ultrafast")
    parser.add_argument("--max-clips", type=int, default=8)
    parser.add_argument("--clean", action="store_true", help="Hapus isi sementara work/ setelah output terverifikasi")
    parser.add_argument("--fast-preview", action="store_true",
                        help="Render preview cepat (preset ultrafast, kualitas lebih rendah)")
    args = parser.parse_args()

    sys.path.insert(0, str(SCRIPTS))
    from fetch_clips import find_blacklisted  # noqa: E402

    t_start = time.time()
    timings = []

    script_path = Path(args.script)
    if not script_path.is_absolute():
        script_path = ROOT / script_path
    if not script_path.exists():
        raise SystemExit(f"Script tidak ditemukan: {script_path}")

    data = json.loads(script_path.read_text(encoding="utf-8"))
    styles = json.loads((ROOT / "config" / "styles.json").read_text(encoding="utf-8"))
    try:
        style_id = int(data.get("style_id", 0))
    except (TypeError, ValueError):
        style_id = 0
    if str(style_id) not in styles:
        raise SystemExit(f"style_id tidak dikenal: {data.get('style_id')} (tersedia 1-10 di config/styles.json)")
    style = styles[str(style_id)]
    disclosure = bool(style.get("requires_disclosure") or data.get("requires_disclosure"))

    slug = slugify(args.slug)
    today = date.today().isoformat()
    sxx = f"S{style_id:02d}"
    base = f"{sxx}_{today}_{slug}"
    marker = ROOT / "topics_done" / f"{today}_{sxx}_{slug}.md"

    duplicates = sorted((ROOT / "topics_done").glob(f"*_{sxx}_{slug}.md"))
    if duplicates:
        raise SystemExit(f"Topik sudah ada di topics_done/: {duplicates[0].name} (pipeline dihentikan)")

    video_rel = f"output/yt_shorts/{base}.mp4"
    slides_dir_rel = "output/ig_carousel"
    fb_rel = f"output/fb_posts/{base}_fb.txt"
    meta_rel = "output/yt_shorts/metadata.txt"

    keywords = unique_keywords(data)
    source_clips = data.get("source_clips") if isinstance(data.get("source_clips"), list) else []
    if not keywords and not source_clips:
        raise SystemExit("Tidak ada visual_keyword di segments dan source_clips kosong")

    # 1. Lint (termasuk aturan anti AI slop untuk naskah & fb_post)
    run_step("1/10 lint_script", [sys.executable, str(SCRIPTS / "lint_script.py"),
                                  "--script", str(script_path)], timings)

    # 2. Fetch klip (yt-dlp Clip-First: manual -> source_clips -> fallback search)
    run_step("2/10 fetch_clips", [
        sys.executable, str(SCRIPTS / "fetch_clips.py"),
        "--script", str(script_path),
        "--out", "work/clips",
        "--max", str(args.max_clips),
        "--used-log", "data/used_clips.txt",
    ], timings)

    # 2b. Cek blacklist watermark pada hasil fetch
    credits_file = ROOT / "work" / "clips" / "credits.json"
    credits_map = {}
    if credits_file.exists():
        credits_map = json.loads(credits_file.read_text(encoding="utf-8"))
    violations = []
    for fname, credit in credits_map.items():
        term = find_blacklisted(f"{fname} {credit}")
        if term:
            violations.append(f"{fname}: '{credit}' (kata terlarang: {term})")
    if violations:
        raise SystemExit("[GAGAL] Sumber klip mengandung blacklist watermark/stock:\n- " + "\n- ".join(violations))
    fetched = sorted((ROOT / "work" / "clips").glob("clip_*.mp4"))
    if not fetched:
        raise SystemExit("[GAGAL] fetch_clips tidak menghasilkan klip apa pun.")
    print(f"[OK] Cek blacklist watermark: {len(credits_map)} kredit bersih, {len(fetched)} klip siap render.")

    # 3. TTS + SRT (rate/pitch dari preset style_id)
    run_step("3/10 tts_and_srt", [
        sys.executable, str(SCRIPTS / "tts_and_srt.py"),
        "--script", str(script_path), "--outdir", "work/audio", "--styles", "config/styles.json",
    ], timings)

    narration = ROOT / "work" / "audio" / "narration.mp3"
    nar_dur = probe_duration(narration)
    target = style.get("target_sec")
    if nar_dur is not None and isinstance(target, list) and len(target) == 2:
        if nar_dur < float(target[0]) or nar_dur > float(target[1]):
            print(f"[WARN] Durasi narasi {nar_dur:.1f} dtk di luar target style {style_id} ({target[0]}-{target[1]} dtk).")

    # 4. Subtitle ASS 1 baris (2-3 kata per pop-up) + warna aksen preset
    run_step("4/10 srt_to_ass", [
        sys.executable, str(SCRIPTS / "srt_to_ass.py"),
        "--audio-dir", "work/audio", "--out", "work/audio/subtitles.ass",
        "--subtitle", str(style.get("subtitle_color", "#FFFFFF")),
        "--accent", str(style.get("accent_color", "#FFD60A")),
    ], timings)

    # 5. Render video (zoom dinamis, ASS, BGM ducking, loudnorm -14 LUFS)
    render_cmd = [
        sys.executable, str(SCRIPTS / "render_short.py"),
        "--clips", "work/clips", "--audio", "work/audio/narration.mp3",
        "--ass", "work/audio/subtitles.ass", "--out", video_rel, "--preset", args.preset,
        "--max-cut", str(style.get("max_cut_sec", 4.5)),
    ]
    bgm_name = str(style.get("bgm", "") or "")
    if bgm_name:
        render_cmd += ["--bgm", bgm_name]
    if args.fast_preview:
        render_cmd += ["--fast-preview"]
    if style.get("color_grade"):
        render_cmd += ["--grade", str(style["color_grade"])]
    run_step("5/10 render_short", render_cmd, timings)

    # 6. IG Carousel
    run_step("6/10 make_ig_carousel", [
        sys.executable, str(SCRIPTS / "make_ig_carousel.py"),
        "--script", str(script_path), "--out", slides_dir_rel,
        "--prefix", base, "--accent", str(style.get("accent_color", "#FFCC00")),
    ], timings)

    # 7. metadata.txt + fb post
    credits = []
    for value in credits_map.values():
        if value not in credits:
            credits.append(value)

    (ROOT / meta_rel).parent.mkdir(parents=True, exist_ok=True)
    (ROOT / meta_rel).write_text(build_metadata(data, credits, keywords, disclosure), encoding="utf-8")
    print(f"[OK] metadata -> {meta_rel}")

    fb_text = str(data.get("fb_post", "")).strip()
    fb_hashtags = " ".join(build_hashtags(data, keywords, "facebook"))
    fb_parts = [fb_text]
    if disclosure:
        fb_parts.append(DISCLOSURE_AFFILIATE)
    fb_parts.append(fb_hashtags)
    (ROOT / fb_rel).parent.mkdir(parents=True, exist_ok=True)
    (ROOT / fb_rel).write_text("\n\n".join(fb_parts) + "\n", encoding="utf-8")
    print(f"[OK] fb post -> {fb_rel}")

    # 8. Penanda topik baru (anti merge conflict)
    sources = ", ".join(credits) if credits else "lihat work/clips/credits.json"
    marker.parent.mkdir(parents=True, exist_ok=True)
    with marker.open("x", encoding="utf-8") as f:
        f.write(
            f"# {sxx} - {data.get('title', '')}\n\n"
            f"- style_id: {style_id}\n"
            f"- judul: {data.get('title', '')}\n"
            f"- sumber: {sources}\n"
            f"- engine_pembuat: autoshorts-engine/run_pipeline.py\n"
            f"- dibuat: {datetime.now().isoformat(timespec='seconds')}\n"
            f"- disclosure: {'ya' if disclosure else 'tidak'}\n"
            f"- output: {video_rel}; {slides_dir_rel}/{base}_slide_01..07.png; {fb_rel}\n"
        )
    print(f"[OK] penanda topik -> {marker.relative_to(ROOT)}")

    # 9. Append tracker
    tracker = ROOT / "data" / "tracker.csv"
    if not tracker.exists() or tracker.stat().st_size == 0:
        tracker.write_text(TRACKER_HEADER + "\n", encoding="utf-8")
    content = tracker.read_text(encoding="utf-8")
    notes = f"video={video_rel}; slides=7; fb={fb_rel}; metadata={meta_rel}"
    if disclosure:
        notes += "; disclosure=wajib"
    with tracker.open("a", encoding="utf-8", newline="") as f:
        if content and not content.endswith("\n"):
            f.write("\n")
        csv.writer(f, lineterminator="\n").writerow([
            today, style_id, slug, data.get("title", ""), "autoshorts-engine/run_pipeline.py",
            "READY_TO_UPLOAD", "", "", "", "", notes,
        ])
    print("[OK] tracker -> data/tracker.csv")

    # Verifikasi output utama sebelum clean
    outputs = [ROOT / video_rel, ROOT / meta_rel, ROOT / fb_rel, marker]
    outputs += [ROOT / slides_dir_rel / f"{base}_slide_{i:02d}.png" for i in range(1, 8)]
    bad = [str(p.relative_to(ROOT)) for p in outputs if not p.exists() or p.stat().st_size == 0]
    if bad:
        raise SystemExit("[GAGAL] Output utama hilang/kosong: " + ", ".join(bad))

    # 10. Clean opsional
    if args.clean:
        work_dir = ROOT / "work"
        for child in work_dir.iterdir():
            if child.name == ".gitkeep" or child.name == "manual":
                continue
            if child.is_dir():
                shutil.rmtree(child)
            else:
                child.unlink()
        print("[OK] work/ sementara dibersihkan (--clean)")
    else:
        print("[INFO] --clean tidak dipakai; isi work/ dipertahankan.")

    total = time.time() - t_start
    print("\n=== RINGKASAN PIPELINE ===")
    for name, sec in timings:
        print(f"- {name}: {sec:.1f} dtk")
    print(f"Total: {total:.1f} dtk")
    print(f"Video : {video_rel}")
    print(f"Slide : {slides_dir_rel}/{base}_slide_01..07.png")
    print(f"FB    : {fb_rel}")
    print(f"Topik : {marker.relative_to(ROOT)}")


if __name__ == "__main__":
    if VENV_PY.exists() and Path(sys.executable).resolve() != VENV_PY.resolve():
        sys.exit(subprocess.call([str(VENV_PY), str(Path(__file__).resolve()), *sys.argv[1:]]))
    main()
