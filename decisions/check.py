#!/usr/bin/env python3
"""Decision-traced development: the project graph and its checker.

The graph has three kinds of node:
  Decision  decisions/D###-slug.md        an approach. Needs Samuel's yes before code.
  Task      decisions/tasks/T###-slug.md  what to build under a decision, and the
                                          named tests that prove it. Written before code.
  Work      decisions/work/W###-slug.md   an agent's report of finished work. It closes
                                          tasks and lists the code files it changed.

    Decision --implements--> Task --closes--> Work

Every node stores the fingerprint of each node it depends on, as it was when the
node was last verified. A fingerprint covers the node's own content and the
fingerprints of everything upstream of it. A work node's fingerprint also covers
its code files and the test files of the tasks it closes. So an edit to any node,
or to any code or test file, makes every node downstream STALE until it is
verified again. Verifying a work node runs its tasks' tests; the machine, not the
agent, writes the result.

Usage (from the repo root):
  python decisions/check.py                    check everything, rewrite GRAPH.md and
                                               decisions/dashboard.html (local, view only)
  python decisions/check.py --no-write         check only
  python decisions/check.py --run-tests        run the tests of every closed task
  python decisions/check.py --verify W001 --by "agent name" --note "what was checked"
  python decisions/check.py --approve D004 --quote "Samuel's exact words"
  python decisions/check.py --new task "title" [--by "agent"]   next free ID, from the template
  python decisions/check.py --claim T001 --by "agent" [--force]  take a task
  python decisions/check.py --trace D004       nodes, commits and code lines linked to D004
  python decisions/check.py --history          git commits that touched or cited each node
  python decisions/check.py --no-write --commit-msg FILE   (used by the commit-msg hook)

Exit code 0 = no problems, 1 = problems found.

Front matter (flat keys; lists and maps as JSON):
  all:        id, title, status, date, depends_on, verified (written by --verify)
  decision:   supersedes, scope, forbid, require, approval, approved_fp (by --approve)
  task:       implements [D###], tests ["tests/test_x.py::TestX::test_y", ...],
              assignee (written by --claim)
  work:       closes [T###], files ["src/x.py", ...], agent,
              test_result and tested_fp (written by --verify)
"""
import datetime
import fnmatch
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEC_DIR = ROOT / "decisions"
SKIP_DIRS = {".git", "decisions", ".githooks", ".github", "node_modules",
             "__pycache__", ".venv", "venv", ".pytest_cache"}
DEFAULT_SCOPE = ["**/*.py", "**/*.yaml", "**/*.yml", "**/*.json", "**/*.toml", "**/*.sh"]
LIVE = {"proposed", "accepted"}
STATUS = {"decision": {"proposed", "accepted", "superseded", "rejected"},
          "task": {"active", "dropped"},
          "work": {"done", "reverted"}}
DEFAULT_STATUS = {"decision": "proposed", "task": "active", "work": "done"}
KIND_BY_PREFIX = {"D": "decision", "T": "task", "W": "work"}
VOLATILE = {"status", "approval", "approved_fp", "verified", "date",
            "test_result", "tested_fp", "assignee"}
FOLDER = {"decision": "", "task": "tasks/", "work": "work/"}
PREFIX = {"decision": "D", "task": "T", "work": "W"}
LIST_KEYS = ("depends_on", "implements", "closes", "supersedes", "scope", "forbid",
             "require", "tests", "files")
ID_RX = re.compile(r"\b[DTW]\d{3}\b")
FREE_PREFIXES = ("decisions/", ".githooks/", ".github/", ".gitattributes", ".gitignore")
LOG_HEADING = "## Verification log"


# ---------- loading ----------

def parse_value(raw):
    raw = raw.strip()
    if raw[:1] in "[{":
        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            if raw.startswith("["):
                inner = raw.strip("[]").strip()
                return [x.strip().strip("'\"") for x in inner.split(",") if x.strip()]
            return {}
    if raw[:1] == '"' and raw[-1:] == '"':
        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            pass
    return raw.strip("'\"")


def split_file(text):
    text = text.replace("\r\n", "\n")
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n?(.*)$", text, re.S)
    return (m.group(1), m.group(2)) if m else (None, text)


def node_paths():
    return (sorted(DEC_DIR.glob("D*.md")) + sorted((DEC_DIR / "tasks").glob("T*.md"))
            + sorted((DEC_DIR / "work").glob("W*.md")))


def load_nodes():
    nodes, errors = {}, []
    for path in node_paths():
        front, body = split_file(path.read_text(encoding="utf-8"))
        if front is None:
            errors.append(f"{path.name}: missing front matter")
            continue
        meta = {}
        for line in front.splitlines():
            if not line.strip() or line.lstrip().startswith("#") or ":" not in line:
                continue
            key, val = line.split(":", 1)
            meta[key.strip()] = parse_value(val)
        for key in LIST_KEYS:
            v = meta.get(key, [])
            meta[key] = v if isinstance(v, list) else [v] if v else []
        if not isinstance(meta.get("verified"), dict):
            meta["verified"] = {}
        nid = meta.get("id")
        if not nid:
            errors.append(f"{path.name}: missing id")
            continue
        kind = KIND_BY_PREFIX.get(str(nid)[:1])
        if not kind:
            errors.append(f"{path.name}: id {nid} must start with D, T or W")
            continue
        meta["kind"] = kind
        meta.setdefault("status", DEFAULT_STATUS[kind])
        meta["file"] = path.relative_to(DEC_DIR).as_posix()
        meta["path"] = path
        meta["body"] = body
        meta["front"] = front
        if nid in nodes:
            errors.append(f"{path.name}: duplicate id {nid}")
            continue
        nodes[nid] = meta
    return nodes, errors


def deps(n):
    return list(dict.fromkeys(n["depends_on"] + n["implements"] + n["closes"]))


def test_file(test_id):
    return test_id.split("::", 1)[0]


def work_files(n, nodes):
    """Code files of a work node plus the test files of the tasks it closes."""
    files = list(n["files"])
    for t in n["closes"]:
        if t in nodes:
            files += [test_file(x) for x in nodes[t]["tests"]]
    return sorted(set(files))


def work_tests(n, nodes):
    tests = []
    for t in n["closes"]:
        if t in nodes:
            tests += nodes[t]["tests"]
    return list(dict.fromkeys(tests))


# ---------- fingerprints ----------

def files_fp(paths):
    h = hashlib.sha256()
    for rel in sorted(paths):
        p = ROOT / rel
        h.update(rel.encode())
        h.update(p.read_bytes().replace(b"\r\n", b"\n") if p.is_file() else b"<missing>")
    return h.hexdigest()[:10]


def content_fp(n, nodes=None):
    keep = []
    for line in n["front"].splitlines():
        key = line.split(":", 1)[0].strip()
        if ":" in line and key not in VOLATILE:
            keep.append(line.rstrip())
    body = n["body"].split(LOG_HEADING)[0].strip()
    blob = "\n".join(sorted(keep)) + "\n\n" + body
    if n["kind"] == "work" and nodes is not None:
        blob += "\n\nfiles:" + files_fp(work_files(n, nodes))
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()[:10]


def effective_fps(nodes):
    """Merkle fingerprint: own content (and files) plus all upstream fingerprints."""
    memo, active = {}, set()

    def eff(nid):
        if nid in memo:
            return memo[nid]
        if nid in active or nid not in nodes:
            return "missing"
        active.add(nid)
        parts = [content_fp(nodes[nid], nodes)]
        parts += [f"{d}:{eff(d)}" for d in sorted(deps(nodes[nid]))]
        active.discard(nid)
        memo[nid] = hashlib.sha256("|".join(parts).encode()).hexdigest()[:10]
        return memo[nid]

    for nid in nodes:
        eff(nid)
    return memo


def approval_ok(n):
    return (n["kind"] == "decision" and n["status"] == "accepted" and bool(n.get("approval"))
            and n.get("approved_fp") == content_fp(n))


def stale_deps(nid, nodes, eff):
    n = nodes[nid]
    return [d for d in deps(n) if d in nodes and n["verified"].get(d) != eff[d]]


def files_changed(nid, nodes):
    n = nodes[nid]
    return n["kind"] == "work" and n["status"] == "done" and \
        n.get("tested_fp") != files_fp(work_files(n, nodes))


def is_stale(nid, nodes, eff):
    return bool(stale_deps(nid, nodes, eff)) or files_changed(nid, nodes)


# ---------- tests ----------

def test_defined(test_id):
    """True if the test file exists and defines every name in the id."""
    parts = test_id.split("::")
    p = ROOT / parts[0]
    if not p.is_file():
        return False
    text = p.read_text(encoding="utf-8", errors="ignore")
    return all(re.search(rf"^\s*(def|class)\s+{re.escape(name)}\b", text, re.M)
               for name in parts[1:])


_PYTEST = None


def have_pytest():
    global _PYTEST
    if _PYTEST is None:
        r = subprocess.run([sys.executable, "-c", "import pytest"], capture_output=True)
        _PYTEST = r.returncode == 0
    return _PYTEST


def run_ids(test_ids, use_pytest):
    if use_pytest:
        cmd = [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", *test_ids]
    else:
        names = []
        for test_id in test_ids:
            parts = test_id.split("::")
            module = parts[0][:-3].replace("/", ".") if parts[0].endswith(".py") else parts[0]
            names.append(".".join([module] + parts[1:]))
        cmd = [sys.executable, "-m", "unittest", *names]
    r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True,
                       encoding="utf-8", errors="ignore", timeout=900)
    return r.returncode == 0, (r.stdout + r.stderr).strip()


def run_tests(test_ids):
    """Run each test id. Returns (passed, total, runner, failures)."""
    use_pytest = have_pytest()
    runner = "pytest" if use_pytest else "unittest"
    failures = [(t, "test not found") for t in test_ids if not test_defined(t)]
    found = [t for t in test_ids if test_defined(t)]
    if found:
        ok, _ = run_ids(found, use_pytest)
        if not ok:  # run one by one to name the failures
            for t in found:
                ok_one, out = run_ids([t], use_pytest)
                if not ok_one:
                    failures.append((t, out[-800:]))
    return len(test_ids) - len(failures), len(test_ids), runner, failures


# ---------- checks ----------

def check_graph(nodes):
    errors = []
    eff = effective_fps(nodes)
    for nid, n in nodes.items():
        kind = n["kind"]
        if n["status"] not in STATUS[kind]:
            errors.append(f"{nid}: unknown status '{n['status']}' for a {kind}")
        for ref in deps(n) + n["supersedes"]:
            if ref not in nodes:
                errors.append(f"{nid}: refers to unknown node {ref}")
        if kind == "decision":
            errors += check_decision(nid, n, nodes)
        elif kind == "task":
            errors += check_task(nid, n, nodes)
        else:
            errors += check_work(nid, n, nodes)
        for d in stale_deps(nid, nodes, eff):
            if d not in n["verified"]:
                errors.append(f"STALE {nid}: never verified against {d}. "
                              f"Check {nid} against {d}, then run --verify {nid}.")
            else:
                errors.append(f"STALE {nid}: {d} changed since {nid} was last verified. "
                              f"Re-check {nid}, then run --verify {nid}.")
        if files_changed(nid, nodes):
            errors.append(f"STALE {nid}: its code or test files changed since it was last "
                          f"verified. Re-check {nid}, then run --verify {nid}.")
    errors += find_cycles(nodes)
    return errors


def check_decision(nid, n, nodes):
    errors = []
    if n["implements"] or n["closes"] or n["tests"] or n["files"]:
        errors.append(f"{nid}: a decision cannot have implements, closes, tests or files")
    for d in n["depends_on"]:
        if d in nodes and nodes[d]["kind"] != "decision":
            errors.append(f"{nid}: a decision can only depend on decisions, not {d}")
    if n["status"] == "accepted" and not n.get("approval"):
        errors.append(f"{nid}: accepted without Samuel's approval quote")
    elif n["status"] == "accepted" and not approval_ok(n):
        errors.append(f"{nid}: edited after approval. It counts as proposed until "
                      f"Samuel says yes again (then run --approve {nid}).")
    if n["status"] in LIVE:
        for d in n["depends_on"]:
            if d in nodes and nodes[d]["status"] not in LIVE:
                errors.append(f"{nid}: depends on {d}, which is "
                              f"{nodes[d]['status']}. Revisit {nid}.")
    for old in n["supersedes"]:
        if old in nodes and nodes[old]["status"] != "superseded":
            errors.append(f"{nid}: supersedes {old}, but {old} is not marked superseded")
    return errors


def check_task(nid, n, nodes):
    errors = []
    if n["supersedes"] or n["closes"] or n["files"]:
        errors.append(f"{nid}: a task cannot have supersedes, closes or files")
    for d in n["depends_on"]:
        if d in nodes and nodes[d]["kind"] != "task":
            errors.append(f"{nid}: a task can only depend on tasks, not {d}. "
                          f"Use implements for decisions.")
    if n["status"] == "dropped":
        return errors
    if not n["tests"]:
        errors.append(f"{nid}: a task must name at least one test")
    for t in n["tests"]:
        if "::" not in t:
            errors.append(f"{nid}: test '{t}' must look like path/test_x.py::TestX::test_y")
    if not n["implements"]:
        errors.append(f"{nid}: a task must implement at least one decision")
    for d in n["implements"]:
        if d not in nodes:
            continue
        if nodes[d]["kind"] != "decision":
            errors.append(f"{nid}: implements {d}, which is not a decision")
        elif nodes[d]["status"] in ("superseded", "rejected"):
            errors.append(f"{nid}: implements {d}, which is {nodes[d]['status']}. "
                          f"Review the task, then re-point it or drop it.")
        elif not approval_ok(nodes[d]):
            errors.append(f"{nid}: implements {d}, which has no valid approval from Samuel. "
                          f"No task or code until Samuel says yes.")
    return errors


def check_work(nid, n, nodes):
    errors = []
    if n["supersedes"] or n["implements"] or n["tests"]:
        errors.append(f"{nid}: work cannot have supersedes, implements or tests. "
                      f"Close a task instead; the task holds the decisions and tests.")
    for d in n["depends_on"]:
        if d in nodes and nodes[d]["kind"] != "work":
            errors.append(f"{nid}: work can only depend on work, not {d}")
        elif d in nodes and nodes[d]["status"] != "done" and n["status"] == "done":
            errors.append(f"{nid}: depends on {d}, which is reverted")
    if n["status"] != "done":
        return errors
    if not n["closes"]:
        errors.append(f"{nid}: work must close at least one task")
    if not n["files"]:
        errors.append(f"{nid}: work must list the code files it changed")
    for f in n["files"]:
        if not (ROOT / f).is_file():
            errors.append(f"{nid}: listed file {f} does not exist")
    for t in n["closes"]:
        if t not in nodes:
            continue
        if nodes[t]["kind"] != "task":
            errors.append(f"{nid}: closes {t}, which is not a task")
            continue
        if nodes[t]["status"] == "dropped":
            errors.append(f"{nid}: closes {t}, which is dropped. Revert the work or re-open "
                          f"the task.")
        for test in nodes[t]["tests"]:
            if not test_defined(test):
                errors.append(f"{nid}: test {test} of {t} does not exist")
    if not str(n.get("test_result", "")).strip():
        errors.append(f"{nid}: no test result. Run --verify {nid}; it runs the tests.")
    return errors


def find_cycles(nodes):
    errors, state = [], {}

    def visit(n, stack):
        state[n] = 1
        for m in deps(nodes[n]):
            if m not in nodes:
                continue
            if state.get(m) == 1:
                errors.append("cycle: " + " -> ".join(stack + [n, m]))
            elif not state.get(m):
                visit(m, stack + [n])
        state[n] = 2

    for n in nodes:
        if not state.get(n):
            visit(n, [])
    return errors


def files_in_scope(patterns):
    out = []
    for p in ROOT.rglob("*"):
        if not p.is_file() or any(part in SKIP_DIRS for part in p.relative_to(ROOT).parts):
            continue
        rel = p.relative_to(ROOT).as_posix()
        if any(fnmatch.fnmatch(rel, pat) or fnmatch.fnmatch(rel, pat.replace("**/", ""))
               for pat in patterns):
            out.append((rel, p))
    return out


def check_code(nodes):
    errors, notes = [], []
    for nid, d in nodes.items():
        if d["kind"] != "decision" or d["status"] not in LIVE:
            continue
        if not (d["forbid"] or d["require"]):
            continue
        files = files_in_scope(d["scope"] or DEFAULT_SCOPE)
        for pat in d["forbid"]:
            rx = re.compile(pat)
            for rel, p in files:
                for i, line in enumerate(
                        p.read_text(encoding="utf-8", errors="ignore").splitlines(), 1):
                    if rx.search(line):
                        errors.append(f"{rel}:{i} violates {nid} ({d.get('title', '')}): "
                                      f"matches forbidden /{pat}/")
        for pat in d["require"]:
            rx = re.compile(pat)
            if not files:
                notes.append(f"{nid}: require /{pat}/ not checked yet (no files in scope)")
                continue
            if not any(rx.search(p.read_text(encoding="utf-8", errors="ignore"))
                       for _, p in files):
                errors.append(f"{nid} ({d.get('title', '')}): required /{pat}/ "
                              f"not found in scope {d['scope'] or DEFAULT_SCOPE}")
    return errors, notes


# ---------- writing ----------

def set_fields(path, updates):
    text = path.read_text(encoding="utf-8").replace("\r\n", "\n")
    front, body = split_file(text)
    lines = front.splitlines()
    for key, value in updates.items():
        shown = value if key == "status" else json.dumps(value, ensure_ascii=False)
        line = f"{key}: {shown}"
        for i, old in enumerate(lines):
            if old.split(":", 1)[0].strip() == key:
                lines[i] = line
                break
        else:
            lines.append(line)
    path.write_text("---\n" + "\n".join(lines) + "\n---\n\n" + body.lstrip("\n"),
                    encoding="utf-8")


def append_log(path, entry):
    text = path.read_text(encoding="utf-8").replace("\r\n", "\n").rstrip("\n")
    if LOG_HEADING not in text:
        text += f"\n\n{LOG_HEADING}\n"
    path.write_text(text + "\n" + entry + "\n", encoding="utf-8")


def today():
    return datetime.date.today().isoformat()


def cmd_verify(nid, by, note):
    nodes, errors = load_nodes()
    if errors or nid not in nodes:
        print("\n".join(errors) or f"unknown node {nid}")
        return 1
    if not by or not note:
        print("--verify needs --by \"who\" and --note \"what you checked\"")
        return 1
    n = nodes[nid]
    eff = effective_fps(nodes)
    blockers = []
    for d in deps(n):
        if d not in nodes:
            blockers.append(f"{d} does not exist")
        elif is_stale(d, nodes, eff):
            blockers.append(f"{d} is stale. Verify {d} first.")
        elif nodes[d]["kind"] == "decision" and nodes[d]["status"] == "accepted" \
                and not approval_ok(nodes[d]):
            blockers.append(f"{d} was edited after approval. Samuel must approve it again.")
    if n["kind"] == "work" and n["status"] == "done":
        missing = [f for f in n["files"] if not (ROOT / f).is_file()]
        blockers += [f"listed file {f} does not exist" for f in missing]
        if not n["closes"]:
            blockers.append("work closes no task, so there are no tests to run")
    if blockers:
        print(f"Cannot verify {nid}:\n  " + "\n  ".join(blockers))
        return 1
    updates = {"verified": {d: eff[d] for d in deps(n)}}
    result = ""
    if n["kind"] == "work" and n["status"] == "done":
        tests = work_tests(n, nodes)
        passed, total, runner, failures = run_tests(tests)
        if failures or total == 0:
            print(f"Cannot verify {nid}: {passed}/{total} tests pass.")
            for t, out in failures:
                print(f"  FAILED {t}\n    " + out.replace("\n", "\n    "))
            return 1
        result = f"{passed}/{total} pass ({runner})"
        updates["test_result"] = result
        updates["tested_fp"] = files_fp(work_files(n, nodes))
    set_fields(n["path"], updates)
    against = ", ".join(f"{d}@{v[:6]}" for d, v in updates["verified"].items()) \
        or "no dependencies"
    tail = f"; tests {result}" if result else ""
    append_log(n["path"], f"- {today()} by {by}: {note} (against {against}{tail})")
    print(f"{nid} verified against {against}{tail}.")
    return 0


def cmd_approve(nid, quote):
    nodes, errors = load_nodes()
    if errors or nid not in nodes:
        print("\n".join(errors) or f"unknown node {nid}")
        return 1
    n = nodes[nid]
    if n["kind"] != "decision":
        print(f"{nid} is a {n['kind']} node. Only decisions are approved.")
        return 1
    if not quote:
        print("--approve needs --quote with Samuel's exact words")
        return 1
    set_fields(n["path"], {"status": "accepted", "approval": quote,
                           "approved_fp": content_fp(n)})
    append_log(n["path"], f"- {today()} approved by Samuel: \"{quote}\"")
    print(f"{nid} accepted.")
    return 0


def known_ids():
    """IDs in the local graph and in every branch git knows, local and fetched."""
    ids = {p.name.split("-")[0] for p in node_paths()}
    refs = git("for-each-ref", "--format=%(refname)", "refs/heads", "refs/remotes").split()
    for ref in refs:
        for f in git("ls-tree", "-r", "--name-only", ref, "decisions/").splitlines():
            m = re.match(r"^[DTW]\d{3}", Path(f).name)
            if m:
                ids.add(m.group(0))
    return ids


def slug(title):
    return re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")[:40] or "node"


def cmd_new(kind, title, by):
    if kind not in PREFIX or not title:
        print('usage: --new decision|task|work "title" [--by "agent"]')
        return 1
    prefix = PREFIX[kind]
    used = [int(i[1:]) for i in known_ids() if i.startswith(prefix)]
    nid = f"{prefix}{(max(used) if used else 0) + 1:03d}"
    template = DEC_DIR / f"TEMPLATE-{kind}.md"
    if not template.is_file():
        print(f"missing {template}")
        return 1
    text = template.read_text(encoding="utf-8").replace("\r\n", "\n")
    text = re.sub(r"^id: .*$", f"id: {nid}", text, count=1, flags=re.M)
    text = re.sub(r"^title: .*$", f"title: {title}", text, count=1, flags=re.M)
    text = re.sub(r"^date: .*$", f"date: {today()}", text, count=1, flags=re.M)
    if kind == "work" and by:
        text = re.sub(r"^agent: .*$", f"agent: {by}", text, count=1, flags=re.M)
    path = DEC_DIR / FOLDER[kind] / f"{nid}-{slug(title)}.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    print(f"{nid} created: {path.relative_to(ROOT).as_posix()}")
    return 0


def cmd_claim(nid, by, force):
    nodes, errors = load_nodes()
    if errors or nid not in nodes:
        print("\n".join(errors) or f"unknown node {nid}")
        return 1
    n = nodes[nid]
    if n["kind"] != "task":
        print(f"{nid} is a {n['kind']}. Only tasks are claimed.")
        return 1
    if not by:
        print("--claim needs --by \"agent name\"")
        return 1
    if n["status"] != "active" or closed_by(nid, nodes):
        print(f"{nid} is {n['status']} or already closed. Write a new task instead.")
        return 1
    holder = str(n.get("assignee", "")).strip()
    if holder and holder != by and not force:
        print(f"{nid} is claimed by {holder}. Ask them, or Samuel, before using --force.")
        return 1
    set_fields(n["path"], {"assignee": by})
    note = f" (taken over from {holder})" if holder and holder != by else ""
    append_log(n["path"], f"- {today()} claimed by {by}{note}")
    print(f"{nid} claimed by {by}{note}.")
    return 0


def cmd_run_tests():
    nodes, _ = load_nodes()
    tests = []
    for n in nodes.values():
        if n["kind"] == "work" and n["status"] == "done":
            tests += work_tests(n, nodes)
    tests = list(dict.fromkeys(tests))
    if not tests:
        print("No closed tasks, so no task tests to run.")
        return 0
    passed, total, runner, failures = run_tests(tests)
    for t, out in failures:
        print(f"FAILED {t}\n    " + out.replace("\n", "\n    "))
    print(f"Task tests: {passed}/{total} pass ({runner}).")
    return 0 if not failures else 1


# ---------- reporting ----------

def git(*args):
    r = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True,
                       encoding="utf-8", errors="ignore")
    return r.stdout


def node_state(nid, nodes, eff):
    n = nodes[nid]
    if is_stale(nid, nodes, eff):
        return "STALE"
    if n["kind"] == "decision" and n["status"] == "accepted" and not approval_ok(n):
        return "needs approval"
    return "ok"


def closed_by(tid, nodes):
    return [w for w, n in nodes.items()
            if n["kind"] == "work" and n["status"] == "done" and tid in n["closes"]]


def cell(text):
    return str(text).replace("|", "/")


def render_graph(nodes):
    eff = effective_fps(nodes)
    style = {"accepted": ":::acc", "proposed": ":::prop", "superseded": ":::old",
             "rejected": ":::old", "active": ":::task", "dropped": ":::old",
             "done": ":::work", "reverted": ":::old"}
    lines = ["# Project graph", "",
             "Generated by `python decisions/check.py`. Do not edit by hand.", "",
             "Decision (approach, needs Samuel's yes) → Task (goal and named tests) → "
             "Work (code, closes the task).", "",
             "Green: accepted decision. Yellow: proposed decision. Purple: task. Blue: work. "
             "Grey: superseded, rejected, dropped or reverted. "
             "Red: stale, must be verified again.", "",
             "```mermaid", "graph TD"]
    for nid, n in nodes.items():
        title = str(n.get("title", "")).replace('"', "'")
        cls = ":::stale" if node_state(nid, nodes, eff) != "ok" else style.get(n["status"], "")
        lines.append(f'  {nid}["{nid}: {title}"]{cls}')
    for nid, n in nodes.items():
        for d in n["depends_on"]:
            lines.append(f"  {d} --> {nid}")
        for d in n["implements"]:
            lines.append(f"  {d} == implements ==> {nid}")
        for t in n["closes"]:
            lines.append(f"  {t} == closed by ==> {nid}")
        for old in n["supersedes"]:
            lines.append(f"  {nid} -. supersedes .-> {old}")
    lines += ["  classDef acc fill:#d4f4dd,stroke:#2a7;",
              "  classDef prop fill:#fff4cc,stroke:#c90;",
              "  classDef task fill:#eadcff,stroke:#73c;",
              "  classDef work fill:#dbe9ff,stroke:#36c;",
              "  classDef stale fill:#ffd6d6,stroke:#c00,stroke-width:2px;",
              "  classDef old fill:#eee,stroke:#999,color:#888;", "```", "",
              "## Nodes", "",
              "| ID | Kind | Title | Status | Depends on | State |",
              "|---|---|---|---|---|---|"]
    for nid, n in nodes.items():
        lines.append(f"| [{nid}]({n['file']}) | {n['kind']} | {cell(n.get('title', ''))} | "
                     f"{n['status']} | {', '.join(deps(n)) or '-'} | "
                     f"{node_state(nid, nodes, eff)} |")
    tasks = [n for n in nodes.values() if n["kind"] == "task"]
    lines += ["", "## Tasks", "",
              "| Task | Implements | Tests | Assignee | Closed by | Status |",
              "|---|---|---|---|---|---|"]
    for n in tasks:
        tests = "<br>".join(f"`{cell(t)}`" for t in n["tests"]) or "-"
        lines.append(f"| [{n['id']}]({n['file']}) {cell(n.get('title', ''))} | "
                     f"{', '.join(n['implements']) or '-'} | {tests} | "
                     f"{cell(n.get('assignee', '')) or 'unclaimed'} | "
                     f"{', '.join(closed_by(n['id'], nodes)) or 'open'} | {n['status']} |")
    if not tasks:
        lines.append("| No tasks yet | | | | | |")
    work = sorted((n for n in nodes.values() if n["kind"] == "work"),
                  key=lambda n: (str(n.get("date", "")), n["id"]))
    lines += ["", "## Work history", "",
              "| Date | Work | Agent | Closes | Files | Tests | Status |",
              "|---|---|---|---|---|---|---|"]
    for n in work:
        files = "<br>".join(f"`{cell(f)}`" for f in n["files"]) or "-"
        lines.append(f"| {n.get('date', '')} | [{n['id']}]({n['file']}) "
                     f"{cell(n.get('title', ''))} | {cell(n.get('agent', ''))} | "
                     f"{', '.join(n['closes']) or '-'} | {files} | "
                     f"{cell(n.get('test_result', '')) or 'not run'} | {n['status']} |")
    if not work:
        lines.append("| - | No work recorded yet | | | | | |")
    events = []
    for nid, n in nodes.items():
        if LOG_HEADING in n["body"]:
            for line in n["body"].split(LOG_HEADING, 1)[1].splitlines():
                m = re.match(r"^- (\d{4}-\d{2}-\d{2}) (.*)$", line.strip())
                if m:
                    events.append((m.group(1), nid, m.group(2)))
    lines += ["", "## Verification and approval log", "", "| Date | Node | Entry |",
              "|---|---|---|"]
    for date, nid, text in sorted(events):
        lines.append(f"| {date} | {nid} | {cell(text)} |")
    if not events:
        lines.append("| - | - | No entries yet |")
    return "\n".join(lines) + "\n"


# ---------- dashboard (local, view only) ----------

def commit_index():
    """Map node ID -> commits whose message cites it. One git call."""
    out = git("log", "--all", "--format=%x1e%h%x1f%ad%x1f%an%x1f%s%x1f%b", "--date=short")
    index = {}
    for rec in out.split("\x1e"):
        parts = rec.split("\x1f")
        if len(parts) < 5:
            continue
        sha, date, author, subject, body = parts[:5]
        for nid in set(ID_RX.findall(subject + "\n" + body)):
            index.setdefault(nid, []).append(
                {"sha": sha, "date": date, "author": author, "subject": subject.strip()})
    return index


def dashboard_data(nodes, commits=None):
    eff = effective_fps(nodes)
    commits = commit_index() if commits is None else commits
    out = []
    for nid, n in nodes.items():
        state = node_state(nid, nodes, eff)
        log = []
        if LOG_HEADING in n["body"]:
            for line in n["body"].split(LOG_HEADING, 1)[1].splitlines():
                m = re.match(r"^- (\d{4}-\d{2}-\d{2}) (.*)$", line.strip())
                if m:
                    log.append({"date": m.group(1), "text": m.group(2)})
        reasons = []
        for d in stale_deps(nid, nodes, eff):
            reasons.append(f"{d} changed since last verify" if d in n["verified"]
                           else f"never verified against {d}")
        if files_changed(nid, nodes):
            reasons.append("code or test files changed since last verify")
        if state == "needs approval":
            reasons.append("edited after Samuel's approval")
        out.append({
            "id": nid, "kind": n["kind"], "title": str(n.get("title", "")),
            "status": n["status"], "state": state, "reasons": reasons,
            "date": str(n.get("date", "")), "file": n["file"],
            "depends_on": n["depends_on"], "implements": n["implements"],
            "closes": n["closes"], "supersedes": n["supersedes"],
            "tests": n["tests"], "files": n["files"],
            "agent": str(n.get("agent", "")), "assignee": str(n.get("assignee", "")),
            "test_result": str(n.get("test_result", "")),
            "approval": str(n.get("approval", "")),
            "closed_by": closed_by(nid, nodes) if n["kind"] == "task" else [],
            "body": n["body"].split(LOG_HEADING)[0].strip(),
            "log": log, "commits": commits.get(nid, []),
        })
    return out


def render_dashboard(nodes, commits=None):
    data = json.dumps(dashboard_data(nodes, commits), ensure_ascii=False)
    data = data.replace("</", "<\\/")
    return DASHBOARD_HTML.replace("/*DATA*/null", data)


def write_dashboard(nodes):
    (DEC_DIR / "dashboard.html").write_text(render_dashboard(nodes), encoding="utf-8")


DASHBOARD_HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Project graph</title>
<style>
:root { --bg:#1e1e1e; --panel:#252526; --panel2:#2d2d30; --ink:#dcddde; --muted:#8a8f98; --line:#33343a;
  --acc:#4caf7d; --prop:#e0b341; --task:#a882ff; --work:#5b9cf2; --stale:#e5534b; --old:#6b6f76; --hl:#ffffff; }
* { box-sizing:border-box; }
html, body { height:100%; }
body { margin:0; font:14px/1.5 -apple-system,"Segoe UI",Inter,system-ui,sans-serif; color:var(--ink); background:var(--bg);
  display:grid; grid-template-columns:minmax(220px,270px) minmax(0,1fr) minmax(260px,340px);
  grid-template-rows:auto minmax(0,1fr) 210px; height:100vh; overflow:hidden; }
header { grid-column:1/4; grid-row:1; display:flex; gap:14px; align-items:center; padding:8px 14px;
  border-bottom:1px solid var(--line); background:var(--panel); flex-wrap:wrap; }
header h1 { font-size:15px; font-weight:600; margin:0 10px 0 0; letter-spacing:.01em; }
header label { color:var(--muted); font-size:12px; display:flex; gap:6px; align-items:center; }
select { font:inherit; font-size:12px; padding:3px 6px; color:var(--ink); background:var(--panel2);
  border:1px solid var(--line); border-radius:5px; }
.legend { display:flex; gap:12px; margin-left:auto; font-size:12px; color:var(--muted); flex-wrap:wrap; }
.legend span::before { content:""; display:inline-block; width:9px; height:9px; border-radius:50%;
  margin-right:5px; vertical-align:0; background:var(--c); }
aside, #detail { overflow:auto; padding:12px 14px; background:var(--panel); min-height:0; }
aside { grid-column:1; grid-row:2/4; border-right:1px solid var(--line); }
#detail { grid-column:3; grid-row:2/4; border-left:1px solid var(--line); }
h2 { font-size:11px; text-transform:uppercase; letter-spacing:.08em; color:var(--muted); margin:16px 0 6px; font-weight:600; }
h2:first-child { margin-top:2px; }
h3 { font-size:15px; margin:0 0 8px; font-weight:600; }
.item { padding:6px 9px; border-radius:6px; cursor:pointer; margin-bottom:4px; display:flex; gap:8px; align-items:flex-start; }
.item:hover { background:var(--panel2); }
.item::before { content:""; flex:none; width:8px; height:8px; margin-top:6px; border-radius:50%; background:var(--c); }
.item b { font-variant-numeric:tabular-nums; font-weight:600; }
.item small { display:block; color:var(--muted); font-size:12px; }
.empty { color:var(--muted); font-style:italic; font-size:13px; }
#graphwrap { grid-column:2; grid-row:2; position:relative; overflow:hidden; min-width:0; min-height:0; background:var(--bg); }
canvas { display:block; width:100%; height:100%; cursor:default; }
canvas.grab { cursor:grab; } canvas.grabbing { cursor:grabbing; } canvas.point { cursor:pointer; }
.hint { position:absolute; left:12px; bottom:8px; font-size:12px; color:var(--muted); pointer-events:none; }
#timeline { grid-column:2; grid-row:3; overflow:auto; background:var(--panel); border-top:1px solid var(--line);
  padding:8px 14px; min-width:0; }
table { border-collapse:collapse; width:100%; font-size:13px; }
th, td { text-align:left; padding:5px 8px; border-bottom:1px solid var(--line); vertical-align:top; }
th { color:var(--muted); font-weight:600; font-size:11px; text-transform:uppercase; letter-spacing:.06em;
  position:sticky; top:0; background:var(--panel); }
tr.click { cursor:pointer; } tr.click:hover { background:var(--panel2); }
.pill { display:inline-block; padding:1px 9px; border-radius:10px; font-size:12px; color:#111; background:var(--c); font-weight:600; }
.kv { display:grid; grid-template-columns:92px 1fr; gap:5px 10px; font-size:13px; }
.kv > div:nth-child(odd) { color:var(--muted); }
code { font:12px ui-monospace,Consolas,monospace; background:var(--panel2); padding:1px 5px; border-radius:4px; word-break:break-all; }
pre { white-space:pre-wrap; font:13px/1.5 ui-monospace,Consolas,monospace; background:var(--panel2); padding:10px; border-radius:6px; margin:0; }
.reason { color:var(--stale); margin:4px 0; }
a.idlink { color:var(--task); cursor:pointer; text-decoration:none; border-bottom:1px dotted var(--task); }
::-webkit-scrollbar { width:10px; height:10px; } ::-webkit-scrollbar-thumb { background:#3a3b40; border-radius:5px; }
::-webkit-scrollbar-track { background:transparent; }
</style>
</head>
<body>
<header>
  <h1>Project graph</h1>
  <label>AI <select id="fAgent"></select></label>
  <label>Status <select id="fStatus"></select></label>
  <label>Decision <select id="fDecision"></select></label>
  <div class="legend">
    <span style="--c:var(--acc)">accepted</span><span style="--c:var(--prop)">proposed</span>
    <span style="--c:var(--task)">task</span><span style="--c:var(--work)">work</span>
    <span style="--c:var(--stale)">stale / needs approval</span><span style="--c:var(--old)">closed off</span>
  </div>
</header>
<aside>
  <h2>Needs you</h2><div id="needs"></div>
  <h2>Stale</h2><div id="stale"></div>
  <h2>Open tasks</h2><div id="open"></div>
</aside>
<div id="graphwrap">
  <canvas id="cv"></canvas>
  <div class="hint">Hover to highlight · drag nodes · drag space to pan · scroll to zoom · click for details</div>
</div>
<section id="detail"><p class="empty">Click a node to see its details.</p></section>
<section id="timeline"></section>
<script>
const DATA = /*DATA*/null;
const byId = Object.fromEntries(DATA.map(n => [n.id, n]));
const CSS = getComputedStyle(document.documentElement);
const V = k => CSS.getPropertyValue(k).trim();
const PAL = { acc:V("--acc"), prop:V("--prop"), task:V("--task"), work:V("--work"), stale:V("--stale"), old:V("--old") };
const KEY = { accepted:"acc", proposed:"prop", active:"task", done:"work",
  superseded:"old", rejected:"old", dropped:"old", reverted:"old" };
const ckey = n => n.state !== "ok" ? "stale" : (KEY[n.status] || "old");
const color = n => PAL[ckey(n)];
const cvar = n => `var(--${ckey(n)})`;
const ups = n => [...new Set([...n.depends_on, ...n.implements, ...n.closes])].filter(d => byId[d]);
const esc = s => String(s).replace(/[&<>"]/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
const link = id => byId[id] ? `<a class="idlink" data-id="${id}">${esc(id)}</a>` : esc(id);

// ---- graph model ----
const edges = [];
DATA.forEach(n => {
  n.depends_on.forEach(d => byId[d] && edges.push({ a: d, b: n.id }));
  n.implements.forEach(d => byId[d] && edges.push({ a: d, b: n.id }));
  n.closes.forEach(d => byId[d] && edges.push({ a: d, b: n.id }));
  n.supersedes.forEach(d => byId[d] && edges.push({ a: n.id, b: d, dash: true }));
});
const nbrs = Object.fromEntries(DATA.map(n => [n.id, new Set()]));
edges.forEach(e => { nbrs[e.a].add(e.b); nbrs[e.b].add(e.a); });
const KX = { decision: -1, task: 0, work: 1 };
const P = {};
DATA.forEach((n, i) => {
  const a = i * 2.39996;
  P[n.id] = { x: KX[n.kind] * 140 + Math.cos(a) * (40 + i * 6), y: Math.sin(a) * (40 + i * 6),
    vx: 0, vy: 0, r: 5 + Math.min(9, Math.sqrt(nbrs[n.id].size) * 2.6), fixed: false };
});

// ---- physics (simple force layout) ----
let alpha = 1;
function tick() {
  const ids = Object.keys(P);
  for (let i = 0; i < ids.length; i++) for (let j = i + 1; j < ids.length; j++) {
    const p = P[ids[i]], q = P[ids[j]];
    let dx = q.x - p.x, dy = q.y - p.y, d2 = dx * dx + dy * dy || 0.01;
    const f = 2600 / d2 * alpha, d = Math.sqrt(d2);
    dx /= d; dy /= d;
    p.vx -= dx * f; p.vy -= dy * f; q.vx += dx * f; q.vy += dy * f;
  }
  edges.forEach(e => {
    const p = P[e.a], q = P[e.b], dx = q.x - p.x, dy = q.y - p.y, d = Math.hypot(dx, dy) || 1;
    const f = (d - 90) * 0.02 * alpha;
    p.vx += dx / d * f; p.vy += dy / d * f; q.vx -= dx / d * f; q.vy -= dy / d * f;
  });
  ids.forEach(id => {
    const p = P[id], kind = byId[id].kind;
    p.vx += (KX[kind] * 120 - p.x) * 0.004 * alpha; p.vy += -p.y * 0.004 * alpha;
    if (!p.fixed) { p.vx *= 0.82; p.vy *= 0.82; p.x += p.vx; p.y += p.vy; } else { p.vx = p.vy = 0; }
  });
  alpha = Math.max(0.02, alpha * 0.992);
}

// ---- canvas, camera ----
const cv = document.getElementById("cv"), ctx = cv.getContext("2d");
let W = 0, H = 0, dpr = 1, cam = { x: 0, y: 0, k: 1 };
function resize() {
  const r = cv.getBoundingClientRect(); dpr = window.devicePixelRatio || 1;
  W = r.width; H = r.height; cv.width = W * dpr; cv.height = H * dpr;
}
window.addEventListener("resize", resize); resize();
const toWorld = (sx, sy) => ({ x: (sx - W / 2 - cam.x) / cam.k, y: (sy - H / 2 - cam.y) / cam.k });

let hover = null, selected = null, visible = n => true;
function lit(id) {
  const focus = hover || selected;
  return !focus || id === focus || nbrs[focus].has(id);
}
function draw() {
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  ctx.clearRect(0, 0, W, H);
  ctx.translate(W / 2 + cam.x, H / 2 + cam.y); ctx.scale(cam.k, cam.k);
  const focus = hover || selected;
  edges.forEach(e => {
    const p = P[e.a], q = P[e.b], on = focus && (e.a === focus || e.b === focus);
    const show = visible(byId[e.a]) && visible(byId[e.b]);
    ctx.globalAlpha = !show ? 0.05 : focus ? (on ? 0.95 : 0.08) : 0.45;
    ctx.strokeStyle = on ? PAL.task : "#7a7d85";
    ctx.lineWidth = (on ? 1.8 : 1) / Math.sqrt(cam.k);
    ctx.setLineDash(e.dash ? [4, 4] : []);
    ctx.beginPath(); ctx.moveTo(p.x, p.y); ctx.lineTo(q.x, q.y); ctx.stroke();
    const ang = Math.atan2(q.y - p.y, q.x - p.x), tx = q.x - Math.cos(ang) * (q.r + 2), ty = q.y - Math.sin(ang) * (q.r + 2);
    ctx.setLineDash([]); ctx.fillStyle = ctx.strokeStyle; ctx.beginPath();
    ctx.moveTo(tx, ty); ctx.lineTo(tx - Math.cos(ang - 0.45) * 7, ty - Math.sin(ang - 0.45) * 7);
    ctx.lineTo(tx - Math.cos(ang + 0.45) * 7, ty - Math.sin(ang + 0.45) * 7); ctx.fill();
  });
  DATA.forEach(n => {
    const p = P[n.id], show = visible(n), on = lit(n.id);
    ctx.globalAlpha = !show ? 0.08 : on ? 1 : 0.15;
    ctx.fillStyle = color(n);
    ctx.beginPath(); ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2); ctx.fill();
    if (n.id === selected || n.id === hover) {
      ctx.strokeStyle = "#fff"; ctx.lineWidth = 2 / cam.k; ctx.beginPath(); ctx.arc(p.x, p.y, p.r + 3, 0, Math.PI * 2); ctx.stroke();
    }
    const labelAlpha = !show ? 0 : focus ? (on ? 1 : 0.1) : Math.min(1, Math.max(0, (cam.k - 0.45) * 2));
    if (labelAlpha > 0.02) {
      ctx.globalAlpha = labelAlpha;
      ctx.fillStyle = n.id === focus ? "#fff" : "#c9cbd0";
      ctx.font = `${n.id === focus ? 600 : 400} ${12 / Math.sqrt(cam.k)}px -apple-system,Segoe UI,sans-serif`;
      ctx.textAlign = "center";
      const t = n.title.length > 34 ? n.title.slice(0, 33) + "…" : n.title;
      ctx.fillText(`${n.id} · ${t}`, p.x, p.y + p.r + 14 / Math.sqrt(cam.k));
    }
  });
  ctx.globalAlpha = 1;
}
let frames = 0, fitted = false;
function fit() {
  const xs = DATA.map(n => P[n.id].x), ys = DATA.map(n => P[n.id].y);
  if (!xs.length) return;
  const x0 = Math.min(...xs) - 60, x1 = Math.max(...xs) + 60, y0 = Math.min(...ys) - 40, y1 = Math.max(...ys) + 50;
  cam.k = Math.min(2, Math.max(0.15, Math.min(W / (x1 - x0), H / (y1 - y0))));
  cam.x = -(x0 + x1) / 2 * cam.k; cam.y = -(y0 + y1) / 2 * cam.k;
}
function loop() {
  tick(); draw();
  if (!fitted && ++frames > 120) { fit(); fitted = true; }
  requestAnimationFrame(loop);
}

// ---- interaction ----
function hit(sx, sy) {
  const w = toWorld(sx, sy);
  let best = null, bd = Infinity;
  DATA.forEach(n => { const p = P[n.id], d = Math.hypot(p.x - w.x, p.y - w.y);
    if (d < p.r + 5 / cam.k && d < bd) { bd = d; best = n.id; } });
  return best;
}
let drag = null;
cv.addEventListener("mousemove", ev => {
  const r = cv.getBoundingClientRect(), sx = ev.clientX - r.left, sy = ev.clientY - r.top;
  if (drag) {
    const dx = ev.clientX - drag.sx, dy = ev.clientY - drag.sy;
    if (Math.abs(dx) + Math.abs(dy) > 3) drag.moved = true;
    if (drag.id) { const w = toWorld(sx, sy); const p = P[drag.id]; p.x = w.x; p.y = w.y; alpha = Math.max(alpha, 0.3); }
    else { cam.x = drag.cx + dx; cam.y = drag.cy + dy; }
    return;
  }
  hover = hit(sx, sy);
  cv.className = hover ? "point" : "grab";
});
cv.addEventListener("mouseleave", () => { hover = null; });
cv.addEventListener("mousedown", ev => {
  const r = cv.getBoundingClientRect(), id = hit(ev.clientX - r.left, ev.clientY - r.top);
  fitted = true;
  drag = { id, sx: ev.clientX, sy: ev.clientY, cx: cam.x, cy: cam.y, moved: false };
  if (id) P[id].fixed = true;
  cv.className = "grabbing";
});
window.addEventListener("mouseup", () => {
  if (!drag) return;
  if (drag.id) { P[drag.id].fixed = false; if (!drag.moved) select(drag.id); }
  else if (!drag.moved) { selected = null; }
  drag = null; cv.className = hover ? "point" : "grab";
});
cv.addEventListener("wheel", ev => {
  ev.preventDefault(); fitted = true;
  const r = cv.getBoundingClientRect(), sx = ev.clientX - r.left - W / 2, sy = ev.clientY - r.top - H / 2;
  const k = Math.min(4, Math.max(0.15, cam.k * (ev.deltaY < 0 ? 1.12 : 1 / 1.12)));
  cam.x = sx - (sx - cam.x) * k / cam.k; cam.y = sy - (sy - cam.y) * k / cam.k; cam.k = k;
}, { passive: false });
function focusOn(id) { const p = P[id]; cam.x = -p.x * cam.k; cam.y = -p.y * cam.k; }

// ---- details ----
function list(items, f) { return items.length ? items.map(f).join(", ") : "–"; }
function select(id) {
  selected = id;
  const n = byId[id];
  const down = DATA.filter(m => ups(m).includes(id)).map(m => m.id);
  let h = `<h2>${esc(n.kind)}</h2><h3>${esc(n.id)}: ${esc(n.title)}</h3>
    <p><span class="pill" style="--c:${cvar(n)}">${esc(n.state === "ok" ? n.status : n.state)}</span></p>`;
  if (n.reasons.length) h += n.reasons.map(r => `<p class="reason">⚠ ${esc(r)}</p>`).join("");
  h += `<div class="kv"><div>Date</div><div>${esc(n.date)}</div>
    <div>Builds on</div><div>${list(ups(n), link)}</div>
    <div>Downstream</div><div>${list(down, link)}</div>`;
  if (n.kind === "decision") h += `<div>Approval</div><div>${n.approval ? "“" + esc(n.approval) + "”" : "waiting for Samuel"}</div>`;
  if (n.kind === "task") h += `<div>Assignee</div><div>${esc(n.assignee || "unclaimed")}</div>
    <div>Closed by</div><div>${list(n.closed_by, link)}</div>
    <div>Tests</div><div>${n.tests.map(t => `<code>${esc(t)}</code>`).join("<br>") || "–"}</div>`;
  if (n.kind === "work") h += `<div>Agent</div><div>${esc(n.agent)}</div>
    <div>Tests</div><div>${esc(n.test_result || "not run")}</div>
    <div>Files</div><div>${n.files.map(f => `<code>${esc(f)}</code>`).join("<br>") || "–"}</div>`;
  h += `<div>File</div><div><code>decisions/${esc(n.file)}</code></div></div>`;
  h += `<h2>Commits</h2>` + (n.commits.length ? n.commits.map(c =>
    `<div class="item" style="--c:var(--old)"><div><b>${esc(c.sha)}</b> ${esc(c.subject)}<small>${esc(c.date)} · ${esc(c.author)}</small></div></div>`).join("")
    : `<p class="empty">No commit cites ${esc(n.id)} yet.</p>`);
  h += `<h2>Content</h2><pre>${esc(n.body)}</pre>`;
  h += `<h2>Log</h2>` + (n.log.length ? n.log.map(l => `<div class="item" style="--c:var(--old)"><div>${esc(l.text)}<small>${esc(l.date)}</small></div></div>`).join("")
    : `<p class="empty">No approvals or checks yet.</p>`);
  document.getElementById("detail").innerHTML = h;
}
document.body.addEventListener("click", ev => {
  const a = ev.target.closest("[data-id]");
  if (a) { select(a.dataset.id); focusOn(a.dataset.id); }
});

// ---- side panels ----
function item(n, sub) {
  return `<div class="item" data-id="${n.id}" style="--c:${cvar(n)}"><div><b>${esc(n.id)}</b> ${esc(n.title)}<small>${esc(sub)}</small></div></div>`;
}
const needs = DATA.filter(n => n.kind === "decision" && (n.status === "proposed" || n.state === "needs approval"));
document.getElementById("needs").innerHTML = needs.length
  ? needs.map(n => item(n, n.status === "proposed" ? "proposed: waiting for your yes" : "edited after your yes: approve again")).join("")
  : `<p class="empty">Nothing waits for you.</p>`;
const stale = DATA.filter(n => n.state === "STALE");
document.getElementById("stale").innerHTML = stale.length
  ? stale.map(n => item(n, n.reasons.join("; "))).join("") : `<p class="empty">Nothing is stale.</p>`;
const open = DATA.filter(n => n.kind === "task" && n.status === "active" && !n.closed_by.length);
document.getElementById("open").innerHTML = open.length
  ? open.map(n => item(n, n.assignee ? "claimed by " + n.assignee : "unclaimed")).join("") : `<p class="empty">No open tasks.</p>`;

// ---- filters ----
const fAgent = document.getElementById("fAgent"), fStatus = document.getElementById("fStatus"),
  fDecision = document.getElementById("fDecision");
const agents = [...new Set(DATA.flatMap(n => [n.agent, n.assignee]).filter(Boolean))].sort();
const decisions = DATA.filter(n => n.kind === "decision");
const opt = (v, t) => `<option value="${esc(v)}">${esc(t)}</option>`;
fAgent.innerHTML = opt("", "all") + agents.map(a => opt(a, a)).join("");
fStatus.innerHTML = opt("", "all") + ["accepted", "proposed", "active", "done", "STALE", "needs approval", "superseded", "dropped", "reverted"].map(s => opt(s, s)).join("");
fDecision.innerHTML = opt("", "all") + decisions.map(d => opt(d.id, d.id + ": " + d.title.slice(0, 40))).join("");
function closure(id, dir) {
  const out = new Set([id]); let grew = true;
  while (grew) { grew = false; DATA.forEach(n => {
    if (out.has(n.id)) return;
    const hitIt = dir === "down" ? ups(n).some(u => out.has(u)) : [...out].some(o => ups(byId[o]).includes(n.id));
    if (hitIt) { out.add(n.id); grew = true; } }); }
  return out;
}
function filter() {
  const a = fAgent.value, s = fStatus.value, d = fDecision.value;
  const near = d ? new Set([...closure(d, "down"), ...closure(d, "up")]) : null;
  visible = n => (!a || n.agent === a || n.assignee === a)
    && (!s || n.status === s || n.state === s) && (!near || near.has(n.id));
  timeline(visible);
}
[fAgent, fStatus, fDecision].forEach(el => el.addEventListener("change", filter));

// ---- timeline ----
function timeline(keep) {
  const rows = [];
  DATA.forEach(n => {
    if (!keep(n)) return;
    if (n.kind === "work") rows.push({ date: n.date, who: n.agent, id: n.id,
      what: "work: " + n.title, extra: (n.test_result || "tests not run") + " · closes " + (n.closes.join(", ") || "–") });
    n.log.forEach(l => rows.push({ date: l.date,
      who: (l.text.match(/^by (.+?):/) || l.text.match(/^(approved by Samuel|claimed by [^ (]+)/) || ["", ""])[1],
      id: n.id, what: l.text, extra: "" }));
  });
  rows.sort((x, y) => (y.date + y.id).localeCompare(x.date + x.id));
  document.getElementById("timeline").innerHTML = `<table><thead><tr><th>Date</th><th>AI / person</th><th>Node</th><th>What happened</th><th>Tests</th></tr></thead><tbody>${
    rows.map(r => `<tr class="click" data-id="${r.id}"><td>${esc(r.date)}</td><td>${esc(r.who)}</td><td><b>${esc(r.id)}</b></td><td>${esc(r.what)}</td><td>${esc(r.extra)}</td></tr>`).join("")
    || '<tr><td colspan="5" class="empty">No work or checks yet.</td></tr>'}</tbody></table>`;
}
timeline(() => true);
cv.className = "grab";
if (needs.length) select(needs[0].id); else if (stale.length) select(stale[0].id);
selected = null;
loop();
</script>
</body>
</html>
"""


def write_graph(nodes):
    (DEC_DIR / "GRAPH.md").write_text(render_graph(nodes), encoding="utf-8")


def downstream(nid, nodes):
    out, todo = [], [nid]
    while todo:
        cur = todo.pop()
        for k, n in nodes.items():
            if cur in deps(n) and k not in out:
                out.append(k)
                todo.append(k)
    return out


def cmd_trace(nid):
    nodes, _ = load_nodes()
    if nid in nodes:
        n = nodes[nid]
        print(f"{nid}: {n.get('title', '')} [{n['kind']}, {n['status']}]")
        print(f"  builds on:  {', '.join(deps(n)) or '-'}")
        print(f"  downstream: {', '.join(downstream(nid, nodes)) or '-'}")
        if n["kind"] == "task":
            print(f"  tests:      {', '.join(n['tests']) or '-'}")
            print(f"  closed by:  {', '.join(closed_by(nid, nodes)) or 'open'}")
        if n["kind"] == "work":
            print(f"  files:      {', '.join(n['files']) or '-'}")
            print(f"  tests:      {n.get('test_result', 'not run')}")
    print(f"\nCommits that cite {nid}:")
    print(git("log", "--all", "--format=  %h %ad %s", "--date=short",
              f"--grep={nid}").rstrip() or "  (none)")
    print(f"\nCode lines tagged {nid}:")
    hits = 0
    for rel, p in files_in_scope(DEFAULT_SCOPE):
        for i, line in enumerate(p.read_text(encoding="utf-8", errors="ignore").splitlines(), 1):
            if re.search(rf"\b{nid}\b", line):
                print(f"  {rel}:{i}: {line.strip()[:100]}")
                hits += 1
    if not hits:
        print("  (none)")
    return 0


def cmd_history():
    nodes, _ = load_nodes()
    for nid, n in nodes.items():
        print(f"{nid}: {n.get('title', '')}")
        rel = (Path("decisions") / n["file"]).as_posix()
        edits = git("log", "--format=    edit  %h %ad %s", "--date=short", "--", rel).rstrip()
        cites = git("log", "--format=    cite  %h %ad %s", "--date=short",
                    f"--grep={nid}").rstrip()
        print(edits or "    (no commits yet)")
        if cites:
            print(cites)
    return 0


def commit_msg(msg_file, nodes):
    """Gate for the commit-msg hook."""
    msg = Path(msg_file).read_text(encoding="utf-8", errors="ignore")
    if msg.startswith("Merge"):
        return []
    staged = [f for f in git("diff", "--cached", "--name-only").splitlines() if f]
    code = [f for f in staged
            if not f.startswith(FREE_PREFIXES) and not f.lower().endswith(".md")]
    cited = set(ID_RX.findall(msg))
    errors = [f"commit message cites unknown node {c}" for c in sorted(cited) if c not in nodes]
    if not code:
        return errors
    work = [c for c in sorted(cited)
            if c in nodes and nodes[c]["kind"] == "work" and nodes[c]["status"] == "done"]
    if not work:
        errors.append("this commit changes code but cites no work record. Write a W### that "
                      "closes a task, run --verify, and cite it, e.g. 'Implements D004 via "
                      "T001, W002'. Code files: " + ", ".join(code[:5]))
        return errors
    staged_work = {f for f in staged if f.startswith("decisions/work/")}
    for w in work:
        if f"decisions/{nodes[w]['file']}" not in staged_work:
            errors.append(f"{w} is cited but its record is not part of this commit. "
                          f"Update and stage decisions/{nodes[w]['file']}.")
    covered = set()
    for w in work:
        covered |= set(work_files(nodes[w], nodes))
    loose = [f for f in code if f not in covered]
    if loose:
        errors.append("these code files belong to no cited work record or task test: "
                      + ", ".join(loose[:8]) + ". List them in the work record's files.")
    return errors


def arg(name):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else None


def main():
    if "--verify" in sys.argv:
        return cmd_verify(arg("--verify"), arg("--by"), arg("--note"))
    if "--approve" in sys.argv:
        return cmd_approve(arg("--approve"), arg("--quote"))
    if "--trace" in sys.argv:
        return cmd_trace(arg("--trace"))
    if "--history" in sys.argv:
        return cmd_history()
    if "--run-tests" in sys.argv:
        return cmd_run_tests()
    if "--new" in sys.argv:
        i = sys.argv.index("--new")
        title = sys.argv[i + 2] if len(sys.argv) > i + 2 else ""
        return cmd_new(sys.argv[i + 1], title, arg("--by"))
    if "--claim" in sys.argv:
        return cmd_claim(arg("--claim"), arg("--by"), "--force" in sys.argv)
    nodes, errors = load_nodes()
    errors += check_graph(nodes)
    code_errors, notes = check_code(nodes)
    errors += code_errors
    if "--commit-msg" in sys.argv:
        errors += commit_msg(arg("--commit-msg"), nodes)
    if "--no-write" not in sys.argv:
        write_graph(nodes)
        write_dashboard(nodes)
    count = {k: sum(1 for n in nodes.values() if n["kind"] == k)
             for k in ("decision", "task", "work")}
    print(f"{count['decision']} decisions, {count['task']} tasks, "
          f"{count['work']} work records loaded.")
    for n in notes:
        print("NOTE  " + n)
    for e in errors:
        print("FAIL  " + e)
    if errors:
        print(f"{len(errors)} problem(s).")
        return 1
    print("OK: graph is sound.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
