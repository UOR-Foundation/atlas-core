#!/usr/bin/env bash
# Fetch the two extra models for the scale test with resumable curl. Weights, configs and tokenizers only: no code files.
set -u
fetch() { # repo, local dir, files...
  repo="$1"; dir="$2"; shift 2
  mkdir -p "$dir"
  for f in "$@"; do
    until curl -sS -L -f -C - --retry 20 --retry-delay 5 \
        --speed-limit 2000 --speed-time 40 -o "$dir/$f" \
        "https://huggingface.co/$repo/resolve/main/$f"; do
      rc=$?
      [ "$rc" = 22 ] && { echo "skip $repo/$f (not found)"; rm -f "$dir/$f"; break; }
      [ "$rc" = 33 ] && break
      echo "retry $repo/$f (curl $rc)"; sleep 5
    done
  done
  echo "fetched $repo -> $dir ($(du -sh "$dir" | cut -f1))"
}
SMALL="config.json generation_config.json tokenizer.json tokenizer_config.json vocab.json merges.txt special_tokens_map.json"
fetch Qwen/Qwen2.5-1.5B models/Qwen2.5-1.5B $SMALL model.safetensors
fetch stabilityai/stablelm-2-1_6b models/stablelm-2-1_6b $SMALL model.safetensors
echo "all done"
