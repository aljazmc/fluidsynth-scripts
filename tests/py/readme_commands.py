"""Run the commands of README.md, in order, as a reader would.

Every ```sh block runs as one bash script that must exit with 0. A block that
follows the comment <!-- readme: skip --> is not run, e.g. one with
<placeholders>.

`git clone` of the repository clones this checkout instead, so the quick start
tests the commit under test rather than the one on GitHub. The other blocks run
in a clone of this checkout too, so they never touch its build/ and npy/.

A block that follows <!-- readme: sample --> names every project or a whole
group. It runs in a clone that only holds the projects of SAMPLE, as the others
take minutes each and go beyond the limits of tests/py/meter.py.

Not one of the test_*.py tests, as it renders: CI runs it in its test-readme
job, and locally, with the requirements of the README, ShellCheck and Ruff:

    python3 tests/py/readme_commands.py
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
README = ROOT / "README.md"
SKIP = "<!-- readme: skip -->"
# CI runs this in an image without Docker, on GitHub and in act, so where there
# is no Docker the blocks with docker run are left out
NO_DOCKER = shutil.which("docker") is None
SAMPLED = "<!-- readme: sample -->"
TIMEOUT = 30 * 60

# an arrangement for piano, and one for orchestra
SAMPLE = (
    "simplified/beethoven-fur-elise",
    "simplified/holst-the-planets-07-neptune-the-mystic",
)

# what every block runs with: a clone of this checkout in place of GitHub
PRELUDE = r"""
git() {
    if [ "$1" = clone ]; then
        # the repository is the last argument, after options such as --depth 1
        local url
        for url; do :; done
        command git clone -q "$README_ROOT" "$(basename "${url%.git}")"
    else
        command git "$@"
    fi
}
"""


def blocks(text):
    """The (line, mark, body) of the sh blocks of the README that are not
    skipped; the mark is the comment before the block, or ''."""
    lines = text.splitlines()
    index = 0
    while index < len(lines):
        if lines[index] != "```sh":
            index += 1
            continue
        start = index
        end = lines.index("```", start + 1)
        before = next((x.strip() for x in reversed(lines[:start]) if x.strip()), "")
        body = "\n".join(lines[start + 1:end])
        if before != SKIP and not (NO_DOCKER and "docker run" in body):
            yield start + 1, before, body
        index = end + 1


def clone(target):
    subprocess.run(["git", "clone", "-q", str(ROOT), str(target)], check=True)


def keep_sample(checkout):
    """Drop the projects that are not in SAMPLE from a clone."""
    for script in list((checkout / "scripts").glob("*/*/*.py")):
        folder = script.parent
        project = folder.relative_to(checkout / "scripts").as_posix()
        if project not in SAMPLE and folder.is_dir():
            shutil.rmtree(folder)
    missing = [p for p in SAMPLE if not (checkout / "scripts" / p).is_dir()]
    if missing:
        sys.exit(f"SAMPLE names no projects: {missing}")


def run(script, cwd):
    """The exit code and the output, stdout and stderr together, of a bash
    script."""
    result = subprocess.run(
        ["bash", "-e", "-o", "pipefail", "-c", PRELUDE + script], check=False,
        cwd=cwd, env={**os.environ, "README_ROOT": str(ROOT)},
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=TIMEOUT)
    return result.returncode, result.stdout


def main():
    found = list(blocks(README.read_text(encoding="utf-8")))
    if not found:
        sys.exit("no sh blocks in README.md")
    # a fence that isn't exactly ```sh would silently go untested
    odd = re.findall(r"^\s*```(?:bash|shell|console)\b.*$", README.read_text(encoding="utf-8"), re.MULTILINE)
    if odd:
        sys.exit(f"use ```sh fences in README.md, not {odd}")

    failures = 0
    with tempfile.TemporaryDirectory() as tmp:
        scratch = Path(tmp)
        full, sample = scratch / "full", scratch / "sample"
        clone(full)
        clone(sample)
        keep_sample(sample)
        for line, mark, body in found:
            cwd = scratch if "git clone" in body else sample if mark == SAMPLED else full
            print(f"README.md:{line}: {body.splitlines()[0]}", flush=True)
            code, output = run(body, cwd)
            if code == 0:
                print("  ok", flush=True)
            else:
                failures += 1
                print(f"  FAIL: exited with {code}\n{output}", flush=True)
    if failures:
        print(f"FAILED: {failures}", file=sys.stderr)
        return 1
    print("PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
