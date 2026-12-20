# Agent rules: decision-traced development

All AI coding in this repo goes through the project graph in `decisions/`. Use the `decision-trace` skill if you have it. The graph is the history of the project: every approach, every task and every piece of work is a node.

## Nodes
- **Decision `D###`** in `decisions/`: an approach. Only Samuel's yes accepts it. Template: `decisions/TEMPLATE-decision.md`.
- **Task `T###`** in `decisions/tasks/`: what to build under accepted decisions, and the named tests that prove it. Written before any code. No approval needed. Template: `decisions/TEMPLATE-task.md`.
- **Work `W###`** in `decisions/work/`: your report of finished work. It closes tasks and lists the code files you changed. Template: `decisions/TEMPLATE-work.md`.

Decision → (implements) → Task → (closed by) → Work

## The graph is shared
Every AI that works in this repo uses this one graph. Other agents may be working at the same time.
- Pull before you start: `git pull`. Then run `python decisions/check.py`.
- Create nodes only with `python decisions/check.py --new decision|task|work "title" --by "your name"`. It picks the next free ID across all branches, so two agents never take the same ID.
- Claim a task before you work on it: `python decisions/check.py --claim T### --by "your name"`. If another agent holds it, leave it. Use `--force` only when Samuel or that agent agrees.
- Name yourself the same way everywhere (`--by`, `agent:`), for example `Claude (SDMAS session)` or `Codex`.
- Never edit another agent's open work. Ask in the work record's Open issues, or tell Samuel.
- After any merge or pull, run `python decisions/check.py`. Never merge `decisions/GRAPH.md` by hand: take either side, then run the checker to regenerate it.
- If two branches created the same ID, the checker reports a duplicate. The later branch renumbers its node with `--new` and moves its content.

## Keep the live board current
The live board is `decisions/dashboard.html`. Samuel reads it to see the project, so it must never fall behind the graph.
- `python decisions/check.py` rebuilds the board and `GRAPH.md` every time it runs.
- Run it after every change to a node, code file or test, and after every pull, merge, checkout or rebase.
- The git hooks rebuild it after each commit, merge, checkout and rewrite. Keep them enabled.
- Never edit the board by hand. Never commit it: it is local and git ignores it.

## The loop
1. Read `decisions/GRAPH.md`. Read every node that touches the task.
2. No accepted decision covers the approach? Write a decision with `status: proposed`. Explain it to Samuel in plain words and stop. Write no task and no code.
3. Samuel says yes in his own words. Run `python decisions/check.py --approve D### --quote "his exact words"`. Never approve without his yes.
4. Create the task with `--new task`, then claim it with `--claim`. Write the goal and the tests, named as `tests/test_x.py::TestX::test_y`. Run `python decisions/check.py --verify T### --by "your name" --note "what you checked"`.
5. Write the tests first, then the code. Tag the main function or block with a comment such as `# D004 T001 W002`.
6. Create the work record with `--new work`: `closes` the task, `files` lists every code file you changed. Run `--verify W###`. It runs the task's tests and writes the real result. If a test fails, verify refuses: fix the code.
7. Run `python decisions/check.py`, `python decisions/check.py --run-tests` and `python -m unittest discover -s decisions/tests`. All must pass.
8. Commit with a message that cites the chain, for example `Implements D004 via T001, W002`. Stage the work record in the same commit.

## Editing earlier nodes, code or tests
- Any node, code file or test file can be edited. The edit makes every node downstream STALE (red).
- Editing a file listed in a work record, or a test of its task, makes that work stale. Re-verify it; the tests run again.
- An edited accepted decision needs Samuel's yes again (step 3).
- Clear stale nodes from the top down. `--verify` refuses a node whose upstream is still stale. In the note, write what you checked and what you changed.
- Never delete a node. Mark a decision `superseded` or `rejected`, a task `dropped`, or a work record `reverted`.

## Never
- Never write a task or code for a proposed decision.
- Never write code without a task that names its tests.
- Never type a test result by hand. Only `--verify` writes it.
- Never run `--verify` without reading the node and its upstream nodes.
- Never use `git commit --no-verify`. Never edit `GRAPH.md` by hand.

To trace a problem: `python decisions/check.py --trace D004` and `python decisions/check.py --history`.

Enable the git hooks once per clone: `git config core.hooksPath .githooks`.
