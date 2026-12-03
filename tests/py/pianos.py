"""The piano.py of every arrangement, for the test_* files about the
notation, and the arrangements themselves."""
import hashlib
import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "scripts"
# piano.py imports common
sys.path.insert(0, str(SCRIPTS))

ARRANGEMENTS = sorted(p.parent for p in (SCRIPTS / "simplified").glob("*/piano.py"))


def piano_modules():
    """Each distinct piano.py, imported under its own name, as the
    arrangements carry their own copies."""
    modules, seen = [], set()
    for folder in ARRANGEMENTS:
        path = folder / "piano.py"
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        if digest in seen:
            continue
        seen.add(digest)
        spec = importlib.util.spec_from_file_location(f"piano_{len(modules)}", path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        modules.append((folder.name, module))
    return modules


# [(project, piano module)]
PIANOS = piano_modules()
