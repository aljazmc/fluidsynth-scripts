"""The piano.py of every arrangement, for the test_* files about the
notation, and the arrangements themselves."""
import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "scripts"
# piano.py imports common
sys.path.insert(0, str(SCRIPTS))

ARRANGEMENTS = sorted(p.parent for p in (SCRIPTS / "simplified").glob("*/piano.py"))


def piano_modules():
    """The piano.py of every arrangement, imported under its own name: each
    arrangement carries its own copy, which may change on its own."""
    modules = []
    for folder in ARRANGEMENTS:
        spec = importlib.util.spec_from_file_location(f"piano_{len(modules)}", folder / "piano.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        modules.append((folder.name, module))
    return modules


# [(project, piano module)]
PIANOS = piano_modules()
