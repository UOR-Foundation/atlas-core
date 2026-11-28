#!/usr/bin/env bash
# Fetch two models with resumable curl (the Hugging Face downloader stalls on this link),
# then run the experiment. Run from the phase4 folder.
set -u
fetch() { # repo, local dir, files...
  repo="$1"; dir="$2"; shift 2
  mkdir -p "$dir"
  for f in "$@"; do
    until curl -sS -L -f -C - --retry 100 --retry-all-errors --retry-delay 5 \
        --speed-limit 2000 --speed-time 40 -o "$dir/$f" \
        "https://huggingface.co/$repo/resolve/main/$f"; do
      rc=$?
      [ "$rc" = 22 ] && { echo "skip $repo/$f (not found)"; rm -f "$dir/$f"; break; }
      [ "$rc" = 33 ] && break   # range not supported after complete file
      echo "retry $repo/$f (curl $rc)"; sleep 5
    done
  done
  echo "fetched $repo -> $dir ($(du -sh "$dir" | cut -f1))"
}
SMALL="config.json generation_config.json tokenizer.json tokenizer_config.json vocab.json merges.txt special_tokens_map.json"
fetch HuggingFaceTB/SmolLM2-1.7B models/SmolLM2-1.7B $SMALL model.safetensors &
fetch openai-community/gpt2-medium models/gpt2-medium $SMALL model.safetensors &
wait
python -u platos_key.py --models Qwen/Qwen2.5-1.5B models/SmolLM2-1.7B models/gpt2-medium \
  --facts facts.jsonl --out results --seeds 3 --max-val 40 --max-eval 150 --layer-step 2 \
  --nulls 200 --per-relation 120 --threads 12
echo "run exit=$?"
