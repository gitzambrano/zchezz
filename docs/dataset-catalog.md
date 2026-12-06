# Dataset catalog

This catalog lists every dataset, its origin, its evaluator, which engine it trained,
and whether you may use it again. Storage locations, account names and download
links stay private; see `AGENTS.local.md` on the operator machine.

Status on 2026-12-06: **no dataset is approved for training.** A dataset marked
*Candidate* still needs the steps in [Use a dataset](#use-a-dataset).

## Datasets

Columns: **Kept in** — local archive (operator workstation, mirrored to the
private Drive archive) or the Colab worker that produced it. **Result** — whether
game outcomes are stored. **Stage** — the role the dataset had when trained on.

| Dataset | Kept in | Positions from | Evaluator | Budget | Positions | Result | Stage | Future use |
|---|---|---|---|---|---:|---|---|---|
| `extraquiet_cp_sf5k_res_filter` | Local archive | Human games, extra-quiet positions | Stockfish | 5k nodes | 40,098,183 | yes | warmup | Candidate |
| `extraquiet_cp_sf60k_filter` | Local archive | Human games, extra-quiet positions | Stockfish | 60k nodes | 1,500,000 | — | finetune | Candidate |
| `extraquiet_cp_sfd12_endgames_filter` | Local archive | Human games, extra-quiet positions | Stockfish | depth 12 | 262,101 | — | finetune | Candidate |
| `extraquiet_cp_sfd14_endgames_filter` | Local archive | Human games, extra-quiet positions | Stockfish | depth 14 | 2,800,000 | — | finetune | Candidate |
| `lc0_t91_big_res4_filter` | Local archive | Leela Chess Zero training games (run2 test91) | Lc0 root Q (cp = 320·logit) | training-game visits | 20,917,923 | yes | unknown | Candidate — Lc0 evaluator; keep apart from Stockfish targets |
| `lc0_test91_res_q` | Local archive | Leela Chess Zero training games (run2 test91) | Lc0 root Q (cp = 320·logit) | training-game visits | 244,375 | yes | unknown | Candidate — Lc0 evaluator; keep apart from Stockfish targets |
| `lichess_cp_sf400k_filter` | Local archive | Lichess human games | Stockfish | 400k nodes | 150,000 | — | finetune | Candidate |
| `lichess_cp_sf_filter` | Local archive | Lichess human games | Stockfish | unknown | 15,223,769 | — | warmup | Review — Stockfish budget not recorded |
| `lichess_cp_sfdb_filter` | Local archive | Lichess human games | Stockfish | varies | 18,558,222 | — | warmup | Warmup only — mixed Stockfish versions |
| `miscelaneous_cp_sf1M_res_filter` | Local archive | Unknown | Stockfish | 1M nodes | 34,103 | yes | unknown | Do not use — position source unknown |
| `selfplay-lichess_cp_sf500k_res_filter_endgames` | Local archive | Self-play + Lichess endgames | Stockfish | 500k nodes | 2,700,000 | yes | finetune | Candidate |
| `selfplay_cp_sf100k_res_endgames_filter_data20260414` | Local archive | Zchezz self-play | Stockfish | 100k nodes | 5,657,835 | yes | finetune | Candidate |
| `selfplay_cp_sf50k_res_filter_data20260404` | Local archive | Zchezz self-play | Stockfish | 50k nodes | 7,475,000 | yes | finetune | Candidate |
| `selfplay_cp_sf50k_res_filter_data20260410` | Local archive | Zchezz self-play | Stockfish | 50k nodes | 16,063,299 | yes | finetune | Candidate |
| `selfplay_cp_zchezz_res_filter_data20260401` | Local archive | Zchezz self-play | Zchezz self-play search | search-time | 9,140,226 | yes | finetune | Candidate — Zchezz self-play evaluator; keep apart from Stockfish targets |
| `selfplay_cp_zchezz_res_filter_data20260404` | Local archive | Zchezz self-play | Zchezz self-play search | search-time | 8,789,380 | yes | finetune | Candidate — Zchezz self-play evaluator; keep apart from Stockfish targets |
| `selfplay_cp_zchezz_res_filter_data20260410` | Local archive | Zchezz self-play | Zchezz self-play search | search-time | 850,000 | yes | finetune | Candidate — Zchezz self-play evaluator; keep apart from Stockfish targets |
| `selfplay_lookahead_filter` | Local archive | Zchezz self-play | Derived lookahead target (v507 search at t, t+2, t+4 + result) | as source | 19,720,741 | yes | unknown | Do not use — regenerate the lookahead target from the original shards |
| `selfplay_v331_filter` | Local archive | Zchezz self-play | Zchezz v331 self-play search | movetime 50 ms | 1,065,780 | yes | unknown | Candidate — Zchezz self-play evaluator; keep apart from Stockfish targets |
| `selfplay_v507_filter` | Local archive | Zchezz self-play | Zchezz v507 self-play search | movetime 200->50 ms (linear, 60 plies) | 17,559,218 | yes | unknown | Candidate — Zchezz self-play evaluator; keep apart from Stockfish targets |
| `synthetic_endgame_cp_sf_filter_data20260413` | Local archive | Synthetic endgame positions | Stockfish | unknown | 521,158 | — | finetune | Review — Stockfish budget not recorded |
| `synthetic_endgame_cp_sf_filter_data20260414` | Local archive | Synthetic endgame positions | Stockfish | unknown | 1,220,000 | — | finetune | Review — Stockfish budget not recorded |
| `selfplay_v507` | Colab worker 3 | Zchezz self-play | unknown | unknown | 5,075,918 | ? | unknown | Review — evaluator not recorded |
| `selfplay_v507` | Colab worker 4 | Zchezz self-play | unknown | unknown | 5,077,567 | ? | unknown | Review — evaluator not recorded |
| `selfplay_v507` | Colab worker 5 | Zchezz self-play | unknown | unknown | 5,084,687 | ? | unknown | Review — evaluator not recorded |
| `selfplay_v331` | Colab worker 6 | Zchezz self-play | unknown | unknown | 1,593,407 | ? | unknown | Review — evaluator not recorded |
| `selfplay_v331_r2` | Colab worker 6 | Zchezz self-play | unknown | unknown | 5,681,138 | ? | unknown | Review — evaluator not recorded |
| `selfplay_v507` | Colab worker 7 | Zchezz self-play | unknown | unknown | 22,301,375 | ? | unknown | Review — evaluator not recorded |
| `selfplay_v507_100ms` | Colab worker 7 | Zchezz self-play | unknown | unknown | 287,165 | ? | unknown | Review — evaluator not recorded |
| `selfplay_v507_r2` | Colab worker 7 | Zchezz self-play | unknown | unknown | 5,882,621 | ? | unknown | Review — evaluator not recorded |
Future use:

- **Candidate**: audit passed. Use it after the steps below.
- **Candidate — … keep apart**: the evaluator differs from Stockfish. Train on it alone or through an explicit recipe; never mix it into a Stockfish `cp` column.
- **Warmup only**: evaluator settings vary inside the dataset. Use it for warmup, not for finetune.
- **Review**: a required field (evaluator or budget) was never recorded. Re-label with a known evaluator, or measure it, before use.
- **Do not use**: the source is unknown or the target is wrong. Keep it in the archive for history only.

## Engines and their training data

Checkpoints before 2026-12-06 store only a run label, not the list of input files.
The inputs behind these labels were not recorded and cannot be recovered.

| Profile | Family | Run label in the checkpoint | Inputs |
|---|---|---|---|
| `v335` (default), `v334`, `v333`, `v332`, `v331` | NNU3 | `v331_finetune_recent` | Not recorded |
| `v510`, `v509`, `v508`, `v507` | NNU4 | `v507_finetune_recent` | Not recorded |
| `v605` | NNU5 | `halfka_v2_hm_32b_v605_stage2` | Not recorded |
| `v604`, `v603`, `v602`, `v601` | NNU5 | `v600_stage2_finetune_50ep` | Not recorded |
| `v325` | NNU3 | `bootstrap_v325` | Not recorded |

From 2026-12-06 on, `python train/run.py` writes
`checkpoints/<profile>/runs/<UTC>.json` for every run, and
`checkpoints/<profile>/latest.training.json` next to `latest.pt`. The record
lists each `--source`, the dataset directories it read, every file with its
SHA-256, the Git commit, and the checkpoint produced. When you train a new
release, add a row here with the dataset names from that record.

## Use a dataset

1. Pick a *Candidate* row. Restore its files into `data/<dataset>/`.
2. Check each file's SHA-256 against the private archive record.
3. Run `python train/labeling/audit_datasets.py --data-root data --dataset <dataset>`. It must exit 0.
4. Train through `python train/run.py --source "kind=...,path=data/<dataset>/..."`.
   Use `k=1.0` (or `lam=1.0`) only for datasets with *Result = yes*.
5. Keep the training record and add the engine row above.

Score conventions and the audit rules are in [datasets.md](datasets.md).
