#!/bin/bash
# serve2.sh <hf model> <port> <log>: serve.py's command, two servers share the card so each gets 0.36 of it
cd /workspace/sdmas; CMD=$(python3 serve.py $1 | tail -1); CMD=${CMD/--gpu-memory-utilization 0.70/--gpu-memory-utilization 0.36}; CMD=${CMD/--port 8000/--port $2}
eval "env $CMD" > $3 2>&1
