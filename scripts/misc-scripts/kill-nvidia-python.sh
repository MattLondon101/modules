#!/bin/bash
# kill-nvidia-python.sh
# Kills all python processes that are using the GPU (via nvidia-smi)

echo "Checking for Python processes using the GPU..."

# Get list of PIDs of python processes from nvidia-smi
pids=$(nvidia-smi | grep python | awk '{print $5}')

if [ -z "$pids" ]; then
    echo "No Python GPU processes found."
else
    echo "Killing the following PIDs: $pids"
    for pid in $pids; do
        kill -9 $pid
    done
    echo "Done."
fi
