#!/usr/bin/env bash
# The sealed code test on two models, one after the other. Run from the intengine folder.
W=../work
python -u code_test.py gpt2 $W/candidates-gpt2.json ../atlas-core.json $W/exact.json 400 40 $W/code-gpt2.json
echo "small exit=$?"
until [ -f $W/candidates-gpt2-medium.json ]; do sleep 20; done
python -u code_test.py ../phase4/models/gpt2-medium $W/candidates-gpt2-medium.json ../atlas-core.json $W/exact.json 250 25 $W/code-gpt2-medium.json
echo "medium exit=$?"
