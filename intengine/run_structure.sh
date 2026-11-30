#!/usr/bin/env bash
# Q5 and Q7 on both models. Run from the intengine folder. Medium waits until round 3 has finished, for memory.
W=../work
python -u structure_tests.py $W/states-gpt2 ../atlas-core.json $W/exact.json 200 $W/structure-gpt2.json
echo "small exit=$?"
until grep -q "medium exit=" $W/code-test3.out.log; do sleep 120; done
python -u save_states.py ../phase4/models/gpt2-medium $W/candidates-gpt2-medium.json 250 21 $W/states-gpt2-medium
echo "states exit=$?"
python -u structure_tests.py $W/states-gpt2-medium ../atlas-core.json $W/exact.json 200 $W/structure-gpt2-medium.json
echo "medium exit=$?"
