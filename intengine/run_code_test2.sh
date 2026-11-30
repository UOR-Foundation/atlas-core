#!/usr/bin/env bash
# Round 2 of the code test on two models, one after the other. Run from the intengine folder.
W=../work
python -u code_test2.py gpt2 $W/candidates-gpt2.json ../atlas-core.json $W/exact.json 400 1 30 40 $W/code2-gpt2.json
echo "small exit=$?"
python -u code_test2.py ../phase4/models/gpt2-medium $W/candidates-gpt2-medium.json ../atlas-core.json $W/exact.json 250 3 20 25 $W/code2-gpt2-medium.json
echo "medium exit=$?"
