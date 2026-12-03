"""Every project, read from its source without running it, for the test_*
files about the rules of the README."""
import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "scripts"


def projects():
    """{path inside scripts/: folder}, like project.sh lists them."""
    found = {}
    for script in SCRIPTS.glob("**/*.py"):
        folder = script.parent
        if folder != SCRIPTS and script.stem == folder.name.rsplit("-", 1)[-1]:
            found[folder.relative_to(SCRIPTS).as_posix()] = folder
    return dict(sorted(found.items()))


PROJECTS = projects()


def parse(path):
    return ast.parse(path.read_text(), filename=str(path))


def settings(tree):
    """{name: value} of the constants assigned at the top level."""
    out = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 \
                and isinstance(node.targets[0], ast.Name):
            try:
                out[node.targets[0].id] = ast.literal_eval(node.value)
            except ValueError:
                pass  # computed, e.g. FRAMES = round(SECONDS * RATE)
    return out
