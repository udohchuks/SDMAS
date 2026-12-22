#!/bin/bash
# hint.sh <name> <plan prefix a|b>: hinted tries from the plans, one process per task
cd /workspace/sdmas; . ../robotalk/.venv/bin/activate; R=$1; mkdir -p /workspace/out; date -u +%FT%TZ > /workspace/out/$R.start
for T in add_sugar_cubes veggie_dip_prep alcohol_serving_prep; do
  MUJOCO_GL=egl python star.py --backend vllm --vllm-model qwen35-2b --manifest /workspace/cur1/manifest.json --dataset-root /workspace/cur1 --output-dir /workspace/out/$R-$T --tasks $T --resume-plan /workspace/plans/$2-$T.json --max-retries 0 --base-seed 20261223 --vllm-temperature 1.0 --max-new-tokens 256 --no-record-firsts > /workspace/out/$R-$T.log 2>&1 &
done; wait; date -u +%FT%TZ > /workspace/out/$R.end
python curriculum.py report /workspace/out/$R-*/ > /workspace/out/$R-report.txt 2>&1
