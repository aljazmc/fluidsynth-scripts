"""Tests a project: renders and masters its audio, then runs the universal
tests of tests/, which every project passes, and its own tests of
scripts/<project>/tests/. A test is a function test_<what>(audio, project_dir)
of a file test_<what>.py, audio the (frames, channels) array of float32 that
the exporters get.

    python3 scripts/test.py <project>"""

import importlib.util
import os
import runpy
import sys

SCRIPTS = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(SCRIPTS)


def project():
    if len(sys.argv) != 2:
        sys.exit("usage: python3 scripts/test.py <project>")
    project_dir = os.path.join(SCRIPTS, sys.argv[1])
    script = os.path.join(project_dir, sys.argv[1].rsplit("-", 1)[-1] + ".py")
    if not os.path.isfile(script):
        sys.exit(f"project not found: {project_dir}")
    return script, project_dir


def tests(folder):
    """The test functions of the test_*.py files of a folder, in order."""
    if not os.path.isdir(folder):
        return []
    found = []
    for file in sorted(os.listdir(folder)):
        if file.startswith("test_") and file.endswith(".py"):
            path = os.path.join(folder, file)
            spec = importlib.util.spec_from_file_location(file[:-3], path)
            test_module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(test_module)
            found += [(f"{file}::{name}", getattr(test_module, name))
                      for name in vars(test_module)
                      if name.startswith("test_")]
    return found


script, project_dir = project()
own = tests(os.path.join(project_dir, "tests"))
if not own:
    sys.exit(f"no test in scripts/{os.path.basename(project_dir)}/tests/")
audio, _ = runpy.run_path(script)["load_project"]("build")
for name, test in tests(os.path.join(ROOT, "tests")) + own:
    test(audio, project_dir)
    print(f"  {name}: ok")
print(f"{os.path.basename(project_dir)}: ok")
