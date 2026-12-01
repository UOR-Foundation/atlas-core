#!/usr/bin/env bash
# StableLM's part of the second scale attempt, which crashed on loading (exit 139) while memory was short.
# Waits for the first runner to finish its transfers, stops the round 3 job that runner then starts (it has no
# saved progress to lose at that point), runs the missing keys and directions with the sealed script, then round 3.
W=../work
S=$W/scale2
until grep -q "scale test 2 finished" $W/scale2.out.log; do sleep 30; done
sleep 5
powershell -NoProfile -Command "Get-CimInstance Win32_Process | Where-Object { (\$_.Name -match 'bash' -and \$_.CommandLine -match 'run_scale2\.sh') -or (\$_.Name -match 'python' -and \$_.CommandLine -match 'code_test3\.py') } | ForEach-Object { Stop-Process -Id \$_.ProcessId -Force -Confirm:\$false }"
sleep 10
MODELS="SmolLM2-1.7B Qwen2.5-1.5B stablelm-2-1_6b"
for try in 1 2 3; do
  [ -f $S/keys-stablelm-2-1_6b.npz ] || python -u scale_test2.py keys models/stablelm-2-1_6b facts.jsonl $S/keys-stablelm-2-1_6b.npz
  echo "keys stablelm try $try exit=$?"
  [ -f $S/keys-stablelm-2-1_6b.npz ] && break
  sleep 60
done
for rec in $MODELS; do
  for don in $MODELS; do
    [ "$rec" = "$don" ] && continue
    python -u scale_test2.py transfer models/$rec facts.jsonl $S/keys-$rec.npz $S/keys-$don.npz ../atlas-core.json $W/exact.json $S/$don--to--$rec.jsonl
    echo "direction $don -> $rec exit=$?"
  done
done
echo "scale test 2 all directions finished"
( cd ../intengine && { [ -f $W/code3-gpt2-medium.json ] || python -u code_test3.py ../phase4/models/gpt2-medium $W/candidates-gpt2-medium.json ../atlas-core.json $W/exact.json 250 3 20 50 $W/code3-gpt2-medium.json; } ; echo "round3 medium exit=$?" )
