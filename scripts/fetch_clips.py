import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
USED_LOG_DEFAULT = "data/used_clips.txt"
DEFAULT_SECTION_SEC = 20
VIDEO_EXTS = (".mp4", ".mkv", ".webm", ".mov", ".m4v", ".avi")

# Anti-watermark: kata kunci/judul/channel/domain stock yang diblokir
BLACKLIST = (
    "videoblocks", "shutterstock", "storyblocks", "getty", "istock", "pond5",
    "envato", "vecteezy", "watermark", "dreamstime", "alamy", "123rf",
    "depositphotos", "adobe stock", "adobestock", "canva stock",
)
# Indikasi video statis / slideshow yang dilewati pada fallback search
STATIC_WORDS = (
    "slideshow", "slide show", "slides", "static", "still image", "photo montage",
    "image loop", "picture loop", "photo slideshow", "ken burns photo",
)
STATIC_THRESHOLD = 1.0  # rata-rata selisih piksel (0-255) antar frame 40x40 @2fps
STATIC_MOVING_FRACTION = 0.3  # porsi pasangan frame yang berubah (>0.5) minimal agar dianggap bergerak


def ytdlp_cmd():
    try:
        import yt_dlp  # noqa: F401
        return [sys.executable, "-m", "yt_dlp"]
    except Exception:
        exe = shutil.which("yt-dlp")
        if exe:
            return [exe]
        raise SystemExit("yt-dlp tidak ditemukan. Pastikan paket yt-dlp ada di .venv atau di PATH.")


def find_blacklisted(text: str):
    low = str(text or "").lower()
    for term in BLACKLIST:
        if term in low:
            return term
    return None


def load_used(path) -> set:
    p = Path(path)
    if not p.exists():
        return set()
    return {ln.strip() for ln in p.read_text(encoding="utf-8").splitlines() if ln.strip()}


def mark_used(path, url: str):
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("a", encoding="utf-8") as f:
        f.write(str(url).strip() + "\n")


def ts(sec: float) -> str:
    sec = max(0, int(sec))
    m, s = divmod(sec, 60)
    return f"{m:02d}:{s:02d}"


def probe_media(path: Path):
    try:
        out = subprocess.check_output([
            "ffprobe", "-v", "error", "-select_streams", "v:0",
            "-show_entries", "stream=width,height:format=duration",
            "-of", "json", str(path),
        ], timeout=30)
        data = json.loads(out.decode())
    except Exception:
        return None
    streams = data.get("streams") or []
    if not streams:
        return None
    try:
        dur = float((data.get("format") or {}).get("duration") or 0)
    except (TypeError, ValueError):
        dur = 0.0
    return {
        "width": int(streams[0].get("width") or 0),
        "height": int(streams[0].get("height") or 0),
        "duration": dur,
    }


def motion_score(path: Path, seconds: float = 8.0, size: int = 40):
    """Analisis gerak ringan: (rata-rata selisih piksel, porsi frame berubah) pada 40x40 @2fps. None = gagal ukur."""
    cmd = [
        "ffmpeg", "-v", "error", "-i", str(path), "-t", str(seconds),
        "-vf", f"fps=2,scale={size}:{size}:flags=fast_bilinear,format=gray",
        "-f", "rawvideo", "-",
    ]
    try:
        res = subprocess.run(cmd, capture_output=True, timeout=60)
    except Exception:
        return None
    raw = res.stdout or b""
    frame = size * size
    if len(raw) < frame:
        return None
    if len(raw) < frame * 2:
        return (0.0, 0.0)
    diffs = []
    prev = raw[0:frame]
    for off in range(frame, len(raw) - frame + 1, frame):
        cur = raw[off:off + frame]
        diffs.append(sum(abs(a - b) for a, b in zip(prev, cur)) / frame)
        prev = cur
    if not diffs:
        return (0.0, 0.0)
    mean = sum(diffs) / len(diffs)
    moving = sum(1 for d in diffs if d > 0.5) / len(diffs)
    return (mean, moving)


def is_static_metrics(metrics) -> bool:
    if metrics is None:
        return False
    mean, moving = metrics
    return mean < STATIC_THRESHOLD or moving < STATIC_MOVING_FRACTION


def download_section(url: str, out_dir: Path, stem: str, start: float = 0.0, end: float = DEFAULT_SECTION_SEC,
                     sponsorblock: bool = False):
    out_dir = Path(out_dir)
    tmpl = str(out_dir / f"{stem}.%(ext)s")
    end = max(end, start + 2)
    cmd = ytdlp_cmd() + [
        url, "--no-playlist", "--no-warnings", "--no-progress",
        "--download-sections", f"*{ts(start)}-{ts(end)}",
        "-f", "mp4[height<=1080]/best[height<=1080]/best",
        "--merge-output-format", "mp4", "--remux-video", "mp4",
        "--write-info-json", "-o", tmpl,
    ]
    if sponsorblock:
        # SponsorBlock API publik via yt-dlp (tanpa API key).
        cmd += ["--sponsorblock-remove", "sponsor,selfpromo,intro,outro"]
    if start > 0:
        cmd += ["--force-keyframes-at-cuts"]
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
    files = [
        p for p in out_dir.glob(f"{stem}.*")
        if not p.name.endswith((".info.json", ".part", ".ytdl"))
    ]
    files.sort(key=lambda p: (p.suffix.lower() != ".mp4", p.name))
    if not files:
        lines = [ln for ln in (res.stderr or "").strip().splitlines() if ln.strip()]
        raise RuntimeError(lines[-1] if lines else f"yt-dlp exit {res.returncode}")
    info = {}
    info_file = out_dir / f"{stem}.info.json"
    if info_file.exists():
        try:
            info = json.loads(info_file.read_text(encoding="utf-8"))
        except Exception:
            info = {}
    return files[0], info


def fetch_auto_subs(url: str, out_dir: Path, stem: str, langs: str = "id,en"):
    """Unduh auto-subtitle (yt-dlp --write-auto-subs --skip-download) untuk referensi pacing."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    cmd = ytdlp_cmd() + [
        url, "--no-playlist", "--no-warnings", "--skip-download",
        "--write-auto-subs", "--sub-langs", langs, "--sub-format", "srt",
        "-o", str(out_dir / f"{stem}.%(ext)s"),
    ]
    try:
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
        if res.returncode != 0:
            print(f"[WARN] Auto-subs gagal untuk {url}: {(res.stderr or '').strip().splitlines()[-1:]}")
            return []
    except Exception as e:
        print(f"[WARN] Auto-subs gagal untuk {url}: {e}")
        return []
    return sorted(str(p) for p in out_dir.glob(f"{stem}*.srt"))


def search_candidates(query: str, limit: int = 6):
    cmd = ytdlp_cmd() + [
        f"ytsearch{limit}:{query}",
        "--flat-playlist", "--dump-json", "--no-warnings", "--skip-download", "--no-playlist",
    ]
    try:
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
    except Exception as e:
        print(f"[WARN] Pencarian yt-dlp gagal untuk '{query}': {e}")
        return []
    entries = []
    for line in (res.stdout or "").splitlines():
        line = line.strip()
        if not line.startswith("{"):
            continue
        try:
            entries.append(json.loads(line))
        except Exception:
            continue
    if not entries and res.returncode != 0:
        err = (res.stderr or "").strip().splitlines()
        print(f"[WARN] Pencarian yt-dlp gagal untuk '{query}': {err[-1] if err else 'exit ' + str(res.returncode)}")
    return entries


def evaluate_candidate(info: dict, used: set):
    vid = str(info.get("id") or "")
    url = info.get("webpage_url") or info.get("url") or ""
    if not str(url).startswith("http") and vid:
        url = f"https://www.youtube.com/watch?v={vid}"
    url = str(url or "")
    if not url:
        return None, "tanpa URL"
    if url in used or (vid and f"https://www.youtube.com/watch?v={vid}" in used):
        return None, "sudah pernah dipakai"
    text = " ".join(str(info.get(k) or "") for k in ("title", "uploader", "channel", "description", "webpage_url", "url", "id"))
    bad = find_blacklisted(text)
    if bad:
        return None, f"blacklist '{bad}'"
    title_l = str(info.get("title") or "").lower()
    for word in STATIC_WORDS:
        if word in title_l:
            return None, f"indikasi statis/slideshow ('{word}')"
    dur = info.get("duration")
    try:
        dur = float(dur) if dur is not None else None
    except (TypeError, ValueError):
        dur = None
    if dur is not None and (dur < 3 or dur > 600):
        return None, f"durasi {dur:.0f} dtk di luar 3-600 dtk"
    return url, ""


def convert_manual_to_mp4(src: Path, dest: Path):
    subprocess.run([
        "ffmpeg", "-y", "-i", str(src), "-t", "20", "-an",
        "-vf", "scale='min(1080,iw)':-2",
        "-c:v", "libx264", "-preset", "ultrafast", "-crf", "24", "-pix_fmt", "yuv420p",
        str(dest),
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def keyword_tokens(keyword: str):
    return [t.lower() for t in re.findall(r"[A-Za-z]{4,}", keyword or "")]


def build_slots(args, data):
    slots = []
    if data:
        segments = data.get("segments") if isinstance(data.get("segments"), list) else []
        for i, seg in enumerate(segments, 1):
            kw = str(seg.get("visual_keyword", "")).strip() if isinstance(seg, dict) else ""
            slots.append({"index": i, "keyword": kw})
    if args.queries:
        for q in [x.strip() for x in args.queries.split(",") if x.strip()]:
            slots.append({"index": len(slots) + 1, "keyword": q})
    if args.max and args.max > 0:
        slots = slots[:args.max]
    return slots


def assign_manual(slots, manual_dir: Path):
    """Prioritas 1: file lokal di work/clips/manual cocok dengan segmen."""
    mapping = {}
    if not manual_dir.is_dir():
        return mapping
    files = sorted(p for p in manual_dir.iterdir() if p.is_file() and p.suffix.lower() in VIDEO_EXTS)
    used = set()
    for slot in slots:
        sid = slot["index"]
        pat = re.compile(rf"^(seg[_\-]?0*{sid}(?:[_\-.]|$)|s?0*{sid}[_\-])", re.I)
        picked = None
        for f in files:
            if f.name in used:
                continue
            if pat.match(f.stem):
                picked = f
                break
        if picked is None:
            tokens = keyword_tokens(slot["keyword"])
            if tokens:
                for f in files:
                    if f.name in used:
                        continue
                    stem = f.stem.lower()
                    if any(tok in stem for tok in tokens):
                        picked = f
                        break
        if picked is not None:
            mapping[sid] = picked
            used.add(picked.name)
    for slot in slots:
        sid = slot["index"]
        if sid in mapping:
            continue
        rest = [f for f in files if f.name not in used]
        if rest:
            mapping[sid] = rest[0]
            used.add(rest[0].name)
    return mapping


def parse_source_clips(data):
    if not data:
        return []
    raw = data.get("source_clips")
    if not raw:
        return []
    if isinstance(raw, str):
        raw = [raw]
    if not isinstance(raw, list):
        print("[WARN] source_clips harus berupa list URL; diabaikan.")
        return []
    entries = []
    for item in raw:
        if isinstance(item, str) and item.strip():
            entries.append({"url": item.strip()})
        elif isinstance(item, dict) and str(item.get("url", "")).strip():
            entry = {"url": str(item["url"]).strip()}
            if item.get("credit"):
                entry["credit"] = str(item["credit"])
            try:
                entry["start"] = float(item.get("start") or 0)
            except (TypeError, ValueError):
                entry["start"] = 0.0
            if item.get("end") is not None:
                try:
                    entry["end"] = float(item["end"])
                except (TypeError, ValueError):
                    pass
            if isinstance(item.get("segment"), int):
                entry["segment"] = item["segment"]
            entries.append(entry)
    return entries


def map_explicit(slots, entries, manual_map):
    """Prioritas 2: petakan entry source_clips ke slot segmen (yang belum punya klip manual)."""
    mapping = {}
    if not entries:
        return mapping
    slot_ids = [s["index"] for s in slots]
    loose = []
    for ei, entry in enumerate(entries):
        seg = entry.get("segment")
        if isinstance(seg, int) and seg in slot_ids and seg not in manual_map and seg not in mapping:
            mapping[seg] = ei
        else:
            loose.append(ei)
    free = [sid for sid in slot_ids if sid not in manual_map and sid not in mapping]
    pool = loose if loose else list(range(len(entries)))
    for n, sid in enumerate(free):
        if pool:
            mapping[sid] = pool[n % len(pool)]
    return mapping


def main():
    parser = argparse.ArgumentParser(description="yt-dlp Clip-First: manual -> source_clips -> fallback search (anti-watermark)")
    parser.add_argument("--script", default="", help="Path script.json (sumber visual_keyword & source_clips)")
    parser.add_argument("--queries", default="", help="Keyword dipisah koma (dipakai bila tanpa --script)")
    parser.add_argument("--out", default="work/clips")
    parser.add_argument("--manual-dir", default="", help="Folder klip manual (default: <out>/manual)")
    parser.add_argument("--max", type=int, default=8)
    parser.add_argument("--used-log", default=USED_LOG_DEFAULT)
    parser.add_argument("--sponsorblock", action="store_true",
                        help="Buang segmen sponsor/selfpromo/intro/outro via SponsorBlock publik (tanpa key)")
    parser.add_argument("--auto-subs", action="store_true",
                        help="Unduh auto-subtitle yt-dlp (--write-auto-subs --skip-download) ke <out>/subs")
    args = parser.parse_args()

    data = None
    if args.script:
        script_path = Path(args.script)
        if not script_path.is_absolute():
            script_path = ROOT / script_path
        if not script_path.exists():
            raise SystemExit(f"Script tidak ditemukan: {script_path}")
        data = json.loads(script_path.read_text(encoding="utf-8"))
    if not args.script and not args.queries:
        raise SystemExit("Isi --script atau --queries")

    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    manual_dir = Path(args.manual_dir) if args.manual_dir else out_dir / "manual"

    # Bersihkan sisa klip lama (manual/ tidak disentuh)
    for old in list(out_dir.glob("clip_*.mp4")) + list(out_dir.glob("tmp_*")) + list(out_dir.glob("*.info.json")):
        if old.is_file():
            old.unlink(missing_ok=True)
    credits_file = out_dir / "credits.json"
    credits_file.unlink(missing_ok=True)

    slots = build_slots(args, data)
    if not slots:
        raise SystemExit("Tidak ada slot segmen/query untuk dicari klipnya")

    used = load_used(args.used_log)
    manual_map = assign_manual(slots, manual_dir)
    entries = parse_source_clips(data)
    explicit_map = map_explicit(slots, entries, manual_map)
    explicit_cache = {}
    credits_out = {}
    saved = 0

    def explicit_result(ei: int):
        if ei in explicit_cache:
            return explicit_cache[ei]
        entry = entries[ei]
        url = entry["url"]
        result = {"path": None, "credit": entry.get("credit") or "YT/unknown", "page_url": url}
        bad = find_blacklisted(url)
        if bad:
            print(f"[WARN] URL eksplisit diblokir blacklist '{bad}': {url}")
            explicit_cache[ei] = result
            return result
        start = float(entry.get("start") or 0)
        end = float(entry.get("end")) if entry.get("end") is not None else start + DEFAULT_SECTION_SEC
        print(f"[INFO] Unduh URL eksplisit #{ei + 1}: {url} (potongan {ts(start)}-{ts(end)})")
        try:
            fpath, info = download_section(url, out_dir, f"tmp_src_e{ei}", start, end, args.sponsorblock)
        except Exception as e:
            print(f"[WARN] Gagal unduh URL eksplisit #{ei + 1}: {e}")
            explicit_cache[ei] = result
            return result
        meta = probe_media(fpath)
        if not meta or meta["duration"] < 1.0:
            print(f"[WARN] Hasil unduhan URL eksplisit tidak valid: {fpath.name}")
            fpath.unlink(missing_ok=True)
            explicit_cache[ei] = result
            return result
        meta_text = " ".join(str(info.get(k) or "") for k in ("title", "uploader", "channel", "webpage_url", "description"))
        bad = find_blacklisted(meta_text)
        if bad:
            print(f"[REJECT] Metadata URL eksplisit mengandung '{bad}' (blacklist); klip ditolak.")
            fpath.unlink(missing_ok=True)
            explicit_cache[ei] = result
            return result
        result["path"] = fpath
        result["page_url"] = info.get("webpage_url") or url
        if not entry.get("credit") and info.get("uploader"):
            result["credit"] = f"YT/{info['uploader']}"
        metrics = motion_score(fpath)
        if is_static_metrics(metrics):
            print(f"[WARN] Klip eksplisit #{ei + 1} terlihat statis (gerak {metrics[0]:.2f}, berubah {metrics[1] * 100:.0f}%); diterima, render memakai zoom Ken Burns.")
        explicit_cache[ei] = result
        return result

    for slot in slots:
        sid = slot["index"]
        kw = slot["keyword"]
        dest = out_dir / f"clip_{saved + 1:02d}.mp4"

        # Prioritas 1: manual
        src = manual_map.get(sid)
        if src is not None:
            try:
                if src.suffix.lower() == ".mp4":
                    shutil.copyfile(src, dest)
                else:
                    convert_manual_to_mp4(src, dest)
                meta = probe_media(dest)
                if not meta or meta["duration"] < 0.5:
                    dest.unlink(missing_ok=True)
                    raise RuntimeError("file manual tidak valid / tanpa stream video")
                metrics = motion_score(dest)
                if is_static_metrics(metrics):
                    print(f"[WARN] Klip manual {src.name} terlihat statis (gerak {metrics[0]:.2f}, berubah {metrics[1] * 100:.0f}%); tetap dipakai dengan zoom Ken Burns.")
                credit = f"manual/{src.stem}"
                credits_out[dest.name] = credit
                saved += 1
                print(f"[OK] {dest.name} <- {credit} (slot {sid}: {kw or '-'}) [manual]")
                continue
            except Exception as e:
                print(f"[WARN] Klip manual {src.name} gagal dipakai: {e}")
                dest.unlink(missing_ok=True)

        # Prioritas 2: URL eksplisit dari source_clips
        if sid in explicit_map:
            ei = explicit_map[sid]
            res = explicit_result(ei)
            if res["path"] is not None and res["path"].exists():
                try:
                    shutil.copyfile(res["path"], dest)
                    meta = probe_media(dest)
                    if meta and meta["duration"] >= 1.0:
                        credits_out[dest.name] = res["credit"]
                        page_url = res["page_url"]
                        if page_url and page_url not in used:
                            mark_used(args.used_log, page_url)
                            used.add(page_url)
                        saved += 1
                        print(f"[OK] {dest.name} <- {res['credit']} (slot {sid}: {kw or '-'}) [source_clips #{ei + 1}]")
                        continue
                    dest.unlink(missing_ok=True)
                except Exception as e:
                    print(f"[WARN] Gagal menyalin klip eksplisit: {e}")
                    dest.unlink(missing_ok=True)

        # Prioritas 3: fallback yt-dlp search (filter anti-watermark + tolak statis)
        if not kw:
            print(f"[WARN] Slot {sid} tanpa visual_keyword dan tanpa klip; dilewati.")
            continue
        query = kw
        if not any(w in query.lower() for w in ("animal", "hewan", "wildlife", "shorts")):
            query = f"{kw} animal"
        candidates = search_candidates(query, limit=6)
        ok = False
        tried = 0
        for info in candidates:
            if tried >= 3:
                break
            url, reason = evaluate_candidate(info, used)
            if not url:
                if reason:
                    print(f"[SKIP] '{str(info.get('title', '?'))[:60]}': {reason}")
                continue
            tried += 1
            title_short = str(info.get("title") or "?")[:50]
            try:
                fpath, finfo = download_section(url, out_dir, f"tmp_search_{saved + 1:02d}_{tried}", 0, DEFAULT_SECTION_SEC, args.sponsorblock)
            except Exception as e:
                print(f"[WARN] Gagal unduh kandidat '{title_short}': {e}")
                continue
            meta = probe_media(fpath)
            if not meta or meta["duration"] < 1.0:
                print("[WARN] Hasil unduhan tidak valid; coba kandidat lain.")
                fpath.unlink(missing_ok=True)
                continue
            meta_text = " ".join(str(finfo.get(k) or "") for k in ("title", "uploader", "channel", "webpage_url", "description"))
            bad = find_blacklisted(meta_text)
            if bad:
                print(f"[REJECT] '{title_short}': metadata mengandung '{bad}' (blacklist).")
                fpath.unlink(missing_ok=True)
                continue
            metrics = motion_score(fpath)
            if is_static_metrics(metrics):
                print(f"[REJECT] '{title_short}': statis/slideshow (gerak {metrics[0]:.2f}, berubah {metrics[1] * 100:.0f}%).")
                fpath.unlink(missing_ok=True)
                continue
            fpath.replace(dest)
            uploader = (
                finfo.get("uploader") or finfo.get("channel")
                or info.get("uploader") or info.get("channel") or "YouTube"
            )
            credits_out[dest.name] = f"YT/{uploader}"
            page_url = finfo.get("webpage_url") or url
            if page_url not in used:
                mark_used(args.used_log, page_url)
                used.add(page_url)
            saved += 1
            score_txt = f"gerak {metrics[0]:.2f}" if metrics is not None else "gerak n/a"
            print(f"[OK] {dest.name} <- YT/{uploader} (slot {sid}: {kw}) [search, {score_txt}]")
            ok = True
            break
        if not ok:
            print(f"[WARN] Slot {sid} ({kw}) tidak mendapat klip.")

    # Auto-subs opsional untuk referensi pacing (tidak dipakai render)
    if args.auto_subs:
        sub_dir = out_dir / "subs"
        for n, page_url in enumerate(sorted(used), 1):
            if page_url.startswith("http"):
                got = fetch_auto_subs(page_url, sub_dir, f"ref_{n:02d}")
                if got:
                    print(f"[OK] Auto-subs ref_{n:02d}: {len(got)} file")

    # Bersihkan file sementara
    for tmp in list(out_dir.glob("tmp_*")) + list(out_dir.glob("*.info.json")):
        if tmp.is_file():
            tmp.unlink(missing_ok=True)

    credits_file.write_text(json.dumps(credits_out, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Total klip tersimpan: {saved} (credits -> {credits_file})")


if __name__ == "__main__":
    main()
