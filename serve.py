"""The one way to serve Qwen3.5-2B for SDMAS runs (D014).

RoboTalk pins vLLM 0.27.1, which cannot start Qwen3.5-2B. SDMAS serves the
model with vLLM 0.35.0 from its own environment and keeps RoboTalk's paper
server settings. Run `python serve.py` to print the install lines and the
serve command for a pod.
"""
# D014 T011 W012
import json
import shlex
import sys

VLLM_VERSION = "0.35.0"
PYTHON = "3.12"
VENV = "/workspace/vllm-sdmas"
MODEL = "Qwen/Qwen3.5-2B"
SERVED_NAME = "qwen35-2b"
MODELS = {MODEL: SERVED_NAME, "Qwen/Qwen3.5-4B": "qwen35-4b"}  # D028 T035 W036
PAPER_IMAGE_CAP = 3
IMAGE_PIXELS = 262144  # training must use the same picture size


def command(image_cap=PAPER_IMAGE_CAP, diagnostic=False, port=8000, model=MODEL):
    if image_cap != PAPER_IMAGE_CAP and not diagnostic:
        raise ValueError("the image cap differs from the paper's 3; mark the run diagnostic")
    return [f"{VENV}/bin/vllm", "serve", model, "--served-model-name", MODELS[model],
            "--dtype", "bfloat16", "--max-model-len", "16384",
            "--gpu-memory-utilization", "0.70", "--enable-prefix-caching",
            "--limit-mm-per-prompt", json.dumps({"image": image_cap}, separators=(",", ":")),
            "--mm-processor-kwargs", json.dumps({"min_pixels": IMAGE_PIXELS, "max_pixels": IMAGE_PIXELS}, separators=(",", ":")),
            "--mm-processor-cache-gb", "2",
            "--enable-auto-tool-choice", "--tool-call-parser", "qwen3_coder",
            "--reasoning-parser", "qwen3", "--port", str(port)]


def install_lines():
    return ["apt-get update -qq && DEBIAN_FRONTEND=noninteractive apt-get install -y -qq libegl1 libgl1",
            f"uv venv -q -p {PYTHON} {VENV}",
            f"VIRTUAL_ENV={VENV} uv pip install -q vllm=={VLLM_VERSION}"]


if __name__ == "__main__":
    print("\n".join(install_lines()))
    print("HF_HOME=/workspace/hf " + shlex.join(command(model=sys.argv[1] if len(sys.argv) > 1 else MODEL)))
