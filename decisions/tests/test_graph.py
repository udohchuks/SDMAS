"""Integrity tests for the project graph and its checker.

Run from the repo root:
    python -m unittest discover -s decisions/tests -v

RealGraph    the graph committed in this repo is sound, approved and up to date.
Checker      every kind of broken graph is caught (throwaway folders).
Tasks        tasks name tests before code; work must close a task; the machine runs tests.
Staleness    an edit to a node or to code/test files makes everything downstream stale.
Approval     decisions need Samuel's yes, and again after an edit. Tasks do not.
CommitGate   code commits must cite a work record whose files and tests cover the change.
SharedGraph  many agents share one graph: free IDs across branches, task claims.
Dashboard    the local, view-only HTML page shows every node, its state and the timeline.
"""
import json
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

SECTIONS = {
    "decision": ("## Decision", "## Why", "## Rules out"),
    "task": ("## Goal", "## Tests", "## Done when"),
    "work": ("## Work", "## How it closes the tasks", "## Open issues"),
}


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


def task(tid, implements="[]", tests="[]", depends_on="[]", status="active", text="Test."):
    return f"""---
id: {tid}
title: Task {tid}
status: {status}
date: 2026-12-20
implements: {implements}
depends_on: {depends_on}
tests: {tests}
---

## Goal
{text}

## Tests
Test.

## Done when
Test.
"""


def work(wid, closes="[]", files="[]", depends_on="[]", status="done", text="Test."):
    return f"""---
id: {wid}
title: Work {wid}
status: {status}
date: 2026-12-20
agent: test
closes: {closes}
files: {files}
depends_on: {depends_on}
---

## Work
{text}

## How it closes the tasks
Test.

## Open issues
None
"""


PASSING = '''import unittest
from src.{mod} import value


class TestIt(unittest.TestCase):
    def test_value(self):
        self.assertEqual(value(), 1)
'''


def quiet(fn, *args):
    with contextlib.redirect_stdout(io.StringIO()):
        return fn(*args)


# ---------------------------------------------------------------- real graph

class RealGraph(unittest.TestCase):
    """The graph in this repo must be whole, approved, tested and up to date."""

    def setUp(self):
        self.nodes, self.load_errors = check.load_nodes()

    def test_every_record_loads(self):
        self.assertEqual(self.load_errors, [])
        self.assertEqual(len(check.node_paths()), len(self.nodes))

    def test_ids_match_kind_and_folder(self):
        folder = {"decision": "", "task": "tasks/", "work": "work/"}
        for nid, n in self.nodes.items():
            self.assertRegex(nid, r"^[DTW]\d{3}$")
            self.assertRegex(n["file"], rf"^{folder[n['kind']]}{nid}-")

    def test_required_fields_present(self):
        for nid, n in self.nodes.items():
            for key in ("title", "status", "date"):
                self.assertTrue(n.get(key), f"{nid} has no {key}")
            self.assertRegex(str(n["date"]), r"^\d{4}-\d{2}-\d{2}$", f"{nid} date")
            if n["kind"] == "work":
                self.assertTrue(n.get("agent"), f"{nid} has no agent")

    def test_required_sections_present(self):
        for nid, n in self.nodes.items():
            for s in SECTIONS[n["kind"]]:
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

    def test_task_tests_pass(self):
        self.assertEqual(quiet(check.cmd_run_tests), 0, "a closed task's tests fail")

    def test_graph_file_is_up_to_date(self):
        on_disk = (DEC / "GRAPH.md").read_text(encoding="utf-8").replace("\r\n", "\n")
        self.assertEqual(on_disk, check.render_graph(self.nodes),
                         "GRAPH.md is stale. Run: python decisions/check.py")

    def test_nodes_are_never_deleted(self):
        """A node that was ever committed must still exist. Supersede, drop or revert."""
        r = subprocess.run(["git", "log", "--diff-filter=D", "--name-only", "--format=",
                            "--", "decisions/"], cwd=REPO, capture_output=True, text=True)
        deleted_ids = {Path(f).name.split("-")[0] for f in r.stdout.split()
                       if re.match(r"^[DTW]\d{3}-", Path(f).name)}
        lost = sorted(deleted_ids - set(self.nodes))
        self.assertEqual(lost, [], f"nodes deleted from history: {lost}")


# ---------------------------------------------------------------- throwaway graphs

class TempGraph(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        for d in ("decisions/work", "decisions/tasks", "src", "tests"):
            (self.tmp / d).mkdir(parents=True)
        self._root, self._dec, self._py = check.ROOT, check.DEC_DIR, check._PYTEST
        check.ROOT, check.DEC_DIR = self.tmp, self.tmp / "decisions"
        check._PYTEST = False  # unittest runner: same logic, much faster to start

    def tearDown(self):
        check.ROOT, check.DEC_DIR, check._PYTEST = self._root, self._dec, self._py
        shutil.rmtree(self.tmp, ignore_errors=True)

    def write(self, name, text):
        p = self.tmp / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")
        return p

    def edit(self, name, old, new):
        p = self.tmp / name
        text = p.read_text(encoding="utf-8")
        self.assertIn(old, text, f"test setup: '{old}' not in {name}")
        p.write_text(text.replace(old, new), encoding="utf-8")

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

    def code(self, mod, value=1):
        self.write(f"src/{mod}.py", f"def value():  # test\n    return {value}\n")
        self.write(f"tests/test_{mod}.py", PASSING.format(mod=mod))

    def build_chain(self):
        """D001 <- D002 -> T001 -> W001 -> W002 (W002 also closes T002 under D001)."""
        self.write("decisions/D001-a.md", decision("D001"))
        self.write("decisions/D002-b.md", decision("D002", depends_on='["D001"]'))
        self.approve("D001")
        self.approve("D002")
        self.assertEqual(self.verify("D002"), 0)
        self.code("one")
        self.code("two")
        self.write("decisions/tasks/T001-x.md", task(
            "T001", implements='["D002"]', tests='["tests/test_one.py::TestIt::test_value"]'))
        self.write("decisions/tasks/T002-y.md", task(
            "T002", implements='["D001"]', tests='["tests/test_two.py::TestIt::test_value"]'))
        self.write("decisions/work/W001-x.md",
                   work("W001", closes='["T001"]', files='["src/one.py"]'))
        self.write("decisions/work/W002-y.md",
                   work("W002", closes='["T002"]', files='["src/two.py"]',
                        depends_on='["W001"]'))
        for nid in ("T001", "T002", "W001", "W002"):
            self.assertEqual(self.verify(nid), 0, f"verify {nid}")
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

    def test_decision_cannot_depend_on_task_or_work(self):
        self.build_chain()
        self.write("decisions/D003-c.md", decision("D003", depends_on='["T001"]'))
        self.assertFails("can only depend on decisions")

    def test_live_decision_on_superseded_dependency(self):
        self.write("decisions/D001-a.md", decision("D001", status="superseded"))
        self.write("decisions/D002-b.md", decision("D002", depends_on="[D001]"))
        self.write("decisions/D003-c.md", decision("D003", supersedes="[D001]"))
        self.assertFails("depends on D001, which is superseded")

    def test_supersede_without_marking_old(self):
        self.write("decisions/D001-a.md", decision("D001"))
        self.write("decisions/D002-b.md", decision("D002", supersedes="[D001]"))
        self.assertFails("not marked superseded")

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

    def test_graph_lists_nodes_edges_tasks_and_history(self):
        self.build_chain()
        nodes, _ = check.load_nodes()
        text = check.render_graph(nodes)
        self.assertIn("D001 --> D002", text)
        self.assertIn("D002 == implements ==> T001", text)
        self.assertIn("T001 == closed by ==> W001", text)
        self.assertIn("W001 --> W002", text)
        self.assertIn("## Tasks", text)
        self.assertIn("tests/test_one.py::TestIt::test_value", text)
        self.assertIn("## Work history", text)
        self.assertIn("1/1 pass", text)
        self.assertIn("approved by Samuel", text)


class Tasks(TempGraph):
    def setUp(self):
        super().setUp()
        self.write("decisions/D001-a.md", decision("D001"))
        self.approve("D001")

    def test_task_without_tests_refused(self):
        self.write("decisions/tasks/T001-x.md", task("T001", implements='["D001"]'))
        self.assertFails("must name at least one test")

    def test_task_with_badly_named_test_refused(self):
        self.write("decisions/tasks/T001-x.md",
                   task("T001", implements='["D001"]', tests='["tests/test_one.py"]'))
        self.assertFails("must look like")

    def test_task_must_implement_a_decision(self):
        self.write("decisions/tasks/T001-x.md",
                   task("T001", tests='["tests/test_one.py::TestIt::test_value"]'))
        self.assertFails("must implement at least one decision")

    def test_task_under_unapproved_decision_refused(self):
        self.write("decisions/D002-b.md", decision("D002"))
        self.write("decisions/tasks/T001-x.md", task(
            "T001", implements='["D002"]', tests='["tests/test_one.py::TestIt::test_value"]'))
        self.assertFails("no valid approval from Samuel")

    def test_task_needs_no_approval_and_may_name_tests_before_code(self):
        self.write("decisions/tasks/T001-x.md", task(
            "T001", implements='["D001"]', tests='["tests/test_one.py::TestIt::test_value"]'))
        self.assertEqual(self.verify("T001"), 0)
        self.assertEqual(self.problems(), [], "an open task may name tests not yet written")

    def test_work_must_close_a_task(self):
        self.code("one")
        self.write("decisions/work/W001-x.md", work("W001", files='["src/one.py"]'))
        self.assertFails("must close at least one task")

    def test_work_must_list_files(self):
        self.code("one")
        self.write("decisions/tasks/T001-x.md", task(
            "T001", implements='["D001"]', tests='["tests/test_one.py::TestIt::test_value"]'))
        self.write("decisions/work/W001-x.md", work("W001", closes='["T001"]'))
        self.assertFails("must list the code files")

    def test_work_listing_missing_file_refused(self):
        self.code("one")
        self.write("decisions/tasks/T001-x.md", task(
            "T001", implements='["D001"]', tests='["tests/test_one.py::TestIt::test_value"]'))
        self.write("decisions/work/W001-x.md",
                   work("W001", closes='["T001"]', files='["src/nothere.py"]'))
        self.assertFails("does not exist")

    def test_closed_task_tests_must_exist(self):
        self.code("one")
        self.write("decisions/tasks/T001-x.md", task(
            "T001", implements='["D001"]', tests='["tests/test_one.py::TestIt::test_missing"]'))
        self.write("decisions/work/W001-x.md",
                   work("W001", closes='["T001"]', files='["src/one.py"]'))
        self.assertFails("test tests/test_one.py::TestIt::test_missing of T001 does not exist")
        self.assertEqual(self.verify("T001"), 0)
        self.assertEqual(self.verify("W001"), 1, "verify must refuse a missing test")

    def test_verify_runs_tests_and_records_result(self):
        self.code("one")
        self.write("decisions/tasks/T001-x.md", task(
            "T001", implements='["D001"]', tests='["tests/test_one.py::TestIt::test_value"]'))
        self.write("decisions/work/W001-x.md",
                   work("W001", closes='["T001"]', files='["src/one.py"]'))
        self.assertFails("no test result")
        self.verify("T001")
        self.assertEqual(self.verify("W001"), 0)
        text = (self.tmp / "decisions/work/W001-x.md").read_text(encoding="utf-8")
        self.assertRegex(text, r'test_result: "1/1 pass \((pytest|unittest)\)"')
        self.assertEqual(self.problems(), [])

    def test_failing_test_blocks_verify(self):
        self.code("one", value=2)
        self.write("decisions/tasks/T001-x.md", task(
            "T001", implements='["D001"]', tests='["tests/test_one.py::TestIt::test_value"]'))
        self.write("decisions/work/W001-x.md",
                   work("W001", closes='["T001"]', files='["src/one.py"]'))
        self.verify("T001")
        self.assertEqual(self.verify("W001"), 1)
        self.assertFails("no test result")

    def test_work_on_dropped_task_refused(self):
        self.code("one")
        self.write("decisions/tasks/T001-x.md", task(
            "T001", implements='["D001"]', tests='["tests/test_one.py::TestIt::test_value"]',
            status="dropped"))
        self.write("decisions/work/W001-x.md",
                   work("W001", closes='["T001"]', files='["src/one.py"]'))
        self.assertFails("which is dropped")

    def test_task_on_superseded_decision_flagged(self):
        self.write("decisions/tasks/T001-x.md", task(
            "T001", implements='["D001"]', tests='["tests/test_one.py::TestIt::test_value"]'))
        self.edit("decisions/D001-a.md", "status: accepted", "status: superseded")
        self.write("decisions/D002-b.md", decision("D002", supersedes='["D001"]'))
        self.assertFails("implements D001, which is superseded")

    def test_run_tests_reports_failures(self):
        self.code("one")
        self.write("decisions/tasks/T001-x.md", task(
            "T001", implements='["D001"]', tests='["tests/test_one.py::TestIt::test_value"]'))
        self.write("decisions/work/W001-x.md",
                   work("W001", closes='["T001"]', files='["src/one.py"]'))
        self.verify("T001")
        self.verify("W001")
        self.assertEqual(quiet(check.cmd_run_tests), 0)
        self.write("src/one.py", "def value():\n    return 3\n")
        self.assertEqual(quiet(check.cmd_run_tests), 1)


class Staleness(TempGraph):
    def test_edit_makes_every_downstream_node_stale(self):
        self.build_chain()
        self.edit("decisions/D001-a.md", "## Decision\nTest.", "## Decision\nChanged.")
        errors = " ".join(self.problems())
        for nid in ("D002", "T001", "T002", "W001", "W002"):
            self.assertIn(f"STALE {nid}", errors)

    def test_code_edit_makes_work_and_downstream_stale(self):
        self.build_chain()
        self.write("src/one.py", "def value():  # edited\n    return 1\n")
        errors = " ".join(self.problems())
        self.assertIn("STALE W001: its code or test files changed", errors)
        self.assertIn("STALE W002: W001 changed", errors)
        self.assertNotIn("STALE T001", errors)

    def test_test_edit_makes_work_stale(self):
        self.build_chain()
        self.edit("tests/test_one.py", "assertEqual(value(), 1)", "assertEqual(value(), 1)  # x")
        self.assertFails("STALE W001: its code or test files changed")

    def test_reverify_after_code_edit_reruns_tests(self):
        self.build_chain()
        self.write("src/one.py", "def value():\n    return 5\n")
        self.assertEqual(self.verify("W001"), 1, "tests now fail, verify must refuse")
        self.write("src/one.py", "def value():\n    return 1  # fixed\n")
        self.assertEqual(self.verify("W001"), 0)
        self.assertEqual(self.verify("W002"), 0)
        self.assertEqual(self.problems(), [])

    def test_upstream_must_be_verified_first(self):
        self.build_chain()
        self.edit("decisions/D002-b.md", "## Decision\nTest.", "## Decision\nChanged.")
        self.approve("D002")
        self.assertEqual(self.verify("W001"), 1, "W001 must wait for T001")
        self.assertEqual(self.verify("T001"), 0)
        self.assertEqual(self.verify("W002"), 1, "W002 must wait for W001")
        self.assertEqual(self.verify("W001"), 0)
        self.assertEqual(self.verify("W002"), 0)
        self.assertEqual(self.problems(), [])

    def test_new_node_must_be_verified_against_its_dependencies(self):
        self.build_chain()
        self.write("decisions/D003-c.md", decision("D003", depends_on='["D001"]'))
        self.assertFails("STALE D003: never verified against D001")
        self.assertEqual(self.verify("D003"), 0)
        self.assertEqual(self.problems(), [])

    def test_log_and_status_changes_do_not_cascade(self):
        self.build_chain()
        self.verify("D002")
        self.approve("D001")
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

    def test_only_decisions_can_be_approved(self):
        self.build_chain()
        self.assertEqual(quiet(check.cmd_approve, "T001", "yes"), 1)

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
        self.assertEqual(self.gate("Implements D002 via T001, W001",
                                   ["src/one.py", "tests/test_one.py",
                                    "decisions/work/W001-x.md"]), [])

    def test_no_work_record_blocked(self):
        self.assertTrue(self.gate("Implements D002", ["src/one.py"]))

    def test_work_cited_but_not_staged_blocked(self):
        self.assertTrue(self.gate("Implements D002 via T001, W001", ["src/one.py"]))

    def test_code_outside_work_files_blocked(self):
        errors = self.gate("Implements D002 via T001, W001",
                           ["src/one.py", "src/other.py", "decisions/work/W001-x.md"])
        self.assertTrue(any("src/other.py" in e for e in errors), errors)

    def test_unknown_id_blocked(self):
        self.assertTrue(self.gate("Implements T001, W001, D099",
                                  ["src/one.py", "decisions/work/W001-x.md"]))

    def test_docs_only_needs_no_id(self):
        self.assertEqual(self.gate("Edit notes", ["README.md", "decisions/D001-a.md"]), [])

    def test_graph_tooling_needs_no_id(self):
        self.assertEqual(self.gate("Tooling", [".gitattributes", ".gitignore", ".githooks/pre-commit",
                                               ".github/workflows/decision-graph.yml"]), [])

    def test_merge_commit_passes(self):
        self.assertEqual(self.gate("Merge branch 'x'", ["src/a.py"]), [])


class SharedGraph(TempGraph):
    def setUp(self):
        super().setUp()
        for kind in ("decision", "task", "work"):
            shutil.copy(DEC / f"TEMPLATE-{kind}.md", self.tmp / "decisions")

    def git(self, *args):
        subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *args],
                       cwd=self.tmp, capture_output=True, check=True)

    def test_new_takes_next_free_id_and_fills_template(self):
        self.write("decisions/tasks/T004-x.md", task("T004"))
        self.assertEqual(quiet(check.cmd_new, "task", "Load the pool", None), 0)
        p = self.tmp / "decisions/tasks/T005-load-the-pool.md"
        self.assertTrue(p.is_file())
        text = p.read_text(encoding="utf-8")
        self.assertIn("id: T005", text)
        self.assertIn("title: Load the pool", text)
        self.assertNotIn("YYYY-MM-DD", text)

    def test_new_work_records_agent(self):
        quiet(check.cmd_new, "work", "Pool list", "agent-7")
        text = (self.tmp / "decisions/work/W001-pool-list.md").read_text(encoding="utf-8")
        self.assertIn("agent: agent-7", text)

    def test_new_sees_ids_on_other_branches(self):
        self.git("init", "-q", "-b", "main")
        self.git("add", "-A")
        self.git("commit", "-qm", "base")
        self.git("checkout", "-qb", "other-agent")
        self.write("decisions/tasks/T007-theirs.md", task("T007"))
        self.git("add", "-A")
        self.git("commit", "-qm", "their task")
        self.git("checkout", "-q", "main")
        self.assertFalse((self.tmp / "decisions/tasks/T007-theirs.md").exists())
        quiet(check.cmd_new, "task", "Mine", None)
        self.assertTrue((self.tmp / "decisions/tasks/T008-mine.md").is_file())

    def test_new_rejects_unknown_kind(self):
        self.assertEqual(quiet(check.cmd_new, "idea", "x", None), 1)

    def test_claim_and_refuse_second_agent(self):
        self.build_chain()
        self.write("decisions/tasks/T003-z.md", task(
            "T003", implements='["D001"]', tests='["tests/test_one.py::TestIt::test_value"]'))
        self.verify("T003")
        self.assertEqual(quiet(check.cmd_claim, "T003", "agent-a", False), 0)
        self.assertEqual(quiet(check.cmd_claim, "T003", "agent-b", False), 1)
        self.assertEqual(quiet(check.cmd_claim, "T003", "agent-a", False), 0)
        self.assertEqual(quiet(check.cmd_claim, "T003", "agent-b", True), 0)
        text = (self.tmp / "decisions/tasks/T003-z.md").read_text(encoding="utf-8")
        self.assertIn('assignee: "agent-b"', text)
        self.assertIn("taken over from agent-a", text)

    def test_claim_does_not_make_downstream_stale(self):
        self.build_chain()
        self.write("decisions/tasks/T003-z.md", task(
            "T003", implements='["D001"]', tests='["tests/test_one.py::TestIt::test_value"]'))
        self.verify("T003")
        quiet(check.cmd_claim, "T003", "agent-a", False)
        self.assertEqual(self.problems(), [])

    def test_closed_task_cannot_be_claimed(self):
        self.build_chain()
        self.assertEqual(quiet(check.cmd_claim, "T001", "agent-a", False), 1)

    def test_only_tasks_can_be_claimed(self):
        self.build_chain()
        self.assertEqual(quiet(check.cmd_claim, "D001", "agent-a", False), 1)

    def test_graph_shows_assignee(self):
        self.build_chain()
        self.write("decisions/tasks/T003-z.md", task(
            "T003", implements='["D001"]', tests='["tests/test_one.py::TestIt::test_value"]'))
        quiet(check.cmd_claim, "T003", "agent-a", False)
        nodes, _ = check.load_nodes()
        self.assertIn("| agent-a | open |", check.render_graph(nodes))


class Dashboard(TempGraph):
    def page(self):
        nodes, _ = check.load_nodes()
        return check.render_dashboard(nodes, commits={})

    def data(self, html):
        m = re.search(r"const DATA = (\[.*?\]);\n", html, re.S)
        self.assertIsNotNone(m, "no embedded data")
        return json.loads(m.group(1).replace("<\\/", "</"))

    def test_generates_self_contained_page(self):
        self.build_chain()
        html = self.page()
        self.assertTrue(html.startswith("<!DOCTYPE html>"))
        self.assertNotRegex(html, r"(?i)<script[^>]+src=|<link[^>]+href=|@import|fetch\(|XMLHttpRequest")
        self.assertNotRegex(html, r"https?://(?!www\.w3\.org/2000/svg)")

    def test_check_writes_the_page(self):
        self.build_chain()
        nodes, _ = check.load_nodes()
        check.write_dashboard(nodes)
        self.assertTrue((self.tmp / "decisions/dashboard.html").is_file())

    def test_every_node_appears(self):
        self.build_chain()
        ids = {n["id"] for n in self.data(self.page())}
        self.assertEqual(ids, {"D001", "D002", "T001", "T002", "W001", "W002"})

    def test_stale_and_proposed_marked(self):
        self.build_chain()
        self.write("decisions/D003-c.md", decision("D003"))
        self.edit("decisions/D001-a.md", "## Decision\nTest.", "## Decision\nChanged.")
        by = {n["id"]: n for n in self.data(self.page())}
        self.assertEqual(by["D003"]["status"], "proposed")
        self.assertEqual(by["D001"]["state"], "needs approval")
        self.assertEqual(by["W001"]["state"], "STALE")
        self.assertTrue(by["W001"]["reasons"])
        self.assertEqual(by["D002"]["state"], "STALE")

    def test_work_shows_agent_tests_and_files(self):
        self.build_chain()
        by = {n["id"]: n for n in self.data(self.page())}
        self.assertEqual(by["W001"]["agent"], "test")
        self.assertRegex(by["W001"]["test_result"], r"^1/1 pass")
        self.assertEqual(by["W001"]["files"], ["src/one.py"])
        self.assertEqual(by["T001"]["closed_by"], ["W001"])

    def test_commits_are_linked(self):
        self.build_chain()
        nodes, _ = check.load_nodes()
        commits = {"W001": [{"sha": "abc1234", "date": "2026-12-20", "author": "t",
                             "subject": "Implements D002 via T001, W001"}]}
        by = {n["id"]: n for n in self.data(check.render_dashboard(nodes, commits))}
        self.assertEqual(by["W001"]["commits"][0]["sha"], "abc1234")

    def test_text_cannot_break_out_of_the_page(self):
        self.write("decisions/D001-a.md", decision("D001", title="Evil </script><b>x"))
        html = self.page()
        self.assertEqual(html.count("</script>"), 1)
        self.assertEqual(self.data(html)[0]["title"], "Evil </script><b>x")

    def test_view_only(self):
        html = self.page()
        self.assertNotRegex(html, r"(?i)<form|<button|<input|approve\(|method=")


if __name__ == "__main__":
    unittest.main()
