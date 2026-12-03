"""Every project imports only the standard library, NumPy, common and its
own modules: it needs nothing outside its folder apart from common.py.

Run: python3 -m unittest discover tests/py -p test_imports_stay_inside_the_project.py
"""
import ast
import sys
import unittest

from project_sources import PROJECTS, parse


class ImportsStayInsideTheProjectTest(unittest.TestCase):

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
