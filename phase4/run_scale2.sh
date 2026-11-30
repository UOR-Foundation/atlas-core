#!/usr/bin/env bash
# Second attempt at the scale test, then the rest of the GPT-2 medium work. Run from the phase4 folder.
# Order: wait for the GPT-2 medium states, run the structure tests, run the scale test, then round 3 on GPT-2 medium.
# Safe to run again after an interruption: finished keys, seeds and result files are skipped.
W=../work
S=$W/scale2
mkdir -p $S
until [ -f $W/states-gpt2-medium.json ]; do sleep 30; done
( cd ../intengine && { [ -f $W/structure-gpt2-medium.json ] || python -u structure_tests.py $W/states-gpt2-medium ../atlas-core.json $W/exact.json 200 $W/structure-gpt2-medium.json; } ; echo "structure medium exit=$?" )
MODELS="SmolLM2-1.7B Qwen2.5-1.5B stablelm-2-1_6b"
for m in $MODELS; do
  [ -f $S/keys-$m.npz ] || python -u scale_test2.py keys models/$m facts.jsonl $S/keys-$m.npz
  echo "keys $m exit=$?"
done
for rec in $MODELS; do
  for don in $MODELS; do
    [ "$rec" = "$don" ] && continue
    python -u scale_test2.py transfer models/$rec facts.jsonl $S/keys-$rec.npz $S/keys-$don.npz ../atlas-core.json $W/exact.json $S/$don--to--$rec.jsonl
    echo "direction $don -> $rec exit=$?"
  done
done
echo "scale test 2 finished"
( cd ../intengine && { [ -f $W/code3-gpt2-medium.json ] || python -u code_test3.py ../phase4/models/gpt2-medium $W/candidates-gpt2-medium.json ../atlas-core.json $W/exact.json 250 3 20 50 $W/code3-gpt2-medium.json; } ; echo "round3 medium exit=$?" )
