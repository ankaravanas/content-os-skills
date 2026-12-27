#!/usr/bin/env python3
"""Turn slides.json into ready-to-post images. Fields: references/design.md

  python3 render.py slides.json          PNG for every slide, plus overview.png
  python3 render.py slides.json --pdf    also carousel.pdf, for a LinkedIn document post
  python3 render.py slides.json --styles only the first 3 slides, in all 3 styles, side by side
  python3 render.py slides.json --compare=FOLDER  also compare.png: the older posts in FOLDER above the new slides

Needs Python 3.9+ and Chrome, Edge, Brave or Chromium. Installs nothing and uploads nothing.
"""
import base64
import html
import json
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import zlib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
FONTS = HERE.parent / "fonts"
SIZES = {"4:5": (1080, 1350), "3:4": (1080, 1440), "1:1": (1080, 1080), "9:16": (1080, 1920)}
STYLES = {"clean": ["Manrope"], "bold": ["Manrope", "SofiaXC"], "editorial": ["Manrope", "Literata"]}  # and their fonts
TYPES = ("cover", "text", "list", "compare", "number", "copy", "close")
SPARE = 200  # extra window height, cut off afterwards, because some Chrome versions draw a shorter page
FIT = """
addEventListener('load', () => {
  const small = [];
  document.querySelectorAll('.slide').forEach((s, n) => {
    const all = q => [...s.querySelectorAll(q)], set = (name, value) => s.style.setProperty(name, value);
    const wide = q => all(q).some(e => e.scrollWidth > e.clientWidth + 2);
    const tall = () => all('.body, .side:not(.photo), .copy').some(e => {
      const box = e.getBoundingClientRect(), room = e.matches('.body') ? -1 : 20;
      return [...e.children].some(c => {
        const inner = c.getBoundingClientRect();
        return inner.bottom > box.bottom - room || (!c.matches('.pic') && inner.top < box.top + room);
      });
    });
    const words = !all('.pic, .items, .pair, .copy, .big').length;  // only a title and a line: they may grow
    let size = 1;
    while (wide('.big') && size > .2) set('--n', size -= .02);
    let t = words ? 1.25 : 1, k = all('.pic').length ? 1 : 1.25;
    const apply = () => { set('--t', t); set('--k', k); };
    apply();
    while ((tall() || wide('.title, .text, .item, .side, .copy')) && (t > .5 || k > .5)) {
      if (k > .9 && !wide('.title')) k -= .02; else { t -= .02; k = Math.min(k, Math.max(t + .1, .5)); }
      apply();
    }
    if (t < .7 || k < .75) small.push(n + 1);
  });
  document.documentElement.dataset.small = small.join(',') || 'none';
});
"""


def stop(message):
    sys.exit(f"render.py: {message}")


def find_browser():
    names = ["google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "microsoft-edge", "brave-browser", "chrome", "msedge"]
    paths = [f"/Applications/{a}.app/Contents/MacOS/{a}" for a in ("Google Chrome", "Microsoft Edge", "Brave Browser", "Chromium")]
    for root in filter(None, map(os.environ.get, ("PROGRAMFILES", "PROGRAMFILES(X86)", "LOCALAPPDATA"))):
        paths += [f"{root}/Google/Chrome/Application/chrome.exe", f"{root}/Microsoft/Edge/Application/msedge.exe"]
    paths += map(str, sorted(Path.home().glob(".cache/ms-playwright/chromium-*/chrome-linux*/chrome")))
    return os.environ.get("CHROME_PATH") or next(filter(None, map(shutil.which, names)), None) or next((p for p in paths if Path(p).exists()), None)


def chrome(browser, *options):
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) if sys.version_info >= (3, 10) else tempfile.TemporaryDirectory() as profile:
        command = [browser, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1", "--no-first-run",
                   "--allow-file-access-from-files", "--virtual-time-budget=8000", f"--user-data-dir={profile}", *options]
        if hasattr(os, "geteuid") and os.geteuid() == 0:
            command.insert(1, "--no-sandbox")
        try:
            return subprocess.run(command, capture_output=True, text=True, encoding="utf-8", timeout=90).stdout
        except subprocess.TimeoutExpired:
            stop("the browser did not answer in 90 seconds")


def crop(path, height):
    """Keep the top rows of a PNG. Rows only depend on the ones above them, so no pixels are decoded."""
    data, at, body, out = path.read_bytes(), 8, b"", b"\x89PNG\r\n\x1a\n"

    def chunk(kind, content):
        return struct.pack(">I", len(content)) + kind + content + struct.pack(">I", zlib.crc32(kind + content))
    while at < len(data):
        size, kind = struct.unpack(">I4s", data[at:at + 8])
        content = data[at + 8:at + 8 + size]
        at += size + 12
        if kind == b"IHDR":
            width, _, depth, colour = struct.unpack(">IIBB", content[:10])
            row = 1 + (width * depth * {0: 1, 2: 3, 4: 2, 6: 4}[colour] + 7) // 8
            out += chunk(kind, struct.pack(">II", width, height) + content[8:])
        elif kind == b"IDAT":
            body += content
    path.write_bytes(out + chunk(b"IDAT", zlib.compress(zlib.decompress(body)[:row * height], 6)) + chunk(b"IEND", b""))


def readable_on(colour):
    r, g, b = (int(colour[i:i + 2], 16) / 255 for i in (1, 3, 5))
    r, g, b = (c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4 for c in (r, g, b))
    light = .2126 * r + .7152 * g + .0722 * b
    return "#ffffff" if 1.05 / (light + .05) >= (light + .05) / .0533 else "#111111"


def say(text):
    """Plain text to HTML: **bold**, ==highlight==, line breaks."""
    text = html.escape(re.sub(r"(?<=\d)\s*[\u2013\u2014]\s*(?=\d)", "-", str(text)))  # 20-30, with a plain hyphen
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    return re.sub(r"==(.+?)==", r"<mark>\1</mark>", text).replace("\n", "<br>")


def say_title(text):
    """A title never leaves a single letter alone at the end of a line."""
    return re.sub(r"(?<!\S)(\w) (?=\S)", "\\1\u00a0", say(text))


def link(base, name):
    path = (base / name).resolve()
    if not path.exists():
        stop(f"cannot find {path}")
    return html.escape(path.as_uri())


def slide_html(slide, number, total, style, brand, base):
    kind = slide.get("type", "text")
    if kind not in TYPES:
        stop(f"slide {number}: unknown type '{kind}'. Use one of: {', '.join(TYPES)}")
    parts = []
    if kind == "number":
        parts.append(f'<div class="big">{say(slide["number"])}</div>')
    if slide.get("title"):
        parts.append(f'<h2 class="title">{say_title(slide["title"])}</h2>')
    if slide.get("text"):
        parts.append(f'<p class="text">{say(slide["text"])}</p>')
    if kind == "list":
        rows = ""
        for n, item in enumerate(slide["items"], 1):
            item = item if isinstance(item, dict) else {"text": item}
            sign = f'<img src="{link(base, item["icon"])}">' if item.get("icon") else n if slide.get("numbered", True) else "✓"
            rows += f'<div class="item"><i>{sign}</i><span>{say(item["text"])}</span></div>'
        parts.append(f'<div class="items">{rows}</div>')
    if kind == "compare":
        sides = []
        for side in slide["sides"]:
            label = f'<h3>{say(side["label"])}</h3>'
            sides.append(f'<div class="side photo"><img src="{link(base, side["image"])}">{label}</div>' if side.get("image")
                         else f'<div class="side">{label}<p>{say(side["text"])}</p></div>')
        parts.append(f'<div class="pair">{"".join(sides)}</div>')
    if kind == "copy":
        parts.append('<div class="copy">' + "".join(f"<p>{say(line)}</p>" for line in slide["lines"]) + "</div>")
    if slide.get("image"):
        fit = " contain" if slide.get("fit") == "contain" else ""
        focus = f' style="object-position:{html.escape(slide["focus"])}"' if slide.get("focus") else ""
        caption = f'<span>{say(slide["caption"])}</span>' if slide.get("caption") else ""
        parts.append(f'<div class="pic{fit}"><img src="{link(base, slide["image"])}"{focus}>{caption}</div>')
    elif kind in ("cover", "text", "number", "close"):
        parts[0] = parts[0].replace('class="', 'class="push ', 1)  # no photo: the words sit at the bottom
    looks = {"clean": "dark" if kind in ("number", "close") else "tint" if kind in ("compare", "copy") else "",
             "bold": ("one", "two dark", "three")[(number - 1) % 3],
             "editorial": "dark" if kind in ("number", "close") else ""}[style]
    who = ""
    if kind in ("cover", "close") and (brand.get("name") or brand.get("logo")):
        logo = f'<img src="{link(base, brand["logo"])}">' if brand.get("logo") else ""
        who = f'<div class="who">{logo}<div><b>{say(brand.get("name", ""))}</b>{say(brand.get("line", ""))}</div></div>'
    page = f'<div class="page">{number}/{total}</div>' if total > 1 else ""
    return f'<section class="slide {style} is-{kind} {looks}" id="s{number}"><div class="body">{"".join(parts)}</div><div class="foot">{who}{page}</div></section>'


def load_look(plan, base):
    """A saved look is a folder with look.css and brand.json. What slides.json says itself wins."""
    folder = (base / plan["look"]).resolve()
    if not (folder / "look.css").exists():
        stop(f"cannot find {folder / 'look.css'}")
    saved = json.loads((folder / "brand.json").read_text(encoding="utf-8")) if (folder / "brand.json").exists() else {}
    for key in ("logo", "font", "title_font"):
        if saved.get(key):
            saved[key] = str(folder / saved[key])
    for key in ("style", "size", "lang"):
        if saved.get(key):
            plan.setdefault(key, saved[key])
    plan["brand"] = {**saved, **plan.get("brand", {})}
    plan["css"] = (folder / "look.css").read_text(encoding="utf-8")


def font_face(name, path):
    """Fonts go inside the page, so they are there before the text is measured."""
    data = base64.b64encode(path.read_bytes()).decode()
    return f'@font-face {{ font-family: "{name}"; src: url("data:font/ttf;base64,{data}"); font-weight: 1 1000; }}\n'


def page_html(plan, style, base, size, only=None):
    brand = plan.get("brand", {})
    ink, accent = brand.get("ink", "#14213d"), brand.get("accent", "#ffb703")
    for colour in (ink, accent):
        if not re.fullmatch(r"#[0-9a-fA-F]{6}", colour):
            stop(f"'{colour}' is not a colour like #1a2b3c")
    css = (HERE / "slides.css").read_text(encoding="utf-8") + "\n" + "".join(font_face(f, FONTS / f"{f}.ttf") for f in STYLES[style])
    font = ""
    if brand.get("font"):
        link(base, brand["font"])
        css += font_face("Own", base / brand["font"])
        font = '--font: "Own";'
    if brand.get("title_font"):
        link(base, brand["title_font"])
        css += font_face("OwnTitle", base / brand["title_font"])
        plan_css = '.slide { --head: "OwnTitle"; }\n' + plan.get("css", "")
    else:
        plan_css = plan.get("css", "")
    w, h = size
    css += (f"\n:root {{ --w: {w}px; --h: {h}px; --ink: {ink}; --accent: {accent}; --on-ink: {readable_on(ink)}; --on-accent: {readable_on(accent)}; {font} }}"
            f"\n@page {{ size: {w}px {h}px; margin: 0; }} * {{ -webkit-print-color-adjust: exact; }}")
    css += "\n" + plan_css
    if only:
        css += f"\n.slide:not(#s{only}) {{ display: none; }}"
    slides = plan["slides"]
    body = "".join(slide_html(s, n, len(slides), style, brand, base) for n, s in enumerate(slides, 1))
    language = html.escape(plan.get("lang", "en"))
    return f'<!doctype html><html lang="{language}"><meta charset="utf-8"><style>{css}</style>{body}<script>{FIT}</script></html>'


def shoot(browser, page, target, size):
    chrome(browser, f"--window-size={size[0]},{size[1] + SPARE}", f"--screenshot={target}", page.as_uri())
    if not target.exists():
        stop(f"the browser made no image for {target.name}")
    crop(target, size[1])


def overview(browser, rows, target, folder, labels=None):
    """All slides on one image, at about the size of a phone."""
    columns, width = max(map(len, rows)), 360
    ratio = rows[0][0][1][1] / rows[0][0][1][0]
    height = int(width * ratio)
    cells = ""
    for n, row in enumerate(rows):
        if labels:
            cells += f'<h1 style="grid-column:1/-1">{labels[n]}</h1>'
        cells += "".join(f'<img src="{image.as_uri()}">' for image, _ in row) + "<i></i>" * (columns - len(row))
    page = folder / "overview.html"
    page.write_text(f'<!doctype html><meta charset="utf-8"><style>body{{margin:24px;background:#d9d9de;display:grid;gap:16px;grid-template-columns:repeat({columns},{width}px)}}'
                    f'img{{width:{width}px;height:{height}px;display:block;object-fit:contain}}h1{{margin:0;font:700 30px sans-serif;height:44px;line-height:44px}}</style>{cells}', encoding="utf-8")
    size = (48 + columns * width + (columns - 1) * 16, 48 + len(rows) * (height + 16) - 16 + (60 * len(rows) if labels else 0))
    shoot(browser, page, target, size)


def main():
    options = {a for a in sys.argv[1:] if a.startswith("--")}
    files = [a for a in sys.argv[1:] if not a.startswith("--")]
    older = next((Path(o.split("=", 1)[1]).expanduser().resolve() for o in options if o.startswith("--compare=")), None)
    if len(files) != 1 or {o for o in options if not o.startswith("--compare=")} - {"--pdf", "--styles"}:
        sys.exit(__doc__)
    path = Path(files[0]).resolve()
    try:
        plan = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        stop(f"cannot read {path.name}: {error}")
    if plan.get("look"):
        load_look(plan, path.parent)
    base, style, size = path.parent, plan.get("style", "clean"), SIZES.get(plan.get("size", "4:5"))
    if style not in STYLES:
        stop(f"unknown style '{style}'. Use one of: {', '.join(STYLES)}")
    if not size:
        stop(f"unknown size. Use one of: {', '.join(SIZES)}")
    if not plan.get("slides"):
        stop("there are no slides")
    out = base / plan.get("output", "slides")
    out.mkdir(parents=True, exist_ok=True)
    browser = find_browser()
    if not browser:
        (out / "carousel.html").write_text(page_html(plan, style, base, size), encoding="utf-8")
        stop(f"no Chrome, Edge, Brave or Chromium here. The design is in {out / 'carousel.html'}, open it in any browser")

    with tempfile.TemporaryDirectory() as temporary:
        folder = Path(temporary).resolve()
        styles = STYLES if "--styles" in options else (style,)
        slides = range(1, (min(3, len(plan["slides"])) if "--styles" in options else len(plan["slides"])) + 1)
        jobs = []
        for look in styles:
            for n in slides:
                page = folder / f"{look}-{n}.html"
                page.write_text(page_html(plan, look, base, size, n), encoding="utf-8")
                jobs.append((page, folder / f"{look}-{n}.png" if "--styles" in options else out / f"slide-{n:02}.png"))
        whole = folder / "all.html"
        whole.write_text(page_html(plan, style, base, size), encoding="utf-8")
        with ThreadPoolExecutor(4) as pool:
            report = pool.submit(chrome, browser, "--dump-dom", f"--window-size={size[0]},{size[1]}", whole.as_uri())
            list(pool.map(lambda job: shoot(browser, job[0], job[1], size), jobs))
        if "--styles" in options:
            rows = [[(job[1], size) for job in jobs if job[0].name.startswith(look)] for look in styles]
            overview(browser, rows, out / "styles.png", folder, list(styles))
            print(f"Look at {out / 'styles.png'} and pick one")
            return
        for old in out.glob("slide-*.png"):
            if old not in [job[1] for job in jobs]:
                old.unlink()  # left over from a longer version of this carousel
        done = [(job[1], size) for job in jobs]
        overview(browser, [done[i:i + 4] for i in range(0, len(done), 4)], out / "overview.png", folder)
        if older:
            pictures = sorted(p for p in older.glob("*") if p.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp"))
            if not pictures:
                stop(f"no pictures in {older}")
            count = max(4, min(8, max(len(pictures), len(done))))
            overview(browser, [[(p, size) for p in pictures[:count]], done[:count]], out / "compare.png", folder, ["Older posts", "New"])
        if "--pdf" in options:
            chrome(browser, "--no-pdf-header-footer", f"--print-to-pdf={out / 'carousel.pdf'}", whole.as_uri())
        found = re.search(r'data-small="([^"]*)"', report.result())
    print(f"{len(jobs)} slides, {size[0]} x {size[1]}, in {out}")
    if not found:
        print("Could not check the text sizes. Look at every slide yourself")
    elif found[1] != "none":
        print(f"Too much text on slide {found[1]}: it shrank a lot. Cut words and run again")
    print("Look at overview.png, then at each slide")


if __name__ == "__main__":
    main()
