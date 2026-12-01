#!/usr/bin/env bash
# Replication of the configuration test. Run from the intengine folder. Finished results are skipped.
W=../work
run() { [ -f $W/config-rep-$2.json.done ] || { python -u config_replication.py $1 ../atlas-core.json $W/exact.json 200 $W/config-rep-$2.json && touch $W/config-rep-$2.json.done; }; echo "$2 exit=$?"; }
run $W/scale2/keys-SmolLM2-1.7B.npz SmolLM2-1.7B
run $W/scale2/keys-Qwen2.5-1.5B.npz Qwen2.5-1.5B
run $W/states-gpt2-medium gpt2-medium
run $W/states-gpt2 gpt2
until [ -f $W/scale2/keys-stablelm-2-1_6b.npz ]; do sleep 60; done
sleep 180
run $W/scale2/keys-stablelm-2-1_6b.npz stablelm-2-1_6b
echo "replication finished"
