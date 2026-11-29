"""Every project follows the rules of the README, read from its source
without running it. Run: python3 -m unittest discover tests/py

- the folder holds <name>.py with a <name>() function that takes no arguments
- it imports only the standard library, NumPy, common and its own modules
- it is reproducible: it has a SEED, and its randomness only comes from
  numpy.random.default_rng(seed)
- the README counts the projects right, and lists each of them
"""
import ast
import re
import sys
import unittest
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


class ProjectTest(unittest.TestCase):

    def test_there_are_projects(self):
        self.assertGreater(len(PROJECTS), 0)

    def test_each_has_its_function(self):
        for project, folder in PROJECTS.items():
            with self.subTest(project=project):
                name = folder.name.rsplit("-", 1)[-1]
                tree = parse(folder / f"{name}.py")
                functions = {n.name: n for n in tree.body if isinstance(n, ast.FunctionDef)}
                self.assertIn(name, functions, f"{name}.py has no def {name}()")
                arguments = functions[name].args
                required = len(arguments.args) - len(arguments.defaults)
                self.assertEqual(required, 0, f"{name}() must take no arguments")

    def test_imports_stay_inside_the_project(self):
        # a project needs nothing outside its folder apart from common.py
        allowed = set(sys.stdlib_module_names) | {"numpy", "common"}
        for project, folder in PROJECTS.items():
            own = {path.stem for path in folder.glob("*.py")}
            for path in folder.glob("*.py"):
                with self.subTest(project=project, file=path.name):
                    for node in ast.walk(parse(path)):
                        if isinstance(node, ast.Import):
                            modules = [alias.name for alias in node.names]
                        elif isinstance(node, ast.ImportFrom):
                            self.assertEqual(node.level, 0, "relative import")
                            modules = [node.module]
                        else:
                            continue
                        for module in modules:
                            top = module.split(".")[0]
                            self.assertIn(top, allowed | own, f"line {node.lineno}: import {module}")


class ReproducibleTest(unittest.TestCase):

    def test_each_has_its_seed(self):
        for project, folder in PROJECTS.items():
            with self.subTest(project=project):
                name = folder.name.rsplit("-", 1)[-1]
                self.assertIsInstance(settings(parse(folder / f"{name}.py")).get("SEED"), int,
                                      "SEED must be an int")

    def test_randomness_comes_from_the_seed(self):
        # anything else would give another sound on every run
        for project, folder in PROJECTS.items():
            for path in folder.glob("*.py"):
                with self.subTest(project=project, file=path.name):
                    for node in ast.walk(parse(path)):
                        if isinstance(node, ast.Import):
                            self.assertNotIn("random", [alias.name for alias in node.names])
                        if isinstance(node, ast.ImportFrom):
                            self.assertNotIn(node.module, ("random", "numpy.random"))
                        if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Attribute) \
                                and node.value.attr == "random":
                            self.assertEqual(node.attr, "default_rng",
                                             f"line {node.lineno}: np.random.{node.attr}")
                        if isinstance(node, ast.Call) and getattr(node.func, "attr", "") == "default_rng":
                            self.assertIn(ast.unparse(node.args[0]) if node.args else "",
                                          ("SEED", "seed"), f"line {node.lineno}: no seed")


class ReadmeTest(unittest.TestCase):

    WORDS = ("zero", "one", "two", "three", "four", "five", "six", "seven", "eight",
             "nine", "ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen",
             "sixteen", "seventeen", "eighteen", "nineteen", "twenty", "thirty",
             "forty", "fifty", "sixty", "seventy", "eighty", "ninety")

    def spell(self, count):
        if count < 20:
            return self.WORDS[count]
        tens, ones = divmod(count, 10)
        word = self.WORDS[18 + tens] if count < 100 else str(count)
        return word if ones == 0 or count >= 100 else f"{word}-{self.WORDS[ones]}"

    def test_counts_the_projects_right(self):
        readme = " ".join((ROOT / "README.md").read_text().split()).lower()
        # (what the README counts, as a regex after the number; the count)
        claims = {
            r"projects[:.]": len(PROJECTS),
            r"arrangements of classical music": len(PROJECTS),
        }
        number = rf"\d+|(?:{'|'.join(self.WORDS)})(?:-\w+)?"
        for claim, count in claims.items():
            with self.subTest(claim=claim):
                found = re.findall(rf"\b({number}) {claim}", readme)
                self.assertTrue(found, f"the README never counts its {claim}")
                wrong = [n for n in found if n not in (str(count), self.spell(count))]
                self.assertEqual(wrong, [], f"the README counts {count} as {wrong}")

    def test_lists_every_project(self):
        readme = (ROOT / "README.md").read_text()
        for project, folder in PROJECTS.items():
            with self.subTest(project=project):
                self.assertRegex(readme, rf"(?m)^\| {re.escape(folder.name)} \|")

    def test_links_to_every_file_of_the_gallery(self):
        readme = (ROOT / "README.md").read_text()
        linked = set(re.findall(r"\((gallery/[^)]+)\)", readme))
        there = {p.relative_to(ROOT).as_posix() for p in (ROOT / "gallery").iterdir()}
        self.assertEqual(linked, there)


if __name__ == "__main__":
    unittest.main()
