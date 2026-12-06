# Which script to run

Every script runs with no arguments on the default profile (`v335`) and accepts
`--show-config` to print what it would do without doing it. Pass `--profile`
to target another engine. Use the canonical script in each row; do not write a
new runner for one match or one round.

## Play games

| Goal | Script | Notes |
|---|---|---|
| Self-play games for training data | `tests/run_selfplay.py` | UCI, any profile. Writes `.bin` shards. |
| Fast self-play with the native tool | `tests/run_selfplay_native.py` | Drives `engine/c/tools/selfplay.c`; NNU4 host build. |
| Self-play from hard positions | `train/teaching/targeted_selfplay.py` | Uses roots from `train/teaching/seeds.py`. |
| Compare two engines (A/B, Elo) | `experiments/run_experiment.py --spec <id>` | Declarative spec in `experiments/specs/`; records seed, hashes, Elo. Use this for any promotion decision. |
| Round-robin tournament | `tests/run_tournament.py` | Formats, pairings and time control by argument. |
| Quick head-to-head | `tests/run_tournament_quick.py` | Smoke-level match; not promotion evidence. |
| Native SPRT / cross-table | `tests/run_arena.py` | Drives `engine/c/tools/arena.c`. |
| Benchmark against Stockfish | `tests/benchmark.py` | 200 ms, Threads=1, paired openings. |
| Pondering on vs off | `tests/run_ponder_match.py` | 3+2 paired match. |
| Elo from a W/D/L count | `tests/elo_calc.py` | Confidence interval only. |

## Build data

| Goal | Script | Notes |
|---|---|---|
| Convert positions (PGN, EPD, Parquet) to `.bin` | `train/labeling/process_positions.py` | The one position pipe. |
| Import Leela Chess Zero training data | `train/labeling/import_lc0.py` | Lc0 evaluator; keep apart from Stockfish targets. |
| Generate synthetic endgames | `train/labeling/generate_endgames.py` | |
| Lookahead targets from self-play | `train/labeling/process_lookahead.py` | Respects game and shard boundaries. |
| Label with a teacher (Stockfish) | `train/teacher.py` | Methods and plugins by argument; see `train/teaching/README.md`. |
| Export teacher labels for the trainers | `train/teaching/export_eval_bin.py` | Train on the result with `k=0`. |
| Audit labels before training | `train/labeling/audit_datasets.py` | Must exit 0 before any training run. |
| Refresh dataset manifests | `train/labeling/manifest.py --generate` | Then update [dataset-catalog.md](dataset-catalog.md). |

## Train and export

| Goal | Script | Notes |
|---|---|---|
| Train any profile | `train/run.py --source "kind=...,path=..."` | Picks the NNU3/NNU4/NNU5 trainer from the profile and writes the training record. `train/train_nnu3.py` and `train/train_nnue.py` forward here. |
| Train on Colab | `colab/remote/run_train_colab.sh` | Audits the Drive shards, then calls `train/run.py`. |
| Export weights to the engine | `train/export_nnu3.py`, `export_nnu4.py`, `export_nnu5.py` | Family must match the profile. |
| Rebuild a checkpoint from engine weights | `train/import_nnu3.py`, `import_nnu4.py`, `import_nnu5.py` | |
| Fit the auxiliary fast head | `train/train_aux_head.py` | |

## Check and release

| Goal | Script |
|---|---|
| Run the local test suite | `tests/run_tests.py` |
| Fast repository contract check | `tools/check_repo.py` |
| Validate an installed NNUE file | `tools/check_nnue.py` |
| Publish the web build | `tools/publish_web.py` |
| Release provenance manifest | `tools/release_manifest.py` |

Scripts under `tools/historical/` and `colab/playwright/diagnostics/` are kept
for reference. Do not run them for new work.
