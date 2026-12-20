"""Integrity tests for the project graph and its checker.

Run from the repo root:
    python -m unittest discover -s decisions/tests -v

RealGraph       checks the graph committed in this repo.
Checker         checks that every kind of broken graph is caught, in throwaway folders.
Staleness       checks that an edit makes every downstream node stale until verified.
Approval        checks that decisions need Samuel's yes, and again after an edit.
CommitGate      checks that code commits cite an approved decision and a work record.
"""
import contextlib
import importlib.util
import io
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
DEC = REPO / "decisions"

spec = importlib.util.spec_from_file_location("check", DEC / "check.py")
check = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check)

DECISION_SECTIONS = ("## Decision", "## Why", "## Rules out")
WORK_SECTIONS = ("## Work", "## How it implements the decisions", "## Open issues")


def decision(did, status="proposed", depends_on="[]", supersedes="[]", scope="[]",
             forbid="[]", require="[]", title=None, text="Test."):
    return f"""---
id: {did}
title: {title or 'Decision ' + did}
status: {status}
date: 2026-12-20
depends_on: {depends_on}
supersedes: {supersedes}
scope: {scope}
forbid: {forbid}
require: {require}
---

## Decision
{text}

## Why
Test.

## Rules out
Test.
"""


def work(wid, implements="[]", depends_on="[]", status="done", text="Test."):
    return f"""---
id: {wid}
title: Work {wid}
status: {status}
date: 2026-12-20
agent: test
implements: {implements}
depends_on: {depends_on}
tests: "1/1 pass"
---

## Work
{text}

## How it implements the decisions
Test.

## Open issues
None
"""


def quiet(fn, *args):
    with contextlib.redirect_stdout(io.StringIO()):
        return fn(*args)


# ---------------------------------------------------------------- real graph

class RealGraph(unittest.TestCase):
    """The graph in this repo must be whole, approved and up to date."""

    def setUp(self):
        self.nodes, self.load_errors = check.load_nodes()

    def test_every_record_loads(self):
        self.assertEqual(self.load_errors, [])
        self.assertEqual(len(check.node_paths()), len(self.nodes))

    def test_ids_match_kind_and_file(self):
        for nid, n in self.nodes.items():
            if n["kind"] == "decision":
                self.assertRegex(nid, r"^D\d{3}$")
                self.assertRegex(n["file"], rf"^{nid}-")
            else:
                self.assertRegex(nid, r"^W\d{3}$")
                self.assertRegex(n["file"], rf"^work/{nid}-")

    def test_required_fields_present(self):
        for nid, n in self.nodes.items():
            for key in ("title", "status", "date"):
                self.assertTrue(n.get(key), f"{nid} has no {key}")
            self.assertRegex(str(n["date"]), r"^\d{4}-\d{2}-\d{2}$", f"{nid} date")
            if n["kind"] == "work":
                for key in ("agent", "tests"):
                    self.assertTrue(n.get(key), f"{nid} has no {key}")

    def test_required_sections_present(self):
        for nid, n in self.nodes.items():
            sections = DECISION_SECTIONS if n["kind"] == "decision" else WORK_SECTIONS
            for s in sections:
                self.assertIn(s, n["body"], f"{nid} lacks '{s}'")

    def test_regex_rules_compile(self):
        for nid, n in self.nodes.items():
            for pat in n["forbid"] + n["require"]:
                try:
                    re.compile(pat)
                except re.error as e:
                    self.fail(f"{nid}: bad regex /{pat}/: {e}")

    def test_every_accepted_decision_has_valid_approval(self):
        for nid, n in self.nodes.items():
            if n["kind"] == "decision" and n["status"] == "accepted":
                self.assertTrue(check.approval_ok(n), f"{nid} approval missing or outdated")

    def test_graph_is_sound_and_nothing_is_stale(self):
        self.assertEqual(check.check_graph(self.nodes), [])

    def test_code_obeys_decisions(self):
        self.assertEqual(check.check_code(self.nodes)[0], [])

    def test_graph_file_is_up_to_date(self):
        on_disk = (DEC / "GRAPH.md").read_text(encoding="utf-8").replace("\r\n", "\n")
        self.assertEqual(on_disk, check.render_graph(self.nodes),
                         "GRAPH.md is stale. Run: python decisions/check.py")

    def test_nodes_are_never_deleted(self):
        """A node that was ever committed must still exist. Supersede or revert instead."""
        r = subprocess.run(["git", "log", "--diff-filter=D", "--name-only", "--format=",
                            "--", "decisions/"], cwd=REPO, capture_output=True, text=True)
        deleted_ids = {Path(f).name.split("-")[0] for f in r.stdout.split()
                       if re.match(r"^[DW]\d{3}-", Path(f).name)}
        lost = sorted(deleted_ids - set(self.nodes))
        self.assertEqual(lost, [], f"nodes deleted from history: {lost}")


# ---------------------------------------------------------------- throwaway graphs

class TempGraph(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        (self.tmp / "decisions" / "work").mkdir(parents=True)
        self._root, self._dec = check.ROOT, check.DEC_DIR
        check.ROOT, check.DEC_DIR = self.tmp, self.tmp / "decisions"

    def tearDown(self):
        check.ROOT, check.DEC_DIR = self._root, self._dec
        shutil.rmtree(self.tmp, ignore_errors=True)

    def write(self, name, text):
        p = self.tmp / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")
        return p

    def edit(self, name, old, new):
        p = self.tmp / name
        p.write_text(p.read_text(encoding="utf-8").replace(old, new), encoding="utf-8")

    def approve(self, nid):
        self.assertEqual(quiet(check.cmd_approve, nid, "yes"), 0)

    def verify(self, nid):
        return quiet(check.cmd_verify, nid, "test", "checked")

    def problems(self):
        nodes, errors = check.load_nodes()
        return errors + check.check_graph(nodes) + check.check_code(nodes)[0]

    def assertFails(self, fragment):
        errors = self.problems()
        self.assertTrue(any(fragment in e for e in errors),
                        f"expected a problem containing '{fragment}', got {errors}")

    def build_chain(self):
        """D001 <- D002 <- W001 <- W002, all approved and verified."""
        self.write("decisions/D001-a.md", decision("D001"))
        self.write("decisions/D002-b.md", decision("D002", depends_on="[\"D001\"]"))
        self.write("decisions/work/W001-x.md", work("W001", implements="[\"D002\"]"))
        self.write("decisions/work/W002-y.md",
                   work("W002", implements="[\"D001\"]", depends_on="[\"W001\"]"))
        self.approve("D001")
        self.approve("D002")
        for nid in ("D002", "W001", "W002"):
            self.assertEqual(self.verify(nid), 0)
        self.assertEqual(self.problems(), [])


class Checker(TempGraph):
    def test_sound_graph_passes(self):
        self.build_chain()

    def test_missing_front_matter(self):
        self.write("decisions/D001-a.md", "no front matter")
        self.assertFails("missing front matter")

    def test_missing_id(self):
        self.write("decisions/D001-a.md", decision("D001").replace("id: D001\n", ""))
        self.assertFails("missing id")

    def test_duplicate_id(self):
        self.write("decisions/D001-a.md", decision("D001"))
        self.write("decisions/D001-b.md", decision("D001"))
        self.assertFails("duplicate id D001")

    def test_unknown_reference(self):
        self.write("decisions/D001-a.md", decision("D001", depends_on="[D099]"))
        self.assertFails("unknown node D099")

    def test_unknown_status(self):
        self.write("decisions/D001-a.md", decision("D001", status="maybe"))
        self.assertFails("unknown status")

    def test_cycle(self):
        self.write("decisions/D001-a.md", decision("D001", depends_on="[D002]"))
        self.write("decisions/D002-b.md", decision("D002", depends_on="[D001]"))
        self.assertFails("cycle")

    def test_decision_cannot_depend_on_work(self):
        self.build_chain()
        self.write("decisions/D003-c.md", decision("D003", depends_on="[\"W001\"]"))
        self.assertFails("cannot depend on work")

    def test_live_decision_on_superseded_dependency(self):
        self.write("decisions/D001-a.md", decision("D001", status="superseded"))
        self.write("decisions/D002-b.md", decision("D002", depends_on="[D001]"))
        self.write("decisions/D003-c.md", decision("D003", supersedes="[D001]"))
        self.assertFails("depends on D001, which is superseded")

    def test_supersede_without_marking_old(self):
        self.write("decisions/D001-a.md", decision("D001"))
        self.write("decisions/D002-b.md", decision("D002", supersedes="[D001]"))
        self.assertFails("not marked superseded")

    def test_work_must_implement_a_decision(self):
        self.write("decisions/work/W001-x.md", work("W001"))
        self.assertFails("must implement at least one decision")

    def test_work_on_unapproved_decision(self):
        self.write("decisions/D001-a.md", decision("D001"))
        self.write("decisions/work/W001-x.md", work("W001", implements="[D001]"))
        self.verify("W001")
        self.assertFails("no valid approval")

    def test_work_on_superseded_decision(self):
        self.build_chain()
        self.edit("decisions/D002-b.md", 'status: accepted', "status: superseded")
        self.write("decisions/D003-c.md", decision("D003", supersedes="[\"D002\"]"))
        self.assertFails("implements D002, which is superseded")

    def test_reverted_work_is_exempt(self):
        self.build_chain()
        self.edit("decisions/work/W002-y.md", "status: done", "status: reverted")
        self.edit("decisions/work/W002-y.md", "depends_on: [\"W001\"]", "depends_on: []")
        self.verify("W002")
        self.edit("decisions/D001-a.md", 'status: accepted', "status: superseded")
        self.write("decisions/D003-c.md", decision("D003", supersedes="[\"D001\"]"))
        errors = self.problems()
        self.assertFalse(any("W002" in e and "superseded" in e for e in errors), errors)

    def test_forbidden_pattern_in_code(self):
        self.write("decisions/D001-a.md",
                   decision("D001", forbid='["(?i)looped?[_ -]?transformer"]'))
        self.write("src/model.py", 'arch = "Looped-Transformer"\n')
        self.assertFails("src/model.py:1 violates D001")

    def test_forbidden_pattern_respects_scope(self):
        self.write("decisions/D001-a.md",
                   decision("D001", scope='["src/**"]', forbid='["banned"]'))
        self.write("tools/x.py", "banned = 1\n")
        self.assertEqual(self.problems(), [])

    def test_required_pattern_missing(self):
        self.write("decisions/D001-a.md", decision("D001", require='["(?i)qwen"]'))
        self.write("src/model.py", 'name = "llama"\n')
        self.assertFails("required")

    def test_graph_lists_nodes_edges_and_history(self):
        self.build_chain()
        nodes, _ = check.load_nodes()
        text = check.render_graph(nodes)
        self.assertIn("D001 --> D002", text)
        self.assertIn("D002 == implements ==> W001", text)
        self.assertIn("W001 --> W002", text)
        self.assertIn("## Work history", text)
        self.assertIn("approved by Samuel", text)


class Staleness(TempGraph):
    def test_edit_makes_every_downstream_node_stale(self):
        self.build_chain()
        self.edit("decisions/D001-a.md", "## Decision\nTest.", "## Decision\nChanged.")
        errors = " ".join(self.problems())
        for nid in ("D002", "W001", "W002"):
            self.assertIn(f"STALE {nid}", errors)

    def test_upstream_must_be_verified_first(self):
        self.build_chain()
        self.edit("decisions/D002-b.md", "## Decision\nTest.", "## Decision\nChanged.")
        self.approve("D002")
        self.assertEqual(self.verify("W002"), 1, "W002 must wait for W001")
        self.assertEqual(self.verify("W001"), 0)
        self.assertEqual(self.verify("W002"), 0)
        self.assertEqual(self.problems(), [])

    def test_verifying_middle_node_does_not_clear_downstream(self):
        self.build_chain()
        self.edit("decisions/D001-a.md", "## Decision\nTest.", "## Decision\nChanged.")
        self.approve("D001")
        self.verify("D002")
        self.verify("W001")
        errors = " ".join(self.problems())
        self.assertIn("STALE W002", errors)
        self.assertNotIn("STALE W001", errors)

    def test_log_and_status_changes_do_not_cascade(self):
        self.build_chain()
        self.verify("D002")
        self.approve("D001")
        self.assertEqual(self.problems(), [])

    def test_new_node_must_be_verified_against_its_dependencies(self):
        self.build_chain()
        self.write("decisions/D003-c.md", decision("D003", depends_on="[\"D001\"]"))
        self.assertFails("STALE D003: never verified against D001")
        self.assertEqual(self.verify("D003"), 0)
        self.assertEqual(self.problems(), [])

    def test_stale_nodes_are_red_in_graph(self):
        self.build_chain()
        self.edit("decisions/D001-a.md", "## Decision\nTest.", "## Decision\nChanged.")
        nodes, _ = check.load_nodes()
        self.assertRegex(check.render_graph(nodes), r'W001\["W001: [^"]*"\]:::stale')


class Approval(TempGraph):
    def test_accepted_without_quote_fails(self):
        self.write("decisions/D001-a.md", decision("D001", status="accepted"))
        self.assertFails("without Samuel's approval quote")

    def test_edit_after_approval_needs_new_yes(self):
        self.build_chain()
        self.edit("decisions/D001-a.md", "## Rules out\nTest.", "## Rules out\nMore.")
        self.assertFails("D001: edited after approval")
        self.assertEqual(self.verify("D002"), 1, "cannot verify against unapproved edit")
        self.approve("D001")
        self.assertNotIn("edited after approval", " ".join(self.problems()))

    def test_approve_records_quote_in_log(self):
        self.write("decisions/D001-a.md", decision("D001"))
        self.approve("D001")
        text = (self.tmp / "decisions/D001-a.md").read_text(encoding="utf-8")
        self.assertIn('approval: "yes"', text)
        self.assertIn('approved by Samuel: "yes"', text)


class CommitGate(TempGraph):
    def setUp(self):
        super().setUp()
        self.build_chain()
        self.write("decisions/D003-c.md", decision("D003"))
        self.nodes, _ = check.load_nodes()
        self._git = check.git

    def tearDown(self):
        check.git = self._git
        super().tearDown()

    def gate(self, message, staged):
        check.git = lambda *a: "\n".join(staged) if a[:2] == ("diff", "--cached") else ""
        f = self.write("MSG", message)
        return check.commit_msg(f, self.nodes)

    def test_full_citation_passes(self):
        self.assertEqual(self.gate("Implements D001, W001",
                                   ["src/a.py", "decisions/work/W001-x.md"]), [])

    def test_no_decision_blocked(self):
        self.assertTrue(self.gate("Add picker W001", ["src/a.py", "decisions/work/W001-x.md"]))

    def test_proposed_decision_blocked(self):
        self.assertTrue(self.gate("Implements D003, W001",
                                  ["src/a.py", "decisions/work/W001-x.md"]))

    def test_no_work_record_blocked(self):
        self.assertTrue(self.gate("Implements D001", ["src/a.py"]))

    def test_work_cited_but_not_staged_blocked(self):
        self.assertTrue(self.gate("Implements D001, W001", ["src/a.py"]))

    def test_unknown_id_blocked(self):
        self.assertTrue(self.gate("Implements D001, W001, D099",
                                  ["src/a.py", "decisions/work/W001-x.md"]))

    def test_docs_only_needs_no_id(self):
        self.assertEqual(self.gate("Edit notes", ["README.md", "decisions/D003-c.md"]), [])

    def test_graph_tooling_needs_no_id(self):
        self.assertEqual(self.gate("Tooling", [".gitattributes", ".githooks/pre-commit",
                                               ".github/workflows/decision-graph.yml"]), [])

    def test_merge_commit_passes(self):
        self.assertEqual(self.gate("Merge branch 'x'", ["src/a.py"]), [])


if __name__ == "__main__":
    unittest.main()
