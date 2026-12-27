"""`pact metrics` and the session reminder price every model: exact, estimated from its family, or not priced
(issue #48). Synthetic logs and a synthetic price table, in a temporary HOME; the reminder (which has no
--prices option) uses the real table, with versions that will never exist and expected values read from it.

Run from the repository root: python3 -m unittest discover -s tests -v
"""
import concurrent.futures
import fcntl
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
from unittest import mock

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


def tool_use(n, name, inp, ts="2026-12-20T09:30:00.000Z", cwd="/nowhere"):
    """A Claude Code assistant line that calls a tool (no usage: not a model call of its own)."""
    return json.dumps({"type": "assistant", "timestamp": ts, "cwd": cwd, "message": {
        "id": "tool_%s" % n, "content": [{"type": "tool_use", "name": name, "input": inp}]}}) + "\n"


def codex_rollout(path, sid, cwd, prompts=(), patches=(), parent=None, model="gpt-5-codex", execs=()):
    with open(path, "w") as f:
        meta = {"id": sid, "cwd": cwd}
        if parent:
            meta["parent_thread_id"] = parent
        f.write(json.dumps({"timestamp": "2026-12-20T10:00:00.000Z", "type": "session_meta", "payload": meta}) + "\n")
        f.write(json.dumps({"timestamp": "2026-12-20T10:00:00.000Z", "type": "turn_context",
                            "payload": {"model": model}}) + "\n")
        for text in prompts:
            f.write(json.dumps({"timestamp": "2026-12-20T10:00:00.000Z", "type": "response_item", "payload": {
                "type": "message", "role": "user", "content": [{"type": "input_text", "text": text}]}}) + "\n")
        codes = ["text(await tools.apply_patch(`*** Begin Patch\n*** Add File: %s\n+x\n*** End Patch`))" % patch
                 for patch in patches] + list(execs)
        for code in codes:
            f.write(json.dumps({"timestamp": "2026-12-20T10:00:01.000Z", "type": "response_item", "payload": {
                "type": "custom_tool_call", "name": "exec", "input": code}}) + "\n")
        f.write(json.dumps({"timestamp": "2026-12-20T10:00:02.000Z", "type": "event_msg", "payload": {
            "type": "token_count", "info": {"last_token_usage": {"input_tokens": 1000, "output_tokens": 10},
                                            "total_token_usage": {"input_tokens": 1000, "output_tokens": 10}}}}) + "\n")


class CostFile(unittest.TestCase):
    """`pact metrics --write <folder>` (issue #26): attribution of sessions to work folders, COST.md."""

    def setUp(self):
        self.home = tempfile.mkdtemp(prefix="pact-test-cost-")
        self.addCleanup(shutil.rmtree, self.home, True)
        self.proj = os.path.realpath(os.path.join(self.home, "proj"))
        os.makedirs(self.proj)
        subprocess.run(["git", "init", "-q", self.proj], check=True)
        self.pact = os.path.join(self.proj, ".pact")
        self.x = os.path.join(self.pact, "chantiers", "x")
        self.y = os.path.join(self.pact, "tickets", "y")
        for d in (self.x, self.y):
            os.makedirs(d)
        self.claude = os.path.join(self.home, ".claude", "projects", "-proj")
        os.makedirs(self.claude)
        self.codex = os.path.join(self.home, ".codex", "sessions", "2026", "12", "20")
        os.makedirs(self.codex)
        self.table = os.path.join(self.home, "prices.json")
        with open(self.table, "w") as f:
            json.dump(TABLE, f)

    def session(self, sid, prompts=(), tools=(), models=("claude-x-5-10",), sub_of=None):
        """A Claude Code transcript; `tools` are (name, input) pairs; `sub_of` makes it a sub-agent."""
        folder = os.path.join(self.claude, sub_of, "subagents") if sub_of else self.claude
        os.makedirs(folder, exist_ok=True)
        with open(os.path.join(folder, sid + ".jsonl"), "w") as f:
            for text in prompts:
                f.write(prompt(text).replace('"/nowhere"', json.dumps(self.proj)))
            for n, (name, inp) in enumerate(tools):
                f.write(tool_use("%s-%d" % (sid, n), name, inp, cwd=self.proj))
            for n, model in enumerate(models):
                f.write(line("%s-%d" % (sid, n), model).replace('"/nowhere"', json.dumps(self.proj)))

    def run_metrics(self, *args):
        env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": self.home,
               "CODEX_HOME": os.path.join(self.home, ".codex"), "XDG_CACHE_HOME": os.path.join(self.home, "cache")}
        return subprocess.run([sys.executable, "-I", METRICS, "--logs", os.path.join(self.home, ".claude"),
                               "--prices", self.table] + list(args), env=env, capture_output=True, text=True,
                              timeout=60)

    def write(self, folder=None):
        r = self.run_metrics("--write", folder or self.x)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout

    def text(self, folder=None):
        with open(os.path.join(folder or self.x, "COST.md"), encoding="utf-8") as f:
            return f.read()

    def rows(self, folder=None):
        return {(r["Session"], r["Model"]): r for r in m.read_rows(os.path.join(folder or self.x, "COST.md"))}

    def ignore_cost(self):
        with open(os.path.join(self.proj, ".gitignore"), "w") as f:
            f.write(".pact/\n")

    def stop(self, sid, script=CLAUDE, git_env=None, **extra):
        env = dict(PATH=os.environ["PATH"], HOME=self.home, PACT_HOME=ROOT, **(git_env or {}))
        r = subprocess.run([sys.executable, "-I", script, "session-reminder"], env=env, cwd=self.proj,
                           input=json.dumps(dict({"session_id": sid, "cwd": self.proj}, **extra)), capture_output=True,
                           text=True, timeout=10)
        self.assertEqual((r.returncode, r.stderr), (0, ""))
        return r.stdout

    def test_stop_matches_write_and_preserves_other_sessions(self):
        self.ignore_cost()
        self.table = m.PRICES
        report = "Report file: " + self.x + "/reports/T1-dev.md"
        self.session("one", [report], models=[NEVER])
        self.session("child", sub_of="one")
        self.session("two", [report])
        for sid, parent, prompts in [("a", "b", []), ("b", "root", ["Report file: " + self.y + "/report.md"]),
                                     ("root", None, [report]), ("other", None, [report])]:
            codex_rollout(os.path.join(self.codex, "rollout-" + sid + ".jsonl"), sid, self.proj, prompts, parent=parent)
        with concurrent.futures.ThreadPoolExecutor(2) as pool:
            self.assertEqual(list(pool.map(self.stop, ["one", "two"])), ["", ""])
        self.assertEqual(self.stop("root", CODEX), "")
        self.assertEqual({sid for sid, _ in self.rows()}, {"one", "one/child", "two", "root"})
        self.assertEqual({sid for sid, _ in self.rows(self.y)}, {"a", "b"})
        self.assertIn("not priced", self.text(self.y))
        before = self.text(), self.text(self.y)
        self.stop("root", CODEX)
        self.assertEqual(before, (self.text(), self.text(self.y)))
        os.unlink(os.path.join(self.codex, "rollout-other.jsonl"))
        self.write()
        self.write(self.y)
        self.assertEqual(before, (self.text(), self.text(self.y)))

    def test_stop_refusals(self):
        self.session("one", ["Report file: " + self.x + "/report.md"])
        self.assertEqual(self.stop("one"), "")  # Git does not ignore COST.md
        self.assertEqual(os.listdir(self.x), [])
        path = os.path.join(self.x, "COST.md")
        with open(path, "w") as f:
            f.write("tracked")
        subprocess.run(["git", "-C", self.proj, "add", path], check=True)
        self.ignore_cost()
        self.assertEqual(self.stop("one"), "")
        self.assertEqual(self.text(), "tracked")
        os.unlink(path)
        subprocess.run(["git", "-C", self.proj, "add", "-u"], check=True)
        self.session("none")
        for sid in ("none", "missing", ["invalid"]):
            self.assertEqual(self.stop(sid), "")
        self.assertEqual(os.listdir(self.x), [])
        alias = self.x + "-link"
        os.symlink(self.x, alias)
        self.session("alias", ["Report file: " + alias + "/report.md"])
        self.assertEqual(self.stop("alias"), "")
        self.assertEqual(os.listdir(self.x), [])
        os.symlink(self.table, path)
        self.assertEqual(self.stop("one"), "")
        self.assertTrue(os.path.islink(path))

    def test_stop_git_discovery(self):
        report = "Report file: " + self.x + "/report.md"
        self.session("one", [report])
        self.write()
        before = self.text()
        self.session("two", [report])
        ceiling = {"GIT_CEILING_DIRECTORIES": self.proj}
        self.assertEqual(self.stop("two", git_env=ceiling), "")
        self.assertEqual(self.text(), before)
        self.ignore_cost()
        self.assertEqual(self.stop("two", git_env=ceiling), "")
        self.assertNotEqual(self.text(), before)
        before = self.text()
        git = os.path.join(self.proj, ".git")
        os.rename(git, git + "-saved")
        with open(git, "w") as f:
            f.write("gitdir: missing\n")
        self.session("three", [report])
        self.assertEqual(self.stop("three"), "")
        self.assertEqual(self.text(), before)

    def test_stop_command_ignores_git_dir(self):
        self.ignore_cost()
        other = os.path.join(self.home, "other")
        subprocess.run(["git", "init", "-q", other], check=True)
        target = os.path.join(other, ".pact", "chantiers", "x")
        os.makedirs(target)
        with open(os.path.join(other, ".gitignore"), "w") as f:
            f.write(".pact/\n")
        self.session("one", ["/pact-orchestrator x"])
        self.assertEqual(self.stop("one", git_env={"GIT_DIR": os.path.join(other, ".git")}), "")
        self.assertEqual(os.listdir(target), [])
        self.assertIn(("one", "claude-x-5-10"), self.rows())

    def test_write_refuses_swapped_folder(self):
        def swap(folder, prices):
            os.rename(folder, folder + "-original")
            os.symlink(self.y, folder)
            return [], set(), {}

        with mock.patch.object(m, "folder_rows", swap):
            with self.assertRaises(ValueError):
                m.update_cost_file(self.x, prices=REAL)
        self.assertEqual(os.listdir(self.y), [])

    def test_handwritten_cost_is_preserved(self):
        self.ignore_cost()
        self.session("one", ["Report file: " + self.x + "/report.md"])
        with open(os.path.join(self.x, "COST.md"), "w") as f:
            f.write("My budget")
        self.assertEqual(self.stop("one"), "")
        self.assertEqual(self.text(), "My budget")
        r = self.run_metrics("--write", self.x)
        self.assertEqual(r.returncode, 1)
        self.assertIn("without a generated session table", r.stderr)
        self.assertEqual(self.text(), "My budget")

    def test_stop_during_write_keeps_newer_calls(self):
        self.ignore_cost()
        report = "Report file: " + self.x + "/report.md"
        self.session("one", [report])
        scan = m.folder_rows

        def finish_turn(folder, prices):
            snapshot = scan(folder, prices)
            # The scan must already own the lock when the final calls arrive.
            fd = os.open(folder, os.O_RDONLY)
            try:
                with self.assertRaises(BlockingIOError):
                    fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            finally:
                os.close(fd)
            self.session("one", [report], models=["claude-x-5-10"] * 2)
            pending.append(pool.submit(self.stop, "one"))
            return snapshot

        pending = []
        with concurrent.futures.ThreadPoolExecutor(1) as pool, mock.patch.object(m, "folder_rows", finish_turn), \
                mock.patch.object(m, "CLAUDE_PROJECTS", [os.path.dirname(self.claude)]), \
                mock.patch.object(m, "CODEX_SESSIONS", self.codex), mock.patch("builtins.print"):
            m.write_cost(self.x, REAL)
            self.assertEqual(pending[0].result(), "")
        self.assertEqual(self.rows()[("one", "claude-x-5-10")]["Input"], "2000000")

    def test_stop_stalled_read_leaves_time_for_reminder(self):
        self.ignore_cost()
        self.session("one", ["Report file: " + self.x + "/report.md"], models=[NEVER] * 10)
        os.mkfifo(os.path.join(self.x, "COST.md"))
        self.assertIn("/pact-handoff", self.stop("one"))
        self.assertEqual(os.listdir(self.x), ["COST.md"])

    def test_stop_failures_are_independent(self):
        self.ignore_cost()
        self.session("one", ["Report file: " + self.x + "/report.md"], models=[NEVER] * 10)
        fd = os.open(self.x, os.O_RDONLY)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX)
            self.assertIn("/pact-handoff", self.stop("one"))
        finally:
            os.close(fd)
        self.assertEqual(os.listdir(self.x), [])
        if os.geteuid():
            os.chmod(self.x, 0o555)
            try:
                self.assertIn("/pact-handoff", self.stop("one"))
                self.assertEqual(os.listdir(self.x), [])
            finally:
                os.chmod(self.x, 0o755)
        # An invalid cwd breaks the reminder at profile lookup.
        self.assertEqual(self.stop("one", cwd=["invalid"]), "")
        self.assertTrue(self.rows())

    def test_stop_outside_git_and_malformed_log(self):
        folder = os.path.join(self.home, ".pact", "reviews", "r")
        os.makedirs(folder)
        self.session("one", ["Report file: " + folder + "/report.md"])
        self.assertEqual(self.stop("one"), "")
        before = self.text(folder)
        with open(os.path.join(self.claude, "one.jsonl"), "w") as f:
            f.write("not JSON")
        self.assertEqual(self.stop("one"), "")
        self.assertEqual(self.text(folder), before)

    def test_sources_a_b_c_and_none(self):
        self.session("sa", ["Read ~/pact/roles/dev.md."], [("Write", {"file_path": self.x + "/reports/T1-dev.md"})])
        self.session("sb", ["Read ~/pact/roles/reviewer.md.\nReport file: %s/reports/T1-reviewer.md" % self.x])
        self.session("sc", ["<command-name>/pact-orchestrator</command-name>\n<command-args>x</command-args>"])
        self.session("none", ["Read ~/pact/roles/dev.md and %s/STATE.md" % self.x],
                     [("Bash", {"command": "cat > %s/notes.md" % self.x}), ("Read", {"file_path": self.x + "/a"})])
        out = self.write()
        self.assertIn("3 sessions from the logs (a 1, b 1, c 1, parent 0), 0 rows kept", out)
        rows = self.rows()
        self.assertEqual(sorted(s for s, _ in rows), ["sa", "sb", "sc"])
        self.assertEqual([rows[("sa", "claude-x-5-10")][k] for k in ("Agent", "Task", "Role", "Cost (USD)")],
                         ["claude-code", "T1", "dev", "12.00"])
        self.assertEqual([rows[("sb", "claude-x-5-10")][k] for k in ("Task", "Role")], ["T1", "reviewer"])
        self.assertEqual([rows[("sc", "claude-x-5-10")][k] for k in ("Task", "Role")], ["—", "orchestrator"])
        self.assertEqual(rows[("sa", "claude-x-5-10")]["Input"], "1000000")
        self.assertEqual(rows[("sa", "claude-x-5-10")]["First call (UTC)"], "2026-12-20 10:00")
        text = self.text()
        self.assertIn("| Task | dev | orchestrator | reviewer | Total |", text)
        self.assertIn("| T1 | 12.00 |  | 12.00 | 24.00 |", text)
        self.assertIn("| **Total** | 12.00 | 12.00 | 12.00 | 36.00 |", text)
        self.assertNotIn("Read ~/pact", text)

    def test_codex_sources_and_sub_agent(self):
        codex_rollout(os.path.join(self.codex, "rollout-a-cdx-a.jsonl"), "cdx-a", self.proj,
                      ["Read ~/pact/roles/dev.md"], [".pact/tickets/y/reports/T9-dev.md"])
        codex_rollout(os.path.join(self.codex, "rollout-b-cdx-b.jsonl"), "cdx-b", self.proj,
                      ["Report file: %s/reports/T9-reviewer.md" % self.y])
        codex_rollout(os.path.join(self.codex, "rollout-c-cdx-c.jsonl"), "cdx-c", self.proj, parent="cdx-a")
        out = self.write(self.y)
        self.assertIn("3 sessions from the logs (a 1, b 1, c 0, parent 1)", out)
        rows = self.rows(self.y)
        self.assertEqual([rows[("cdx-a", "gpt-5-codex")][k] for k in ("Agent", "Task", "Role", "Cost (USD)")],
                         ["codex", "T9", "dev", "not priced"])
        self.assertEqual(rows[("cdx-b", "gpt-5-codex")]["Role"], "reviewer")
        self.assertEqual(rows[("cdx-c", "gpt-5-codex")]["Task"], "T9")
        self.assertIn("| **Total** | not priced | not priced |", self.text(self.y))

    def test_claude_sub_agent_takes_its_parent_folder(self):
        self.session("p1", ["Report file: %s/reports/T3-dev.md" % self.x])
        self.session("agent-1", ["Check the diff."], sub_of="p1")
        self.session("agent-2", ["Write the study."], [("Write", {"file_path": self.y + "/s.md"})], sub_of="p1")
        self.assertIn("(a 0, b 1, c 0, parent 1)", self.write())
        self.assertEqual(sorted(s for s, _ in self.rows()), ["p1", "p1/agent-1"])
        self.assertEqual(self.rows()[("p1/agent-1", "claude-x-5-10")]["Task"], "T3")

    def test_several_folders_go_to_the_first(self):
        self.session("s1", tools=[("Edit", {"file_path": self.y + "/SPEC.md"}),
                                  ("Write", {"file_path": self.x + "/reports/T1-dev.md"}),
                                  ("Write", {"file_path": self.x + "/b.md"})])
        self.write()
        self.write(self.y)
        self.assertEqual(self.rows(), {})
        row = self.rows(self.y)[("s1", "claude-x-5-10")]
        self.assertEqual((row["Also wrote to"], row["Task"]), ("chantiers/x", "—"))

    def test_second_run_changes_nothing_and_rows_survive_their_logs(self):
        self.session("s1", tools=[("Write", {"file_path": self.x + "/reports/T1-dev.md"})])
        self.session("s2", tools=[("Write", {"file_path": self.x + "/reports/T2-dev.md"})], models=["gpt-5-codex"])
        self.write()
        first = self.text()
        self.write()
        self.assertEqual(self.text(), first)
        os.remove(os.path.join(self.claude, "s1.jsonl"))
        self.assertIn("1 rows kept", self.write())
        self.assertEqual(self.text(), first)
        self.assertIn("| T2 | not priced | not priced |", first)
        self.assertIn("| **Total** | 12.00 partial | 12.00 partial |", first)

    def test_parallel_writers_lose_no_row(self):
        code = ("import importlib.machinery,importlib.util,sys\n"
                "l=importlib.machinery.SourceFileLoader('pm',sys.argv[1]);mod=importlib.util.module_from_spec("
                "importlib.util.spec_from_loader('pm',l));l.exec_module(mod)\n"
                "for i in range(20):\n"
                "  s='%s-%d'%(sys.argv[3],i)\n"
                "  r=dict(zip(mod.SESSION_COLS,[s,'claude-code','T1','dev','m','t','t','1','0','0','0','1','1.00','—']))\n"
                "  mod.update_cost_file(sys.argv[2],[r],{s})\n")
        procs = [subprocess.Popen([sys.executable, "-I", "-c", code, METRICS, self.x, "w%d" % n]) for n in range(4)]
        self.assertEqual([p.wait(timeout=60) for p in procs], [0] * 4)
        self.assertEqual(len(self.rows()), 80)
        self.assertEqual(os.listdir(self.x), ["COST.md"])

    def test_refused_folders(self):
        link = os.path.join(self.pact, "chantiers", "link")
        os.symlink(self.home, link)
        outside = os.path.join(self.pact, "chantiers", "z")
        os.makedirs(outside)
        target = os.path.join(self.home, "elsewhere.md")
        os.symlink(target, os.path.join(outside, "COST.md"))
        for folder in (self.pact, os.path.join(self.pact, "chantiers"), self.proj, link,
                       os.path.join(self.pact, "notes", "x"), outside):
            r = self.run_metrics("--write", folder)
            self.assertEqual(r.returncode, 1, folder)
            self.assertIn("pact metrics:", r.stderr)
        self.assertFalse(os.path.lexists(target))
        self.assertEqual(os.listdir(outside), ["COST.md"])
        self.assertEqual(self.run_metrics("--write", self.x, "--json").returncode, 1)

    def test_intermediate_symlink_refused_and_symlink_above_allowed(self):
        other = os.path.join(self.home, "other", ".pact", "chantiers", "z")
        os.makedirs(other)
        alias = os.path.join(self.home, "alias", ".pact")
        os.makedirs(alias)
        os.symlink(os.path.dirname(other), os.path.join(alias, "chantiers"))
        r = self.run_metrics("--write", os.path.join(alias, "chantiers", "z"))
        self.assertEqual(r.returncode, 1)
        self.assertEqual(os.listdir(other), [])
        os.symlink(os.path.join(self.home, "other", ".pact"), os.path.join(self.home, "alias2"))
        self.assertEqual(self.run_metrics("--write", os.path.join(self.home, "alias2", "chantiers", "z")).returncode, 1)
        above = os.path.join(self.home, "above")
        os.symlink(self.proj, above)
        self.session("s1", tools=[("Write", {"file_path": self.x + "/reports/T1-dev.md"})])
        self.assertIn("1 sessions from the logs", self.write(os.path.join(above, ".pact", "chantiers", "x")))
        self.assertEqual(list(self.rows()), [("s1", "claude-x-5-10")])

    def test_fractional_costs_add_up_to_the_cent(self):
        for n in range(3):  # 2000 input tokens at $2 per million: $0.004 each, $0.012 in all
            with open(os.path.join(self.claude, "f%d.jsonl" % n), "w") as f:
                f.write(tool_use("f%d" % n, "Write", {"file_path": self.x + "/reports/T1-dev.md"}, cwd=self.proj))
                f.write(line("f%d" % n, "claude-x-5-10", out=0).replace('"/nowhere"', json.dumps(self.proj))
                        .replace('"input_tokens": 1000000', '"input_tokens": 2000'))
        self.write()
        self.assertEqual(self.rows()[("f0", "claude-x-5-10")]["Cost (USD)"], "0.004")
        ref = json.loads(self.run_metrics("--by", "agent", "--json").stdout)["cost"]
        self.assertEqual(("%.2f" % ref, ref), ("0.01", 0.012))
        self.assertIn("| **Total** | 0.01 | 0.01 |", self.text())
        os.remove(os.path.join(self.claude, "f0.jsonl"))
        self.assertIn("1 rows kept", self.write())
        self.assertIn("| **Total** | 0.01 | 0.01 |", self.text())

    def test_codex_exec_counts_only_real_apply_patch(self):
        shell = ("text(await tools.exec_command({cmd: \"printf '*** Begin Patch\\n*** Add File: %s/a.md\\n'\"}))"
                 % self.x)
        real = ("const patch = \"*** Begin Patch\\n*** Add File: %s/reports/T5-dev.md\\n+x\\n*** End Patch\";\n"
                "text(await tools.apply_patch(patch))" % self.y)
        codex_rollout(os.path.join(self.codex, "rollout-a-cdx-s.jsonl"), "cdx-s", self.proj, execs=[shell])
        codex_rollout(os.path.join(self.codex, "rollout-b-cdx-r.jsonl"), "cdx-r", self.proj, execs=[shell, real])
        self.write()
        self.assertEqual(self.rows(), {})
        self.write(self.y)
        self.assertEqual(self.rows(self.y)[("cdx-r", "gpt-5-codex")]["Task"], "T5")

    def test_codex_printed_call_and_patch_through_a_variable(self):
        """A call through a variable reads every patch header before it (round 3): a reassigned variable gives its
        first header's folder and names the other; an arrow parameter or a property write in between changes nothing."""
        printed = ("text(await tools.exec_command({cmd: \"echo 'tools.apply_patch(*** Begin Patch\\n*** Add File: "
                   "%s/a.md\\n*** End Patch)'\"}))" % self.y)
        reassigned = ("let p = \"*** Begin Patch\\n*** Add File: %s/a.md\\n+x\\n*** End Patch\";\n"
                      "p = \"*** Begin Patch\\n*** Add File: %s/b.md\\n+x\\n*** End Patch\";\n"
                      "text(await tools.apply_patch(p))" % (self.y, self.x))
        patch = "const p = \"*** Begin Patch\\n*** Add File: %s/reports/T8-dev.md\\n+x\\n*** End Patch\";\n" % self.x
        arrow = patch + "const f = p => p;\ntext(await tools.apply_patch(p))"
        prop = patch + "const obj = {}; obj.p = 5;\ntext(await tools.apply_patch(p))"
        codex_rollout(os.path.join(self.codex, "rollout-a-cdx-p.jsonl"), "cdx-p", self.proj, execs=[printed])
        codex_rollout(os.path.join(self.codex, "rollout-b-cdx-v.jsonl"), "cdx-v", self.proj, execs=[reassigned])
        codex_rollout(os.path.join(self.codex, "rollout-c-cdx-a.jsonl"), "cdx-a", self.proj, execs=[arrow])
        codex_rollout(os.path.join(self.codex, "rollout-d-cdx-o.jsonl"), "cdx-o", self.proj, execs=[prop])
        self.write()
        self.assertEqual(sorted(s for s, _ in self.rows()), ["cdx-a", "cdx-o"])
        self.assertEqual(self.rows()[("cdx-a", "gpt-5-codex")]["Task"], "T8")
        self.write(self.y)
        self.assertEqual(sorted(s for s, _ in self.rows(self.y)), ["cdx-v"])
        self.assertEqual(self.rows(self.y)[("cdx-v", "gpt-5-codex")]["Also wrote to"], "chantiers/x")

    def test_three_generations_any_order(self):
        # The grandchild's rollout is the oldest file: scanned first.
        codex_rollout(os.path.join(self.codex, "rollout-1-g.jsonl"), "cdx-g", self.proj, parent="cdx-c")
        codex_rollout(os.path.join(self.codex, "rollout-2-c.jsonl"), "cdx-c", self.proj, parent="cdx-r")
        codex_rollout(os.path.join(self.codex, "rollout-3-r.jsonl"), "cdx-r", self.proj,
                      ["<command-name>/pact-orchestrator</command-name> <command-args>x</command-args>"])
        codex_rollout(os.path.join(self.codex, "rollout-4-loop.jsonl"), "cdx-l1", self.proj, parent="cdx-l2")
        codex_rollout(os.path.join(self.codex, "rollout-5-loop.jsonl"), "cdx-l2", self.proj, parent="cdx-l1")
        self.assertIn("3 sessions from the logs (a 0, b 0, c 1, parent 2)", self.write())
        self.assertEqual(sorted(s for s, _ in self.rows()), ["cdx-c", "cdx-g", "cdx-r"])

    def test_parent_log_gone_keeps_the_sub_agent_row(self):
        parent = os.path.join(self.codex, "rollout-1-p.jsonl")
        codex_rollout(parent, "cdx-p", self.proj, ["Report file: %s/reports/T7-dev.md" % self.x])
        codex_rollout(os.path.join(self.codex, "rollout-2-k.jsonl"), "cdx-k", self.proj, parent="cdx-p")
        self.session("s1", tools=[("Write", {"file_path": self.x + "/reports/T1-dev.md"})])
        self.write()
        first = self.text()
        self.assertEqual(sorted(s for s, _ in self.rows()), ["cdx-k", "cdx-p", "s1"])
        os.remove(parent)
        self.assertIn("2 rows kept", self.write())
        self.assertEqual(self.text(), first)
        self.session("s1", tools=[("Write", {"file_path": self.y + "/a.md"})])  # now known to work elsewhere
        self.write()
        self.assertEqual(sorted(s for s, _ in self.rows()), ["cdx-k", "cdx-p"])

    def test_write_refuses_by(self):
        for by in ("role", ""):
            r = self.run_metrics("--write", self.x, "--by", by)
            self.assertEqual(r.returncode, 1, by)
            self.assertIn("--write takes only", r.stderr)
            self.assertEqual(os.listdir(self.x), [])

    def test_totals_equal_pact_metrics(self):
        self.session("s1", tools=[("Write", {"file_path": self.x + "/reports/T1-dev.md"})],
                     models=["claude-x-5-10", "claude-x-5-11", "gpt-5-codex"])
        self.session("agent-1", ["Review."], sub_of="s1", models=["claude-y-4-5"])
        self.write()
        rows = self.rows().values()
        r = self.run_metrics("--by", "session", "--json")
        ref = json.loads(r.stdout)
        self.assertAlmostEqual(sum(m.cost_parts(x["Cost (USD)"])[0] for x in rows), ref["cost"])
        self.assertEqual(sum(int(x["Output"]) for x in rows), ref["output"])
        self.assertEqual(sum(int(x["Input"]) + int(x["Cache write 5m"]) + int(x["Cache write 1h"]) for x in rows),
                         ref["new_input"])


if __name__ == "__main__":
    unittest.main()
