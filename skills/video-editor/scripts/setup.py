#!/usr/bin/env python3
"""Get this computer ready for video editing.

  python3 setup.py            look only, change nothing
  python3 setup.py --install  put ffmpeg, Pillow and Whisper in one private folder, then test them

Everything lives in ~/.content-os-skills/video-editor. Delete that folder to remove it all.
To keep it somewhere else, set CONTENT_OS_HOME to another folder.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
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


def self_test():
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
            "keep": [[0, 1], [2, 3]], "hook": {"text": "Test", "until": 1}}))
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
    elif sys.argv[1:]:
        sys.exit(__doc__)
    elif READY.exists() and PYTHON.exists():
        print("READY")
    else:
        print(f"NOT READY\nPython: {sys.version.split()[0]}" + ("" if sys.version_info >= (3, 10) else " (3.10 or newer is needed)"))
        print(f"Will install: ffmpeg, Pillow, Whisper with its '{MODEL}' speech model\nInto: {HOME}")
        print(f"Free space needed: {SPACE_GB} GB\nTo install: {RUN} --install")


if __name__ == "__main__":
    main()
