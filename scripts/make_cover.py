"""Generate the podcast cover art (docs/cover.jpg), 1500x1500.

Run once; the result is committed. Re-run to regenerate.
CLI:  python make_cover.py
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config

SIZE = 1500
TOP = (18, 22, 38)
BOTTOM = (44, 28, 74)
ACCENT = (122, 162, 255)


def _font(size, bold=True):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold
        else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    ]
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def _wrap(draw, text, font, max_w):
    words, lines, cur = text.split(), [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=font) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def main():
    img = Image.new("RGB", (SIZE, SIZE), TOP)
    # vertical gradient
    px = img.load()
    for y in range(SIZE):
        t = y / SIZE
        r = int(TOP[0] + (BOTTOM[0] - TOP[0]) * t)
        g = int(TOP[1] + (BOTTOM[1] - TOP[1]) * t)
        b = int(TOP[2] + (BOTTOM[2] - TOP[2]) * t)
        for x in range(SIZE):
            px[x, y] = (r, g, b)

    draw = ImageDraw.Draw(img)
    margin = 130
    draw.rectangle([margin, 470, margin + 150, 482], fill=ACCENT)

    title_font = _font(150)
    lines = _wrap(draw, config.PODCAST_TITLE, title_font, SIZE - 2 * margin)
    y = 540
    for ln in lines:
        draw.text((margin, y), ln, font=title_font, fill=(245, 247, 255))
        y += 170

    sub_font = _font(58, bold=False)
    sub = "VLA · VLM · Physical AI · Embodied AI"
    draw.text((margin, y + 30), sub, font=sub_font, fill=ACCENT)
    foot_font = _font(46, bold=False)
    draw.text(
        (margin, SIZE - margin - 50),
        "One paper a day, in the spirit of CoRL & RSS",
        font=foot_font,
        fill=(180, 190, 215),
    )

    out = config.DOCS / "cover.jpg"
    img.save(out, "JPEG", quality=88)
    print(f"wrote {out} ({out.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
