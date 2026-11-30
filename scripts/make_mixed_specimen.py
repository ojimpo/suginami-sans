"""Render the Japanese–Latin display specimen; no font files are modified."""
import argparse
from pathlib import Path

from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
LATIN = ROOT / "fonts/SuginamiSans-ExtendedBold.ttf"
CANVAS = 840
INK = "#242820"
CREAM = "#f0eadd"
GRAY = "#495047"


def coverage(path):
    with TTFont(path) as font:
        return set(font.getBestCmap())


def ink_mask(text, path, cmap, size, y_scale=1.0):
    missing = sorted(set(map(ord, text)) - cmap)
    if missing:
        raise ValueError(f"{path.name}: missing " + ", ".join(f"U+{cp:04X}" for cp in missing))
    font = ImageFont.truetype(str(path), size)
    left, top, right, bottom = font.getbbox(text)
    layer = Image.new("L", (right - left + 16, bottom - top + 16))
    ImageDraw.Draw(layer).text((8 - left, 8 - top), text, fill=255, font=font)
    layer = layer.crop(layer.getbbox())
    if y_scale != 1.0:
        layer = layer.resize((layer.width, round(layer.height * y_scale)), Image.Resampling.LANCZOS)
    return layer


def make_card(zen):
    card = Image.new("RGB", (CANVAS, CANVAS), CREAM)
    latin_chars, zen_chars = coverage(LATIN), coverage(zen)
    rows = [
        ("組版見本", zen, zen_chars, 65, .90, 64, 70, GRAY),
        ("Objects in", LATIN, latin_chars, 124, 1.0, 64, 217, INK),
        ("Motion", LATIN, latin_chars, 124, 1.0, 64, 345, INK),
        ("形と動きの観察", zen, zen_chars, 65, .90, 64, 476, INK),
        ("11.20", LATIN, latin_chars, 107, 1.0, 64, 624, INK),
        ("2026", LATIN, latin_chars, 79, 1.0, 64, 722, GRAY),
    ]
    previous_bottom = 0
    for text, path, cmap, size, scale, x, y, color in rows:
        layer = ink_mask(text, path, cmap, size, scale)
        if y < previous_bottom or x + layer.width > CANVAS - 64 or y + layer.height > CANVAS - 56:
            raise ValueError(f"Specimen overflow or overlap: {text}")
        card.paste(color, (x, y), layer)
        previous_bottom = y + layer.height
        print(f"{text}: 160 px ink height {layer.height * 160 / CANVAS:.1f} px")
    return card


def make_prose(zen):
    """Set actual mixed runs on a shared baseline."""
    page = Image.new("RGB", (1000, 640), CREAM)
    latin_chars, zen_chars = coverage(LATIN), coverage(zen)
    title = ink_mask("形と動きの観察", zen, zen_chars, 62, .90)
    page.paste(INK, (72, 60), title)
    lines = [
        ("展示", "Objects in Motion", "では、形が動くことで"),
        ("見え方がどう変わるかを観察します。"),
        ("会場には", "3", "つの模型があり、同じ形でも"),
        ("光の角度で輪郭や影が違って見えます。"),
        ("気になるものは、少し離れたところから"),
        ("もう一度見てください。"),
    ]
    for row, segments in enumerate(lines):
        x = 72
        baseline = 202 + row * 56
        for segment in segments:
            is_latin = segment.isascii()
            font = LATIN if is_latin else zen
            size = 42 if is_latin else 39
            scale = 1.0 if is_latin else .90
            cmap = latin_chars if is_latin else zen_chars
            run = ink_mask(segment, font, cmap, size, scale)
            face = ImageFont.truetype(str(font), size)
            left, top, _, _ = face.getbbox(segment, anchor="ls")
            if x + left + run.width > page.width - 66:
                raise ValueError(f"Prose overflow: {segments}")
            page.paste(INK, (round(x + left), baseline + round(top * scale)), run)
            x += face.getlength(segment) + 8
    return page


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--zen-font", type=Path, required=True, help="Path to ZenKakuGothicAntique-Bold.ttf")
    parser.add_argument("--output", type=Path, default=ROOT / "proofs/mixed-japanese-latin.png")
    parser.add_argument("--prose-output", type=Path, default=ROOT / "proofs/mixed-japanese-latin-prose.png")
    args = parser.parse_args()
    card = make_card(args.zen_font)
    sheet = Image.new("RGB", (1110, 840), "#e1d9cc")
    sheet.paste(card)
    for size, y in [(160, 64), (64, 294)]:
        sheet.paste(card.resize((size, size), Image.Resampling.LANCZOS), (888, y))
        label = ink_mask(f"{size} px", LATIN, coverage(LATIN), 20)
        sheet.paste(INK, (888, y + size + 16), label)
    sheet.save(args.output, optimize=True)
    make_prose(args.zen_font).save(args.prose_output, optimize=True)


if __name__ == "__main__":
    main()
