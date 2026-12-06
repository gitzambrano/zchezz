# Dataset formats and validation

The public tools define file formats and audit rules. The
[dataset catalog](dataset-catalog.md) lists every dataset, its origin, which
engine it trained, and whether it may be used again. Storage locations and
account details stay in private operator records.

## Score conventions

| Field | Meaning | Perspective |
|---|---|---|
| Parquet `cp` | Evaluation in centipawns | White |
| Parquet `result` | Game outcome (0 for Black, 0.5 for a draw, 1 for White) | White |
| Packed `.bin` `eval_cp` | Evaluation in centipawns | Side to move |
| Packed `.bin` `game_result` | Game outcome | Side to move |
| `wdl` | Evaluation probability computed as `sigmoid(cp / 320)` | Same as the input |
| `target` | Training value computed from evaluation and game outcome | Trainer input perspective |

Keep absent game outcomes missing. The trainer computes `wdl` and the blended
target at load time. With both Parquet fields present, the trainer uses
`lambda * result + (1 - lambda) * wdl`.

Parse UCI evaluations through `utils/uci_score.py`. Zchezz reports centipawns
from White's perspective. Standard UCI engines report from the side-to-move
perspective. For packed shards and `k < 1`, the indexed lookahead target reads
later positions within the same game and shard.

## Validate inputs

1. Verify each input against the hash-pinned allowlist. Check SHA-256, evaluator
   provenance, target compatibility, and split lineage.
2. Audit each approved dataset. The audit checks files and dataset aggregates,
   including checks for an inverted score on Black-to-move positions.
3. Keep failing inputs outside the training paths. Use `_quarantine/` for
   withheld files. Keep the original and the correction record.
4. Regenerate derived targets after a perspective or game-boundary correction.
   Identify checkpoints that depend on the affected inputs.

```bash
python train/labeling/audit_datasets.py --data-root data --dataset example
```

The audit writes reports under `artifacts/data_audit/`.

## Record provenance

Keep a `manifest.json` next to each private dataset. It records file statistics,
producer settings, evaluator, source lineage, and the evidence for each field.
Evidence can be `recorded`, `owner`, `measured`, `inferred`, or `unknown`.
The refresh command preserves fields that have stronger evidence.

```bash
python train/labeling/manifest.py
python train/labeling/manifest.py --generate
python train/labeling/manifest.py --catalog
```

The catalog command writes `artifacts/dataset_catalog.md`. The public
[training guide](training.md) explains how to pass approved data to the trainer.
