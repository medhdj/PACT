"""`pact install` then `pact uninstall` leaves the agents' settings as they were (issue #13).

Run from the repository root: python3 -m unittest discover -s tests -v
Standard library only, Python 3.9+. Every install runs in a temporary HOME (and CODEX_HOME), never the real one.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

from test_guard import CLAUDE, FILLED_PROFILE, REWORDED_PROFILE, ROOT, GuardRepo, pc

PACT = os.path.join(ROOT, "bin", "pact")
USER_RULE = pc.USER_DENY[0]  # a deny rule the user may have had before PACT, identical to one of PACT's


class InstallRoundTrip(unittest.TestCase):
    def setUp(self):
        self.home = tempfile.mkdtemp(prefix="pact-test-home-")
        self.addCleanup(shutil.rmtree, self.home, True)
        self.env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": self.home, "PACT_HOME": ROOT,
                    "CODEX_HOME": os.path.join(self.home, ".codex"), "LANG": "C"}
        self.settings = os.path.join(self.home, ".claude", "settings.json")
        self.record = os.path.join(self.home, ".claude", "pact-install.json")
        os.makedirs(os.path.dirname(self.settings))

    def pact(self, *args):
        """bin/pact with no terminal on stdin, as an agent or a script runs it."""
        r = subprocess.run([PACT] + list(args), env=self.env, stdin=subprocess.DEVNULL, capture_output=True,
                           text=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        return r.stdout

    def claude(self, *args):
        r = subprocess.run([sys.executable, "-I", CLAUDE, "user-settings", "--yes"] + list(args), env=self.env,
                           stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=30)
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        return r.stdout

    def write(self, data):
        with open(self.settings, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
            f.write("\n")
        with open(self.settings, encoding="utf-8") as f:
            return f.read()

    def text(self):
        with open(self.settings, encoding="utf-8") as f:
            return f.read()

    def data(self):
        return json.loads(self.text())

    def test_default_mode_and_user_rules_restored(self):
        """The default mode, a user rule identical to PACT's (in place) and the user's `$defaults` come back."""
        before = self.write({"permissions": {"deny": ["Bash(npm publish)", USER_RULE, "Read(**/x.txt)"],
                                             "allow": ["Bash(ls)"], "defaultMode": "default"},
                             "autoMode": {"soft_deny": ["$defaults"]}, "model": "opus"})
        out = self.claude()
        self.assertIn("Default permission mode: default -> auto", out)
        self.assertEqual(self.data()["permissions"]["defaultMode"], "auto")
        self.assertEqual(self.data()["permissions"]["deny"].count(USER_RULE), 1)
        self.claude("--remove")
        self.assertEqual(self.text(), before)
        self.assertFalse(os.path.exists(self.record))

    def test_no_default_mode_before(self):
        before = self.write({"permissions": {"deny": [USER_RULE]}})
        self.claude()
        self.claude("--remove")
        self.assertEqual(self.text(), before)
        self.assertNotIn("defaultMode", self.data()["permissions"])

    def test_no_settings_before(self):
        self.claude()
        self.claude("--remove")
        self.assertEqual(self.data(), {})

    def test_mode_changed_by_the_user_is_left(self):
        self.write({"permissions": {"defaultMode": "default"}})
        self.claude()
        s = self.data()
        s["permissions"]["defaultMode"] = "acceptEdits"
        self.write(s)
        out = self.claude("--remove")
        self.assertEqual(self.data(), {"permissions": {"defaultMode": "acceptEdits"}})
        self.assertIn("defaultMode is left as is (acceptEdits)", out)

    def test_reinstall_keeps_the_first_record(self):
        before = self.write({"permissions": {"deny": [USER_RULE], "defaultMode": "plan"}})
        self.claude()
        with open(self.record, encoding="utf-8") as f:
            first = f.read()
        self.claude()
        self.pact("install", "--claude", "--yes")
        with open(self.record, encoding="utf-8") as f:
            self.assertEqual(f.read(), first)
        self.claude("--remove")
        self.assertEqual(self.text(), before)

    def test_reinstall_after_the_user_changed_the_mode(self):
        """The mode the user chose since the first install is the one uninstall puts back."""
        self.write({"permissions": {"defaultMode": "default"}})
        self.claude()
        s = self.data()
        s["permissions"]["defaultMode"] = "plan"
        self.write(s)
        self.claude()
        self.assertEqual(self.data()["permissions"]["defaultMode"], "auto")
        self.claude("--remove")
        self.assertEqual(self.data(), {"permissions": {"defaultMode": "plan"}})

    def test_stale_record_replaced(self):
        """Settings reset by hand without PACT: the old record is stale and a new install records afresh."""
        self.write({"permissions": {"defaultMode": "default"}})
        self.claude()
        before = self.write({"permissions": {"defaultMode": "plan"}})
        self.claude()
        self.claude("--remove")
        self.assertEqual(self.text(), before)

    def test_reinstall_after_pact_entries_removed_by_hand(self):
        """The record proves the install even when PACT's hooks and auto mode rules were removed by hand."""
        before = self.write({"permissions": {"defaultMode": "default"}})
        self.claude()
        s = self.data()
        del s["hooks"], s["autoMode"]
        self.write(s)
        self.claude()
        self.claude("--remove")
        self.assertEqual(self.text(), before)

    def test_reinstall_after_pact_stripped_and_mode_changed(self):
        """Case E: hooks and auto mode rules removed by hand, mode set to plan: PACT's list entries still show
        the install, so the record's kept entries stay and plan is what uninstall puts back."""
        self.write({"permissions": {"defaultMode": "default", "deny": [USER_RULE]}})
        self.claude()
        s = self.data()
        del s["hooks"], s["autoMode"]
        s["permissions"]["defaultMode"] = "plan"
        self.write(s)
        self.claude()
        self.claude("--remove")
        self.assertEqual(self.data(), {"permissions": {"defaultMode": "plan", "deny": [USER_RULE]}})

    def test_stale_record_settings_reset_to_auto(self):
        """Case F: settings reset by hand to auto without PACT: the record is rebuilt, auto is the user's."""
        self.write({"permissions": {"defaultMode": "default", "deny": [USER_RULE]}})
        self.claude()
        before = self.write({"permissions": {"defaultMode": "auto"}})
        self.claude()
        self.claude("--remove")
        self.assertEqual(self.text(), before)

    def test_restored_mode_shown(self):
        self.write({"permissions": {"defaultMode": "plan"}})
        self.claude()
        out = self.pact("uninstall", "--yes")
        self.assertIn("Default permission mode: auto -> plan (as before PACT)", out)

    def test_unknown_recorded_mode_not_restored(self):
        self.write({"permissions": {"defaultMode": "default"}})
        self.claude()
        with open(self.record, encoding="utf-8") as f:
            rec = json.load(f)
        rec["defaultMode"]["previous"] = "everything"
        with open(self.record, "w", encoding="utf-8") as f:
            json.dump(rec, f)
        out = self.claude("--remove")
        self.assertEqual(self.data(), {"permissions": {"defaultMode": "auto"}})
        self.assertIn("'everything' is not a Claude Code mode", out)

    def test_damaged_record_ignored(self):
        """Invalid JSON or a non-object: no record, one warning, never a traceback or a blocked uninstall."""
        for damaged in ("{", "[]", '{"kept": [1], "defaultMode": "x"}'):
            with self.subTest(record=damaged):
                self.write({"permissions": {"defaultMode": "default", "deny": ["Bash(ls)"]}})
                self.claude()
                with open(self.record, "w", encoding="utf-8") as f:
                    f.write(damaged)
                self.claude()  # a re-install over a damaged record does not stop either
                with open(self.record, "w", encoding="utf-8") as f:
                    f.write(damaged)
                out = self.pact("uninstall", "--yes")
                self.assertNotIn("Traceback", out)
                if damaged != '{"kept": [1], "defaultMode": "x"}':
                    self.assertIn("is damaged; ignored", out)
                self.assertEqual(self.data(), {"permissions": {"defaultMode": "auto", "deny": ["Bash(ls)"]}})
                self.assertFalse(os.path.exists(self.record))

    def test_record_written_before_the_settings(self):
        """A failed settings write leaves the record: the mode to give back is not lost."""
        before = self.write({"permissions": {"defaultMode": "default"}})
        real_replace = os.replace

        def failing_replace(src, dst):
            if dst == self.settings:
                raise OSError("disk full")
            return real_replace(src, dst)

        with mock.patch.object(pc, "USER_SETTINGS", self.settings), \
                mock.patch.object(pc, "USER_RECORD", self.record), \
                mock.patch.object(pc.os, "replace", failing_replace), \
                mock.patch("sys.stdout"):
            with self.assertRaises(OSError):
                pc.user_settings(True, False)
        self.assertEqual(self.text(), before)
        with open(self.record, encoding="utf-8") as f:
            self.assertEqual(json.load(f)["defaultMode"], {"pact": "auto", "previous": "default"})

    def test_install_before_records(self):
        """An install made before records: uninstall as before (PACT's rules removed, the mode left), one note.
        A re-install over it does not record PACT's values as the user's."""
        self.write({"permissions": {"defaultMode": "default", "deny": ["Bash(npm publish)"]}})
        self.claude()
        os.remove(self.record)
        self.claude()
        self.assertFalse(os.path.exists(self.record))
        out = self.claude("--remove")
        self.assertEqual(self.data(), {"permissions": {"deny": ["Bash(npm publish)"], "defaultMode": "auto"}})
        self.assertIn("defaultMode is left as is (auto): no record", out)

    def test_declined_install_writes_no_record(self):
        before = self.write({"permissions": {"defaultMode": "default"}})
        r = subprocess.run([sys.executable, "-I", CLAUDE, "user-settings"], env=self.env, stdin=subprocess.DEVNULL,
                           capture_output=True, text=True, timeout=30)
        self.assertNotEqual(r.returncode, 0)
        self.assertEqual(self.text(), before)
        self.assertFalse(os.path.exists(self.record))

    def test_uninstall_yes_without_terminal_removes_both_agents(self):
        before = self.write({"permissions": {"deny": [USER_RULE], "defaultMode": "default"}, "model": "opus"})
        codex = os.path.join(self.home, ".codex")
        os.makedirs(codex)
        config = 'model = "gpt-5"\n\n[mcp_servers.docs]\ncommand = "docs-mcp"\n\n[profiles.mine]\nmodel = "o3"\n'
        with open(os.path.join(codex, "config.toml"), "w", encoding="utf-8") as f:
            f.write(config)
        self.pact("install", "--yes")
        with open(os.path.join(codex, "config.toml"), encoding="utf-8") as f:
            self.assertIn('default_permissions = "pact"', f.read())
        self.assertTrue(os.path.exists(os.path.join(codex, "hooks.json")))
        self.pact("uninstall", "--yes")
        self.assertEqual(self.text(), before)
        self.assertFalse(os.path.exists(self.record))
        with open(os.path.join(codex, "config.toml"), encoding="utf-8") as f:
            self.assertEqual(f.read(), config)
        self.assertFalse(os.path.exists(os.path.join(codex, "hooks.json")))
        self.assertFalse(os.path.exists(os.path.join(codex, "rules", "pact.rules")))

    def test_uninstall_rejects_unknown_option(self):
        r = subprocess.run([PACT, "uninstall", "--force"], env=self.env, stdin=subprocess.DEVNULL,
                           capture_output=True, text=True, timeout=30)
        self.assertNotEqual(r.returncode, 0)


class DoctorSizes(GuardRepo):
    """`pact doctor` warns about files read at every boot that grew past one screen; the exit code never changes."""

    def doctor(self):
        r = subprocess.run(["bash", PACT, "doctor"], env=self.env, cwd=self.repo, capture_output=True, text=True,
                           timeout=60)
        return r.returncode, [line for line in r.stdout.splitlines() if line.startswith("Size:")]

    def sized(self, rel, size, head=""):
        self.write(rel, head + "x" * (size - len(head)))

    def assertSizes(self, expected, profile_size=None):
        """The given warnings, and the exit code of a valid (0) or invalid (1) guard block alone."""
        for profile, code in ((FILLED_PROFILE, 0), (REWORDED_PROFILE, 1)):
            self.sized(".pact/PROFILE.md", profile_size or len(profile), profile)
            self.assertEqual(self.doctor(), (code, expected))

    def test_within_limits_prints_nothing(self):
        self.sized(".pact/chantiers/c/STATE.md", 7 * 1024, "Status: in progress\n")
        self.sized(".pact/chantiers/c/TASKS.md", 8 * 1024)
        self.sized(".pact/knowledge/a.md", 16 * 1024)
        self.assertSizes([])

    def test_hidden_knowledge_files_ignored(self):
        self.sized(".pact/knowledge/a.md", 15 * 1024)
        self.sized(".pact/knowledge/.DS_Store", 2 * 1024)
        self.sized(".pact/knowledge/sub/.a.md.swp", 2 * 1024)
        self.assertSizes([])

    def test_open_state_over_limit_warns_once(self):
        self.sized(".pact/chantiers/c/STATE.md", 9 * 1024, "# State\nStatus: in progress\n")
        self.assertSizes(["Size: chantiers/c/STATE.md 9.0 KB (over 8 KB, read at every boot)"])

    def test_closed_chantier_ignored(self):
        self.sized(".pact/chantiers/c/STATE.md", 9 * 1024, "# State\nstatus: Closed (2026-12-01)\n")
        self.sized(".pact/chantiers/c/TASKS.md", 9 * 1024)
        self.assertSizes([])

    def test_profile_and_knowledge_over_limit_warn(self):
        self.sized(".pact/knowledge/a.md", 10 * 1024)
        self.sized(".pact/knowledge/sub/b.md", 7 * 1024)
        self.assertSizes(["Size: PROFILE.md 6.5 KB (over 6 KB, read at every boot)",
                          "Size: knowledge/ 17.0 KB (over 16 KB, read at every boot)"], profile_size=6656)


class NewChantier(GuardRepo):
    """`pact init` then `pact new-chantier` creates the chantier folder: STATE.md, specs/, reports/ (issue #46)."""

    def pact(self, *args):
        r = subprocess.run(["bash", PACT] + list(args), env=self.env, cwd=self.repo, stdin=subprocess.DEVNULL,
                           capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)

    def test_creates_state_specs_reports(self):
        self.pact("init")
        self.pact("new-chantier", "demo")
        folder = os.path.join(self.repo, ".pact", "chantiers", "demo")
        self.assertEqual(sorted(os.listdir(folder)), ["STATE.md", "reports", "specs"])
        self.assertTrue(os.path.isdir(os.path.join(folder, "specs")))
        self.assertTrue(os.path.isdir(os.path.join(folder, "reports")))


if __name__ == "__main__":
    unittest.main()
