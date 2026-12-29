"""Animated effects over the video: what each one needs, and how they become pictures. Used by edit.py.

HyperFrames draws them, one layer behind the person and one in front. A small model on this computer
cuts the person out when something goes behind them. Nothing is uploaded.
"""
import json
import os
import shutil
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import setup

FPS, W, H = 30, 1080, 1920
HERE = Path(__file__).resolve().parent.parent
NEEDS = {  # the fields each effect cannot do without
    "title": ["text"], "word": ["text"], "checklist": ["items"], "chat": ["title", "messages"],
    "notifications": ["items"], "comment": ["name", "text"], "approve": ["title", "text", "button", "done"],
    "number": ["to", "text"], "tiles": ["items"], "versus": ["before", "after"], "screen": ["image"],
    "behind": ["text"], "cutout": [], "backdrop": ["items"], "orbit": ["items"], "phone": [], "corner": ["image"],
    "cover": ["text"], "kinetic": ["items"], "split": ["items"], "timeline": [], "storyboard": ["items"],
}
MOST = {"checklist": 3, "chat": 5, "notifications": 3, "tiles": 4, "backdrop": 4, "orbit": 6, "phone": 4, "kinetic": 6, "split": 3, "storyboard": 6}
BEHIND = {"behind", "cutout", "backdrop", "orbit", "phone", "corner", "cover", "kinetic", "split"}  # draw something behind the person
PERSON = {"behind": 0, "orbit": 0, "cover": 0, "kinetic": 0, "cutout": 1, "backdrop": 1}  # need the person cut out, 1 = with a white edge
HIGH = {"title", "behind", "kinetic"}  # leave the usual place of the captions free
TOP = {"title", "behind", "phone", "corner", "cover", "kinetic", "split"}  # drawn where the hook text is
CAPTIONS = 1545  # where captions go while an effect has their place
PHONE, CORNER = {"x": 216, "y": 285, "scale": .6}, {"x": 640, "y": 1110, "size": 370}
VIDEOS = {".mp4", ".mov", ".m4v", ".webm"}
LOOKS = {  # colour changes for the picture, with ffmpeg filters that can be switched on and off
    "warm": ["colorbalance=rs=.05:bs=-.04:rm=.08:bm=-.07:rh=.04:bh=-.04", "eq=contrast=1.05:saturation=1.12"],
    "cool": ["colorbalance=rs=-.05:bs=.08:rm=-.07:bm=.09:rh=-.03:bh=.05", "eq=contrast=1.05:saturation=1.02"],
    "bright": ["eq=brightness=.05:contrast=1.06:gamma=1.1:saturation=1.12"],
    "contrast": ["eq=contrast=1.22:saturation=1.12:gamma=.96"],
    "mono": ["hue=s=0", "eq=contrast=1.16"],
}


def look(name, a=None, b=None):
    during = "" if a is None else f":enable='between(t,{a - .001:.4f},{b - .02:.4f})'"
    return ",".join(part + during for part in LOOKS[name])


def looks(items, whole):
    """Colour changes over the whole video or a part of it. `wipe` slides the new colour in from the left."""
    graph, now = ([f"[base]{look(whole)},format=yuv420p[look]"], "look") if whole else ([], "base")
    for k, item in enumerate(items):
        a, b = float(item["at"]), float(item["at"]) + float(item["for"])
        wipe = min(float(item.get("wipe") or 0), b - a)
        if wipe > 0:
            edge = f"W*(1-pow(1-clip((T-{a:.4f})/{wipe:.4f},0,1),2))"
            planes = ":".join(f"c{c}_expr='if(lt(abs(X-{edge}),4*SW),{255 if c == 0 else 128},if(lt(X,{edge}),B,A))'" for c in range(3))
            graph.append(f"[{now}]split[la{k}][lb{k}];[lb{k}]{look(item['style'], a, a + wipe)},format=yuv420p[lc{k}];"
                         f"[la{k}][lc{k}]blend={planes}:enable='between(t,{a - .001:.4f},{a + wipe - .02:.4f})'[ld{k}]")
            now = f"ld{k}"
        graph.append(f"[{now}]{look(item['style'], a + wipe, b)},format=yuv420p[le{k}]")
        now = f"le{k}"
    return graph, now


def check_looks(items, whole, total):
    wrong = [f"unknown look '{name}'. Use one of: {', '.join(LOOKS)}" for name in [whole, *(i.get("style") for i in items)]
             if name not in LOOKS and not (name is whole and not whole)]
    return wrong + [f"the look at {i['at']} goes past the end ({total:.2f} seconds)" for i in items if i["at"] < 0 or i["at"] + i["for"] > total + .05]


FACES = {"clean": "InterTight", "condensed": "Condensed", "elegant": "Elegant", "hand": "Hand"}  # style: file in fonts/


def moments(item):
    """Every dict inside an effect that can carry its own time."""
    return [x for key in ("items", "messages") for x in item.get(key, [])] + ([item["seal"]] if item.get("seal") else [])


def check(effects, base, total):
    """What is wrong with the effects, in words, before anything slow starts."""
    wrong = []
    for item in effects:
        name = item["effect"]
        where = f"{name} at {item.get('at')}"
        if name not in NEEDS:
            wrong.append(f"unknown effect '{name}'. Use one of: {', '.join(NEEDS)}")
            continue
        wrong += [f"{where}: needs '{field}'" for field in NEEDS[name] if item.get(field) in (None, "", [])]
        if len(item.get("items", item.get("messages", []))) > MOST.get(name, 99):
            wrong.append(f"{where}: up to {MOST[name]} lines fit")
        start, end = float(item["at"]), float(item["at"]) + float(item["for"])
        if end - start < 1:
            wrong.append(f"{where}: give it at least 1 second")
        times = [float(x["at"]) for x in moments(item) if "at" in x] + ([float(item["then"])] if "then" in item else [])
        if any(not start <= t < end for t in times):
            wrong.append(f"{where}: every time inside it must be between {start:g} and {end:g}, in seconds of the final video")
        for holder in [item] + moments(item):
            for key in ("image", "background"):
                if holder.get(key) and not (base / holder[key]).exists():
                    wrong.append(f"{where}: cannot find {holder[key]}")
        if Path(str(item.get("image", ""))).suffix.lower() in VIDEOS:
            wrong.append(f"{where}: needs a still picture. To play a video there, use an insert with 'file'")
    wrong += [f"title at {a['at']} and {b['effect']} at {b['at']} need the same place" for a in effects for b in effects
              if a["effect"] == "title" and b["effect"] in TOP - {"title"}
              and a["at"] < b["at"] + b["for"] and b["at"] < a["at"] + a["for"]]
    big = sorted((float(i["at"]), float(i["at"]) + float(i["for"]), i["effect"]) for i in effects if i["effect"] != "title")
    wrong += [f"{b[2]} at {b[0]:g} starts before {a[2]} ends" for a, b in zip(big, big[1:]) if b[0] < a[1] - .001]
    return wrong


def groups(effects):
    """Effects that touch become one stretch. Only the stretches are drawn, not the whole video."""
    found = []
    for item in sorted(effects, key=lambda i: float(i["at"])):
        start, end = float(item["at"]), float(item["at"]) + float(item["for"])
        if found and start <= found[-1]["end"]:
            found[-1]["end"] = max(found[-1]["end"], end)
            found[-1]["items"].append(item)
        else:
            found.append({"start": start, "end": end, "items": [item]})
    offset = 0
    for group in found:
        group["first"], group["frames"] = round(group["start"] * FPS), 0
        group["frames"] = round(group["end"] * FPS) - group["first"]
        group["offset"], offset = offset, offset + group["frames"]
    return found, offset


def colours(brand):
    from graphics import readable_on
    from PIL import ImageColor
    ink, accent = brand.get("ink", "#14213d"), brand.get("accent", "#ffb703")
    light = [c / 255 for c in ImageColor.getrgb(accent)[:3]]
    pale = .2126 * light[0] ** 2.2 + .7152 * light[1] ** 2.2 + .0722 * light[2] ** 2.2 > .32
    return (f"--ink:{ink};--accent:{accent};--on-ink:{readable_on(ink)};--on-accent:{readable_on(accent)};"
            f"--accent-text:{ink if pale else accent}")


def strip(source, target, seconds, ffmpeg, rate=15, size=(270, 480), start=0):
    """A short video as one big picture of its frames, so every render shows exactly the same ones."""
    from PIL import Image
    raw = target.with_suffix(".rgb")
    done = subprocess.run([ffmpeg, "-y", "-v", "error", "-stream_loop", "-1" if not start else "0", "-ss", f"{start:.3f}", "-t", f"{seconds:.3f}", "-i", str(source), "-an",
                           "-vf", f"fps={rate},scale={size[0]}:{size[1]}:force_original_aspect_ratio=increase,crop={size[0]}:{size[1]},format=rgb24",
                           "-f", "rawvideo", str(raw)], capture_output=True, text=True)
    data, one = raw.read_bytes() if raw.exists() else b"", size[0] * size[1] * 3
    if done.returncode or len(data) < one:
        raise RuntimeError(f"could not read {Path(source).name}:\n{done.stderr[-500:]}")
    count = len(data) // one
    across = min(count, 12)
    sheet = Image.new("RGB", (across * size[0], -(-count // across) * size[1]))
    for n in range(count):
        sheet.paste(Image.frombytes("RGB", size, data[n * one:(n + 1) * one]), (n % across * size[0], n // across * size[1]))
    sheet.save(target, quality=86)
    raw.unlink()
    return {"count": count, "across": across, "down": -(-count // across), "rate": rate}


def draw(found, frames, brand, base, folder, total, cut, ffmpeg):
    """Render the layers. Returns {"front": file, "back": file or None}."""
    from PIL import Image
    data, pictures, clips = [], {}, {}

    def picture(name):
        if name not in pictures:
            pictures[name] = f"p{len(pictures)}{Path(name).suffix.lower()}"
        return pictures[name]

    def clip(name, seconds):
        """A video inside a card."""
        if name not in clips:
            clips[name] = {"src": f"clip{len(clips)}.jpg", **strip(base / name, folder / f"clip{len(clips)}.jpg", min(seconds, 6), ffmpeg)}
        return clips[name]

    for group in found:
        move = group["offset"] / FPS - group["first"] / FPS
        for item in group["items"]:
            one = json.loads(json.dumps(item))
            one["last"] = float(one["at"]) + float(one["for"]) > total - .1  # nothing to go back to, so it stays
            one["at0"] = float(one.pop("at")) + move
            if "then" in one:
                one["at"] = float(one.pop("then")) + move
            for part in moments(one):
                if "at" in part:
                    part["at"] = float(part["at"]) + move
            if one["effect"] in ("timeline", "storyboard"):  # small pictures of this same video
                many = 8 if one["effect"] == "timeline" else len(one["items"])
                name = f"clip{len(clips)}.jpg"
                clips[f"{name} of the video"] = one["frames"] = {"src": name, **strip(cut, folder / name, total, ffmpeg, max(1, many) / total, (162, 288))}
            for holder in [one] + moments(one):
                for key in ("image", "background"):
                    if holder.get(key) and Path(holder[key]).suffix.lower() in VIDEOS:
                        holder["clip"] = clip(holder.pop(key), float(item["for"]))
                    elif holder.get(key):
                        if key == "image" and holder is one:
                            with Image.open(base / holder[key]) as opened:
                                one["ratio"] = opened.width / opened.height
                        holder[key] = picture(holder[key])
            one["box"] = PHONE if one["effect"] == "phone" else CORNER
            data.append(one)
    layers = ["front"] + (["back"] if any(i["effect"] in BEHIND for g in found for i in g["items"]) else [])
    faces = json.dumps([f'60px "{name}"' for name in FACES])
    text = json.dumps({"effects": data}, ensure_ascii=False).replace("</", "<\\/")
    for layer in layers:
        page = folder / layer
        page.mkdir()
        for name, copy in pictures.items():
            shutil.copyfile(base / name, page / copy)
        for one in clips.values():
            shutil.copyfile(folder / one["src"], page / one["src"])
        for name in FACES:
            shutil.copyfile(HERE / "fonts" / f"{FACES[name]}.ttf", page / f"{name}.ttf")
        shutil.copyfile(setup.NODE / "node_modules/gsap/dist/gsap.min.js", page / "gsap.min.js")
        shutil.copyfile(HERE / "effects" / "effects.js", page / "effects.js")
        (page / "index.html").write_text(
            '<!doctype html><html><head><meta charset="utf-8"><script src="gsap.min.js"></script><style>'
            + "".join(f'@font-face{{font-family:"{name}";src:url("{name}.ttf")' + (";font-weight:100 900" if name == "clean" else "") + "}" for name in FACES) + f":root{{{colours(brand)}}}"
            + (HERE / "effects" / "page.css").read_text(encoding="utf-8") + '</style></head><body>'
            f'<div id="root" data-composition-id="main" data-start="0" data-duration="{frames / FPS:.6f}" data-fps="{FPS}" data-width="{W}" data-height="{H}"></div>'
            f'<script src="effects.js"></script><script>Promise.all({faces}.map(f => document.fonts.load(f))).then(() => build({text}, "{layer}"))</script></body></html>', encoding="utf-8")

    def render(layer):
        target = folder / f"{layer}.mov"
        done = setup.hyperframes("render", "--format", "mov", "--quiet", "-o", target, folder / layer)
        if done.returncode or not target.exists():
            raise RuntimeError(f"HyperFrames could not draw the effects:\n{(done.stdout + done.stderr)[-1500:]}")
        return target

    with ThreadPoolExecutor(2) as pool:
        return dict(zip(layers, pool.map(render, layers)))


def fill_holes(mask):
    """A bright watch or a print on a shirt can look like background. Small holes inside the person are closed."""
    from PIL import Image, ImageChops, ImageDraw, ImageFilter
    around = Image.new("L", (92, 162), 0)
    around.paste(mask.resize((90, 160)).point(lambda v: 255 if v > 110 else 0), (1, 1))
    around.paste(255, (1, 161, 91, 162))  # the body goes on below the picture
    ImageDraw.floodfill(around, (0, 0), 128)
    holes = Image.new("L", (92, 162), 0)
    while (spot := around.point(lambda v: 255 if v == 0 else 0).getbbox()):
        x = next(x for x in range(spot[0], spot[2]) if around.getpixel((x, spot[1])) == 0)
        ImageDraw.floodfill(around, (x, spot[1]), 64)
        hole = around.point(lambda v: 255 if v == 64 else 0)
        if hole.histogram()[255] < 220:  # about 1.5% of the picture. A gap under an arm is larger and stays open
            holes = ImageChops.lighter(holes, hole)
        around = around.point(lambda v: 255 if v == 64 else v)
    if not holes.getbbox():
        return mask
    return ImageChops.lighter(mask, holes.crop((1, 1, 91, 161)).filter(ImageFilter.MaxFilter(3)).resize(mask.size, Image.BILINEAR))


def cut_out(video, start, end, edge, target, ffmpeg):
    """The person alone, on nothing, for one stretch of the video."""
    import av
    import numpy as np
    import onnxruntime
    from PIL import Image, ImageFilter
    options = onnxruntime.SessionOptions()
    options.log_severity_level = 3
    model = onnxruntime.InferenceSession(str(setup.MATTE), options, providers=["CPUExecutionProvider"])
    memory = [np.zeros((1, 1, 1, 1), np.float32)] * 4
    ratio = np.array([.3], np.float32)
    first, last, warm = round(start * FPS), round(end * FPS), False
    writer = subprocess.Popen([ffmpeg, "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS),
                               "-i", "-", "-c:v", "ffv1", "-pix_fmt", "bgra", str(target)], stdin=subprocess.PIPE)
    with av.open(str(video)) as media:
        stream = media.streams.video[0]
        stream.thread_type = "AUTO"
        media.seek(int(max(0, start - .4) / stream.time_base), stream=stream)
        for frame in media.decode(stream):
            n = round(float(frame.pts * stream.time_base) * FPS)
            if n >= last:
                break
            whole = frame.to_image()
            picture = np.asarray(whole, np.float32) / 255
            for _ in range(1 if warm else 9):  # it needs a few looks at the first frame to tell a chair from a person
                _, alpha, *memory = model.run(None, {"src": picture.transpose(2, 0, 1)[None], "downsample_ratio": ratio,
                                                     **{f"r{k}i": m for k, m in enumerate(memory, 1)}})
            warm = True
            if n < first:
                continue  # the first few frames only warm the model up
            mask = fill_holes(Image.fromarray((alpha[0, 0] * 255).astype(np.uint8)))
            if edge:
                mask = mask.filter(ImageFilter.GaussianBlur(1.5))
                around = mask.resize((540, 960)).filter(ImageFilter.GaussianBlur(5)).point(lambda v: min(255, max(0, (v - 18) * 7)))
                around = around.resize((W, H), Image.BICUBIC)
                picture = Image.composite(whole, Image.new("RGB", (W, H), "white"), mask.resize((W, H), Image.BICUBIC))
                picture.putalpha(around)
            else:
                picture = whole
                picture.putalpha(mask.resize((W, H), Image.BICUBIC))
            writer.stdin.write(picture.tobytes())
    writer.stdin.close()
    if writer.wait():
        raise RuntimeError("could not cut the person out")


def zoom(effects, face):
    """How close the picture is at every moment, as an ffmpeg expression, or None."""
    parts = []
    for item in effects:
        amount = float(item.get("zoom", 1.25 if item["effect"] == "word" else 1)) - 1
        if amount > 0:
            a, b = float(item["at"]), float(item["at"]) + float(item["for"])
            parts.append(f"{amount:.3f}*(1-pow(1-clip((t-{a:.3f})/0.2,0,1),3))*(1-clip((t-{b - .15:.3f})/0.15,0,1))")
    if not parts:
        return None
    z = "(1+" + "+".join(parts) + ")"
    return (f"scale=w='2*ceil({W}*{z}/2)':h='2*ceil({H}*{z}/2)':eval=frame:flags=lanczos,"
            f"crop={W}:{H}:x='(iw-{W})*{face[0]:.3f}':y='(ih-{H})*{face[1]:.3f}'")


def layer_on(cut, found, layers, face, folder, ffmpeg, inputs, graph, current, n, total):
    """Add everything to the ffmpeg command. Returns the name of the picture so far and the next free input."""
    def put(source, start, place="0:0", shape="null", size=None, extra=()):
        nonlocal current, n
        inputs.extend([*extra, "-i", str(source)])
        first = round(start * FPS)
        graph.append(f"[{n}:v:0]{shape},setpts=N/{FPS}/TB+{first / FPS:.6f}/TB[e{n}]")
        until = f":enable='between(t,{first / FPS - .001:.4f},{first / FPS + size / FPS - .02:.4f})'" if size else ""
        graph.append(f"[{current}][e{n}]overlay={place}:eof_action=pass{until}[u{n}]")
        current, n = f"u{n}", n + 1

    jobs = []
    for g, group in enumerate(found):
        for k, item in enumerate(group["items"]):
            if item["effect"] in PERSON:
                a, b = float(item["at"]), float(item["at"]) + float(item["for"])
                jobs.append((cut, a, b, PERSON[item["effect"]], folder / f"person{g}-{k}.mkv", ffmpeg))
    with ThreadPoolExecutor(2) as pool:
        list(pool.map(lambda job: cut_out(*job), jobs))
    for g, group in enumerate(found):
        part = ("-ss", f"{max(0, group['offset'] / FPS - .002):.6f}", "-t", f"{group['frames'] / FPS:.6f}")
        if "back" in layers and any(i["effect"] in BEHIND for i in group["items"]):
            put(layers["back"], group["start"], size=group["frames"], extra=part)
        for k, item in enumerate(group["items"]):
            a, long = float(item["at"]), float(item["for"])
            size = round((a + long) * FPS) - round(a * FPS)
            if item["effect"] in PERSON:
                put(folder / f"person{g}-{k}.mkv", a, size=size)
            elif item["effect"] == "split":  # the person goes to the lower half
                top = min(H // 2, max(0, round(face[1] * H - H * .2)))
                inputs.extend(["-ss", f"{max(0, round(a * FPS) / FPS - .002):.6f}", "-t", f"{size / FPS:.6f}", "-i", str(cut)])
                graph.append(f"[{n}:v:0]crop={W}:{H // 2}:0:{top},setpts=N/{FPS}/TB+{a:.6f}/TB[e{n}]")
                graph.append(f"[{current}][e{n}]overlay=0:{H // 2}:eof_action=pass:enable='between(t,{a - .001:.4f},{a + size / FPS - .02:.4f})'[u{n}]")
                current, n = f"u{n}", n + 1
            elif item["effect"] in ("phone", "corner"):
                s = f"(t-{a:.4f})"
                back = 99 if a + long > total - .1 else long  # at the very end there is nothing to go back to
                if item["effect"] == "phone":
                    grow = f"(1-pow(1-clip({s}/0.45,0,1),3))*(1-pow(clip(({s}-{back - .3:.4f})/0.3,0,1),3))"
                    z, x, y = f"(1-{1 - PHONE['scale']:.3f}*{grow})", f"{PHONE['x']}*{grow}", f"{PHONE['y']}*{grow}"
                    mask, crop, wide, high = "round", "null", W, H
                else:
                    small = CORNER["size"] / W
                    grow = f"(1-pow(1-clip({s}/0.4,0,1),3))*(1-pow(clip(({s}-{back - .3:.4f})/0.3,0,1),3))"
                    top = min(H - W, max(0, round(face[1] * H - W * .46)))
                    z, x, y = f"(1-{1 - small:.4f}*{grow})", f"{CORNER['x']}*{grow}", f"{top}+({CORNER['y'] - top})*{grow}"
                    mask, crop, wide, high = "circle", f"crop={W}:{W}:0:{top}", W, W
                shape_file = folder / f"{mask}.png"
                if not shape_file.exists():
                    from PIL import Image, ImageDraw
                    picture = Image.new("L", (wide * 2, high * 2), 0)
                    ImageDraw.Draw(picture).rounded_rectangle([0, 0, wide * 2 - 1, high * 2 - 1], W if mask == "circle" else 240, fill=255)
                    picture.resize((wide, high), Image.LANCZOS).save(shape_file)
                inputs.extend(["-ss", f"{max(0, round(a * FPS) / FPS - .002):.6f}", "-t", f"{size / FPS:.6f}", "-i", str(cut), "-loop", "1", "-framerate", str(FPS),
                               "-t", f"{size / FPS:.6f}", "-i", str(shape_file)])
                graph.append(f"[{n}:v:0]{crop},setpts=N/{FPS}/TB+{a:.6f}/TB[m{n}];[{n + 1}:v:0]format=gray,setpts=N/{FPS}/TB+{a:.6f}/TB[q{n}]")
                graph.append(f"[m{n}][q{n}]alphamerge,scale=w='2*ceil({wide}*{z}/2)':h='2*ceil({high}*{z}/2)':eval=frame[e{n}]")
                graph.append(f"[{current}][e{n}]overlay=x='{x}':y='{y}':eof_action=pass:"
                             f"enable='between(t,{a - .001:.4f},{a + size / FPS - .02:.4f})'[u{n}]")
                current, n = f"u{n}", n + 2
        put(layers["front"], group["start"], size=group["frames"], extra=part)
    return current, n
