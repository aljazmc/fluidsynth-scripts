"""What typical laptop speakers can play, and FFmpeg's EBU R128 meter to
measure audio against it, for the test_* files about loudness and frequency.
They need FFmpeg."""
import math
import re
import subprocess
import sys

RATE = 48000
CHANNELS = 2

# --- what typical laptop speakers can play --------------------------------------

# Small drivers roll off steeply below about 150 Hz and above about 16 kHz; what
# is left is what a laptop plays.
LAPTOP_LOW = 150
LAPTOP_HIGH = 16000
# Integrated loudness (LUFS): loud enough to hear well at full volume on small
# speakers, near what streaming services play at (-14 to -16), not so loud
# that the speakers distort.
LOUDNESS_MIN = -20.0
LOUDNESS_MAX = -12.0
# True peak (dBTP): headroom for the speakers' own processing and for lossy
# encoding
PEAK_MAX = -1.0
# Loudness range (LU): the soft passages must stay above the noise of a room
# and of the fan
RANGE_MAX = 15.0
# How much quieter (LU) a project sounds once the laptop has dropped the bass
# below LAPTOP_LOW: more means it is mostly made of sound a laptop can't play.
BASS_LOSS_MAX = 6.0
# How much quieter (LU) once the laptop has dropped what lies above
# LAPTOP_HIGH: more means hiss or energy above what it can play.
TREBLE_LOSS_MAX = 0.5

# 24 dB per octave, like the roll-off of a small driver in a closed box
BASS_FILTER = f"highpass=f={LAPTOP_LOW},highpass=f={LAPTOP_LOW}"
TREBLE_FILTER = f"lowpass=f={LAPTOP_HIGH},lowpass=f={LAPTOP_HIGH}"


# --- measuring --------------------------------------------------------------------

def ebur128(audio, filters=""):
    """Measure raw float32 stereo audio at RATE with FFmpeg's EBU R128 meter,
    after the given FFmpeg audio filters. Returns integrated loudness (LUFS),
    loudness range (LU) and true peak (dBTP)."""
    chain = (filters + "," if filters else "") + "ebur128=peak=true:framelog=quiet"
    result = subprocess.run(
        ["ffmpeg", "-hide_banner", "-nostats", "-f", "f32le", "-ar", str(RATE),
         "-ac", str(CHANNELS), "-i", "pipe:0", "-af", chain, "-f", "null", "-"],
        input=audio, capture_output=True, check=True
    )
    summary = result.stderr.decode().rsplit("Summary:", 1)[-1]

    def value(label):
        match = re.search(rf"{label}:\s+(-?inf|-?[\d.]+)", summary)
        if not match:
            raise ValueError(f"no {label} in the output of ebur128:\n{summary}")
        return float(match.group(1))

    return value("I"), value("LRA"), value("Peak")


def measure(audio):
    """Everything the checks need, as a dict."""
    loudness, loudness_range, peak = ebur128(audio)
    bass_cut = ebur128(audio, BASS_FILTER)[0]
    treble_cut = ebur128(audio, TREBLE_FILTER)[0]
    return {
        "loudness": loudness,
        "range": loudness_range,
        "peak": peak,
        "bass_loss": loudness - bass_cut,
        "treble_loss": loudness - treble_cut,
    }


def problems(m):
    """The checks a measurement fails, as readable lines."""
    found = []
    if not LOUDNESS_MIN <= m["loudness"] <= LOUDNESS_MAX:
        found.append(f"loudness {m['loudness']:.1f} LUFS, expected "
                     f"{LOUDNESS_MIN:.0f} to {LOUDNESS_MAX:.0f}")
    if m["peak"] > PEAK_MAX:
        found.append(f"true peak {m['peak']:.1f} dBTP, expected at most {PEAK_MAX:.0f}")
    if m["range"] > RANGE_MAX:
        found.append(f"loudness range {m['range']:.1f} LU, expected at most {RANGE_MAX:.0f}")
    if m["bass_loss"] > BASS_LOSS_MAX:
        found.append(f"{m['bass_loss']:.1f} LU quieter without the bass below "
                     f"{LAPTOP_LOW} Hz, expected at most {BASS_LOSS_MAX:.0f}")
    if m["treble_loss"] > TREBLE_LOSS_MAX:
        found.append(f"{m['treble_loss']:.1f} LU quieter without what lies above "
                     f"{LAPTOP_HIGH} Hz, expected at most {TREBLE_LOSS_MAX}")
    return found


def tone(frequency, dbfs, seconds=10.0):
    """A sine in both channels, as raw float32 stereo."""
    import array
    amplitude = 10 ** (dbfs / 20)
    samples = array.array("f")
    for n in range(round(seconds * RATE)):
        value = amplitude * math.sin(2 * math.pi * frequency * n / RATE)
        samples.extend((value, value))
    if sys.byteorder != "little":
        samples.byteswap()
    return samples.tobytes()
