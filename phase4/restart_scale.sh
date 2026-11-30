#!/usr/bin/env bash
# After the reboot of 2026-11-30 15:54: the sealed scale test, same commands as run_scale.sh without its two waits.
# Safe to run again after any interruption: finished keys and finished seeds are skipped.
W=../work/scale
mkdir -p $W
MODELS="SmolLM2-1.7B Qwen2.5-1.5B stablelm-2-1_6b"
for m in $MODELS; do
  [ -f $W/keys-$m.npz ] || python -u scale_test.py keys models/$m facts.jsonl $W/keys-$m.npz
  echo "keys $m exit=$?"
done
for rec in $MODELS; do
  for don in $MODELS; do
    [ "$rec" = "$don" ] && continue
    python -u scale_test.py transfer models/$rec facts.jsonl $W/keys-$rec.npz $W/keys-$don.npz ../atlas-core.json ../work/exact.json $W/$don--to--$rec.jsonl
    echo "direction $don -> $rec exit=$?"
  done
done
echo "scale test finished"
