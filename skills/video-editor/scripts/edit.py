#!/usr/bin/env python3
"""Turn edit.json into a finished 1080x1920 video. Fields: references/edit-plan.md

Run setup.py once first. Works on this computer and never changes the source file.
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import setup

setup.enter()
import av  # noqa: E402
import imageio_ffmpeg  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402
import effects  # noqa: E402
from graphics import KINDS, draw_graphic, typeface  # noqa: E402

FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()

W, H, FPS = 1080, 1920, 30
IMAGES = {".png", ".jpg", ".jpeg", ".webp"}
OUR_FONTS = Path(__file__).resolve().parent.parent / "fonts"
OUR_FONT = OUR_FONTS / "InterTight.ttf"
STYLES = {"clean": 74, "condensed": 104, "elegant": 82, "hand": 76, "none": 0}  # caption style: letter size
FONTS = [
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    "C:/Windows/Fonts/arialbd.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
]


def stop(message):
    sys.exit(f"edit.py: {message}")


def run(command):
    done = subprocess.run(command, capture_output=True, text=True)
    if done.returncode:
        stop(f"ffmpeg failed:\n{done.stderr[-1500:]}")
    return done.stdout


def probe(path):
    """Seconds, whether it has picture and sound, and whether it is HDR."""
    try:
        with av.open(str(path)) as media:
            video, seconds = media.streams.video, (media.duration or 0) / av.time_base
            hdr = bool(video) and video[0].codec_context.color_trc in (16, 18)  # PQ, HLG
            return seconds, bool(video) and bool(media.streams.audio), hdr
    except av.FFmpegError as error:
        stop(f"cannot open {path.name}: {error}")


def load_words(path):
    data = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(data, dict):
        data = [w for s in data.get("segments", []) for w in s.get("words", [])]
    if not data:
        stop(f"{path.name} has no word times")
    return [(w["word"].strip(), float(w["start"]), float(w["end"])) for w in data if w["word"].strip()]


def caption_groups(words, keep):
    """Move words to final time and group them 2 to 4 at a time."""
    groups, offset = [], 0.0
    for start, end in keep:
        current = []
        for text, a, b in words:
            if not start <= (a + b) / 2 < end:
                continue
            a, b = max(a, start) - start + offset, min(b, end) - start + offset
            line = " ".join(w[0] for w in current)
            if current and (len(current) == 4 or len(line) + len(text) > 21
                            or a - current[-1][2] > 0.35 or line[-1] in ".!?;:,"):
                groups.append(current)
                current = []
            current.append((text, a, b))
        if current:
            groups.append(current)
        offset += end - start
    captions = [[g, g[0][1], g[-1][2]] for g in groups]
    for this, following in zip(captions, captions[1:]):
        if following[1] - this[2] < 0.5:
            this[2] = following[1]
    return captions


def can_write(path, text):
    """Does this font have every letter we need?"""
    font = typeface(path, 40)
    missing = bytes(font.getmask("\uffff"))
    return all(bytes(font.getmask(c)) != missing for c in set(text) if c.isalnum())


def draw_caption(image, words, spoken, middle, font_path, accent, size=74):
    """White words with a dark edge. The word being said takes the colour of the brand."""
    draw = ImageDraw.Draw(image)
    while True:
        font = typeface(font_path, size)
        gap, widths = draw.textlength(" ", font=font), [draw.textlength(w, font=font) for w in words]
        width = sum(widths) + gap * (len(words) - 1)
        if width <= W - 150 or size <= 24:
            break
        size -= 2
    x = (W - width) / 2
    for n, (word, wide) in enumerate(zip(words, widths)):
        draw.text((x, middle), word, font=font, fill=accent if n == spoken else "white", anchor="lm",
                  stroke_width=round(size * (.055 if "Elegant" in str(font_path) else .1)), stroke_fill=(12, 12, 16, 255))
        x += wide + gap


def draw_text(image, text, middle, size, font_path, ink, plate):
    draw = ImageDraw.Draw(image)
    lines = text.split("\n")
    while True:
        font = typeface(font_path, size)
        if max(draw.textlength(line, font=font) for line in lines) <= W - 180 or size <= 24:
            break
        size -= 2
    step = int(size * 1.42)
    y = middle - step * (len(lines) - 1) / 2
    for line in lines:
        half = draw.textlength(line, font=font) / 2 + size * 0.34
        box = [W / 2 - half, y - step / 2, W / 2 + half, y + step / 2]
        draw.rounded_rectangle(box, radius=size * 0.28, fill=plate)
        y += step
    y = middle - step * (len(lines) - 1) / 2
    for line in lines:
        draw.text((W / 2, y), line, font=font, fill=ink, anchor="mm")
        y += step


def text_layer(folder, total, captions, hook, caption_y, font, accent, moved, looks):
    """One transparent image for every moment the text changes, as an ffmpeg concat list.

    `moved` holds the moments when captions leave their usual place: they go on the seam when something
    is above the speaker, and lower when an effect needs their place. `looks` holds the caption style of every
    moment, the first one for the rest of the video.
    """
    times = {0.0, total}
    for a, b, _ in moved:
        times.update((a, b))
    for a, b, _, _ in looks:
        times.update((max(0, a), min(total, b)))
    for words, a, b in captions:
        times.update((a, b, *(w[1] for w in words)))
    if hook:
        times.add(float(hook["until"]))
    marks = sorted({round(t * FPS) for t in times if 0 <= t <= total})
    listing = ["ffconcat version 1.0"]
    for i, (a, b) in enumerate(zip(marks, marks[1:])):
        image, middle = Image.new("RGBA", (W, H), (0, 0, 0, 0)), (a + b) / 2 / FPS
        if hook and middle < hook["until"]:
            draw_text(image, hook["text"], int(hook.get("y", 330)), 84, font, "black", "white")
        for words, start, end in captions:
            if start <= middle < end:
                y = next((y for a, b, y in moved if a <= middle < b), caption_y)
                spoken = sum(w[1] <= middle for w in words) - 1
                _, _, face, size = next(k for k in looks[::-1] if k[0] <= middle < k[1])
                if size:
                    draw_caption(image, [w[0] for w in words], spoken, y, face, accent, size)
                break
        name = f"t{i:04}.png"
        image.save(folder / name)
        listing += [f"file {name}", f"duration {(b - a) / FPS:.6f}"]
    listing.append(listing[-2])
    path = folder / "text.ffconcat"
    path.write_text("\n".join(listing))
    return path


def make_graphics(inserts, brand, font, folder):
    """Swap every graphic for images. Steps become one image for each moment a step appears."""
    ready = []
    for k, item in enumerate(inserts):
        spec, mode = item.get("graphic"), item.get("mode", "card" if item.get("graphic") else "full")
        if not spec:
            ready.append({**item, "mode": mode})
            continue
        start, end = float(item["at"]), float(item["at"]) + float(item["for"])
        times = [start]
        if spec["kind"] == "steps":
            times = [float(s.get("at", start)) if isinstance(s, dict) else start for s in spec["items"]]
            if times != sorted(times) or times[0] < start or times[-1] >= end:
                stop("the steps must appear in order, inside the time of their graphic")
        marks = sorted(set([start] + times)) + [end]
        for n, (a, b) in enumerate(zip(marks, marks[1:])):
            try:
                image = draw_graphic(spec, mode, brand, font, sum(t <= a for t in times))
            except ValueError as error:
                stop(error)
            path = folder / f"g{k}-{n}.png"
            image.save(path)
            ready.append({"file": path, "at": a, "for": b - a, "mode": mode, "drawn": True, "first": n == 0})
    return ready


def main():
    if len(sys.argv) != 2:
        stop("usage: python3 edit.py edit.json")
    plan_path = Path(sys.argv[1]).resolve()
    try:
        plan, base = json.loads(plan_path.read_text(encoding="utf-8")), plan_path.parent
    except (OSError, ValueError) as error:
        stop(f"cannot read {plan_path.name}: {error}")
    source, output = base / plan["source"], base / plan["output"]
    colour = sorted((i for i in plan.get("inserts", []) if i.get("effect") == "look"), key=lambda i: i["at"])
    moving = [i for i in plan.get("inserts", []) if i.get("effect") and i["effect"] != "look"]
    inserts = [i for i in plan.get("inserts", []) if not i.get("effect")]
    if moving and not setup.EFFECTS.exists():
        stop(f"the animated effects are not installed yet. Run: {setup.RUN} --effects")
    for path in [source] + [base / i["file"] for i in inserts if not i.get("graphic")]:
        if not path.exists():
            stop(f"cannot find {path}")
        if path.resolve() == output.resolve():
            stop("output would write over one of your files")
    length, complete, hdr = probe(source)
    if not complete:
        stop("the source needs both picture and sound")
    if hdr:
        print("Note: this is HDR footage, so colours may look pale. Export it as SDR first for correct colour.")
    keep = [(float(a), float(b)) for a, b in plan["keep"]]
    if not keep:
        stop("keep is empty")
    for a, b in keep:
        if not 0 <= a < b <= length + 0.05:
            stop(f"piece {a} to {b} is outside the video (0 to {length:.2f})")
    total = sum(b - a for a, b in keep)
    wrong = effects.check(moving, base, total) + effects.check_looks(colour, plan.get("look"), total)
    changes = plan.get("caption_changes", [])
    wrong += [f"unknown caption style '{s}'. Use one of: {', '.join(STYLES)}" for s in
              [plan.get("caption_style", "clean"), *(c.get("style") for c in changes)] if s not in STYLES]
    for item in inserts:
        if item.get("mode", "full") not in ("full", "top", "card"):
            stop(f"unknown insert mode {item['mode']}")
        if item.get("graphic") and item["graphic"].get("kind") not in KINDS:
            stop(f"unknown graphic. Use one of: {', '.join(KINDS)}")
        wrong += [f"{e['effect']} at {e['at']} and the insert at {item['at']} are on screen together" for e in moving
                  if e["at"] < item["at"] + item["for"] and item["at"] < e["at"] + e["for"]]
    wrong += [f"the insert at {i['at']} goes past the end ({total:.2f} seconds)" for i in inserts + moving
              if i["at"] < 0 or i["at"] + i["for"] > total + 0.05]
    wrong += [f"{e['effect']} at {e['at']} needs the place of the hook. Start it after {plan['hook']['until']}" for e in moving
              if plan.get("hook") and e["effect"] in effects.TOP and e["at"] < plan["hook"]["until"]]
    if wrong:
        stop("fix these first:\n- " + "\n- ".join(wrong))

    captions = caption_groups(load_words(base / plan["words"]), keep) if plan.get("words") else []
    hook, font = plan.get("hook"), None
    if captions or hook or any(i.get("graphic") for i in inserts):
        needed = json.dumps([hook, inserts], ensure_ascii=False) + "".join(w[0] for c in captions for w in c[0])
        fits = [OUR_FONT] if OUR_FONT.exists() and can_write(OUR_FONT, needed) else [f for f in FONTS if Path(f).exists()]
        font = plan.get("font") and str(base / plan["font"]) or next(map(str, fits), None)
        if not font:
            stop("no bold font found, set \"font\" in edit.json")

    command, graph = [FFMPEG, "-y", "-v", "error"], []
    for a, b in keep:
        command += ["-ss", f"{a:.3f}", "-t", f"{b - a:.3f}", "-i", str(source)]
    closer = max(1.0, float(plan.get("closer", 1)))  # crops from the top and the sides, so the face goes up
    wide, high = 2 * round(W * closer / 2), 2 * round(H * closer / 2)
    for i, (a, b) in enumerate(keep):
        graph.append(f"[{i}:v:0]fps={FPS},scale={wide}:{high}:force_original_aspect_ratio=increase,"
                     f"crop={wide}:{high},crop={W}:{H}:(iw-{W})/2:ih-{H},"
                     f"setsar=1,format=yuv420p,setpts=PTS-STARTPTS[v{i}]")
        graph.append(f"[{i}:a:0]aresample=48000,aformat=channel_layouts=stereo,asetpts=PTS-STARTPTS,"
                     f"afade=t=in:d=0.01,afade=t=out:st={max(b - a - 0.01, 0):.3f}:d=0.01[a{i}]")
    graph.append("".join(f"[v{i}][a{i}]" for i in range(len(keep))) + f"concat=n={len(keep)}:v=1:a=1[base][sound]")
    coloured, current = effects.looks(colour, plan.get("look"))
    graph += coloured
    with tempfile.TemporaryDirectory() as temporary:
        inserts = make_graphics(inserts, plan.get("brand", {}), font, Path(temporary))
        n = len(keep)
        if moving:  # the cut comes first as its own video, because the person is cut out of it
            face, cut = plan.get("face", [.5, .36]), Path(temporary) / "cut.mov"
            graph.append(f"[{current}]{effects.zoom(moving, face) or 'null'},format=yuv420p[cut]")
            run([*command, "-filter_complex", ";".join(graph), "-map", "[cut]", "-map", "[sound]", "-c:v", "libx264", "-preset", "veryfast",
                 "-crf", "10", "-c:a", "pcm_s16le", str(cut)])
            command, graph = [FFMPEG, "-y", "-v", "error", "-i", str(cut)], ["[0:v:0]null[base]", "[0:a:0]anull[sound]"]
            current, n = "base", 1
        for k, item in enumerate(inserts):
            path, at, seconds = base / item["file"], float(item["at"]), float(item["for"])
            mode = item["mode"]
            command += (["-loop", "1", "-framerate", str(FPS)] if path.suffix.lower() in IMAGES else [])
            command += ["-t", f"{seconds:.3f}", "-i", str(path)]
            during = f"enable='gte(t,{at - .004:.3f})*lt(t,{at + seconds - .004:.3f})'"
            pop = ""
            if item.get("drawn") and mode == "card":
                shape, place = "null", "(W-w)/2:200"
                if item["first"]:  # it slides up a little and fades in
                    place = f"(W-w)/2:'200+60*pow(max(0,1-(t-{at:.3f})/0.25),2)'"
                    pop = ",format=rgba,fade=t=in:st=0:d=0.2:alpha=1"
            elif mode == "card":
                shape, place = "scale=760:560:force_original_aspect_ratio=decrease", "(W-w)/2:240"
            else:
                height = H if mode == "full" else H // 2
                shape = f"scale={W}:{height}:force_original_aspect_ratio=increase,crop={W}:{height}"
                place = "0:0"
            graph.append(f"[{n}:v:0]fps={FPS},{shape},setsar=1,setpts=PTS-STARTPTS{pop},setpts=PTS+{at:.3f}/TB[i{k}]")
            if mode == "top":
                face_y = min(max(int(plan.get("face_y", 300)), 0), H // 2)
                graph.append(f"[{current}]split[s{k}][f{k}];[f{k}]crop={W}:{H // 2}:0:{face_y}[l{k}]")
                graph.append(f"[s{k}][l{k}]overlay=0:{H // 2}:{during}[h{k}]")
                current = f"h{k}"
            graph.append(f"[{current}][i{k}]overlay={place}:eof_action=repeat:{during}[o{k}]")
            current, n = f"o{k}", n + 1

        if moving:
            print(f"Drawing {len(moving)} effects...", flush=True)
            try:
                found, frames = effects.groups(moving)
                layers = effects.draw(found, frames, plan.get("brand", {}), base, Path(temporary), total, cut, FFMPEG)
                current, n = effects.layer_on(cut, found, layers, face, Path(temporary), FFMPEG, command, graph, current, n, total)
            except RuntimeError as error:
                stop(error)

        if font:
            moved = [(i["at"], i["at"] + i["for"], H // 2) for i in inserts if i["mode"] == "top"]
            moved += [(i["at"], i["at"] + i["for"], H // 2 if i["effect"] == "split" else effects.CAPTIONS)
                      for i in moving if i["effect"] not in effects.HIGH]
            said = "".join(w[0] for c in captions for w in c[0])

            def style(name):
                """The font file and size of a caption style. A font that misses a letter gives its place to the usual one."""
                path = OUR_FONTS / f"{effects.FACES.get(name)}.ttf"
                if name in ("clean", "none") or not can_write(path, said):
                    return font, STYLES[name] if name in ("clean", "none") else STYLES["clean"]
                return str(path), STYLES[name]

            looks = [(-1, total + 1, *style(plan.get("caption_style", "clean")))]
            looks += [(c["at"], c["at"] + c["for"], *style(c["style"])) for c in changes]
            layer = text_layer(Path(temporary), total, captions, hook, int(plan.get("caption_y", 1400)), font,
                               plan.get("brand", {}).get("accent", "#ffb703"), moved, looks)
            command += ["-f", "concat", "-i", str(layer)]
            graph.append(f"[{n}:v:0]fps={FPS},format=rgba[text];[{current}][text]overlay=0:0:eof_action=repeat[texted]")
            current = "texted"
        graph.append(f"[{current}]format=yuv420p[picture];[sound]loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000[out]")
        command += ["-filter_complex", ";".join(graph), "-map", "[picture]", "-map", "[out]", "-t", f"{total:.3f}",
                    "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-c:a", "aac", "-b:a", "192k",
                    "-movflags", "+faststart", str(output)]
        run(command)

        # Frames to look at: the start, both sides of every cut, the middle of every insert, the end.
        moments, elapsed = {0.0, total - 0.1}, 0.0
        for a, b in keep[:-1]:
            elapsed += b - a
            moments.update((elapsed - 0.05, elapsed + 0.05))
        moments.update(i["at"] + i["for"] / 2 for i in inserts)
        moments.update(i["at"] + i["for"] * part for i in moving + colour for part in (.3, .8))
        moments = sorted(m for m in moments if 0 <= m < total)[:40]
        columns = min(6, len(moments))
        sheet = Image.new("RGB", (columns * 270, -(-len(moments) // columns) * 510), "white")
        small = typeface(font, 20) if font else ImageFont.load_default()
        for i, moment in enumerate(moments):
            frame = Path(temporary) / f"f{i}.png"
            run([FFMPEG, "-y", "-v", "error", "-ss", f"{moment:.3f}", "-i", str(output), "-frames:v", "1",
                 "-vf", "scale=270:480", str(frame)])
            x, y = i % columns * 270, i // columns * 510
            sheet.paste(Image.open(frame), (x, y + 30))
            ImageDraw.Draw(sheet).text((x + 8, y + 4), f"{moment:.2f}s", fill="black", font=small)
        sheet_path = output.with_name(output.stem + "-frames.jpg")
        sheet.save(sheet_path, quality=88)
    print(f"{output.name}: {length:.1f}s became {probe(output)[0]:.1f}s, {len(captions)} captions")
    print(f"Look at {sheet_path.name} before you deliver")


if __name__ == "__main__":
    main()
