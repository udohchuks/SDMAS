#!/bin/bash
# serve.sh [model dir]: the D014 command, optionally with merged weights
cd /workspace/sdmas
CMD=$(python3 serve.py | tail -1); [ -n "$1" ] && CMD=${CMD/Qwen\/Qwen3.5-2B/$1}
eval "env $CMD" > /tmp/vllm.log 2>&1
