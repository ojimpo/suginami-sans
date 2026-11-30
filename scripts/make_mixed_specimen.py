"""Render the Japanese–Latin display specimen; no font files are modified."""
import argparse
import unicodedata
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


def baseline_mask(text, face, cmap, y_scale=1.0):
    """Return visible ink and its actual vertical offset from the baseline."""
    missing = sorted(set(map(ord, text)) - cmap)
    if missing:
        raise ValueError("Missing characters: " + ", ".join(f"U+{cp:04X}" for cp in missing))
    left, top, right, bottom = face.getbbox(text, anchor="ls")
    mask = Image.new("L", (right - left + 16, bottom - top + 16))
    ImageDraw.Draw(mask).text((8 - left, 8 - top), text, font=face, anchor="ls", fill=255)
    ink = mask.getbbox()
    mask = mask.crop(ink)
    if y_scale != 1.0:
        mask = mask.resize((mask.width, round(mask.height * y_scale)), Image.Resampling.LANCZOS)
    return mask, round((top + ink[1] - 8) * y_scale)


def make_prose(zen):
    """Set short horizontal prose with optical Japanese spacing."""
    page = Image.new("RGB", (1000, 472), CREAM)
    latin_chars, zen_chars = coverage(LATIN), coverage(zen)
    title = ink_mask("形と動きの観察", zen, zen_chars, 62, .90)
    page.paste(INK, (72, 52), title)
    body_zen = ImageFont.truetype(str(zen), 37)
    body_latin = ImageFont.truetype(str(LATIN), 40)
    lines = [
        (("展示のテーマは", "Objects in Motion", "です。"), 172),
        (("まず", "Open Studio", "で模型の動きを見てから、"), 226),
        (("次の", "Sketch Room", "で、気になる形を描きます。"), 280),
        (("最後の", "Light Lab", "では、", "3", "つの模型を照らし、"), 334),
        (("光の角度で輪郭や影がどう変わるかを比べます。",), 388),
    ]
    for segments, baseline in lines:
        x = 72.0
        for index, segment in enumerate(segments):
            if segment.isascii():
                # Keep the font's own spacing and kerning inside Latin words.
                run, top = baseline_mask(segment, body_latin, latin_chars)
                word = not segment.isdigit()
                x += 8 if word else 1
                page.paste(INK, (round(x), baseline + top), run)
                x += run.width + (11 if word else 4)
                continue
            for ch in segment:
                run, top = baseline_mask(ch, body_zen, zen_chars)
                narrow = unicodedata.name(ch).startswith(("HIRAGANA", "KATAKANA"))
                if ch in "、。":
                    # Attach punctuation to the preceding phrase; leave the pause after it.
                    x -= 2
                    step = run.width + 8
                else:
                    step = max(run.width + 4.2, 24 if narrow else 29)
                inset = 0 if ch in "、。" or index == 0 and x == 72 else (step - run.width) / 2
                if x + inset + run.width > page.width - 66:
                    raise ValueError(f"Prose overflow: {segments}")
                page.paste(INK, (round(x + inset), baseline + top), run)
                x += step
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
