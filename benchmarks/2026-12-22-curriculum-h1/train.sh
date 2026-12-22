#!/bin/bash
# train.sh <name> <run dirs...>: one SFT pass, adapter and merged weights
cd /workspace/sdmas; N=$1; shift
HF_HOME=/workspace/hf PYTHONPATH=/workspace/sdmas_train_pkgs /workspace/vllm-sdmas/bin/python train_sft.py --run-dir "$@" --dataset-root /workspace/cur1 --out-dir /workspace/out/$N --merge-dir /workspace/merged-$N > /workspace/out/$N.log 2>&1; echo EXIT $? >> /workspace/out/$N.log
