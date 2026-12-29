import argparse
import json
import re
import sys
from pathlib import Path

# Frasa AI slop yang langsung ditolak (error)
FORBIDDEN_PHRASES = [
    "halo guys",
    "tahukah kamu",
    "tahukah anda",
    "di dunia yang",
    "di dunia yang luas",
    "pernahkah kamu",
    "bayangkan",
    "fenomena ini menunjukkan",
    "bukan hanya",
    "sangat menarik",
    "luar biasa sekali",
    "tentu saja",
    "oleh karena itu",
    "tak terbayangkan",
    "yang menakjubkan",
    "tak terduga",
    "menariknya,",
    "sebagai kesimpulan",
    "pada akhirnya, perlu diingat",
    "mari kita",
    "inilah alasan mengapa",
]
# Pola regex AI slop
REGEX_RULES = [
    (r"\b(bukan|tidak) hanya\b.{1,80}\btapi juga\b", "kontras 'bukan/tidak hanya X tapi juga Y'"),
    (r"\bdi (dunia|era|zaman) yang (serba|penuh|modern|cepat)", "pembuka klise 'di dunia/era yang...'"),
    (r"\b(imagine|picture this)\b", "pembuka klise 'imagine/picture this'"),
]
# Hashtag sampah / tidak relevan (dilarang di semua teks)
JUNK_HASHTAGS = {
    "#fyp", "#foryou", "#foryoupage", "#viral", "#viralvideo", "#like4like",
    "#follow4follow", "#followforfollow", "#instagood", "#explorepage",
    "#trending", "#f4f", "#l4l", "#shorts",  # #shorts khusus dicek di fb_post
}
FB_FORBIDDEN_HASHTAGS = {"#shorts", "#short", "#youtubeshorts"}
MAX_SEGMENT_WORDS = 16
MAX_TITLE_CHARS = 65
CAROUSEL_SLIDES = 7
FB_MIN_WORDS = 110
FB_MAX_WORDS = 240
CTA_WORDS = re.compile(r"\b(simpan|komentar|comment|follow|ikuti|bagikan|share|save|subscribe)\b", re.I)
MAX_HASHTAGS_FB = 5


def lint(data):
    errors = []
    warnings = []

    if not isinstance(data, dict):
        return ["Root JSON harus berupa object"], []

    style_id = data.get("style_id")
    if isinstance(style_id, bool) or not isinstance(style_id, int) or not (1 <= style_id <= 10):
        errors.append("style_id wajib ada dan berupa angka 1-10")

    source_clips = data.get("source_clips")
    if source_clips is not None:
        if not isinstance(source_clips, list):
            errors.append("source_clips harus berupa list URL (string) atau object {url, ...}")
        else:
            for i, item in enumerate(source_clips, 1):
                if isinstance(item, str):
                    if not item.strip().startswith(("http://", "https://")):
                        errors.append(f"source_clips[{i}] bukan URL http(s): {item[:40]}")
                elif isinstance(item, dict):
                    if not str(item.get("url", "")).strip().startswith(("http://", "https://")):
                        errors.append(f"source_clips[{i}].url wajib URL http(s)")
                else:
                    errors.append(f"source_clips[{i}] harus string URL atau object")

    title = data.get("title")
    if not isinstance(title, str) or not title.strip():
        errors.append("title wajib ada dan tidak boleh kosong")
    elif len(title.strip()) > MAX_TITLE_CHARS:
        warnings.append(f"title {len(title.strip())} karakter (disarankan maksimal {MAX_TITLE_CHARS})")

    segments = data.get("segments")
    if not isinstance(segments, list) or not segments:
        errors.append("segments wajib ada dan berupa list tidak kosong")
        segments = []
    for i, seg in enumerate(segments, 1):
        if not isinstance(seg, dict):
            errors.append(f"segments[{i}] harus berupa object")
            continue
        text = seg.get("text")
        if not isinstance(text, str) or not text.strip():
            errors.append(f"segments[{i}].text wajib ada dan tidak boleh kosong")
        keyword = seg.get("visual_keyword")
        if not isinstance(keyword, str) or not keyword.strip():
            errors.append(f"segments[{i}].visual_keyword wajib ada dan tidak boleh kosong")

    slides = data.get("ig_carousel")
    if not isinstance(slides, list):
        errors.append("ig_carousel wajib ada dan berupa list 7 slide")
        slides = []
    elif len(slides) != CAROUSEL_SLIDES:
        errors.append(f"ig_carousel wajib berisi tepat {CAROUSEL_SLIDES} slide (sekarang {len(slides)})")
    for i, slide in enumerate(slides, 1):
        if not isinstance(slide, dict):
            errors.append(f"ig_carousel slide {i} harus berupa object")
            continue
        if not isinstance(slide.get("headline"), str) or not slide["headline"].strip():
            errors.append(f"ig_carousel slide {i}: headline wajib ada")
    if len(slides) == CAROUSEL_SLIDES and isinstance(slides[-1], dict):
        last_body = slides[-1].get("body", "")
        if isinstance(last_body, str) and CTA_WORDS.search(last_body):
            warnings.append(
                "ig_carousel slide 7: CTA di body akan dipindah otomatis ke tombol tunggal (cukup 1 CTA bersih)"
            )

    fb_post = data.get("fb_post")
    if not isinstance(fb_post, str) or not fb_post.strip():
        errors.append("fb_post wajib ada dan tidak boleh kosong")

    texts = []
    if isinstance(title, str):
        texts.append(("title", title))
    for i, seg in enumerate(segments, 1):
        if isinstance(seg, dict) and isinstance(seg.get("text"), str):
            texts.append((f"segments[{i}].text", seg["text"]))
    for i, slide in enumerate(slides, 1):
        if isinstance(slide, dict):
            for key in ("headline", "body"):
                if isinstance(slide.get(key), str):
                    texts.append((f"ig_carousel[{i}].{key}", slide[key]))
    if isinstance(fb_post, str):
        texts.append(("fb_post", fb_post))

    # 1) Frasa & pola AI slop di semua teks (termasuk fb_post)
    for where, value in texts:
        lowered = value.lower()
        for phrase in FORBIDDEN_PHRASES:
            if phrase in lowered:
                errors.append(f"frasa AI slop '{phrase}' ditemukan di {where}")
        for pattern, label in REGEX_RULES:
            if re.search(pattern, lowered):
                errors.append(f"pola AI slop {label} ditemukan di {where}")

    # 2) Hashtag sampah / tidak relevan
    for where, value in texts:
        for tag in re.findall(r"#[A-Za-z0-9_]+", value.lower()):
            if tag in JUNK_HASHTAGS:
                if tag == "#shorts" and where != "fb_post":
                    continue
                errors.append(f"hashtag terlarang '{tag}' ditemukan di {where}")

    # 3) Aturan khusus postingan Facebook
    if isinstance(fb_post, str):
        low = fb_post.lower()
        for tag in FB_FORBIDDEN_HASHTAGS:
            if re.search(rf"{re.escape(tag)}\b", low):
                errors.append(f"fb_post: hashtag '{tag}' dilarang di postingan Facebook")
        fb_tags = re.findall(r"#[A-Za-z0-9_]+", fb_post)
        if len(fb_tags) > MAX_HASHTAGS_FB:
            warnings.append(f"fb_post punya {len(fb_tags)} hashtag (disarankan maksimal {MAX_HASHTAGS_FB})")
        words = len(fb_post.split())
        if words < FB_MIN_WORDS or words > FB_MAX_WORDS:
            warnings.append(f"fb_post {words} kata (disarankan {FB_MIN_WORDS}-{FB_MAX_WORDS} kata)")

    # 4) Panjang segmen
    for i, seg in enumerate(segments, 1):
        if isinstance(seg, dict) and isinstance(seg.get("text"), str):
            word_count = len(seg["text"].split())
            if word_count > MAX_SEGMENT_WORDS:
                warnings.append(
                    f"segments[{i}].text berisi {word_count} kata (lebih dari {MAX_SEGMENT_WORDS})"
                )

    return errors, warnings


def main():
    parser = argparse.ArgumentParser(description="Linter anti-AI-slop untuk work/script.json")
    parser.add_argument("--script", default="work/script.json")
    args = parser.parse_args()

    script_path = Path(args.script)
    if not script_path.exists():
        print(f"[ERROR] File script tidak ditemukan: {script_path}")
        sys.exit(1)

    try:
        data = json.loads(script_path.read_text(encoding="utf-8"))
    except Exception as e:
        print(f"[ERROR] JSON tidak valid: {e}")
        sys.exit(1)

    errors, warnings = lint(data)
    for w in warnings:
        print(f"[WARN] {w}")
    for e in errors:
        print(f"[ERROR] {e}")

    if errors:
        print(f"[FAIL] {script_path}: {len(errors)} error, {len(warnings)} warning")
        sys.exit(1)

    segs = data.get("segments", []) if isinstance(data, dict) else []
    words = sum(len(str(s.get("text", "")).split()) for s in segs if isinstance(s, dict))
    print(f"[OK] {script_path} lolos lint: {len(segs)} segmen, {words} kata, {len(warnings)} warning")


if __name__ == "__main__":
    main()
