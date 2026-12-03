"""The README counts the projects right, in digits or in words.

Run: python3 -m unittest discover tests/py -p test_readme_counts_the_projects_right.py
"""
import re
import unittest

from project_sources import PROJECTS, ROOT

WORDS = ("zero", "one", "two", "three", "four", "five", "six", "seven", "eight",
         "nine", "ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen",
         "sixteen", "seventeen", "eighteen", "nineteen", "twenty", "thirty",
         "forty", "fifty", "sixty", "seventy", "eighty", "ninety")


def spell(count):
    if count < 20:
        return WORDS[count]
    tens, ones = divmod(count, 10)
    word = WORDS[18 + tens] if count < 100 else str(count)
    return word if ones == 0 or count >= 100 else f"{word}-{WORDS[ones]}"


class ReadmeCountsTheProjectsRightTest(unittest.TestCase):

    def test_readme_counts_the_projects_right(self):
        readme = " ".join((ROOT / "README.md").read_text().split()).lower()
        # (what the README counts, as a regex after the number; the count)
        claims = {
            r"projects[:.]": len(PROJECTS),
            r"arrangements of classical music": len(PROJECTS),
        }
        number = rf"\d+|(?:{'|'.join(WORDS)})(?:-\w+)?"
        for claim, count in claims.items():
            with self.subTest(claim=claim):
                found = re.findall(rf"\b({number}) {claim}", readme)
                self.assertTrue(found, f"the README never counts its {claim}")
                wrong = [n for n in found if n not in (str(count), spell(count))]
                self.assertEqual(wrong, [], f"the README counts {count} as {wrong}")
