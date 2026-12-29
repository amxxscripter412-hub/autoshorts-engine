import argparse
import json
import re
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1350  # rasio 4:5
MARGIN_X = 72
BG = (13, 17, 24)
ACCENT = (255, 204, 0)
ACCENT_TEXT = (15, 18, 24)
WHITE = (246, 248, 252)
BODY = (208, 216, 228)
MUTED = (128, 140, 156)

CTA_RE = re.compile(
    r"\b(simpan|komentar|comment|follow|ikuti|bagikan|share|save|like|sukai|subscribe)\b",
    re.I,
)
CTA_FOOTER = "SIMPAN & KOMENTAR"


def load_font(size: int, bold: bool = True):
    candidates = (
        [
            "assets/fonts/Montserrat-ExtraBold.ttf",
            "assets/fonts/Montserrat-Bold.ttf",
            "C:/Windows/Fonts/arialbd.ttf",
            "C:/Windows/Fonts/segoeuib.ttf",
        ]
        if bold
        else [
            "assets/fonts/Montserrat-Medium.ttf",
            "C:/Windows/Fonts/segoeui.ttf",
            "C:/Windows/Fonts/arial.ttf",
        ]
    )
    for candidate in candidates:
        if Path(candidate).exists():
            try:
                return ImageFont.truetype(candidate, size)
            except Exception:
                continue
    return ImageFont.load_default()


def wrap_px(draw: ImageDraw.ImageDraw, text: str, font, max_width: int):
    lines = []
    for para in str(text or "").splitlines():
        words = [w for w in para.split() if w]
        if not words:
            continue
        cur = words[0]
        for word in words[1:]:
            trial = f"{cur} {word}"
            if draw.textlength(trial, font=font) <= max_width:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        lines.append(cur)
    return lines


def fit_text(draw, text: str, max_width: int, sizes, max_lines: int, bold: bool, max_height: int):
    """Pilih ukuran font terbesar yang muat dalam batas lebar/baris/tinggi."""
    fallback = None
    for size in sizes:
        font = load_font(size, bold=bold)
        lines = wrap_px(draw, text, font, max_width)
        line_h = int(size * 1.16)
        height = len(lines) * line_h
        fallback = (font, lines, line_h, size)
        if len(lines) <= max_lines and height <= max_height:
            return font, lines, line_h, size
    # Ukuran terkecil tapi masih terlalu panjang: biarkan wrap (tinggi dipotong via skala)
    return fallback


def strip_cta(body: str) -> str:
    """Buang kalimat CTA dari body slide terakhir agar CTA hanya muncul 1x (di tombol)."""
    parts = [p.strip() for p in re.split(r"(?<=[.!?])\s+|\n+", str(body or "")) if p.strip()]
    kept = [p for p in parts if not CTA_RE.search(p)]
    return " ".join(kept).strip()


def render_slide(idx: int, total: int, headline: str, body: str, out_file: Path):
    is_last = idx == total
    if is_last and body:
        body = strip_cta(body)

    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)

    # Elemen latar halus agar kanvas terasa penuh dan seimbang
    decor = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dd = ImageDraw.Draw(decor)
    dd.ellipse([W - 380, 110, W + 200, 690], outline=ACCENT + (30,), width=48)
    ghost_font = load_font(270, bold=True)
    ghost = f"{idx:02d}"
    gw = dd.textlength(ghost, font=ghost_font)
    dd.text((W - gw - 36, H - 500), ghost, fill=ACCENT + (20,), font=ghost_font)
    dd.rectangle([MARGIN_X, H - 196, W - MARGIN_X, H - 193], fill=(255, 255, 255, 26))
    img = Image.alpha_composite(img.convert("RGBA"), decor).convert("RGB")
    draw = ImageDraw.Draw(img)

    # Bar aksen atas + header
    draw.rectangle([0, 0, W, 16], fill=ACCENT)
    draw.text((MARGIN_X, 62), "FAKTA LIAR", fill=ACCENT, font=load_font(34, bold=True))
    counter = f"{idx:02d}/{total:02d}"
    f_cnt = load_font(32, bold=True)
    draw.text((W - MARGIN_X - draw.textlength(counter, font=f_cnt), 64), counter, fill=MUTED, font=f_cnt)

    content_w = W - 2 * MARGIN_X
    content_top = 180
    content_bottom = H - (250 if is_last else 190)
    content_h = content_bottom - content_top

    head_size_list = [92, 84, 76, 68, 60, 54, 48] if idx == 1 else [84, 76, 68, 60, 54, 48, 42]
    head_font, head_lines, head_lh, head_size = fit_text(
        draw, headline, content_w, head_size_list, max_lines=4, bold=True, max_height=int(content_h * 0.58)
    )
    body_font = None
    body_lines = []
    body_lh = 0
    if body:
        body_size_list = [48, 44, 40, 36, 34, 30, 27]
        max_body_h = max(120, content_h - len(head_lines) * head_lh - 100)
        body_font, body_lines, body_lh, _ = fit_text(
            draw, body, content_w, body_size_list, max_lines=6, bold=False, max_height=max_body_h
        )

    gap_head_body = 64
    accent_bar_h = 12
    block_h = len(head_lines) * head_lh + accent_bar_h + 30
    if body_lines:
        block_h += gap_head_body + len(body_lines) * body_lh
    # Pusatkan blok secara vertikal di area konten (hindari ruang kosong >40%)
    y = content_top + max(0, (content_h - block_h) // 2)

    for line in head_lines:
        draw.text((MARGIN_X, y), line, fill=WHITE, font=head_font)
        y += head_lh
    y += 22
    draw.rectangle([MARGIN_X, y, MARGIN_X + 132, y + accent_bar_h], fill=ACCENT)
    y += accent_bar_h + 30

    if body_lines and body_font is not None:
        y += gap_head_body - 30
        for line in body_lines:
            draw.text((MARGIN_X, y), line, fill=BODY, font=body_font)
            y += body_lh

    # Footer: CTA tunggal di slide terakhir, ajakan geser di slide lain
    if is_last:
        pill_w, pill_h = 780, 104
        px = (W - pill_w) // 2
        py = H - 250
        draw.rounded_rectangle([px, py, px + pill_w, py + pill_h], radius=52, fill=ACCENT)
        f_cta = load_font(42, bold=True)
        tw = draw.textlength(CTA_FOOTER, font=f_cta)
        draw.text((px + (pill_w - tw) / 2, py + (pill_h - 50) / 2 - 2), CTA_FOOTER, fill=ACCENT_TEXT, font=f_cta)
    else:
        f_nav = load_font(34, bold=True)
        label = "GESER \u2192"
        draw.text((MARGIN_X, H - 132), label, fill=ACCENT, font=f_nav)
        hint = f"{idx + 1} / {total}"
        draw.text((W - MARGIN_X - draw.textlength(hint, font=f_nav), H - 132), hint, fill=MUTED, font=f_nav)

    # Indikator progres (7 dot/pill)
    dots_y = H - 62
    dot_r = 7
    active_w = 40
    gap = 18
    total_w = (total - 1) * (dot_r * 2 + gap) + active_w + gap
    x = (W - total_w) // 2
    for i in range(1, total + 1):
        if i == idx:
            draw.rounded_rectangle([x, dots_y - dot_r, x + active_w, dots_y + dot_r], radius=dot_r, fill=ACCENT)
            x += active_w + gap
        else:
            draw.ellipse([x, dots_y - dot_r, x + dot_r * 2, dots_y + dot_r], fill=(58, 66, 80))
            x += dot_r * 2 + gap

    img.save(out_file)


def main():
    parser = argparse.ArgumentParser(description="IG Carousel 4:5 (1080x1350), 7 slide, layout seimbang, CTA tunggal")
    parser.add_argument("--script", required=True)
    parser.add_argument("--out", default="output/ig_carousel")
    parser.add_argument("--prefix", default="", help="Prefix nama file, mis. S03_2026-12-29_slug")
    parser.add_argument("--accent", default="#FFCC00", help="Warna aksen hex")
    args = parser.parse_args()

    global ACCENT
    raw = str(args.accent or "").strip().lstrip("#")
    if re.fullmatch(r"[0-9a-fA-F]{6}", raw):
        ACCENT = (int(raw[0:2], 16), int(raw[2:4], 16), int(raw[4:6], 16))

    data = json.loads(Path(args.script).read_text(encoding="utf-8"))
    slides = data.get("ig_carousel", [])
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    prefix = f"{args.prefix}_" if args.prefix else ""
    for i, slide in enumerate(slides, start=1):
        out_file = out_dir / f"{prefix}slide_{i:02d}.png"
        render_slide(i, len(slides), slide["headline"], slide.get("body", ""), out_file)
        print(f"[OK] {out_file.name}")


if __name__ == "__main__":
    main()
