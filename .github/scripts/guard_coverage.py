#!/usr/bin/env python3
"""What the default guard covers, in numbers, read from bin/pact-claude.

  python3 .github/scripts/guard_coverage.py         the Markdown table of docs/promises.md
  python3 .github/scripts/guard_coverage.py FILE [SERVER]
      how MCP tool names (one per line, `#` for comments; a bare name is a tool of SERVER) are classified:
      refused, ask, read, or neither (named)

A command counts once by its words, whatever the flags that make it refused (aliases are not counted again),
and only if the guard's own check refuses every example of it. tests/test_guard_coverage.py keeps the docs and this list in step with the guard.
Standard library only.
"""
import fnmatch
import importlib.machinery
import importlib.util
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
GUARD = os.path.join(ROOT, "bin", "pact-claude")

# Push, merge and release commands, per tool. A command counts once by its words, whatever the flags that make
# it refused; each flag form has an example, and every example must be refused.
PUSH_COMMANDS = (
    ("git and `gh`", (("git push", ("git push",)), ("git subtree push", ("git subtree push",)),
                      ("gh pr merge", ("gh pr merge",)), ("gh repo sync", ("gh repo sync",)),
                      ("gh release create", ("gh release create",)), ("gh release upload", ("gh release upload",)),
                      ("gh release edit", ("gh release edit",)), ("gh release delete", ("gh release delete",)))),
    ("`glab`", (("glab mr merge", ("glab mr merge",)), ("glab mr create", ("glab mr create --auto-merge",)),
                ("glab release create", ("glab release create",)), ("glab release upload", ("glab release upload",)),
                ("glab release update", ("glab release update",)), ("glab release delete", ("glab release delete",)),
                ("glab repo mirror", ("glab repo mirror",)), ("glab repo publish", ("glab repo publish",)),
                ("glab api", ("glab api projects/1/merge_requests/1/merge",)))),
    ("`az`", (("az repos pr update", ("az repos pr update --status completed", "az repos pr update --auto-complete true",
                                      "az repos pr update --bypass-policy true")),
              ("az repos pr create", ("az repos pr create --auto-complete true",
                                      "az repos pr create --bypass-policy true")),
              ("az repos ref create", ("az repos ref create",)), ("az repos ref delete", ("az repos ref delete",)),
              ("az repos import create", ("az repos import create",)))),
    ("`tea`", (("tea pulls merge", ("tea pulls merge",)), ("tea releases create", ("tea releases create",)),
               ("tea releases edit", ("tea releases edit",)), ("tea releases delete", ("tea releases delete",)),
               ("tea releases assets create", ("tea releases assets create",)),
               ("tea releases assets delete", ("tea releases assets delete",)),
               ("tea api", ("tea api -X POST repos/o/r/pulls/1/merge",)))),
)
# Other names of the same command, per tool: not counted again.
ALIASES = {
    "glab": {"accept": "merge", "new": "create", "project": "repo"},
    "tea": {"pull": "pulls", "pr": "pulls", "m": "merge", "release": "releases", "r": "releases",
            "asset": "assets", "a": "assets", "c": "create", "rm": "delete", "e": "edit"},
}
COMMIT_COMMANDS = ("git commit", "git am", "git cherry-pick", "git rebase", "git merge", "git revert",
                   "git pull", "git commit-tree")
START, END = "<!-- guard-coverage:start -->", "<!-- guard-coverage:end -->"


def load_guard(path=GUARD):
    loader = importlib.machinery.SourceFileLoader("pact_claude_coverage", path)
    spec = importlib.util.spec_from_loader(loader.name, loader)
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    return module


def expand(pattern):
    """The strings a regex of literals, groups, alternatives, `?` groups, `\\s+` and `\\b` matches; lookarounds
    are dropped. Enough for the guard's command patterns."""
    alts, cur, i = [], [""], 0
    while i < len(pattern):
        c = pattern[i]
        if c == "|":
            alts, cur, i = alts + cur, [""], i + 1
        elif c == "(":
            depth, j = 1, i + 1
            while depth:
                depth += {"(": 1, ")": -1}.get(pattern[j], 0) if pattern[j - 1] != "\\" else 0
                j += 1
            inner = pattern[i + 1:j - 1]
            opts = [] if inner.startswith(("?=", "?!")) else expand(inner[2:] if inner.startswith("?:") else inner)
            if j < len(pattern) and pattern[j] == "?":
                opts, j = opts + [""], j + 1
            cur, i = ([a + b for a in cur for b in opts] if opts else cur), j
        elif pattern.startswith(r"\s+", i):
            cur, i = [a + " " for a in cur], i + 3
        elif pattern.startswith(r"\b", i):
            i += 2
        elif c == "\\":
            cur, i = [a + pattern[i + 1] for a in cur], i + 2
        else:
            cur, i = [a + c for a in cur], i + 1
    return alts + cur


def regex_forms(g):
    """The command forms named by REMOTE_WRITE_RE, COMMIT_RE and OTHER_COMMIT_RE."""
    def tail(rx, after):
        p = rx.pattern
        return p[p.index(after) + len(after):]
    pushes = [a if a.startswith("gh ") else "git" + a for a in expand(tail(g.REMOTE_WRITE_RE, g.GIT_OPTS)[:-1])]
    commits = ["git" + a for a in expand(tail(g.COMMIT_RE, g.GIT_OPTS)) + expand(tail(g.OTHER_COMMIT_RE, g.GIT_OPTS + ")"))]
    return [" ".join(f.split()) for f in pushes], [" ".join(f.split()) for f in commits]


def forge_forms(g):
    """Every word path of FORGE_WRITES, as `tool word word…`."""
    forms = []
    for tool, path, _ in g.FORGE_WRITES:
        paths = [[]]
        for want in path:
            paths = [p + [w] for p in paths for w in ((want,) if isinstance(want, str) else want)]
        forms += [" ".join([tool] + p) for p in paths]
    return forms


def missing_forms(g):
    """Forms of the guard with no canonical command here (aliases resolved)."""
    canonical = [name for _, cmds in PUSH_COMMANDS for name, _ in cmds] + list(COMMIT_COMMANDS)
    pushes, commits = regex_forms(g)
    out = []
    for form in pushes + commits + forge_forms(g):
        words = form.split()
        words = words[:1] + [ALIASES.get(words[0], {}).get(w, w) for w in words[1:]]
        if not any(c.split()[:len(words)] == words for c in canonical):
            out.append(form)
    return out


def unhit_entries(g):
    """FORGE_WRITES entries (path and conditions) that refuse no example of their own: one that no other
    entry refuses."""
    examples = [e for _, cmds in PUSH_COMMANDS for _, ex in cmds for e in ex]
    entries, hits = g.FORGE_WRITES, {}
    try:
        for k, entry in enumerate(entries):
            g.FORGE_WRITES = (entry,)
            hits[k] = {e for e in examples if g.forge_write([e.split()])}
    finally:
        g.FORGE_WRITES = entries
    return [" ".join([entry[0]] + [w if isinstance(w, str) else "|".join(w) for w in entry[1]])
            for k, entry in enumerate(entries)
            if not hits[k] - set().union(*(hits[o] for o in hits if o != k))]


def numbers(g):
    pushes = [(tool, [name for name, ex in cmds if all(g.remote_write(e) for e in ex)])
              for tool, cmds in PUSH_COMMANDS]
    commits = [c for c in COMMIT_COMMANDS if g.COMMIT_RE.search(c) or g.OTHER_COMMIT_RE.search(c)]
    return {"pushes": pushes, "push_total": sum(len(c) for _, c in pushes), "commits": commits,
            "secrets": len(g.SECRET_FILES),
            "mcp_deny": len([d for d in g.USER_DENY if d.startswith("mcp__github__")]),
            "ask": len(g.USER_ASK), "verbs": len(g.WRITE_VERBS), "words": len(g.WRITE_WORDS)}


def table(g):
    n = numbers(g)
    per_tool = ", ".join("%d %s" % (len(c), tool) for tool, c in n["pushes"])
    commits = ", ".join("`%s`" % (c if i == 0 else c[len("git "):]) for i, c in enumerate(n["commits"]))
    rows = [
        ("Push, merge and release commands in a shell", "refused (guard hook)",
         "%d commands: %s" % (n["push_total"], per_tool)),
        ("Commit commands: %s" % commits,
         "in a PACT project, `git commit` checked against the PROFILE's `pact` block; the others need your "
         "approval (refused on Codex)", "%d commands" % len(n["commits"])),
        ("Secret file reads", "refused (deny rules or sandbox, and the guard hook)",
         "%d file patterns" % n["secrets"]),
        ("GitHub MCP tools: file pushes, merge, branch update", "refused (Claude Code deny rules, server named "
         "`github`)", "%d tools" % n["mcp_deny"]),
        ("MCP tools that write to a shared tool", "ask, in every mode (Claude Code)",
         "%d name rules, from %d verbs and %d whole words" % (n["ask"], n["verbs"], n["words"])),
    ]
    return "\n".join(["| Family | Mechanism | Count |", "|---|---|---|"]
                     + ["| %s | %s | %s |" % r for r in rows])


def classify(g, names, server="server"):
    """(refused, ask, read, neither) lists. Refused = in USER_DENY; then the rule of unclassified_mcp_tools in
    bin/pact-claude: ask = matches USER_ASK; read = no match and a word of READ_VERBS. A bare name is read
    as a tool of `server`."""
    written = re.compile("|".join(fnmatch.translate(r) for r in g.USER_ASK))
    refused, ask, read, neither = [], [], [], []
    for name in names:
        full = name if name.startswith("mcp__") else "mcp__%s__%s" % (server, name)
        words = {w.lower() for w in g.WORD_RE.findall(full[len("mcp__"):].split("__", 1)[1])}
        (refused if full in g.USER_DENY else ask if written.match(full) else read if words & g.READ_VERBS
         else neither).append(name)
    return refused, ask, read, neither


def coverage_line(g, path, server="server"):
    with open(path) as f:
        names = [line.strip() for line in f if line.strip() and not line.startswith("#")]
    refused, ask, read, neither = classify(g, names, server)
    return "%d tools: %d refused, %d ask, %d are reads, %d are neither%s" % (
        len(names), len(refused), len(ask), len(read), len(neither), (": " + ", ".join(neither)) if neither else "")


def main():
    g = load_guard()
    if len(sys.argv) > 3:
        sys.exit(__doc__.strip())
    print(coverage_line(g, *sys.argv[1:]) if len(sys.argv) > 1 else table(g))


if __name__ == "__main__":
    main()
