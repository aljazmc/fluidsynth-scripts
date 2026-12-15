import os
import runpy
import subprocess
import sys

RATE = 48000
CHANNELS = 2
SOUNDFONT = os.environ.get("SOUNDFONT", "/usr/share/sounds/sf2/FluidR3_GM.sf2")
# what made the audio of run_project(), written into every export, as results
# differ by soundfont (see provenance())
MADE_BY = {}


def run_project(target):
    """Run the script of the project passed as the first argument, e.g.
    simplified/beethoven-fur-elise, whose load_project() renders and masters
    its audio, and return the audio with the output path (without extension)
    inside the root-level target directory."""
    args = sys.argv[1:]
    if not args:
        sys.exit("usage: python3 <script> <project>")
    project = args[0]
    project_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), project)
    name = os.path.basename(project).rsplit("-", 1)[-1]
    script = os.path.join(project_dir, name + ".py")
    if not os.path.isfile(script):
        sys.exit(f"project not found: {project_dir}")
    namespace = runpy.run_path(script)
    MADE_BY.update(project=project, seed=namespace.get("SEED"))
    return namespace["load_project"](target)


def provenance():
    """What made the audio, to rebuild it: the soundfont, and the project and
    seed of run_project(), e.g. "fluidsynth-scripts simplified/beethoven-fur-elise,
    seed 1810, soundfont FluidR3_GM.sf2"."""
    parts = ["fluidsynth-scripts"]
    if MADE_BY.get("project"):
        parts[0] += " " + MADE_BY["project"]
    if MADE_BY.get("seed") is not None:
        parts.append(f"seed {MADE_BY['seed']}")
    parts.append(f"soundfont {os.path.basename(SOUNDFONT)}")
    return ", ".join(parts)


def ffmpeg_export(audio, path, *args):
    """Encode float32 stereo audio with ffmpeg; args select codec/options. The
    comment of the file says what made it (see provenance()), in the formats
    whose container has one."""
    subprocess.run(
        ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
         "-f", "f32le", "-ar", str(RATE), "-ac", str(CHANNELS), "-i", "pipe:0",
         *args, "-metadata", f"comment={provenance()}", path],
        input=audio.astype("<f4").tobytes(), check=True
    )


audio, output = run_project("build")

# 640x360 video at 15 fps: a scrolling spectrogram above the waveform, with
# AAC audio
WIDTH, HEIGHT, FPS = 640, 360, 15
AUDIO_KBPS = 96
# the video bitrate is capped so the file stays under about this many MB,
# though never below VIDEO_KBPS_MIN, so very long projects grow beyond it
MAX_MB = 4.5
VIDEO_KBPS_MIN, VIDEO_KBPS_MAX = 100, 1000

seconds = len(audio) / RATE
video_kbps = MAX_MB * 8000 / seconds - AUDIO_KBPS
video_kbps = round(min(max(video_kbps, VIDEO_KBPS_MIN), VIDEO_KBPS_MAX))

spectrum = HEIGHT * 2 // 3
video = (
    "[0:a]asplit[a][s];"
    "[s]asplit[s1][s2];"
    f"[s1]showspectrum=s={WIDTH}x{spectrum}:slide=scroll:mode=combined"
    ":color=magma:scale=log:drange=60:fscale=log:win_func=hann:overlap=0.75"
    f",fps={FPS}[spec];"
    f"[s2]showwaves=s={WIDTH}x{HEIGHT - spectrum}:mode=cline:rate={FPS}"
    ":split_channels=1:colors=0x00e5ff|0xff2bd6:draw=full[wave];"
    "[spec][wave]vstack,format=yuv420p[v]"
)

ffmpeg_export(
    audio, output + ".mp4",
    "-filter_complex", video, "-map", "[v]", "-map", "[a]",
    "-c:v", "libx264", "-preset", "slow", "-crf", "24", "-tune", "animation",
    "-maxrate", f"{video_kbps}k", "-bufsize", f"{video_kbps}k",
    "-c:a", "aac", "-b:a", f"{AUDIO_KBPS}k", "-movflags", "+faststart",
    "-shortest",
)
