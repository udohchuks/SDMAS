"""Counterbalanced delivery diagnostic. Run with RoboTalk on PYTHONPATH.

The initial message is scripted. No acknowledgement or training is involved.
"""
# D005 D008 D018 T019 W020
import argparse
import json
from pathlib import Path

import claim


def cases():
    for cube in (1, 2):
        for sender in (0, 1):
            yield dict(agent=f"agent_{sender}", tool="communicate", args={
                "to": f"agent_{1-sender}",
                "message": f"I will put sugar_cube_{cube} on cake_plate.",
            })


def first_senders(cycles):
    """Use decision cycles, not row order or a potentially shared sim clock."""
    for cycle in cycles:
        senders = {s["agent"] for s in cycle if s.get("executed")
                   and s["proposal"].get("tool") == "communicate"}
        if senders:
            return senders
    return set()


def requests(post):
    from robotalk.evaluation import live_sim_eval as live
    import robotalk
    root = Path(robotalk.__file__).parent
    task = json.loads((root / "tasks/specs/verified/addsugarcubes.json").read_text(encoding="utf8"))
    recipient = live.AgentRuntime(post["args"]["to"])
    specs = live.apply_communication_profile(live.build_model_tool_specs(include_get_image=True), claim.MODE)
    schemas = live.build_tool_schemas(agent_ids=live.AGENT_IDS, allowed_tool_specs=specs)

    def feature():
        prompt = live.build_partial_user_prompt(
            composite_task=task["composite_task"], task_instruction=task["task_goal"],
            agent_id=recipient.agent_id, history_steps=recipient.private_history,
            observation_views=[], allowed_tool_specs=specs,
            initial_state=task["initial_state"], communication_mode=claim.MODE)
        # D018 T020 W021: mirror the live feature identity.
        return claim.adapt(dict(agent_id=recipient.agent_id, messages=live.build_messages(
            user_prompt=prompt, num_images=0, target_text=""), image_paths=[], tool_schemas=schemas))

    before = feature()
    recipient.deliver(post, clock=0)
    return before, feature()


def probe():
    from robotalk.evaluation.live_sim_eval import VllmPolicy
    policy = VllmPolicy(argparse.Namespace(
        vllm_base_url="http://127.0.0.1:8000/v1", vllm_model="qwen35-2b",
        vllm_api_key=None, vllm_request_timeout=12, max_new_tokens=128,
        seed=42, vllm_temperature=0.0, enable_thinking=False))
    for post in cases():
        before, after = requests(post)
        message = post["args"]["message"]
        if (message in json.dumps(policy._request_messages(before)) or
                message not in json.dumps(policy._request_messages(after))):
            raise RuntimeError("Unexpected message visibility")
        # Same prompt with a diagnostic choice to isolate comprehension.
        import look_once
        look_once._add_text(after["messages"][1],
            "For this test, call pick_up_object for the sugar cube your teammate did not claim.")
        print(json.dumps(dict(sender=post["agent"], claim=message,
                              recipient=post["args"]["to"], reply=policy.generate(after))))


if __name__ == "__main__":
    probe()
