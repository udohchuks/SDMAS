#!/usr/bin/env python3
"""Decision-traced development: the project graph and its checker.

The graph has two kinds of node:
  Decision  decisions/D###-slug.md       an approach. Needs Samuel's yes before code.
  Work      decisions/work/W###-slug.md  an agent's report of finished work.

Every node stores the fingerprint of each node it depends on, as it was when the
node was last verified. A fingerprint covers the node's own content and the
fingerprints of everything upstream of it, so an edit to any node makes every
node downstream of it STALE until someone verifies it again.

Usage (from the repo root):
  python decisions/check.py                    check everything, rewrite GRAPH.md
  python decisions/check.py --no-write         check only
  python decisions/check.py --verify W001 --by "agent name" --note "what was checked"
  python decisions/check.py --approve D004 --quote "Samuel's exact words"
  python decisions/check.py --trace D004       commits, code lines and nodes linked to D004
  python decisions/check.py --history          git commits that touched or cited each node
  python decisions/check.py --no-write --commit-msg FILE   (used by the commit-msg hook)

Exit code 0 = no problems, 1 = problems found.

Front matter (flat keys; lists and maps as JSON):
  id, title, status, date
  depends_on: [D001]          nodes this one builds on
  implements: [D002]          (work only) decisions this work carries out
  supersedes: [D001]          (decisions only)
  scope / forbid / require    (decisions only) regex rules checked against code
  approval: "Samuel's words"  (decisions only) required when status is accepted
  approved_fp: "..."          (decisions only) written by --approve
  agent, tests                (work only)
  verified: {"D001": "..."}   written by --verify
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
             "__pycache__", ".venv", "venv"}
DEFAULT_SCOPE = ["**/*.py", "**/*.yaml", "**/*.yml", "**/*.json", "**/*.toml", "**/*.sh"]
LIVE = {"proposed", "accepted"}
DECISION_STATUS = {"proposed", "accepted", "superseded", "rejected"}
WORK_STATUS = {"done", "reverted"}
VOLATILE = {"status", "approval", "approved_fp", "verified", "date"}
LIST_KEYS = ("depends_on", "implements", "supersedes", "scope", "forbid", "require")
ID_RX = re.compile(r"\b[DW]\d{3}\b")
FREE_PREFIXES = ("decisions/", ".githooks/", ".github/", ".gitattributes")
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
    return sorted(DEC_DIR.glob("D*.md")) + sorted((DEC_DIR / "work").glob("W*.md"))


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
        meta["kind"] = "work" if nid.startswith("W") else "decision"
        meta.setdefault("status", "done" if meta["kind"] == "work" else "proposed")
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
    return list(dict.fromkeys(n["depends_on"] + n["implements"]))


# ---------- fingerprints ----------

def content_fp(n):
    keep = []
    for line in n["front"].splitlines():
        key = line.split(":", 1)[0].strip()
        if ":" in line and key not in VOLATILE:
            keep.append(line.rstrip())
    body = n["body"].split(LOG_HEADING)[0].strip()
    blob = "\n".join(sorted(keep)) + "\n\n" + body
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()[:10]


def effective_fps(nodes):
    """Merkle fingerprint: own content plus the fingerprints of all upstream nodes."""
    memo, active = {}, set()

    def eff(nid):
        if nid in memo:
            return memo[nid]
        if nid in active or nid not in nodes:
            return "missing"
        active.add(nid)
        parts = [content_fp(nodes[nid])]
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


# ---------- checks ----------

def check_graph(nodes):
    errors = []
    eff = effective_fps(nodes)
    for nid, n in nodes.items():
        is_work = n["kind"] == "work"
        allowed = WORK_STATUS if is_work else DECISION_STATUS
        if n["status"] not in allowed:
            errors.append(f"{nid}: unknown status '{n['status']}'")
        for ref in deps(n) + n["supersedes"]:
            if ref not in nodes:
                errors.append(f"{nid}: refers to unknown node {ref}")
        if not is_work:
            if n["implements"]:
                errors.append(f"{nid}: a decision cannot 'implement'. Use depends_on.")
            for d in n["depends_on"]:
                if d in nodes and nodes[d]["kind"] == "work":
                    errors.append(f"{nid}: a decision cannot depend on work node {d}")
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
        else:
            if n["supersedes"]:
                errors.append(f"{nid}: work cannot supersede. Edit the node instead.")
            if n["status"] == "done":
                if not n["implements"]:
                    errors.append(f"{nid}: work must implement at least one decision")
                for d in n["implements"]:
                    if d not in nodes:
                        continue
                    if nodes[d]["kind"] != "decision":
                        errors.append(f"{nid}: implements {d}, which is not a decision")
                    elif nodes[d]["status"] in ("superseded", "rejected"):
                        errors.append(f"{nid}: implements {d}, which is {nodes[d]['status']}. "
                                      f"Review the work, then re-point it or mark it reverted.")
                    elif not approval_ok(nodes[d]):
                        errors.append(f"{nid}: implements {d}, which has no valid approval "
                                      f"from Samuel")
                for d in n["depends_on"]:
                    if d in nodes and nodes[d]["kind"] == "work" and nodes[d]["status"] != "done":
                        errors.append(f"{nid}: depends on {d}, which is reverted")
        for d in stale_deps(nid, nodes, eff):
            if d not in n["verified"]:
                errors.append(f"STALE {nid}: never verified against {d}. "
                              f"Check {nid} against {d}, then run --verify {nid}.")
            else:
                errors.append(f"STALE {nid}: {d} changed since {nid} was last verified. "
                              f"Re-check {nid}, then run --verify {nid}.")
    errors += find_cycles(nodes)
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
    eff = effective_fps(nodes)
    blockers = []
    for d in deps(nodes[nid]):
        if d not in nodes:
            blockers.append(f"{d} does not exist")
        elif stale_deps(d, nodes, eff):
            blockers.append(f"{d} is stale. Verify {d} first.")
        elif nodes[d]["kind"] == "decision" and nodes[d]["status"] == "accepted" \
                and not approval_ok(nodes[d]):
            blockers.append(f"{d} was edited after approval. Samuel must approve it again.")
    if blockers:
        print(f"Cannot verify {nid}:\n  " + "\n  ".join(blockers))
        return 1
    stamp = {d: eff[d] for d in deps(nodes[nid])}
    set_fields(nodes[nid]["path"], {"verified": stamp})
    against = ", ".join(f"{d}@{v[:6]}" for d, v in stamp.items()) or "no dependencies"
    append_log(nodes[nid]["path"], f"- {today()} by {by}: {note} (against {against})")
    print(f"{nid} verified against {against}.")
    return 0


def cmd_approve(nid, quote):
    nodes, errors = load_nodes()
    if errors or nid not in nodes:
        print("\n".join(errors) or f"unknown node {nid}")
        return 1
    n = nodes[nid]
    if n["kind"] != "decision":
        print(f"{nid} is a work node. Only decisions are approved.")
        return 1
    if not quote:
        print("--approve needs --quote with Samuel's exact words")
        return 1
    set_fields(n["path"], {"status": "accepted", "approval": quote,
                           "approved_fp": content_fp(n)})
    append_log(n["path"], f"- {today()} approved by Samuel: \"{quote}\"")
    print(f"{nid} accepted.")
    return 0


# ---------- reporting ----------

def git(*args):
    r = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True,
                       encoding="utf-8", errors="ignore")
    return r.stdout


def node_state(nid, nodes, eff):
    n = nodes[nid]
    if stale_deps(nid, nodes, eff):
        return "STALE"
    if n["kind"] == "decision" and n["status"] == "accepted" and not approval_ok(n):
        return "needs approval"
    return "ok"


def render_graph(nodes):
    eff = effective_fps(nodes)
    style = {"accepted": ":::acc", "proposed": ":::prop", "superseded": ":::old",
             "rejected": ":::old", "done": ":::work", "reverted": ":::old"}
    lines = ["# Project graph", "",
             "Generated by `python decisions/check.py`. Do not edit by hand.", "",
             "Green: accepted decision. Yellow: proposed decision. Blue: work. "
             "Grey: superseded, rejected or reverted. Red: stale, must be verified again.", "",
             "```mermaid", "graph TD"]
    for nid, n in nodes.items():
        title = str(n.get("title", "")).replace('"', "'")
        state = node_state(nid, nodes, eff)
        cls = ":::stale" if state != "ok" else style.get(n["status"], "")
        lines.append(f'  {nid}["{nid}: {title}"]{cls}')
    for nid, n in nodes.items():
        for d in n["depends_on"]:
            lines.append(f"  {d} --> {nid}")
        for d in n["implements"]:
            lines.append(f"  {d} == implements ==> {nid}")
        for old in n["supersedes"]:
            lines.append(f"  {nid} -. supersedes .-> {old}")
    lines += ["  classDef acc fill:#d4f4dd,stroke:#2a7;",
              "  classDef prop fill:#fff4cc,stroke:#c90;",
              "  classDef work fill:#dbe9ff,stroke:#36c;",
              "  classDef stale fill:#ffd6d6,stroke:#c00,stroke-width:2px;",
              "  classDef old fill:#eee,stroke:#999,color:#888;", "```", "",
              "## Nodes", "",
              "| ID | Kind | Title | Status | Depends on | State |",
              "|---|---|---|---|---|---|"]
    for nid, n in nodes.items():
        up = ", ".join(deps(n)) or "-"
        lines.append(f"| [{nid}]({n['file']}) | {n['kind']} | {n.get('title', '')} | "
                     f"{n['status']} | {up} | {node_state(nid, nodes, eff)} |")
    work = sorted((n for n in nodes.values() if n["kind"] == "work"),
                  key=lambda n: (str(n.get("date", "")), n["id"]))
    lines += ["", "## Work history", "",
              "| Date | Work | Agent | Implements | Builds on | Tests | Status |",
              "|---|---|---|---|---|---|---|"]
    for n in work:
        lines.append(f"| {n.get('date', '')} | [{n['id']}]({n['file']}) {n.get('title', '')} | "
                     f"{n.get('agent', '')} | {', '.join(n['implements']) or '-'} | "
                     f"{', '.join(n['depends_on']) or '-'} | {n.get('tests', '')} | "
                     f"{n['status']} |")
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
        lines.append(f"| {date} | {nid} | {text.replace('|', '/')} |")
    if not events:
        lines.append("| - | - | No entries yet |")
    return "\n".join(lines) + "\n"


def write_graph(nodes):
    (DEC_DIR / "GRAPH.md").write_text(render_graph(nodes), encoding="utf-8")


def cmd_trace(nid):
    nodes, _ = load_nodes()
    if nid in nodes:
        down = [k for k, n in nodes.items() if nid in deps(n)]
        print(f"{nid}: {nodes[nid].get('title', '')} [{nodes[nid]['status']}]")
        print(f"  depends on: {', '.join(deps(nodes[nid])) or '-'}")
        print(f"  used by:    {', '.join(down) or '-'}")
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
    approved = {c for c in cited if c in nodes and approval_ok(nodes[c])}
    work = {c for c in cited if c in nodes and nodes[c]["kind"] == "work"}
    if not approved:
        errors.append("this commit changes code but cites no decision that Samuel approved. "
                      "Add e.g. 'Implements D002'. Code files: " + ", ".join(code[:5]))
    if not work:
        errors.append("this commit changes code but cites no work record. "
                      "Add a W### report in decisions/work/ and cite it.")
    elif not any(f.startswith("decisions/work/") for f in staged):
        errors.append("this commit changes code but adds or updates no work record "
                      "in decisions/work/.")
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
    nodes, errors = load_nodes()
    errors += check_graph(nodes)
    code_errors, notes = check_code(nodes)
    errors += code_errors
    if "--commit-msg" in sys.argv:
        errors += commit_msg(arg("--commit-msg"), nodes)
    if "--no-write" not in sys.argv:
        write_graph(nodes)
    n_dec = sum(1 for n in nodes.values() if n["kind"] == "decision")
    print(f"{n_dec} decisions, {len(nodes) - n_dec} work records loaded.")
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
