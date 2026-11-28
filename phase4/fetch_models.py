"""Download the model files first, with retries, so a stalled download cannot hang the experiment."""
import os, sys, time

os.environ.setdefault("HF_HUB_DOWNLOAD_TIMEOUT", "30")
from huggingface_hub import snapshot_download

for name in sys.argv[1:]:
    for attempt in range(1, 21):
        try:
            snapshot_download(name, allow_patterns=["*.json", "*.safetensors", "*.txt", "tokenizer*", "vocab*", "merges*"])
            print("fetched", name, flush=True)
            break
        except Exception as e:  # network stalls and resets: wait and resume
            print(f"attempt {attempt} for {name} failed: {type(e).__name__}: {str(e)[:200]}", flush=True)
            time.sleep(10)
    else:
        sys.exit(f"could not fetch {name}")
