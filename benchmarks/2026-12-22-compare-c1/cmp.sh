#!/bin/bash
# cmp.sh <size 2b|4b> <port> <attempts> <name>: plain play, then hints on this model's own failures
cd /workspace/sdmas; . ../robotalk/.venv/bin/activate; M=qwen35-$1; N=$4; O=/workspace/out; mkdir -p $O; TASKS="add_sugar_cubes veggie_dip_prep alcohol_serving_prep"
C="--backend vllm --vllm-model $M --vllm-base-url http://localhost:$2/v1 --manifest /workspace/cur1/manifest.json --dataset-root /workspace/cur1 --max-retries 0 --vllm-temperature 1.0 --max-new-tokens 256 --no-record-firsts"
date -u +%FT%TZ > $O/$N-$1-plain.start
for T in $TASKS; do MUJOCO_GL=egl python star.py $C --output-dir $O/$N-$1-plain-$T --tasks $T --attempts $3 --base-seed 20261222 > $O/$N-$1-plain-$T.log 2>&1 & done; wait
date -u +%FT%TZ > $O/$N-$1-plain.end; [ "$5" = plain ] && exit
for T in $TASKS; do ( python resume.py plan $O/$N-$1-plain-$T --dataset-root /workspace/cur1 --level 2 --out $O/$N-$1-plan-$T.json && MUJOCO_GL=egl python star.py $C --output-dir $O/$N-$1-hint-$T --tasks $T --resume-plan $O/$N-$1-plan-$T.json --base-seed 20261223 ) > $O/$N-$1-hint-$T.log 2>&1 & done; wait
date -u +%FT%TZ > $O/$N-$1-hint.end
