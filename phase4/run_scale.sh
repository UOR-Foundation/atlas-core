#!/usr/bin/env bash
# The scale test. Run from the phase4 folder. Waits for the downloads and for the GPT-2 runs to free the memory.
W=../work/scale
mkdir -p $W
until grep -q "all done" ../work/fetch-scale.log; do sleep 60; done
until grep -q "medium exit=" ../work/code-test3.out.log && grep -q "medium exit=" ../work/structure.out.log; do sleep 120; done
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
