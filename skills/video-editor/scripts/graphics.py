"""Draw the cards that go on the video: steps, number, compare, word. Used by edit.py."""
from PIL import Image, ImageColor, ImageDraw, ImageFont

KINDS = ("steps", "number", "compare", "word")
SIZES = {"card": (920, None), "top": (1080, 960), "full": (1080, 1920)}


def typeface(path, size):
    font = ImageFont.truetype(str(path), size)
    if "InterTight" in str(path):
        font.set_variation_by_axes([850])  # our font holds every weight in one file
    return font


def readable_on(colour):
    r, g, b = (c / 255 for c in ImageColor.getrgb(colour)[:3])
    return "#ffffff" if .2126 * r ** 2.2 + .7152 * g ** 2.2 + .0722 * b ** 2.2 < .3 else "#111111"


def wrap(draw, text, font, width):
    lines = []
    for part in str(text).split("\n"):
        line = ""
        for word in part.split():
            longer = f"{line} {word}".strip()
            if line and draw.textlength(longer, font=font) > width:
                lines.append(line)
                line = word
            else:
                line = longer
        lines.append(line)
    return lines


def draw_graphic(spec, mode, brand, font_path, shown=None):
    """One card as an image, as large as fits. `shown` is how many steps are visible so far."""
    for scale in {"card": (1, .85), "top": (1.35, 1.2, 1.05, .9), "full": (1.5, 1.3, 1.1, .9)}[mode]:
        image = attempt(spec, mode, brand, font_path, shown, scale)
        if image:
            return image
    raise ValueError(f"the {spec['kind']} graphic has too much text for mode {mode}")


def attempt(spec, mode, brand, font_path, shown, scale):
    ink, accent = brand.get("ink", "#14213d"), brand.get("accent", "#ffb703")
    on_ink, on_accent = readable_on(ink), readable_on(accent)
    width, height = SIZES[mode]
    pen = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    pad, inside = 64, width - 128
    blocks = []  # (height, how to draw it at a given top)

    def text(words, size, colour, left=pad, room=inside, middle=False, smallest=34):
        size = int(size * scale)
        while True:
            font = typeface(font_path, size)
            lines = wrap(pen, words, font, room)
            if size <= smallest or max(pen.textlength(line, font=font) for line in lines) <= room and len(lines) <= 3:
                break
            size -= 2
        step = int(size * 1.24)

        def paint(draw, top):
            for n, line in enumerate(lines):
                x = width / 2 if middle else left
                draw.text((x, top + step * n + step / 2), line, font=font, fill=colour, anchor="mm" if middle else "lm")
        return step * len(lines), paint

    kind = spec["kind"]
    if spec.get("title"):
        blocks.append(text(spec["title"], 60, on_ink))
    if kind == "steps":
        for n, item in enumerate(spec["items"], 1):
            tall, paint = text(item["text"] if isinstance(item, dict) else item, 50, on_ink, pad + 108, inside - 108)
            row = max(tall, 78)

            def step_row(draw, top, n=n, tall=tall, paint=paint, row=row):
                if shown is not None and n > shown:
                    return
                y = top + row / 2
                draw.ellipse([pad, y - 39, pad + 78, y + 39], fill=accent)
                draw.text((pad + 39, y), str(n), font=ImageFont.truetype(font_path, 46), fill=on_accent, anchor="mm")
                paint(draw, top + (row - tall) / 2)
            blocks.append((row, step_row))
    elif kind == "number":
        size = 380
        while pen.textlength(str(spec["number"]), font=typeface(font_path, size)) > inside:
            size -= 6
        big = typeface(font_path, size)
        blocks.insert(0, (int(size * .78), lambda draw, top: draw.text(
            (width / 2, top + size * .39), str(spec["number"]), font=big, fill=accent, anchor="mm")))
        if spec.get("title"):
            blocks[1] = text(spec["title"], 56, on_ink, middle=True)
    elif kind == "compare":
        for n, side in enumerate(spec["sides"]):
            back, front = (accent, on_accent) if n else (on_ink, ink)
            label, paint_label = text(side["label"], 36, front, pad + 40, inside - 80)
            tall, paint = text(side["text"], 54, front, pad + 40, inside - 80)

            def panel(draw, top, back=back, label=label, paint_label=paint_label, tall=tall, paint=paint):
                draw.rounded_rectangle([pad, top, width - pad, top + label + tall + 76], 30, fill=back)
                paint_label(draw, top + 32)
                paint(draw, top + 40 + label)
            blocks.append((label + tall + 76, panel))
    elif kind == "word":
        tall, paint = text(spec["word"], 170, on_accent, room=inside - 80, middle=True)

        def word(draw, top):
            draw.rounded_rectangle([pad, top, width - pad, top + tall + 50], 36, fill=accent)
            paint(draw, top + 25)
        blocks.append((tall + 50, word))

    gap = 34
    used = sum(b[0] for b in blocks) + gap * (len(blocks) - 1)
    height = height or used + 2 * pad
    safe = 0 if mode == "card" else 180  # the app covers the top of the screen
    if used > height - safe - 2 * 45 or mode == "card" and height > 900:
        return None
    image = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    if mode == "card":
        draw.rounded_rectangle([0, 0, width - 1, height - 1], 48, fill=ink)
    else:
        draw.rectangle([0, 0, width, height], fill=ink)
    top = safe + (height - safe - used) / 2
    for block, put in blocks:
        put(draw, top)
        top += block + gap
    return image
