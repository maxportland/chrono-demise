"""Mix three stereo pulse sounds from the local ElevenLabs recordings."""
from pathlib import Path
import os
import shutil
import subprocess

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, resample_poly, sosfilt


ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / "Source" / "Pulse"
TAKES = OUTPUT / "Audio" / "Originals"
TEMP = ROOT / "build" / "sound" / "pulse"
RATE = 48000
TIME = np.arange(round(RATE * 0.72)) / RATE


def envelope(points):
    times, levels = zip(*points)
    return (10 ** (np.interp(TIME, times, levels) / 20))[:, None]


def high_pass(x, hz):
    return sosfilt(butter(2, hz, fs=RATE, btype="highpass", output="sos"), x, axis=0)


def layer(name, trim_ms, speed, cut, level, width):
    source = TEMP / (name + ".wav")
    ffmpeg = os.environ.get("FFM") or shutil.which("ffmpeg")
    if not ffmpeg:
        raise RuntimeError("Set FFM to the FFmpeg executable or install ffmpeg on PATH")
    subprocess.run([ffmpeg, "-nostdin", "-loglevel", "error", "-y", "-i",
                    str(TAKES / (name + ".mp3")), "-ar", str(RATE), "-ac", "2",
                    str(source)], check=True)
    rate, audio = wavfile.read(source)
    assert rate == RATE
    x = audio[round(trim_ms * RATE / 1000):].astype(float) / 32768
    x = high_pass(resample_poly(x, 100, speed, axis=0), cut)
    x = x[:len(TIME)]
    x = np.pad(x, ((0, len(TIME) - len(x)), (0, 0)))
    # Keep the low end centered and retain the stereo reflections.
    mid = x.mean(axis=1, keepdims=True)
    side = high_pass(x - mid, 380)
    energy = np.sqrt(np.mean(mid[:round(RATE * .085)] ** 2))
    return (mid + side * width) * (10 ** (level / 20) / energy)


def mix(name, core, trim, speed, arc, offset, arc_speed, shift):
    main = layer("PulseBody" + str(core), trim, speed, 44, -12.8, .56)
    snap = layer("PulseBody4", 10, 102 + shift, 96, -16.8, .31)
    tone = layer("PulseArc1", 14, 114 + shift, 310, -21.7, .33)
    detail = layer("PulseArc" + str(arc), offset, arc_speed, 720, -22.6, .29)
    # Let the front of the sound cut through. Make space by the next 200 ms beat.
    x = main * envelope([(0, 0), (.08, 0), (.17, -10), (.26, -15),
                         (.43, -8), (.64, -11)])
    x += snap * envelope([(0, 2.5), (.022, 1), (.07, -6), (.18, -10)])
    x += tone * envelope([(0, 0), (.082, 0), (.18, -9), (.32, -21)])
    x += detail * envelope([(0, 3), (.024, 1), (.069, -7), (.135, -32)])
    x[:26] *= np.linspace(0, 1, 26)[:, None]
    x[-5760:] *= np.cos(np.linspace(0, np.pi / 2, 5760))[:, None] ** 2
    x = .84 * np.tanh(x / .84)
    assert np.all(np.isfinite(x))
    peak = 20 * np.log10(np.max(abs(x)))
    rms = 10 * np.log10(np.mean(x[:4800] ** 2))
    print(f"{name}   peak {peak:.1f} dBFS   first 100 ms {rms:.1f} dBFS")
    wavfile.write(OUTPUT / (name + ".wav"), RATE, np.round(x * 32767).astype("<i2"))


if __name__ == "__main__":
    TEMP.mkdir(parents=True, exist_ok=True)
    mix("S_Pulse",  1,  5, 106, 4, 17, 103,  0)
    mix("S_Pulse2", 3, 19,  99, 2, 47, 107, -3)
    mix("S_Pulse3", 1, 10, 100, 2, 54, 101,  2)
