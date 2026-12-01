# Paused 2026-11-30 23:52

All runs were stopped at the user's request to free memory and disk. Nothing is running. Every seal is intact; all scripts skip work already finished.

## Done and on disk

- Round 3, GPT-2 small: `work/code3-gpt2.json`.
- Configuration and blocks (Q5, Q7), both GPT-2 models: judged by the kernel (app at 161 theorems, committed locally as `a6d09bb`).
- Scale test, second attempt: keys for all three models in `work/scale2/`; one direction complete (Qwen to SmolLM2, gate closed at 17%).
- Configuration replication: SmolLM2-1.7B complete (`work/config-rep-SmolLM2-1.7B.json`, ordinary).

## Not finished

| Work | State | To resume, from the folder named | Rough time |
| --- | --- | --- | --- |
| Configuration replication, four models | Qwen was partway (103 of 200 symmetric tables ahead, lost with the stop; it reruns) | `intengine`: `bash run_config_replication.sh` | 5 hours |
| Scale test, five directions | Keys exist; directions not run | `phase4`: `bash run_scale2_rest.sh` (its first lines wait on a log line that is already present) | 3 hours, needs 7 GB free memory |
| Round 3, GPT-2 medium | Not started since the reboot; it has no saved progress | Runs at the end of `run_scale2_rest.sh` | 7.5 hours, needs 4 GB |

Run the scale test alone. It crashed three times today when free memory was under about 2 GB.

## Models deleted

At 23:55 the user had the four downloaded models deleted to free 10.7 GB: SmolLM2-1.7B, Qwen2.5-1.5B, StableLM 2 1.6B and GPT-2 medium. The saved keys and states remain.

- The configuration replication needs no model and can resume as is.
- The scale test's directions and round 3 on GPT-2 medium need the models again. `phase4/fetch_scale.sh` fetches Qwen and StableLM; `phase4/run_all.sh` shows how SmolLM2 and GPT-2 medium were fetched. About 10.7 GB and over an hour; ask before downloading.

## Not committed

`CONFIG-REPLICATION-DESIGN.md`, `intengine/config_replication.py`, the two runners, the replication seal and results, and this note.

## Update, 1 December

The configuration replication was resumed and finished on all five models: refuted (see FINAL-REPORT.md, section 5). The scale test's remaining directions and round 3 on GPT-2 medium were dropped, not resumed. Nothing is running.
