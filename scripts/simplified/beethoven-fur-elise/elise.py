import os
import re
import struct
import subprocess
import sys
import tempfile
from fractions import Fraction

import numpy as np

# --- rendering and mastering ----------------------------------------------

RATE = 48000
AUDIO_CHANNELS = 2
SOUNDFONT = os.environ.get("SOUNDFONT", "/usr/share/sounds/sf2/FluidR3_GM.sf2")

TICKS_PER_BEAT = 480
TEMPO = 500000  # microseconds per beat, 120 bpm
TICKS_PER_SECOND = TICKS_PER_BEAT * 1000000 // TEMPO


# --- midi ------------------------------------------------------------------

def varlen(value):
    """MIDI variable-length quantity."""
    out = [value & 0x7F]
    value >>= 7
    while value:
        out.append(0x80 | (value & 0x7F))
        value >>= 7
    return bytes(reversed(out))


def write_midi(path, events):
    """Write a format 0 MIDI file. Events are (seconds, status, data1, data2)
    tuples, e.g. (1.5, 0x90, 60, 100) is a note on, channel 0, at 1.5 s."""
    track = bytearray(b"\x00\xff\x51\x03" + TEMPO.to_bytes(3, "big"))
    now = 0
    # note offs before note ons at the same tick, so repeated notes retrigger
    for seconds, status, *data in sorted(events, key=lambda e: (e[0], (e[1] & 0xF0) != 0x80)):
        tick = round(seconds * TICKS_PER_SECOND)
        track += varlen(tick - now) + bytes([status, *data])
        now = tick
    track += b"\x00\xff\x2f\x00"

    with open(path, "wb") as f:
        f.write(b"MThd" + struct.pack(">IHHH", 6, 0, 1, TICKS_PER_BEAT))
        f.write(b"MTrk" + struct.pack(">I", len(track)) + track)


class Score:
    """Collects MIDI events in seconds and renders them through FluidSynth."""

    def __init__(self):
        self.events = []

    def program(self, channel, program, seconds=0.0):
        self.events.append((seconds, 0xC0 | channel, program))

    def control(self, channel, controller, value, seconds=0.0):
        self.events.append((seconds, 0xB0 | channel, controller, value))

    def note(self, seconds, duration, channel, pitch, velocity=100):
        self.events.append((seconds, 0x90 | channel, pitch, velocity))
        self.events.append((seconds + duration, 0x80 | channel, pitch, 0))

    def render(self, seconds, gain=0.5):
        """Render to a float32 array of shape (seconds * RATE, AUDIO_CHANNELS)."""
        if not os.path.isfile(SOUNDFONT):
            sys.exit(f"soundfont not found: {SOUNDFONT} (set SOUNDFONT)")

        with tempfile.TemporaryDirectory() as tmp:
            midi = os.path.join(tmp, "score.mid")
            raw = os.path.join(tmp, "score.raw")
            write_midi(midi, self.events)
            subprocess.run(
                ["fluidsynth", "-niq", "-g", str(gain), "-r", str(RATE),
                 "-T", "raw", "-O", "float", "-F", raw, SOUNDFONT, midi],
                check=True, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL
            )
            audio = np.fromfile(raw, dtype=np.float32).reshape(-1, AUDIO_CHANNELS)

        return fit(audio, round(seconds * RATE))


# --- numpy helpers ---------------------------------------------------------

def fit(audio, frames):
    """Trim or zero-pad audio to exactly the given number of frames."""
    if len(audio) >= frames:
        return audio[:frames]
    return np.pad(audio, ((0, frames - len(audio)), (0, 0)))


def normalize(audio, peak_db=-1.0):
    peak = np.max(np.abs(audio))
    if peak == 0:
        return audio
    return audio * (10 ** (peak_db / 20) / peak)


# --- mastering -------------------------------------------------------------

# every project is mastered to this integrated loudness (LUFS) and true peak
# (dBTP), so it plays well on small speakers such as a laptop's
LOUDNESS = -16.0
TRUE_PEAK = -1.0
# the limiter aims below TRUE_PEAK: meters oversample in different ways, and
# lossy encoders add a little to peaks
LIMIT = TRUE_PEAK - 1.0

# K-weighting of ITU-R BS.1770 at 48 kHz: a high shelf, then a high-pass
K_WEIGHTING = (
    ((1.53512485958697, -2.69169618940638, 1.19839281085285),
     (1.0, -1.69065929318241, 0.73248077421585)),
    ((1.0, -2.0, 1.0),
     (1.0, -1.99004745483398, 0.99007225036621)),
)


def loudness(audio):
    """Integrated loudness (LUFS) of ITU-R BS.1770 with the gating of EBU
    R128: 400 ms blocks every 100 ms, an absolute gate at -70 LUFS and a
    relative one 10 LU below. Returns -inf for silence."""
    if RATE != 48000:
        raise ValueError("K_WEIGHTING is for 48 kHz")
    audio = np.asarray(audio, dtype=np.float64)
    frames = len(audio)
    # filter in the frequency domain, padded so the filters' tails don't wrap
    n = 1 << int(np.ceil(np.log2(frames + RATE)))
    z = np.exp(-1j * np.pi * np.arange(n // 2 + 1) / (n // 2))
    response = np.ones(n // 2 + 1, dtype=complex)
    for b, a in K_WEIGHTING:
        response *= np.polyval(b[::-1], z) / np.polyval(a[::-1], z)
    weighted = np.fft.irfft(np.fft.rfft(audio, n, axis=0) * response[:, None], n, axis=0)
    power = np.concatenate(([0.0], np.cumsum(np.sum(weighted[:frames] ** 2, axis=1))))

    block, step = round(0.4 * RATE), round(0.1 * RATE)
    starts = np.arange(0, frames - block + 1, step)
    if len(starts) == 0:
        return -np.inf
    blocks = (power[starts + block] - power[starts]) / block
    with np.errstate(divide="ignore"):
        levels = -0.691 + 10 * np.log10(blocks)
    gated = blocks[levels > -70]
    if len(gated) == 0:
        return -np.inf
    relative = -0.691 + 10 * np.log10(np.mean(gated)) - 10
    gated = blocks[(levels > -70) & (levels > relative)]
    return -0.691 + 10 * np.log10(np.mean(gated))


def true_peaks(audio):
    """The peak of each frame over both channels, 4 times oversampled, so the
    peaks between the samples count too (as in ITU-R BS.1770)."""
    audio = np.asarray(audio, dtype=np.float64)
    taps = np.arange(-12, 12)
    peaks = np.max(np.abs(audio), axis=1)
    for phase in (0.25, 0.5, 0.75):
        t = taps + phase
        fir = np.sinc(t) * np.kaiser(len(t), 8.0)
        for channel in audio.T:
            # value between frame i and i+1, at i + phase
            between = np.convolve(channel, fir[::-1], mode="full")[12:12 + len(channel)]
            peaks = np.maximum(peaks, np.abs(between))
    return peaks


def limit(audio, ceiling_db=LIMIT, attack=0.005, release_db=200.0, block=64):
    """Look-ahead true-peak limiter: ramps the gain down ahead of a peak, 6 dB
    every `attack` seconds, so nothing goes above `ceiling_db` (dBTP), and
    back up at `release_db` dB a second."""
    ceiling = 10 ** (ceiling_db / 20)
    peaks = true_peaks(audio)
    if np.max(peaks) <= ceiling:
        return audio
    need = np.minimum(1.0, ceiling / np.maximum(peaks, 1e-12))
    blocks = -(-len(need) // block)
    need = np.pad(need, (0, blocks * block - len(need)), constant_values=1.0)
    gain = 20 * np.log10(need.reshape(blocks, block).min(axis=1))
    # each block also takes its neighbours' gain, so interpolating between
    # the block centres never lets a peak through
    gain = np.minimum(gain, np.minimum(np.roll(gain, 1), np.roll(gain, -1)))

    # ramp down before a peak (look-ahead) and back up after it
    seconds = block / RATE
    down = 6.0 * seconds / attack
    up = release_db * seconds
    gain = gain.tolist()
    for i in range(len(gain) - 2, -1, -1):
        gain[i] = min(gain[i], gain[i + 1] + down)
    for i in range(1, len(gain)):
        gain[i] = min(gain[i], gain[i - 1] + up)

    centres = np.arange(blocks) * block + (block - 1) / 2
    curve = np.interp(np.arange(len(audio)), centres, 10 ** (np.array(gain) / 20))
    return audio * curve[:, None]


def master(audio):
    """Bring audio to LOUDNESS, then limit its true peak to LIMIT. Limiting
    takes some loudness away, so it makes up for it and limits again."""
    audio = np.asarray(audio, dtype=np.float64)
    level = loudness(audio)
    if not np.isfinite(level):
        return audio.astype(np.float32)
    gain = LOUDNESS - level
    for _ in range(3):
        mastered = limit(audio * 10 ** (gain / 20))
        missing = LOUDNESS - loudness(mastered)
        if missing < 0.2:
            break
        gain += missing
    return mastered.astype(np.float32)


# --- piano --------------------------------------------------------------------

# A small text notation for piano music, played by FluidSynth's General MIDI
# grand piano through Score.
#
# A voice is a string of whitespace separated tokens:
#
#     c4  eb4:1/2  f#3+a3+d4:1.5   note or chord (+), ":" duration in quarter beats
#     60:1/4                       a MIDI note number works as a pitch too
#     r:2                          rest
#     <note>~                      tie into the next note of the same pitch
#     <note>'                      staccato
#     <note>^                      accent
#     !mf  !<ff  !>n               dynamic (n is niente); < and > ramp from the previous one
#     m3/4                         meter, checked at every bar line
#     |                            bar line (the first bar may be a pickup)
#     *                            pedal change (presses it if it is up)
#     *-                           pedal up
#
# Durations are sticky: a note without ":" reuses the previous duration.

PIANO = 0  # General MIDI program, zero-based
CHANNELS = (0, 1, 2, 3, 4, 5, 6, 7)  # one per voice, so voices never cut each other off

LETTERS = dict(c=0, d=2, e=4, f=5, g=7, a=9, b=11)
# GM pianos fall off steeply below ~40; n (niente) is for fading to nothing
DYNAMICS = dict(n=1, ppp=34, pp=44, p=54, mp=64, mf=75, f=88, ff=102, fff=116)

PITCH = re.compile(r"([a-g])([#b]*)(-?\d)$")
NOTE = re.compile(r"([^:'^~]+)(?::([\d./]+))?([\'^~]*)$")


def pitch(name):
    if name.isdigit():
        return int(name)
    match = PITCH.match(name)
    if not match:
        raise ValueError(f"bad pitch: {name}")
    letter, accidentals, octave = match.groups()
    return 12 * (int(octave) + 1) + LETTERS[letter] + accidentals.count("#") - accidentals.count("b")


def name(midi):
    """MIDI number to a sharp spelled pitch name, e.g. 61 -> c#4."""
    return ("c", "c#", "d", "d#", "e", "f", "f#", "g", "g#", "a", "a#", "b")[midi % 12] + str(midi // 12 - 1)


def bar_length(meter):
    return Fraction(meter) * 4


class Voice:
    """One parsed voice: notes, dynamics and pedal marks, in quarter beats."""

    def __init__(self, text, meter=None, shift=0, label="voice"):
        self.notes = []  # [beat, length, pitch, accent, staccato]
        self.dynamics = []  # (beat, velocity, ramp)
        self.pedals = []
        self.lifts = []
        self.bars = []

        beat, duration, bar_start, bar = Fraction(0), Fraction(1), Fraction(0), 1
        meter = bar_length(meter) if meter else None
        tied = {}

        for token in text.split():
            if token == "|":
                filled = beat - bar_start
                if meter and filled != meter and not (bar == 1 and filled < meter):
                    raise ValueError(f"{label}, bar {bar}: {filled} beats, meter wants {meter}")
                self.bars.append(beat)
                bar_start, bar = beat, bar + 1
            elif token == "*":
                self.pedals.append(beat)
            elif token == "*-":
                self.lifts.append(beat)
            elif token.startswith("m") and "/" in token:
                meter = bar_length(token[1:])
            elif token.startswith("!"):
                ramp = token[1] in "<>"
                self.dynamics.append((beat, DYNAMICS[token[1 + ramp:]], ramp))
            else:
                match = NOTE.match(token)
                if not match:
                    raise ValueError(f"{label}, bar {bar}: bad token {token!r}")
                body, length, marks = match.groups()
                if length:
                    duration = Fraction(length)
                still_tied = {}
                if body != "r":
                    for p in (pitch(part) + shift for part in body.split("+")):
                        if p in tied:
                            note = tied[p]
                            note[1] = beat + duration - note[0]
                        else:
                            note = [beat, duration, p, "^" in marks, "'" in marks]
                            self.notes.append(note)
                        if "~" in marks:
                            still_tied[p] = note
                tied = still_tied
                beat += duration

        self.length = beat

    def velocity(self, beat):
        points = self.dynamics or [(Fraction(0), DYNAMICS["mf"], False)]
        since, level = Fraction(0), points[0][1]
        for at, value, ramp in points:
            if at > beat:
                if ramp and at > since:
                    return level + (value - level) * float((beat - since) / (at - since))
                return level
            since, level = at, value
        return level


def tempo_map(bpm, to, length):
    """Seconds at a beat, with the tempo gliding linearly from bpm to `to`."""
    a, b, total = float(bpm), float(to or bpm), float(length)

    def seconds(beat):
        x = float(beat)
        if a == b or total == 0:
            return 60 * x / a
        k = (b - a) / total
        return 60 / k * np.log((a + k * x) / a)

    return seconds


class Piece:
    """Plays sections of voices one after another and renders the result."""

    def __init__(self, seed=0, reverb=70, humanize=1.0):
        self.score = Score()
        self.seconds = 0.0
        self.rng = np.random.default_rng(seed)
        self.humanize = humanize
        for channel in CHANNELS:
            self.score.program(channel, PIANO)
            self.score.control(channel, 7, 110)  # volume
            self.score.control(channel, 10, 64)  # pan
            self.score.control(channel, 91, reverb)  # reverb send

    def pedal(self, seconds, down):
        for channel in CHANNELS:
            self.score.control(channel, 64, 127 if down else 0, seconds)

    def play(self, *voices, bpm, to=None, meter=None, pedal=None, shift=0, gap=0.0, label="section"):
        """Play voices together starting where the previous section ended.

        A voice is a notation string or a (string, semitones) pair. pedal is
        None, "bar" (change at every bar line) or a number of beats; "*" tokens
        add changes anywhere, "*-" lifts it. to glides the tempo from bpm over
        the section.
        """
        parsed = []
        for i, voice in enumerate(voices):
            text, own = (voice, 0) if isinstance(voice, str) else voice
            parsed.append(Voice(text, meter, shift + own, f"{label}, voice {i + 1}"))

        length = max(v.length for v in parsed)
        clock = tempo_map(bpm, to, length)
        start = self.seconds

        for channel, voice in zip(CHANNELS, parsed):
            for beat, notated, p, accent, staccato in voice.notes:
                on, off = clock(beat), clock(beat + notated)
                held = (off - on) * (0.45 if staccato else 0.96)
                velocity = voice.velocity(beat) + 14 * accent + self.rng.normal(0, 3 * self.humanize)
                jitter = self.rng.normal(0, 0.005 * self.humanize)
                self.score.note(max(0.0, start + on + jitter), max(0.03, held), channel,
                                int(np.clip(p, 21, 108)), int(np.clip(velocity, 1, 127)))

        changes = {beat for v in parsed for beat in v.pedals}
        lifts = {beat for v in parsed for beat in v.lifts} - changes
        if pedal == "bar":
            changes |= set(parsed[0].bars)
        elif pedal:
            changes |= {Fraction(i) * Fraction(pedal) for i in range(int(length / Fraction(pedal)) + 1)}
        if pedal:
            changes.add(Fraction(0))
        if changes:
            for beat in sorted(c for c in changes | lifts if c < length):
                self.pedal(start + clock(beat), False)
                if beat in changes:
                    self.pedal(start + clock(beat) + 0.04, True)
            self.pedal(start + clock(length), False)

        self.seconds = start + clock(length) + gap

    def rest(self, seconds):
        self.seconds += seconds

    def render(self, tail=4.0, gain=0.6):
        audio = self.score.render(self.seconds + tail, gain)
        fade = np.minimum(1, (len(audio) - 1 - np.arange(len(audio))) / (0.5 * RATE))
        return normalize(audio * fade[:, None])


# --- texture helpers -------------------------------------------------------

def trill(a, b, beats, step="1/8"):
    """Alternate two pitches for the given number of beats."""
    count = int(Fraction(beats) / Fraction(step))
    return " ".join(f"{(a, b)[i % 2]}:{step}" for i in range(count))


def tremolo(chord_a, chord_b, beats, step="1/4"):
    return trill(chord_a, chord_b, beats, step)


def run(start, end, step="1/4", octave=False, marks=""):
    """Chromatic run from one pitch to another, optionally in octaves."""
    a, b = pitch(start), pitch(end)
    direction = 1 if b >= a else -1
    notes = range(a, b + direction, direction)
    return " ".join(f"{n}+{n - 12}:{step}{marks}" if octave else f"{n}:{step}{marks}" for n in notes)


def scale(start, steps, degrees, first=0, step="1/2", marks=""):
    """Walk `steps` scale steps (negative goes down) from start, which is
    degree `first` of a scale given as semitone offsets, e.g. MAJOR."""
    base = pitch(start) - degrees[first]
    out = []
    for i in range(abs(steps) + 1):
        octave, degree = divmod(first + (i if steps >= 0 else -i), len(degrees))
        out.append(f"{base + 12 * octave + degrees[degree]}:{step}{marks}")
    return " ".join(out)


MAJOR = (0, 2, 4, 5, 7, 9, 11)
MINOR = (0, 2, 3, 5, 7, 8, 10)


# --- score --------------------------------------------------------------------

# RIGHT (the top line) and LEFT (one bass note a bar) hold one notation
# string per written bar (see the piano section); BAR_NUMBERS and ORDER are those of
# the transcription: bar numbers, and the bars in playing order.

BAR_NUMBERS = [0, 1, 2, 3, 4, 5, 6, 7, 8, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 48, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 59, 60, 61, 62, 63, 64, 65, 66, 67, 68, 69, 70, 71, 72, 73, 74, 75, 76, 77, 78, 79, 80, 81, 82, 83, 84, 85, 86, 87, 88, 89, 90, 91, 92, 93, 94, 95, 96, 97, 98, 99, 100, 101, 102, 103]

ORDER = [0, 1, 2, 3, 4, 5, 6, 7, 8, 0, 1, 2, 3, 4, 5, 6, 7, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 48, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 59, 60, 61, 62, 63, 64, 65, 66, 67, 68, 69, 70, 71, 72, 73, 74, 75, 76, 77, 78, 79, 80, 81, 82, 83, 84, 85, 86, 87, 88, 89, 90, 91, 92, 93, 94, 95, 96, 97, 98, 99, 100, 101, 102, 103, 104, 105]

RIGHT = [
    'm1/8 !pp 76:1/4 75:1/4 |',
    'm3/8 76:1/4 75:1/4 76:1/4 71:1/4 74:1/4 72:1/4 |',
    'm3/8 69:1/2 r:1/4 60:1/4 64:1/4 69:1/4 |',
    'm3/8 71:1/2 r:1/4 64:1/4 68:1/4 71:1/4 |',
    'm3/8 72:1/2 r:1/4 64:1/4 76:1/4 75:1/4 |',
    'm3/8 76:1/4 75:1/4 76:1/4 71:1/4 74:1/4 72:1/4 |',
    'm3/8 69:1/2 r:1/4 60:1/4 64:1/4 69:1/4 |',
    'm3/8 71:1/2 r:1/4 62:1/4 72:1/4 71:1/4 |',
    'm2/8 69:1 |',
    'm3/8 69:1/2 r:1/4 71:1/4 72:1/4 74:1/4 |',
    'm3/8 76:3/4 67:1/4 77:1/4 76:1/4 |',
    'm3/8 74:3/4 65:1/4 76:1/4 74:1/4 |',
    'm3/8 72:3/4 64:1/4 74:1/4 72:1/4 |',
    'm3/8 71:1/2 64:1/4 64:1/4 76:1/4 64:1/4 |',
    'm3/8 76:1/4 76:1/4 88:1/4 75:1/4 76:1/4 75:1/4 |',
    'm3/8 76:1/2 76:1/4 75:1/4 76:1/4 75:1/4 |',
    'm3/8 76:1/4 75:1/4 76:1/4 71:1/4 74:1/4 72:1/4 |',
    'm3/8 69:1/2 r:1/4 60:1/4 64:1/4 69:1/4 |',
    'm3/8 71:1/2 r:1/4 64:1/4 68:1/4 71:1/4 |',
    'm3/8 72:1/2 r:1/4 64:1/4 76:1/4 75:1/4 |',
    'm3/8 76:1/4 75:1/4 76:1/4 71:1/4 74:1/4 72:1/4 |',
    'm3/8 69:1/2 r:1/4 60:1/4 64:1/4 69:1/4 |',
    'm3/8 71:1/2 r:1/4 62:1/4 72:1/4 71:1/4 |',
    'm3/8 69:1/2 r:1/4 71:1/4 72:1/4 74:1/4 |',
    'm3/8 69:1/2 r:1/4 64+72:1/4 65+72:1/4 67+72:1/4 |',
    'm3/8 72:1 77:3/8 76:1/8 |',
    'm3/8 76:1/2 74:1/2 82:3/8 81:1/8 |',
    'm3/8 81:1/4 79:1/4 77:1/4 76:1/4 74:1/4 72:1/4 |',
    'm3/8 70:1/2 69:1/2 69:1/8 67:1/8 69:1/8 70:1/8 |',
    'm3/8 72:1 74:1/4 75:1/4 |',
    'm3/8 76:3/4 76:1/4 77:1/4 69:1/4 |',
    'm3/8 72:1 74:3/8 71:1/8 |',
    'm3/8 72:1/8 79:1/8 67:1/8 79:1/8 69:1/8 79:1/8 71:1/8 79:1/8 72:1/8 79:1/8 74:1/8 79:1/8 |',
    'm3/8 76:1/8 79:1/8 84:1/8 83:1/8 81:1/8 79:1/8 77:1/8 76:1/8 74:1/8 79:1/8 77:1/8 74:1/8 |',
    'm3/8 72:1/8 79:1/8 67:1/8 79:1/8 69:1/8 79:1/8 71:1/8 79:1/8 72:1/8 79:1/8 74:1/8 79:1/8 |',
    'm3/8 76:1/8 79:1/8 84:1/8 83:1/8 81:1/8 79:1/8 77:1/8 76:1/8 74:1/8 79:1/8 77:1/8 74:1/8 |',
    'm3/8 76:1/8 77:1/8 76:1/8 75:1/8 76:1/8 71:1/8 76:1/8 75:1/8 76:1/8 71:1/8 76:1/8 75:1/8 |',
    'm3/8 76:3/4 71:1/4 76:1/4 75:1/4 |',
    'm3/8 76:3/4 71:1/4 76:1/4 75:1/4 |',
    'm3/8 76:1/4 75:1/4 76:1/4 75:1/4 76:1/4 75:1/4 |',
    'm3/8 76:1/4 75:1/4 76:1/4 71:1/4 74:1/4 72:1/4 |',
    'm3/8 69:1/2 r:1/4 60:1/4 64:1/4 69:1/4 |',
    'm3/8 71:1/2 r:1/4 64:1/4 68:1/4 71:1/4 |',
    'm3/8 72:1/2 r:1/4 64:1/4 76:1/4 75:1/4 |',
    'm3/8 76:1/4 75:1/4 76:1/4 71:1/4 74:1/4 72:1/4 |',
    'm3/8 69:1/2 r:1/4 60:1/4 64:1/4 69:1/4 |',
    'm3/8 71:1/2 r:1/4 62:1/4 72:1/4 71:1/4 |',
    'm3/8 69:1/2 r:1/4 71:1/4 72:1/4 74:1/4 |',
    'm3/8 76:3/4 67:1/4 77:1/4 76:1/4 |',
    'm3/8 74:3/4 65:1/4 76:1/4 74:1/4 |',
    'm3/8 72:3/4 64:1/4 74:1/4 72:1/4 |',
    'm3/8 71:1/2 64:1/4 64:1/4 76:1/4 64:1/4 |',
    'm3/8 76:1/4 76:1/4 88:1/4 75:1/4 76:1/4 75:1/4 |',
    'm3/8 76:1/4 75:1/4 76:1/4 75:1/4 76:1/4 75:1/4 |',
    'm3/8 76:1/4 75:1/4 76:1/4 71:1/4 74:1/4 72:1/4 |',
    'm3/8 69:1/2 r:1/4 60:1/4 64:1/4 69:1/4 |',
    'm3/8 71:1/2 r:1/4 64:1/4 68:1/4 71:1/4 |',
    'm3/8 72:1/2 r:1/4 64:1/4 76:1/4 75:1/4 |',
    'm3/8 76:1/4 75:1/4 76:1/4 71:1/4 74:1/4 72:1/4 |',
    'm3/8 69:1/2 r:1/4 60:1/4 64:1/4 69:1/4 |',
    'm3/8 71:1/2 r:1/4 62:1/4 72:1/4 71:1/4 |',
    'm3/8 69:1/2 r:1 |',
    'm3/8 70+73:3/2 |',
    'm3/8 69+74:1 73+76:1/4 74+77:1/4 |',
    'm3/8 74+77:1 74+77:1/2 |',
    'm3/8 72+76:3/2 |',
    'm3/8 65+74:1 64+72:1/4 62+71:1/4 |',
    'm3/8 66+69:1 60+69:1/2 |',
    'm3/8 60+69:1/2 64+72:1/2 62+71:1/2 |',
    'm3/8 60+69:3/2 |',
    'm3/8 70+73:3/2 |',
    'm3/8 69+74:1 73+76:1/4 74+77:1/4 |',
    'm3/8 74+77:1 74+77:1/2 |',
    'm3/8 74+77:3/2 |',
    'm3/8 67+75:1 65+74:1/4 63+72:1/4 |',
    'm3/8 65+70:1 65+69:1/2 |',
    'm3/8 65+68:1 65+68:1/2 |',
    'm3/8 64+69:1 r:1/2 |',
    'm3/8 64+71:1/2 r:1 |',
    'm3/8 !pp 57:1/6 60:1/6 64:1/6 69:1/6 72:1/6 76:1/6 74:1/6 72:1/6 71:1/6 |',
    'm3/8 69:1/6 72:1/6 76:1/6 81:1/6 84:1/6 88:1/6 86:1/6 84:1/6 83:1/6 |',
    'm3/8 81:1/6 84:1/6 88:1/6 93:1/6 96:1/6 100:1/6 98:1/6 96:1/6 95:1/6 |',
    'm3/8 94:1/6 93:1/6 92:1/6 91:1/6 90:1/6 89:1/6 88:1/6 87:1/6 86:1/6 |',
    'm3/8 85:1/6 84:1/6 83:1/6 82:1/6 81:1/6 80:1/6 79:1/6 78:1/6 77:1/6 |',
    'm3/8 76:1/4 75:1/4 76:1/4 71:1/4 74:1/4 72:1/4 |',
    'm3/8 69:1/2 r:1/4 60:1/4 64:1/4 69:1/4 |',
    'm3/8 71:1/2 r:1/4 64:1/4 68:1/4 71:1/4 |',
    'm3/8 72:1/2 r:1/4 64:1/4 76:1/4 75:1/4 |',
    'm3/8 76:1/4 75:1/4 76:1/4 71:1/4 74:1/4 72:1/4 |',
    'm3/8 69:1/2 r:1/4 60:1/4 64:1/4 69:1/4 |',
    'm3/8 71:1/2 r:1/4 62:1/4 72:1/4 71:1/4 |',
    'm3/8 69:1/2 r:1/4 71:1/4 72:1/4 74:1/4 |',
    'm3/8 76:3/4 67:1/4 77:1/4 76:1/4 |',
    'm3/8 74:3/4 65:1/4 76:1/4 74:1/4 |',
    'm3/8 72:3/4 64:1/4 74:1/4 72:1/4 |',
    'm3/8 71:1/2 64:1/4 64:1/4 76:1/4 64:1/4 |',
    'm3/8 76:1/4 76:1/4 88:1/4 75:1/4 76:1/4 75:1/4 |',
    'm3/8 76:1/4 75:1/4 76:1/4 75:1/4 76:1/4 75:1/4 |',
    'm3/8 76:1/4 75:1/4 76:1/4 71:1/4 74:1/4 72:1/4 |',
    'm3/8 69:1/2 r:1/4 60:1/4 64:1/4 69:1/4 |',
    'm3/8 71:1/2 r:1/4 64:1/4 68:1/4 71:1/4 |',
    'm3/8 72:1/2 r:1/4 64:1/4 76:1/4 75:1/4 |',
    'm3/8 76:1/4 75:1/4 76:1/4 71:1/4 74:1/4 72:1/4 |',
    'm3/8 69:1/2 r:1/4 60:1/4 64:1/4 69:1/4 |',
    'm3/8 71:1/2 r:1/4 62:1/4 72:1/4 71:1/4 |',
    'm2/8 69:1/2 r:1/2 |',
]

LEFT = [
    'm1/8 r:1/2 |',
    'm3/8 r:3/2 |',
    'm3/8 * 45:3/4 r:3/4 |',
    'm3/8 * 40:3/4 r:3/4 |',
    'm3/8 * 45:3/4 r:3/4 *- |',
    'm3/8 r:3/2 |',
    'm3/8 * 45:3/4 r:3/4 |',
    'm3/8 * 40:3/4 r:3/4 *- |',
    'm2/8 45:3/4 r:1/4 |',
    'm3/8 45:3/4 r:3/4 |',
    'm3/8 * 48:3/4 r:3/4 |',
    'm3/8 * 43:3/4 r:3/4 |',
    'm3/8 * 45:3/4 r:3/4 *- |',
    'm3/8 40:1/2 r:1 |',
    'm3/8 r:3/2 |',
    'm3/8 r:3/2 |',
    'm3/8 r:3/2 |',
    'm3/8 * 45:3/4 r:3/4 |',
    'm3/8 * 40:3/4 r:3/4 |',
    'm3/8 * 45:3/4 r:3/4 *- |',
    'm3/8 r:3/2 |',
    'm3/8 * 45:3/4 r:3/4 |',
    'm3/8 * 40:3/4 r:3/4 *- |',
    'm3/8 45:3/4 r:3/4 |',
    'm3/8 45:3/2 |',
    'm3/8 53:3/2 |',
    'm3/8 53:3/2 |',
    'm3/8 53:3/2 |',
    'm3/8 53:3/2 |',
    'm3/8 53:3/2 |',
    'm3/8 52:3/2 |',
    'm3/8 55:3/2 |',
    'm3/8 60:3/2 |',
    'm3/8 60:3/2 |',
    'm3/8 60:3/2 |',
    'm3/8 60:3/2 |',
    'm3/8 56:1/2 r:1 |',
    'm3/8 r:3/2 |',
    'm3/8 r:3/2 |',
    'm3/8 r:3/2 |',
    'm3/8 r:3/2 |',
    'm3/8 * 45:3/4 r:3/4 |',
    'm3/8 * 40:3/4 r:3/4 |',
    'm3/8 * 45:3/4 r:3/4 *- |',
    'm3/8 r:3/2 |',
    'm3/8 * 45:3/4 r:3/4 |',
    'm3/8 * 40:3/4 r:3/4 *- |',
    'm3/8 45:3/4 r:3/4 |',
    'm3/8 * 48:3/4 r:3/4 *- |',
    'm3/8 43:3/4 r:3/4 |',
    'm3/8 45:3/4 r:3/4 |',
    'm3/8 * 40:1/2 r:1 |',
    'm3/8 r:3/2 *- |',
    'm3/8 r:3/2 |',
    'm3/8 r:3/2 |',
    'm3/8 45:3/4 r:3/4 |',
    'm3/8 40:3/4 r:3/4 |',
    'm3/8 45:3/4 r:3/4 |',
    'm3/8 r:3/2 |',
    'm3/8 45:3/4 r:3/4 |',
    'm3/8 40:3/4 r:3/4 |',
    'm3/8 45:3/2 |',
    'm3/8 45:3/2 |',
    'm3/8 45:3/2 |',
    'm3/8 45:3/2 |',
    'm3/8 45:3/2 |',
    'm3/8 38:3/2 |',
    'm3/8 39:3/2 |',
    'm3/8 40:3/2 |',
    'm3/8 33:3/2 |',
    'm3/8 45:3/2 |',
    'm3/8 45:3/2 |',
    'm3/8 45:3/2 |',
    'm3/8 46:3/2 |',
    'm3/8 46:3/2 |',
    'm3/8 46:3/2 |',
    'm3/8 47:3/2 |',
    'm3/8 48:1 r:1/2 |',
    'm3/8 52:1/2 r:1 |',
    'm3/8 * 33:3/2 |',
    'm3/8 57:3/2 |',
    'm3/8 57:3/2 |',
    'm3/8 57:1/2 r:1 |',
    'm3/8 r:3/2 *- |',
    'm3/8 r:3/2 |',
    'm3/8 * 45:3/4 r:3/4 |',
    'm3/8 * 40:3/4 r:3/4 |',
    'm3/8 * 45:3/4 r:3/4 *- |',
    'm3/8 r:3/2 |',
    'm3/8 * 45:3/4 r:3/4 |',
    'm3/8 * 40:3/4 r:3/4 *- |',
    'm3/8 45:3/4 r:3/4 |',
    'm3/8 * 48:3/4 r:3/4 |',
    'm3/8 * 43:3/4 r:3/4 |',
    'm3/8 * 45:3/4 r:3/4 |',
    'm3/8 * 40:1/2 r:1 |',
    'm3/8 r:3/2 *- |',
    'm3/8 r:3/2 |',
    'm3/8 r:3/2 |',
    'm3/8 * 45:3/4 r:3/4 |',
    'm3/8 * 40:3/4 r:3/4 |',
    'm3/8 * 45:3/4 r:3/4 *- |',
    'm3/8 r:3/2 |',
    'm3/8 * 45:3/4 r:3/4 |',
    'm3/8 * 40:3/4 r:3/4 *- |',
    'm2/8 33:1/2 r:1/2 |',
]


# --- elise -------------------------------------------------------------------

# Beethoven, Bagatelle No. 25 in A minor, WoO 59, "Für Elise" (1810), simplified.

SEED = 1810

# (first bar, crotchet bpm, crotchet bpm at the end or None, dynamic or None)
# at "Poco moto" in 3/8; a passage starts again wherever its first bar comes
# round in the repeats. Every start falls where the pedal is up.
SECTIONS = (
    (0, 66, None, None),     # A, pp as written
    (9, 66, None, "p"),      # the answering phrase
    (23, 66, None, "p"),     # F major episode
    (30, 66, 62, "mp"),      # the demisemiquaver run, easing into the return
    (38, 66, None, "pp"),    # A
    (59, 66, None, "mf"),    # over the drumming A
    (77, 66, 54, None),      # arpeggios, pp as written, and the chromatic fall
    (82, 66, None, "pp"),    # A
    (100, 66, 56, None),     # the last phrase
)
DYNAMIC = re.compile(r"![<>]?(ppp|pp|p|mp|mf|fff|ff|f)\b")
STARTS = {first: (bpm, to, dynamic) for first, bpm, to, dynamic in SECTIONS}


def passages():
    """(settings, [written bar indices]) in playing order."""
    out = []
    for k in ORDER:
        number = BAR_NUMBERS[k]
        starts_here = number in STARTS and (not out or BAR_NUMBERS[out[-1][1][-1]] != number)
        if starts_here or not out:
            out.append((STARTS.get(number, SECTIONS[0][1:]), []))
        out[-1][1].append(k)
    return out


def picture(piece):
    current = "pp"  # the dynamic in force; the braille writes it in the right hand, for both
    for (bpm, to, dynamic), bars in passages():
        right = " ".join(RIGHT[k] for k in bars)
        written = DYNAMIC.findall(right)
        if dynamic is None:  # the one written at the start, else the one in force
            opens = DYNAMIC.match(RIGHT[bars[0]].split()[1])
            dynamic = opens.group(1) if opens else current
        current = written[-1] if written else dynamic
        right = f"!{dynamic} " + right
        left = f"!{dynamic} " + " ".join(LEFT[k] for k in bars)
        label = f"bars {BAR_NUMBERS[bars[0]]}-{BAR_NUMBERS[bars[-1]]}"
        piece.play(right, left, bpm=bpm, to=to, label=label)


def elise():
    piece = Piece(SEED)
    picture(piece)
    return piece.render()


# --- output ----------------------------------------------------------------

def load_project(target):
    """Render the piece, master it, and return the audio with the output path
    (without extension) of this project inside the root-level target
    directory; the exporters and savenpy.py call it.

    Exports stay flat: simplified/foo is written as foo, any other subfolder
    of scripts/ keeps its name as a prefix (transcribed/foo ->
    transcribed-foo) so it cannot clash with the simplified version.
    """
    audio = np.asarray(elise(), dtype=np.float32)
    if audio.ndim != 2 or audio.shape[1] != AUDIO_CHANNELS:
        sys.exit(f"elise() must return shape (frames, {AUDIO_CHANNELS}), "
                 f"got {audio.shape}")
    audio = np.clip(master(audio), -1.0, 1.0)

    project_dir = os.path.dirname(os.path.abspath(__file__))
    scripts_dir = project_dir
    while os.path.basename(scripts_dir) != "scripts":
        scripts_dir = os.path.dirname(scripts_dir)
    folder, _, name = os.path.relpath(project_dir, scripts_dir).rpartition(os.sep)
    if folder not in ("", "simplified"):
        name = folder.replace(os.sep, "-") + "-" + name

    target_dir = os.path.join(os.path.dirname(scripts_dir), target)
    os.makedirs(target_dir, exist_ok=True)

    return audio, os.path.join(target_dir, name)
