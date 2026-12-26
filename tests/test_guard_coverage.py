"""The guard's numbers in the docs (docs/promises.md, README.md) match .github/scripts/guard_coverage.py,
and every command form of the guard has a canonical command in that script.

Run from the repository root: python3 -m unittest discover -s tests -v
"""
import importlib.util
import os
import re
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(ROOT, ".github", "scripts", "guard_coverage.py")
FIXTURE = os.path.join(ROOT, "tests", "fixtures", "github-mcp-tools.txt")


def read(*path):
    with open(os.path.join(ROOT, *path)) as f:
        return f.read()


spec = importlib.util.spec_from_file_location("guard_coverage", SCRIPT)
cov = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cov)


class GuardCoverage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.g = cov.load_guard()
        cls.promises = read("docs", "promises.md")

    def test_table_in_promises_matches_the_script(self):
        start, end = self.promises.index(cov.START) + len(cov.START), self.promises.index(cov.END)
        self.assertEqual(self.promises[start:end].strip(), cov.table(self.g),
                         "run python3 .github/scripts/guard_coverage.py and paste its table")

    def test_coverage_example_in_promises_matches_the_script(self):
        line = cov.coverage_line(self.g, FIXTURE, "github")
        self.assertIn("\n" + line + "\n", self.promises,
                      "run the coverage command of docs/promises.md and paste its output")

    def test_readme_numbers_match_the_script(self):
        readme = read("README.md")
        section = readme[readme.index("## The default guard, in numbers"):]
        section = section[:section.index("\n## ")]
        n = cov.numbers(self.g)
        expected = [n["push_total"], len(n["commits"]), n["secrets"], n["mcp_deny"], n["ask"]]
        self.assertEqual([int(x) for x in re.findall(r"\*\*(\d+)\*\*", section)], expected)

    def test_every_guard_form_has_a_canonical_command(self):
        self.assertEqual(cov.missing_forms(self.g), [],
                         "add a canonical command (or an alias) to .github/scripts/guard_coverage.py")

    def test_every_forge_entry_refuses_an_example_of_its_own(self):
        self.assertEqual(cov.unhit_entries(self.g), [],
                         "add an example command (path and conditions) to .github/scripts/guard_coverage.py")

    def test_every_example_is_refused_and_every_commit_command_checked(self):
        for _, cmds in cov.PUSH_COMMANDS:
            for _, examples in cmds:
                for e in examples:
                    self.assertTrue(self.g.remote_write(e), e)
        n = cov.numbers(self.g)
        self.assertEqual(n["commits"], list(cov.COMMIT_COMMANDS))


if __name__ == "__main__":
    unittest.main()
