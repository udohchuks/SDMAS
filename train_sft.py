"""Adaptive SFT dataset builder and masked shared-LoRA trainer (D001 D008 D009).

Implements METHODOLOGY.md sections 4 and 5:
- Refuses test and development tasks and deduplicates identical episode keys.
- Computes first-attempt mastery separately from STaR retry repairs.
- Draws one buffer-sized pass via sampler.Sampler (80% adaptive / 20% uniform,
  drawing each dual-view unit once and then picking one eligible view).
- Masks loss strictly to target assistant reply tokens (-100 on system, user,
  images, tool schemas, and any masked error context).
- Raises sampler.BootstrapError when no verified units survive.
"""
# D001 D006 D008 D009 D012 T030 T031 W032
import argparse
from collections import Counter
import json
from pathlib import Path
import time

import extract
from curriculum import CHECK_TASKS
import hindsight
import liveboard
import memorising
import plan_check
import progress
import sampler
import serve
import star

SPLIT = Path(__file__).resolve().parent / "splits" / "sdmas_5_1_3.json"
DEFAULT_MODEL = "Qwen/Qwen3.5-4B"  # D031
DEFAULT_LR = 1e-4
DEFAULT_SEED = 20261220
ADAPTIVE_SHARE = 0.8
DEFAULT_LORA = {
    "r": 16,
    "lora_alpha": 32,
    "lora_dropout": 0.05,
    "target_modules": ["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
}


def check_tasks(tasks):
    """Only training tasks may enter SFT (D012 T031 W032)."""
    split = json.loads(SPLIT.read_text(encoding="utf8"))
    held_out = {t.replace("_", ""): t for t in [*split["test"], *split["development"]]}
    leak = {held_out[k] for k in (t.lower().replace("_", "") for t in tasks) if k in held_out}
    if leak:
        raise ValueError(f"test and development tasks cannot enter SFT: {sorted(leak)}")
    check = set(tasks) & CHECK_TASKS
    if check:
        raise ValueError(f"check tasks cannot enter SFT (D025): {sorted(check)}")


def check_records(records):
    check_tasks([r.get("task", "") for r in records if r.get("task")])


def build_dataset(records, turns_list):
    """Deduplicate records and attach episode keys to units and turns."""
    check_records(records)
    if len(records) != len(turns_list):
        raise ValueError("records and turns_list must have the same length")
    # D020 T032 W033: refused calls are not part of the episode key, so prefer
    # the clean run when the same executed calls appear twice.
    best = {}
    for rec, turns in zip(records, turns_list):
        old = best.get(rec["episode"])
        if old is None or (rec["outcome"]["complete"] and not old[0]["outcome"]["complete"]):
            best[rec["episode"]] = (rec, turns)
    kept_recs, units, turns_by_episode = [], [], {}
    for ep, (rec, turns) in best.items():
        kept_recs.append(rec)
        turns_by_episode[ep] = dict(turns)
        for u in rec.get("units", []):
            item = dict(u)
            item["episode"] = ep
            item["task"] = rec.get("task")
            units.append(item)
    return {"records": kept_recs, "units": units, "turns_by_episode": turns_by_episode}


def sample_pass(units, turns_by_episode, p, seed=DEFAULT_SEED, adaptive_share=ADAPTIVE_SHARE):
    """Draw one buffer-sized 80/20 pass with replacement; each unit is drawn once per draw."""
    sp = sampler.Sampler(units, p, seed=seed, adaptive_share=adaptive_share)
    by_id = {u["id"]: u for u in units}
    examples = []
    for _ in range(len(units)):
        entry = sp.draw()
        unit = by_id[entry["unit"]]
        turns = turns_by_episode.get(unit["episode"], {})
        examples.extend({**ex, "task": unit.get("task")}
                        for ex in star.build_sft_examples(unit, turns, view=entry["view"]))
    return {"examples": examples, "draw_log": sp.log, "p": dict(sp.p)}


def build_labels(full_ids, prompt_len):
    """Mask every prompt token with -100; supervise only target assistant tokens."""
    if prompt_len < 0 or prompt_len >= len(full_ids):
        raise ValueError("target sequence must contain at least one supervised token")
    return [-100] * prompt_len + list(full_ids[prompt_len:])


class AlignError(ValueError):
    """A stored run whose logs do not describe the same turns."""


# D008 T031 W032
def align_turns(steps, turns):
    """The logged turn behind each trajectory step, in step order.

    Both robots can act at the same step number, and RoboTalk numbers steps
    after the fact. Each robot's own turn order is the only shared key.
    """
    queues = {}
    for t in turns:
        queues.setdefault(t["agent"], []).append(t)
    counts = Counter(s["agent"] for s in steps)
    logged = {agent: len(q) for agent, q in queues.items()}
    if dict(counts) != logged:
        raise AlignError(f"trajectory has {dict(counts)} turns, log has {logged}")
    used, out = Counter(), []
    for k, s in enumerate(steps):
        agent = s["agent"]
        turn = queues[agent][used[agent]]
        used[agent] += 1
        tool = s["proposal"].get("tool")
        got = turn["attempts"][-1]["tool"]
        if tool is not None and tool != got:
            raise AlignError(f"step {k}: {agent} ran {tool}, log has {got}")
        out.append(turn)
    return out


def match_episodes(trajs, captured):
    """Logged episode number for each trajectory, or None.

    A scene can run twice (D019), so repeats match in run order.
    """
    scenes = {}
    for c in captured:
        eps = scenes.setdefault((c["task"], c["trajectory_id"]), [])
        if c["episode"] not in eps:
            eps.append(c["episode"])
    rows = {}
    for i, tr in enumerate(trajs):
        rows.setdefault((tr["task_name"], tr["trajectory_id"]), []).append(i)
    out = [None] * len(trajs)
    for key, idx in rows.items():
        eps = sorted(scenes.get(key, []))
        if len(eps) != len(idx):  # a crashed episode may have logged no turn
            idx = [i for i in idx if "steps" in trajs[i]]
        if len(eps) == len(idx):
            for i, ep in zip(idx, eps):
                out[i] = ep
    return out


def _ran(step):
    return bool(step.get("executed") and step.get("legal") is not False
                and step.get("sim_success") is not False)


# D006 T031 W032
def executed_reads(steps, events, index):
    """Board reads by executed step. The board logs rejected turns too."""
    turns = [{"agent": s["agent"], "tool": s["proposal"].get("tool")} for s in steps]
    events = list(events)
    for agent in {t["agent"] for t in turns}:
        # The board drops a refused post when the next cycle starts. A refused
        # post on a robot's last turn has no next cycle, so drop it here.
        last = max(k for k, t in enumerate(turns) if t["agent"] == agent)
        at = max((n for n, e in enumerate(events) if e["agent"] == agent and e["event"] != "read"), default=None)
        if last not in index and at is not None and events[at]["event"] == "post":
            events[at] = {"agent": agent, "event": "act"}
    out = {}
    for agent, entries in extract.board_reads({"steps": turns}, events).items():
        for r in entries:
            later = [k for k in range(r["before"], len(steps)) if k in index and steps[k]["agent"] == agent]
            if not later:
                continue
            missing = [k for k in r["posts"] if k not in index]
            if missing:
                raise AlignError(f"read posts at steps {missing} never executed")
            out.setdefault(agent, []).append(
                {"before": index[later[0]], "posts": [index[k] for k in r["posts"]]})
    return out


# D024 T036 W037
def drop_wrong_plans(rec, turns, sym, trail, reads):
    """Remove steps whose plan is wrong as targets. Runs from before the plan line pass unchanged.

    A segment goes too when the step that earned its milestone is removed. A
    whole clean finish keeps its other steps.
    """
    wrong = {}
    for idx, turn in list(turns.items()):
        if "plan" not in turn:
            continue
        step = sym["steps"][idx]
        before = next((c["before"] for c in trail["commits"] if c["index"] == idx), None)
        if before is None:
            before = next((c["after"] for c in reversed(trail["commits"]) if c["index"] < idx), sym["initial_state"])
        posts = [sym["steps"][p]["args"].get("message", "") for r in reads.get(step["agent"], [])
                 if r["before"] <= idx for p in r["posts"]]
        why = plan_check.why_wrong(turn["plan"], step["agent"], step["tool"], step["args"], before, posts)
        if why:
            wrong[idx] = why
            del turns[idx]
    earned = {i for m in progress.milestones(sym, trail).values() for i in m["credited_at"]}
    rec["units"] = [u for u in rec["units"] if u["kind"] == "complete"
                    or not any(i in wrong and i in earned for idx in u["targets"].values() for i in idx)]
    return wrong


def _load_episode(tr, initial, star_turns, cap_turns, events, allow_recovery):
    """Return (record, turns by executed step, attempt-0 outcome per milestone)."""
    steps = tr["steps"]
    logged = align_turns(steps, star_turns)
    stored = align_turns(steps, cap_turns)
    index, exec_steps, attempt_log, turns = {}, [], {}, {}
    for k, s in enumerate(steps):
        if not _ran(s):
            continue
        p = s["proposal"]
        args = dict(p.get("args") or {})
        if p["tool"] == "communicate" and "to" not in args:
            args["to"] = "agent_1" if s["agent"] == "agent_0" else "agent_0"
        idx = index[k] = len(exec_steps)
        exec_steps.append({"step": idx, "agent": s["agent"], "tool": p["tool"], "args": args, "reasoning": "live"})
        attempt_log[idx] = logged[k]["attempts"]
        if stored[k].get("resolved", True):
            turns[idx] = stored[k]
    if not exec_steps:
        return None
    sym = {**initial, "steps": exec_steps}
    # D020 T032 W033: a refused call never reaches the replay, so pass it on.
    rec = star.build_views(sym, attempt_log, reads=executed_reads(steps, events, index),
                           allow_recovery=allow_recovery, rejected=not all(_ran(s) for s in steps))
    rec["task"] = tr["task_name"]
    trail = progress.trail(sym)
    rec["wrong_plans"] = drop_wrong_plans(rec, turns, sym, trail, executed_reads(steps, events, index))
    # D029 T040 W041: after the plan filter, so a wrong plan is never a target here either.
    rec["hindsight"] = hindsight.examples(tr["task_name"], sym, trail, turns, executed_reads(steps, events, index))
    reached = star.reached_milestones(sym, trail)
    outcome = {}
    for name, info in progress.milestones(sym, trail).items():
        # D009: None means no opportunity, so it is not counted as a failure.
        first = False if name in reached else None
        if info["credited_at"]:
            first = attempt_log[info["credited_at"][0]][0].get("error") is None
        outcome[name] = {"first_attempt": first}
    return rec, turns, outcome


def load_collection(run_dirs, dataset_root, allow_recovery=True):
    """Load star.py output folders into verified records, turns, and attempt-0 mastery.

    An episode whose logs disagree is left out and listed in stats["skipped"].
    """
    if isinstance(run_dirs, (str, Path)):
        run_dirs = [run_dirs]
    records, turns_list, mastery_eps, skipped = [], [], [], []
    for run_dir in run_dirs:  # D020 T032 W033: one folder per task
        for total, part in zip((records, turns_list, mastery_eps, skipped),
                               _load_run(run_dir, dataset_root, allow_recovery)):
            total.extend(part)
    ds = build_dataset(records, turns_list)
    p = star.first_attempt_mastery(mastery_eps) if mastery_eps else {}
    wrong = Counter(why for r in ds["records"] for why in r.get("wrong_plans", {}).values())
    ds["hindsight"] = [ex for r in ds["records"] for ex in r.get("hindsight", [])]
    return ds, p, {**star.summary_stats(ds["records"]), "wrong_plans": dict(wrong),
                   "hindsight": len(ds["hindsight"]), "skipped": skipped}


def _load_run(run_dir, dataset_root, allow_recovery):
    run_path = Path(run_dir)
    ds_root = Path(dataset_root)

    def lines(name):
        return [json.loads(l) for l in (run_path / name).read_text(encoding="utf8").splitlines() if l.strip()]

    trajs, captured = lines("live_sim_trajectories.jsonl"), lines("sft_turns.jsonl")
    board_eps = json.loads((run_path / "board_log.json").read_text(encoding="utf8"))
    star_eps = json.loads((run_path / "star_log.json").read_text(encoding="utf8"))
    check_tasks([tr["task_name"] for tr in trajs])
    memorising.check_layout(trajs)
    resumed = (run_path / "resume_plan.json").exists()

    cap_by_ep = {}
    for c in captured:
        cap_by_ep.setdefault(c["episode"], []).append(c)

    records, turns_list, mastery_eps, skipped = [], [], [], []
    for i, (tr, ep) in enumerate(zip(trajs, match_episodes(trajs, captured))):
        try:
            if "steps" not in tr:
                raise AlignError(f"no steps ({tr.get('termination')})")
            if ep is None:
                raise AlignError("no logged episode matches this trajectory")
            orig = json.loads((ds_root / tr["task_name"] / tr["trajectory_id"]
                               / "original_trajectory.json").read_text(encoding="utf8"))
            initial = {"composite_task": orig["composite_task"], "initial_state": orig["initial_state"]}
            board_ep = star_eps[ep][0].get("board_episode") if star_eps[ep] else None
            events = (board_eps[board_ep] if board_ep is not None
                      else [e for e in board_eps if e][ep])
            loaded = _load_episode(tr, initial, star_eps[ep], cap_by_ep[ep], events, allow_recovery)
        except ValueError as exc:
            skipped.append({"run": run_path.name, "trajectory": i, "task": tr["task_name"],
                            "trajectory_id": tr["trajectory_id"], "reason": str(exc)})
            print(f"[skip] {i} {tr['task_name']}/{tr['trajectory_id']}: {exc}")
            continue
        if loaded is None:
            continue
        rec, turns, outcome = loaded
        if resumed:
            # D023 T034 W035: a hinted try counts only as a whole clean finish,
            # and it says nothing about what the robots can do without a hint.
            if not rec["outcome"]["complete"]:
                continue
            outcome = None
        records.append(rec)
        turns_list.append(turns)
        if outcome is not None:
            mastery_eps.append(outcome)
    return records, turns_list, mastery_eps, skipped


# D009 T031 W032
def target_message(text, plan=""):
    """The assistant message for one stored reply.

    RoboTalk stores a tool call as JSON. The model is prompted for, and vLLM
    parses, the chat template's own tool-call form. Let the template write it.
    """
    name, args = liveboard.tool_call(text)
    if not name:
        raise ValueError(f"training target is not a tool call: {text[:80]!r}")
    return {"role": "assistant", "content": plan,  # D024 T035 W036
            "tool_calls": [{"type": "function", "function": {"name": name, "arguments": args}}]}


def render_texts(processor, ex):
    """Prompt text, and the same text with the target after it."""
    msgs = list(ex["messages"])
    kw = {"tools": ex.get("tool_schemas") or None, "tokenize": False, "enable_thinking": False}
    prompt = processor.apply_chat_template(msgs, add_generation_prompt=True, **kw)
    full = processor.apply_chat_template([*msgs, target_message(ex["target_text"], ex.get("plan", ""))],
                                         add_generation_prompt=False, **kw)
    if not full.startswith(prompt) or len(full) == len(prompt):
        raise ValueError("chat template changed the prompt when the target was added")
    return prompt, full


def _render_inputs(processor, ex):
    from PIL import Image

    prompt_text, full_text = render_texts(processor, ex)
    paths = ex.get("image_paths", [])
    slots = sum(item.get("type") == "image" for m in ex["messages"]
                if isinstance(m.get("content"), list) for item in m["content"])
    if slots != len(paths):
        raise ValueError(f"prompt has {slots} image slots but {len(paths)} stored images")
    kw = {"return_tensors": "pt"}
    if paths:
        kw["images"] = [Image.open(p).convert("RGB") for p in paths]
    p_in = processor(text=[prompt_text], **kw)
    f_in = processor(text=[full_text], **kw)
    prompt_ids = p_in["input_ids"][0].tolist()
    full_ids = f_in["input_ids"][0].tolist()
    if full_ids[:len(prompt_ids)] != prompt_ids:
        raise ValueError("prompt tokens are not a prefix of the training tokens")
    return f_in, build_labels(full_ids, len(prompt_ids))


def served_picture_size(processor):
    """D014 T034 W035: train on pictures at the size the server uses. Maps are stored at 6000 by 4800."""
    processor.image_processor.size = {"shortest_edge": serve.IMAGE_PIXELS, "longest_edge": serve.IMAGE_PIXELS}


# D028 T039 W040
def largest(examples, n):
    """The n examples that need the most memory: most pictures first, then the longest text."""
    return sorted(examples, key=lambda ex: (len(ex.get("image_paths", [])), len(json.dumps(ex["messages"]))),
                  reverse=True)[:n]


def train_lora(examples, out_dir, *, model_id=DEFAULT_MODEL, cache_dir="/workspace/hf/hub",
               epochs=1, lr=DEFAULT_LR, grad_accum=4, seed=DEFAULT_SEED, lora_cfg=None, merge_dir=None,
               checkpointing=False, save=True):
    """Train one shared LoRA adapter with target-only loss masking."""
    import torch
    from peft import LoraConfig, get_peft_model
    from transformers import AutoModelForImageTextToText, AutoProcessor

    if not examples:
        raise sampler.BootstrapError("no SFT examples constructed from sampled units")
    torch.manual_seed(seed)
    out_path = Path(out_dir)
    out_path.mkdir(parents=True, exist_ok=True)
    t0 = time.perf_counter()

    processor = AutoProcessor.from_pretrained(model_id, cache_dir=cache_dir)
    served_picture_size(processor)
    model = AutoModelForImageTextToText.from_pretrained(
        model_id, cache_dir=cache_dir, torch_dtype=torch.bfloat16, device_map="auto"
    )
    cfg = dict(DEFAULT_LORA if lora_cfg is None else lora_cfg)
    model = get_peft_model(model, LoraConfig(task_type="CAUSAL_LM", bias="none", **cfg))
    if checkpointing:  # less memory, more time
        model.gradient_checkpointing_enable(gradient_checkpointing_kwargs={"use_reentrant": False})
    model.train()
    opt = torch.optim.AdamW(model.parameters(), lr=lr)
    opt.zero_grad()

    losses = []
    supervised_tokens = 0
    step_count = 0
    for epoch in range(epochs):
        for n, ex in enumerate(examples, 1):
            inputs, labels = _render_inputs(processor, ex)
            sup = sum(1 for x in labels if x != -100)
            supervised_tokens += sup
            inputs = {k: v.to(model.device) if hasattr(v, "to") else v for k, v in inputs.items()}
            inputs["labels"] = torch.tensor([labels], dtype=torch.long, device=model.device)
            loss = model(**inputs).loss
            (loss / grad_accum).backward()
            losses.append(float(loss.detach().cpu()))
            if n % grad_accum == 0 or n == len(examples):
                torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
                opt.step()
                opt.zero_grad()
                step_count += 1
            print(f"[sft] epoch={epoch+1}/{epochs} ex={n}/{len(examples)} sup_tok={sup} loss={losses[-1]:.4f}", flush=True)

    adapter_dir = out_path / "adapter"
    if save:
        model.save_pretrained(adapter_dir)
        processor.save_pretrained(adapter_dir)
    peak_mb = round(torch.cuda.max_memory_allocated() / 1e6, 1) if torch.cuda.is_available() else 0.0
    log = {
        "model": model_id,
        "seed": seed,
        "epochs": epochs,
        "lr": lr,
        "grad_accum": grad_accum,
        "checkpointing": checkpointing,
        "saved": save,
        "lora": cfg,
        "examples": len(examples),
        "optimizer_steps": step_count,
        "supervised_tokens": supervised_tokens,
        "losses": losses,
        "mean_loss": sum(losses) / len(losses),
        "peak_vram_mb": peak_mb,
        "elapsed_s": round(time.perf_counter() - t0, 2),
    }
    (out_path / "training_log.json").write_text(json.dumps(log, indent=2) + "\n", encoding="utf8")
    if merge_dir:  # D020 T032 W033: plain weights, so serve.py's command can serve the next round
        model.merge_and_unload().save_pretrained(merge_dir)
        processor.save_pretrained(merge_dir)
    return log


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-dir", required=True, nargs="+")
    ap.add_argument("--dataset-root", required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--model", default=DEFAULT_MODEL)
    ap.add_argument("--cache-dir", default="/workspace/hf/hub")
    ap.add_argument("--seed", type=int, default=DEFAULT_SEED)
    ap.add_argument("--epochs", type=int, default=1)
    ap.add_argument("--lr", type=float, default=DEFAULT_LR)
    ap.add_argument("--grad-accum", type=int, default=4)
    ap.add_argument("--no-recovery", action="store_true")
    ap.add_argument("--merge-dir", help="also save the base model with the adapter merged in")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--checkpointing", action="store_true", help="use less memory and more time")
    ap.add_argument("--fit-test", type=int, metavar="N",
                    help="run the N largest examples to measure memory, and keep no weights")
    args = ap.parse_args()
    import native
    native.fixture()  # puts the pinned RoboTalk on sys.path

    ds, p, stats = load_collection(args.run_dir, args.dataset_root, allow_recovery=not args.no_recovery)
    print("STATS:", json.dumps(stats))
    print("MASTERY_P:", json.dumps(p))
    batch = sample_pass(ds["units"], ds["turns_by_episode"], p, seed=args.seed)
    drawn = len(batch["examples"])
    if not args.fit_test:
        batch["examples"] = hindsight.mix(batch["examples"], ds["hindsight"], args.seed)
    spread, trouble = memorising.spread(batch["examples"]), memorising.problems(batch["examples"])
    print("SPREAD:", json.dumps(spread, indent=1))
    for line in trouble:
        print("LIMIT:", line)
    out = Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / "sft_plan.json").write_text(json.dumps({
        "stats": stats,
        "mastery_p": p,
        "draw_log": batch["draw_log"],
        "drawn_examples": drawn,
        "hindsight_examples": sum(ex["view"] == "hindsight" for ex in batch["examples"]),
        "sampled_examples": len(batch["examples"]),
        "spread": spread,
        "limits_broken": trouble,
    }, indent=2) + "\n", encoding="utf8")
    print(f"SAMPLED: {len(batch['draw_log'])} draws -> {len(batch['examples'])} supervised examples")
    if args.dry_run:
        return
    if args.fit_test:
        log = train_lora(largest(batch["examples"], args.fit_test), out, model_id=args.model, cache_dir=args.cache_dir,
                         grad_accum=1, seed=args.seed, checkpointing=args.checkpointing, save=False)
        print("FIT_TEST:", json.dumps({k: log[k] for k in ("model", "examples", "checkpointing", "peak_vram_mb", "elapsed_s")}))
        return
    if trouble:
        raise SystemExit("training refused: the pass breaks the limits above (D025)")
    log = train_lora(batch["examples"], out, model_id=args.model, cache_dir=args.cache_dir,
                     epochs=args.epochs, lr=args.lr, grad_accum=args.grad_accum, seed=args.seed,
                     merge_dir=args.merge_dir, checkpointing=args.checkpointing)
    print("TRAIN_DONE:", json.dumps({k: v for k, v in log.items() if k != "losses"}))


if __name__ == "__main__":
    main()
