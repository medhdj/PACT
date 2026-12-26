"""`pact metrics` and the session reminder price every model: exact, estimated from its family, or not priced
(issue #48). Synthetic logs and a synthetic price table, in a temporary HOME; the reminder (which has no
--prices option) uses the real table, with versions that will never exist and expected values read from it.

Run from the repository root: python3 -m unittest discover -s tests -v
"""
import hashlib
import importlib.machinery
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
METRICS = os.path.join(ROOT, "bin", "pact-metrics")
CLAUDE = os.path.join(ROOT, "bin", "pact-claude")
CODEX = os.path.join(ROOT, "bin", "pact-codex")


def load_metrics():
    loader = importlib.machinery.SourceFileLoader("pact_metrics_test", METRICS)
    mod = importlib.util.module_from_spec(importlib.util.spec_from_loader("pact_metrics_test", loader))
    loader.exec_module(mod)
    return mod


m = load_metrics()


def row(i, o, **kw):
    return dict({"input": i, "cache_write_5m": i * 1.25, "cache_write_1h": i * 2, "cache_read": i / 10, "output": o}, **kw)


# Fixed synthetic table: family claude-x has 5-9 and 5-10 (10 > 9 as numbers), claude-y one version.
TABLE = {"source": "https://example.invalid/prices", "read_on": "2026-01-01", "unit": "USD per million tokens",
         "models": {"claude-x-5-9": row(1, 5), "claude-x-5-10": row(2, 10, fast={"input": 4, "output": 20}),
                    "claude-y-4-5": row(3, 15)}}
PRICES = TABLE["models"]
MTOK = {"input": 1000000, "cache_write_1h": 0, "cache_write_5m": 0, "cache_read": 0, "output": 1000000,
        "fast": False, "us_only": False}
NEVER = "claude-opus-999"  # a version that will not exist: estimated from the real table's newest Opus
REAL = m.load_prices()


def call(model, **kw):
    return dict(MTOK, model=model, **kw)


def line(n, model, out=1000000, ts="2026-12-20T10:00:00.000Z"):
    """One Claude Code transcript line: an assistant response of `model`, 1M input and `out` output tokens."""
    return json.dumps({"type": "assistant", "timestamp": ts, "cwd": "/nowhere", "gitBranch": "main",
                       "message": {"id": "msg_%s" % n, "model": model,
                                   "usage": {"input_tokens": 1000000, "output_tokens": out}}}) + "\n"


def prompt(text, ts="2026-12-20T09:00:00.000Z"):
    return json.dumps({"type": "user", "timestamp": ts, "cwd": "/nowhere", "message": {"content": text}}) + "\n"


class PriceLookup(unittest.TestCase):
    def test_exact(self):
        self.assertEqual(m.price_call(call("claude-x-5-9"), PRICES), (6.0, True))
        self.assertEqual(m.lookup_price("claude-y-4-5", PRICES)[1:], ("claude-y-4-5", True))

    def test_dated_id_is_exact(self):
        self.assertEqual(m.price_call(call("claude-y-4-5-20251001"), PRICES), (18.0, True))

    def test_unknown_version_of_known_family(self):
        self.assertEqual(m.lookup_price("claude-x-5-11", PRICES)[1:], ("claude-x-5-10", False))
        self.assertEqual(m.price_call(call("claude-x-5-11"), PRICES), (12.0, False))
        self.assertEqual(m.lookup_price("claude-x-6", PRICES)[1:], ("claude-x-5-10", False))
        self.assertEqual(m.lookup_price("claude-y-4-6-20260101", PRICES)[1:], ("claude-y-4-5", False))

    def test_unknown_family_and_no_version(self):
        for model in ("gpt-5-codex", "claude-newname-1", "claude-x", "?"):
            self.assertEqual(m.lookup_price(model, PRICES), (None, None, False), model)
            self.assertEqual(m.price_call(call(model), PRICES), (None, False), model)

    def test_newest_version_compared_as_numbers(self):
        self.assertEqual(m.lookup_price("claude-x-5-9-1", PRICES)[1], "claude-x-5-10")
        self.assertEqual(m.lookup_price("claude-x-4", PRICES)[1], "claude-x-5-10")

    def test_fast_follows_the_row_used(self):
        self.assertEqual(m.price_call(call("claude-x-5-11", fast=True), PRICES), (24.0, False))

    def test_real_table_has_the_new_models(self):
        for model in ("claude-opus-5-6", "claude-sonnet-5-6", "claude-fable-5-2", "claude-mythos-5-2"):
            self.assertTrue(m.lookup_price(model, REAL)[2], model)


class Report(unittest.TestCase):
    def setUp(self):
        self.home = tempfile.mkdtemp(prefix="pact-test-metrics-")
        self.addCleanup(shutil.rmtree, self.home, True)
        self.project = os.path.join(self.home, ".claude", "projects", "-nowhere")
        os.makedirs(self.project)
        self.table = os.path.join(self.home, "prices.json")
        with open(self.table, "w") as f:
            json.dump(TABLE, f)

    def write(self, sid, models, role=None):
        with open(os.path.join(self.project, sid + ".jsonl"), "w") as f:
            if role:
                f.write(prompt("Read ~/pact/roles/%s.md and follow it." % role))
            for n, model in enumerate(models):
                f.write(line("%s-%d" % (sid, n), model))

    def metrics(self, *args):
        env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": self.home,
               "CODEX_HOME": os.path.join(self.home, ".codex"), "XDG_CACHE_HOME": os.path.join(self.home, "cache")}
        r = subprocess.run([sys.executable, "-I", METRICS, "--logs", os.path.join(self.home, ".claude"),
                            "--prices", self.table] + list(args), env=env, capture_output=True, text=True, timeout=60)
        return r.stdout, r.stderr

    def test_estimated_and_not_priced(self):
        self.write("s1", ["claude-x-5-10"])
        self.write("s2", ["claude-x-5-11"])
        self.write("s3", ["gpt-5-codex"])
        out, _ = self.metrics("--by", "session")
        self.assertIn("| s1 | 1 | 1.0M | 1.0M | 0 | 12.00 |", out)
        self.assertIn("| s2 | 1 | 1.0M | 1.0M | 0 | ~12.00 |", out)
        self.assertIn("| s3 | 1 | 1.0M | 1.0M | 0 | not priced | - |", out)
        self.assertIn("| ~24.00 partial | 100% |", out)
        self.assertIn("claude-x-5-11 as claude-x-5-10 (1 calls)", out)
        self.assertIn("Not priced (no price in the table", out)
        self.assertIn("gpt-5-codex (1 calls)", out)
        self.assertNotIn("0.00 |", out.replace("12.00 |", "").replace("24.00", ""))

    def test_cost_by_role(self):
        self.write("s1", ["claude-x-5-10"], role="dev")
        self.write("s2", ["gpt-5-codex"], role="reviewer")
        out, _ = self.metrics()
        self.assertIn("Cost by role (partial: calls not priced left out): dev 100% · reviewer not priced", out)
        self.write("s2", ["claude-x-5-9"], role="reviewer")
        out, _ = self.metrics()
        self.assertIn("Cost by role: dev 67% · reviewer 33%", out)

    def test_json(self):
        self.write("s1", ["claude-x-5-10"])
        self.write("s2", ["claude-x-5-11"])
        self.write("s3", ["gpt-5-codex"])
        out, err = self.metrics("--by", "session", "--json")
        rows = {r["session"]: r for r in map(json.loads, out.splitlines())}
        self.assertNotIn("estimated_calls", rows["s1"])
        self.assertNotIn("unpriced_calls", rows["s1"])
        self.assertEqual((rows["s2"]["cost"], rows["s2"]["estimated_calls"]), (12.0, 1))
        self.assertEqual((rows["s3"]["cost"], rows["s3"]["unpriced_calls"]), (None, 1))
        self.assertIn("claude-x-5-11 as claude-x-5-10", err)

    def test_known_models_output_unchanged(self):
        """Known models only: the output of the version before issue #48 (checked against it, see the TP report)."""
        self.write("s1", ["claude-x-5-9", "claude-y-4-5-20251001"], role="dev")
        self.write("s2", ["claude-x-5-10"], role="reviewer")
        out, err = self.metrics()
        self.assertEqual(err, "")
        self.assertEqual(out, "\n".join([
            "Agent activity 2026-12-20 → 2026-12-20: 2 sessions (sub-agents counted separately), 3 model calls",
            "Prices: https://example.invalid/prices, read on 2026-01-01",
            "",
            "| Worktree | Role | Sessions | Output | New input | Cache read | Cost (USD) | Cost % |",
            "|---|---|---|---|---|---|---|---|",
            "| nowhere | dev | 1 | 2.0M | 2.0M | 0 | 24.00 | 67% |",
            "| nowhere | reviewer | 1 | 1.0M | 1.0M | 0 | 12.00 | 33% |",
            "| **Total** | | 2 | 3.0M | 3.0M | 0 | 36.00 | 100% |",
            "",
            "Cost by role: dev 67% · reviewer 33%", ""]))
        out, err = self.metrics("--by", "model", "--json")
        self.assertEqual(err, "")
        self.assertEqual(out.splitlines(), [
            '{"model": "claude-x-5-9", "sessions": 1, "calls": 1, "output": 1000000, "new_input": 1000000, '
            '"cache_read": 0, "cost": 6.0, "first": "2026-12-20", "last": "2026-12-20"}',
            '{"model": "claude-y-4-5-20251001", "sessions": 1, "calls": 1, "output": 1000000, "new_input": 1000000, '
            '"cache_read": 0, "cost": 18.0, "first": "2026-12-20", "last": "2026-12-20"}',
            '{"model": "claude-x-5-10", "sessions": 1, "calls": 1, "output": 1000000, "new_input": 1000000, '
            '"cache_read": 0, "cost": 12.0, "first": "2026-12-20", "last": "2026-12-20"}'])

    def test_doctor_names_models_without_exact_price(self):
        self.write("s1", ["claude-x-5-10"])
        out, _ = self.metrics("--check-prices")
        self.assertEqual(out, "")
        self.write("s2", ["claude-x-5-11", "gpt-5-codex"])
        out, _ = self.metrics("--check-prices")
        self.assertEqual(len(out.splitlines()), 1)
        self.assertIn("claude-x-5-11 (priced as claude-x-5-10)", out)
        self.assertIn("gpt-5-codex (not priced)", out)

    def test_doctor_reads_only_the_tail(self):
        with open(os.path.join(self.project, "s1.jsonl"), "w") as f:
            f.write(line(0, "claude-x-5-11"))
            f.write(json.dumps({"type": "user", "pad": "x" * (300 << 10)}) + "\n")
            f.write(line(1, "claude-x-5-10"))
        self.assertEqual(self.metrics("--check-prices")[0], "")


class SessionReminder(unittest.TestCase):
    def setUp(self):
        self.home = tempfile.mkdtemp(prefix="pact-test-reminder-")
        self.addCleanup(shutil.rmtree, self.home, True)
        self.claude_dir = os.path.join(self.home, ".claude")
        project = os.path.join(self.claude_dir, "projects", "-nowhere")
        os.makedirs(project)
        self.transcript = os.path.join(project, "abc-123.jsonl")
        self.env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": self.home, "PACT_HOME": ROOT,
                    "CLAUDE_CONFIG_DIR": self.claude_dir, "CODEX_HOME": os.path.join(self.home, ".codex"),
                    "XDG_CACHE_HOME": os.path.join(self.home, "cache")}
        row = m.lookup_price(NEVER, REAL)[0]
        self.per_call = row["input"] + row["output"]  # 1M input + 1M output tokens

    def write(self, models, ts="2026-12-20T10:00:00.000Z", mode="w"):
        with open(self.transcript, mode) as f:
            for model in models:
                f.write(line(os.urandom(4).hex(), model, ts=ts))

    def remind(self, script=CLAUDE, hook=None):
        r = subprocess.run([sys.executable, "-I", script, "session-reminder"], env=self.env, cwd=self.home,
                           input=json.dumps(hook or {"session_id": "abc-123", "cwd": self.home}), capture_output=True,
                           text=True, timeout=60)
        return json.loads(r.stdout)["systemMessage"] if r.stdout else ""

    def test_fires_over_limit_on_estimated_model(self):
        n = int(100 // self.per_call)  # the most calls that stay at or under $100
        self.write([NEVER] * n)
        self.assertEqual(self.remind(), "")
        self.write([NEVER], mode="a")
        self.assertIn("/ ~$%.2f —" % ((n + 1) * self.per_call), self.remind())

    def test_not_priced_and_partial(self):
        self.write(["claude-newname-1"])
        self.write(["claude-newname-1"], ts="2026-12-23T10:00:00.000Z", mode="a")  # 72 h: past the age limit
        self.assertIn("/ not priced —", self.remind())
        self.write([NEVER], ts="2026-12-23T11:00:00.000Z", mode="a")
        self.assertIn("/ ~$%.2f partial —" % self.per_call, self.remind())

    def test_codex_not_priced(self):
        day = os.path.join(self.home, ".codex", "sessions", "2026", "12", "20")
        os.makedirs(day)
        path = os.path.join(day, "rollout-2026-12-20T10-00-00-cdx-1.jsonl")
        with open(path, "w") as f:
            f.write(json.dumps({"timestamp": "2026-12-20T10:00:00.000Z", "type": "session_meta",
                                "payload": {"id": "cdx-1", "cwd": "/nowhere"}}) + "\n")
            f.write(json.dumps({"timestamp": "2026-12-20T10:00:00.000Z", "type": "turn_context",
                                "payload": {"model": "gpt-5-codex"}}) + "\n")
            for n, ts in enumerate(("2026-12-20T10:00:01.000Z", "2026-12-23T10:00:00.000Z")):
                usage = {"input_tokens": 1000, "output_tokens": 10}
                total = {"input_tokens": 1000 * (n + 1), "output_tokens": 10 * (n + 1)}
                f.write(json.dumps({"timestamp": ts, "type": "event_msg", "payload": {
                    "type": "token_count", "info": {"last_token_usage": usage, "total_token_usage": total}}}) + "\n")
        out = self.remind(CODEX, {"session_id": "cdx-1", "transcript_path": path, "cwd": self.home})
        self.assertIn("/ not priced —", out)

    def test_old_cache_entries_are_recomputed(self):
        """Entries cached by an earlier rule (unknown models at 0) are not reused."""
        self.addCleanup(setattr, m, "CACHE_DIR", m.CACHE_DIR)
        m.CACHE_DIR = os.path.join(self.home, "cache", "pact", "sessions")
        self.write([NEVER] * 3)
        st = os.stat(m.PRICES)
        key = "%s:%d:%d" % (m.PRICES, st.st_size, int(st.st_mtime))
        tst = os.stat(self.transcript)
        cache = os.path.join(m.CACHE_DIR, hashlib.sha1(self.transcript.encode()).hexdigest() + ".json")
        base = {"path": self.transcript, "inode": tst.st_ino, "prices": key, "offset": tst.st_size, "lines": 3,
                "first": "2026-12-20T10:00:00.000Z", "last": "2026-12-20T10:00:00.000Z", "cost": 0.0,
                "codex": {"session": None, "model": "?", "last_total": None, "start": 0}}
        for old in (dict(base, calls={"a": 0.0, "b": 0.0, "c": 0.0}),  # before issue #48
                    dict(base, rule=2, estimated=False, calls={"a": [0.0, False], "b": [0.0, False]})):
            m.save_cache(cache, old)
            age, cost, shown = m.session_usage([self.transcript], "claude")
            self.assertEqual((round(cost, 2), shown), (3 * self.per_call, "~$%.2f" % (3 * self.per_call)))


if __name__ == "__main__":
    unittest.main()
