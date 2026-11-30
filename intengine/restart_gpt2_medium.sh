#!/usr/bin/env bash
# After the reboot of 2026-11-30 15:54: the GPT-2 medium parts of the sealed runs, same commands, same arguments.
W=../work
[ -f $W/states-gpt2-medium.npy ] || python -u save_states.py ../phase4/models/gpt2-medium $W/candidates-gpt2-medium.json 250 21 $W/states-gpt2-medium
echo "states exit=$?"
[ -f $W/structure-gpt2-medium.json ] || python -u structure_tests.py $W/states-gpt2-medium ../atlas-core.json $W/exact.json 200 $W/structure-gpt2-medium.json
echo "structure medium exit=$?"
[ -f $W/code3-gpt2-medium.json ] || python -u code_test3.py ../phase4/models/gpt2-medium $W/candidates-gpt2-medium.json ../atlas-core.json $W/exact.json 250 3 20 50 $W/code3-gpt2-medium.json
echo "round3 medium exit=$?"
