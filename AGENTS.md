# Agent rules: decision-traced development

All AI coding in this repo goes through the project graph in `decisions/`. Use the `decision-trace` skill. The graph is the history of the project: every approach and every piece of work is a node.

## Nodes
- **Decision `D###`**: an approach. Template: `decisions/TEMPLATE-decision.md`.
- **Work `W###`**: a report of finished work, in `decisions/work/`. Template: `decisions/TEMPLATE-work.md`.

## The loop
1. Read `decisions/GRAPH.md`. Read every node that touches the task.
2. No accepted decision covers the task? Write a new decision with `status: proposed`. Tell Samuel the approach and stop. Write no code.
3. Samuel says yes in his own words. Then run `python decisions/check.py --approve D### --quote "his exact words"`. Never approve without his yes.
4. Write the code. Tag the main function or block with a comment such as `# D004 W007`.
5. Write the work record `W###`: what you did, which decisions it implements, which earlier work it builds on, your name as agent, and the test result. Then run `python decisions/check.py --verify W### --by "your name" --note "what you checked"`.
6. Run `python -m unittest discover -s decisions/tests` and `python decisions/check.py`. Both must pass.
7. Commit with a message that cites the decision and the work, for example `Implements D004, W007`.

## Editing earlier nodes
- Any node can be edited. The edit makes every node downstream of it STALE.
- An edited accepted decision needs Samuel's yes again (step 3).
- Clear stale nodes from the top down. For each one: re-read it against the edited node, fix the code or text if needed, then run `--verify`. Write in the note what you checked and what you changed.
- Never delete a node. Mark a decision `superseded` or `rejected`, or a work record `reverted`.

## Never
- Never write code for a proposed decision.
- Never run `--verify` without reading the node and its upstream nodes.
- Never use `git commit --no-verify`.
- Never edit `GRAPH.md` by hand.

To trace a problem: `python decisions/check.py --trace D004` and `python decisions/check.py --history`.

Enable the git hooks once per clone: `git config core.hooksPath .githooks`.
