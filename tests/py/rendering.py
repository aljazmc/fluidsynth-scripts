"""The projects that RENDER selects, rendered for the test_* files that
measure them. RENDER=all for every project, or a pattern such as
RENDER='simplified/holst-*' (fnmatch, on the path inside scripts/). They need
FluidSynth, a soundfont, NumPy and FFmpeg, like project.sh."""
import fnmatch
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "scripts"
RENDER_PROJECT = Path(__file__).resolve().parent / "render_project.py"


def projects():
    """Projects as paths inside scripts/, like project.sh lists them."""
    found = []
    for script in SCRIPTS.glob("**/*.py"):
        folder = script.parent
        if folder != SCRIPTS and script.stem == folder.name.rsplit("-", 1)[-1]:
            found.append(folder.relative_to(SCRIPTS).as_posix())
    return sorted(found)


def selected():
    pattern = os.environ.get("RENDER", "")
    if pattern == "all":
        pattern = "*"
    return [p for p in projects() if pattern and fnmatch.fnmatch(p, pattern)]


def render(project):
    """Render a project to raw float32 stereo, in its own Python process (see
    render_project.py)."""
    return subprocess.run(
        [sys.executable, str(RENDER_PROJECT), project],
        capture_output=True, check=True, cwd=ROOT
    ).stdout
