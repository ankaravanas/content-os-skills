#!/usr/bin/env python3
"""Write what is said in a video, with the time of every word, next to it as <name>.json

  python3 transcribe.py raw.mp4 [--model large-v3-turbo] [--language en]

Runs on this computer. The first use of another model downloads it.
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

import setup

setup.enter()
import ctranslate2  # noqa: E402
import imageio_ffmpeg  # noqa: E402
import numpy  # noqa: E402
from faster_whisper import WhisperModel  # noqa: E402

ctranslate2.set_log_level(40)  # errors only


def sound(path):
    """The voice as Whisper wants it: one channel, 16000 samples a second."""
    done = subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-v", "error", "-i", str(path), "-vn", "-ac", "1",
                           "-ar", "16000", "-f", "f32le", "-"], capture_output=True)
    if done.returncode or not done.stdout:
        sys.exit(f"transcribe.py: no sound in {path.name}\n{done.stderr.decode(errors='replace')[-800:]}")
    return numpy.frombuffer(done.stdout, numpy.float32)


def main():
    parser = argparse.ArgumentParser(description="Transcribe a video with word times")
    parser.add_argument("video", type=Path)
    parser.add_argument("--model", default=setup.MODEL)
    parser.add_argument("--language", help="two-letter code, found automatically if left out")
    options = parser.parse_args()
    if not options.video.exists():
        sys.exit(f"transcribe.py: cannot find {options.video}")
    target = options.video.with_suffix(".json")
    if target.exists():
        sys.exit(f"transcribe.py: {target.name} already exists. Move it first, it may hold your corrections.")

    voice = sound(options.video)
    model = WhisperModel(options.model, device="cpu", compute_type="int8", download_root=str(setup.MODELS))
    # Each stretch is heard on its own, so repeated takes are written down and not skipped.
    found, _ = model.transcribe(voice, language=options.language, word_timestamps=True,
                                condition_on_previous_text=False)
    segments = []
    for segment in found:
        words = [{"word": w.word, "start": round(float(w.start), 2), "end": round(float(w.end), 2)}
                 for w in segment.words or []]
        segments.append({"start": round(float(segment.start), 2), "end": round(float(segment.end), 2),
                         "text": segment.text.strip(), "words": words})
        print(f"{segment.start:7.2f} {segment.end:7.2f}  {segment.text.strip()}", flush=True)
    if not segments:
        sys.exit("transcribe.py: no speech found")
    target.write_text(json.dumps({"segments": segments}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Saved {target.name}")


if __name__ == "__main__":
    main()
