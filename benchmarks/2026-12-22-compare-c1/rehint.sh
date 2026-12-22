#!/bin/bash
cd /workspace/sdmas; . ../robotalk/.venv/bin/activate; O=/workspace/out; TASKS="add_sugar_cubes veggie_dip_prep alcohol_serving_prep"
mkdir -p $O/crashed; mv $O/c1-4b-hint* $O/crashed/; cp /tmp/v4b.log $O/crashed/server-4b.log
/workspace/serve2.sh Qwen/Qwen3.5-4B 8100 /tmp/v4b-2.log &
for i in $(seq 60); do curl -sf localhost:8100/v1/models >/dev/null && break; sleep 3; done
C="--backend vllm --vllm-model qwen35-4b --vllm-base-url http://localhost:8100/v1 --manifest /workspace/cur1/manifest.json --dataset-root /workspace/cur1 --max-retries 0 --vllm-temperature 1.0 --max-new-tokens 256 --no-record-firsts"
date -u +%FT%TZ > $O/c1-4b-hint.start; P=""
for T in $TASKS; do MUJOCO_GL=egl python star.py $C --output-dir $O/c1-4b-hint-$T --tasks $T --resume-plan $O/c1-4b-plan-$T.json --base-seed 20261223 > $O/c1-4b-hint-$T.log 2>&1 & P="$P $!"; done; wait $P
date -u +%FT%TZ > $O/c1-4b-hint.end
