#!/usr/bin/env python3
"""Get this computer ready for video editing.

  python3 setup.py            look only, change nothing
  python3 setup.py --install  put ffmpeg, Pillow and Whisper in one private folder, then test them
  python3 setup.py --effects  add the animated effects: HyperFrames, its browser, and the model that cuts a person out

Everything lives in ~/.content-os-skills/video-editor. Delete that folder to remove it all.
To keep it somewhere else, set CONTENT_OS_HOME to another folder.
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import urllib.request
from pathlib import Path

HOME = Path(os.environ.get("CONTENT_OS_HOME") or Path.home() / ".content-os-skills") / "video-editor"
TOOLS = HOME / "tools"
MODELS = HOME / "models"
READY = HOME / "ready.json"
PYTHON = TOOLS / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
PACKAGES = ["imageio-ffmpeg>=0.6,<1", "pillow>=10", "faster-whisper==1.2.1"]
MODEL = "small"
RUN = f'"{sys.executable}" "{Path(__file__).resolve()}"'
SPACE_GB = 2

EFFECTS = HOME / "effects.json"
NODE = HOME / "hyperframes"
MATTE = MODELS / "person.onnx"
NODE_PACKAGE = "nodejs-wheel>=22,<25"
NPM_PACKAGES = ["hyperframes@0.10.78", "gsap@3.15.1", "@ffprobe-installer/ffprobe@2.1.2"]
MATTE_URL = "https://github.com/PeterL1n/RobustVideoMatting/releases/download/v1.0.0/rvm_mobilenetv3_fp32.onnx"
MATTE_SHA = "88d4531297118f595bf2fd60f6f566aec2e559393802d1f436c380f0cbbd2828"


def enter():
    """Called by the other scripts: continue inside the private folder, where the tools are."""
    if Path(sys.prefix).resolve() == TOOLS.resolve():
        return
    if not (READY.exists() and PYTHON.exists()):
        sys.exit(f"The video tools are not installed yet. Run: {RUN}")
    sys.exit(subprocess.run([str(PYTHON), *sys.argv]).returncode)


def step(label, command):
    print(f"{label}...", flush=True)
    done = subprocess.run([str(c) for c in command], capture_output=True, text=True)
    if done.returncode:
        sys.exit(f"Stopped at: {label}\n{(done.stderr or done.stdout)[-1500:]}")
    return done.stdout


def quiet_env():
    """HyperFrames sees only our folder: its own home, our ffmpeg, and no usage reports."""
    keep = {k: v for k, v in os.environ.items() if not k.upper().startswith(("HYPERFRAMES", "PRODUCER", "NODE_", "NPM_"))}
    home = str(NODE / "home")
    return {**keep, "HOME": home, "USERPROFILE": home, "DO_NOT_TRACK": "1", "HYPERFRAMES_RENDER_LOCK": "off",
            "PATH": os.pathsep.join([str(NODE / "bin"), str(PYTHON.parent), keep.get("PATH", "")])}


def hyperframes(*arguments):
    node = PYTHON.with_name("node.exe" if os.name == "nt" else "node")
    return subprocess.run([str(a) for a in (node, NODE / "node_modules/hyperframes/dist/cli.js", *arguments)],
                          capture_output=True, text=True, encoding="utf-8", errors="replace", env=quiet_env())


def install_effects():
    if not (READY.exists() and PYTHON.exists()):
        install()
    if shutil.disk_usage(HOME).free < SPACE_GB * 1e9:
        sys.exit(f"Less than {SPACE_GB} GB free. Make some room first.")
    EFFECTS.unlink(missing_ok=True)
    shutil.rmtree(NODE, ignore_errors=True)
    for folder in ("bin", "home"):
        (NODE / folder).mkdir(parents=True)
    step("Downloading Node", [PYTHON, "-m", "pip", "install", "--quiet", "--no-cache-dir", "--disable-pip-version-check",
                              "--only-binary", ":all:", NODE_PACKAGE])
    print("Downloading HyperFrames (a few minutes)...", flush=True)
    npm = PYTHON.with_name("npm.exe" if os.name == "nt" else "npm")
    done = subprocess.run([str(npm), "install", "--prefix", str(NODE), "--no-audit", "--no-fund", "--loglevel=error",
                           "--cache", str(NODE / "cache"), *NPM_PACKAGES], capture_output=True, text=True, env=quiet_env())
    shutil.rmtree(NODE / "cache", ignore_errors=True)
    if done.returncode:
        sys.exit(f"Stopped at: Downloading HyperFrames\n{(done.stderr or done.stdout)[-1500:]}")
    end = ".exe" if os.name == "nt" else ""
    ffmpeg = step("Finding ffmpeg", [PYTHON, "-c", "import imageio_ffmpeg as f; print(f.get_ffmpeg_exe())"]).strip()
    probe = next(p for p in (NODE / "node_modules/@ffprobe-installer").glob(f"*/ffprobe{end}") if p.is_file())
    for tool, name in ((ffmpeg, "ffmpeg"), (probe, "ffprobe")):
        shutil.copy(tool, NODE / "bin" / (name + end))
        (NODE / "bin" / (name + end)).chmod(0o755)
    print("Downloading its browser...", flush=True)
    done = hyperframes("browser", "ensure")
    if done.returncode:
        sys.exit(f"Stopped at: Downloading its browser\n{(done.stderr or done.stdout)[-1500:]}")
    print("Downloading the model that cuts a person out...", flush=True)
    try:
        with urllib.request.urlopen(MATTE_URL, timeout=60) as answer:
            model = answer.read()
    except OSError as error:
        sys.exit(f"Stopped at: the model that cuts a person out\n{error}")
    if hashlib.sha256(model).hexdigest() != MATTE_SHA:
        sys.exit("The model that cuts a person out is not the file we tested, so it was not kept")
    MODELS.mkdir(exist_ok=True)
    MATTE.write_bytes(model)
    EFFECTS.write_text("{}")
    try:
        self_test(effects=True)
    except SystemExit:
        EFFECTS.unlink()
        raise
    print("READY, with effects. The test edit worked.")


def self_test(effects=False):
    """Make a 3 second clip, listen to it, and edit it with a cut, a hook and a caption."""
    ffmpeg = step("Finding ffmpeg", [PYTHON, "-c", "import imageio_ffmpeg as f; print(f.get_ffmpeg_exe())"]).strip()
    with tempfile.TemporaryDirectory() as temporary:
        folder = Path(temporary)
        step("Making a test clip", [ffmpeg, "-v", "error", "-f", "lavfi", "-i", "testsrc=s=720x1280:r=30:d=3",
                                    "-f", "lavfi", "-i", "sine=d=3", "-pix_fmt", "yuv420p", folder / "raw.mp4"])
        print("Listening to it...", flush=True)
        heard = subprocess.run([str(PYTHON), str(Path(__file__).with_name("transcribe.py")), str(folder / "raw.mp4")],
                               capture_output=True, text=True)
        if heard.returncode and "no speech found" not in heard.stderr:  # the test clip is only a tone
            sys.exit(f"Whisper does not work here:\n{heard.stderr[-1500:]}")
        (folder / "raw.json").write_text(json.dumps([{"word": "Ready", "start": 0.2, "end": 0.8}]))
        (folder / "edit.json").write_text(json.dumps({
            "source": "raw.mp4", "output": "final.mp4", "words": "raw.json",
            "keep": [[0, 1], [2, 3]], "hook": {"text": "Test", "until": 1},
            "inserts": [{"effect": "number", "to": 48, "text": "hours", "at": 0, "for": 1}, {"effect": "behind", "text": "BIG", "at": 1, "for": 1}] if effects else []}))
        step("Editing it", [PYTHON, Path(__file__).with_name("edit.py"), folder / "edit.json"])
        if not (folder / "final.mp4").exists():
            sys.exit("The test edit made no video")


def install():
    if sys.version_info < (3, 10):
        sys.exit(f"Python 3.10 or newer is needed, this is {sys.version.split()[0]}. Get it from https://www.python.org/downloads/")
    HOME.mkdir(parents=True, exist_ok=True)
    if shutil.disk_usage(HOME).free < SPACE_GB * 1e9:
        sys.exit(f"Less than {SPACE_GB} GB free. Make some room first.")
    READY.unlink(missing_ok=True)
    os.environ["HF_HOME"] = str(HOME / "cache")  # keeps every download inside the folder
    step("Making a private folder", [sys.executable, "-m", "venv", "--clear", TOOLS])
    step("Downloading ffmpeg, Pillow and Whisper (a few minutes)",
         [PYTHON, "-m", "pip", "install", "--quiet", "--no-cache-dir", "--disable-pip-version-check", "--only-binary", ":all:", *PACKAGES])
    step("Downloading the speech model", [PYTHON, "-c",
         "import sys; from faster_whisper import WhisperModel as W; "
         "W(sys.argv[1], device='cpu', compute_type='int8', download_root=sys.argv[2])", MODEL, MODELS])
    self_test()
    READY.write_text(json.dumps({"model": MODEL}))
    print("READY. The test edit worked.")


def main():
    if sys.argv[1:] == ["--install"]:
        install()
    elif sys.argv[1:] == ["--effects"]:
        install_effects()
    elif sys.argv[1:]:
        sys.exit(__doc__)
    elif READY.exists() and PYTHON.exists():
        print("READY, with effects" if EFFECTS.exists() else f"READY, without the animated effects. To add them: {RUN} --effects")
    else:
        print(f"NOT READY\nPython: {sys.version.split()[0]}" + ("" if sys.version_info >= (3, 10) else " (3.10 or newer is needed)"))
        print(f"Will install: ffmpeg, Pillow, Whisper with its '{MODEL}' speech model\nInto: {HOME}")
        print(f"Free space needed: {SPACE_GB} GB\nTo install: {RUN} --install\nWith the animated effects too: {RUN} --effects")


if __name__ == "__main__":
    main()
