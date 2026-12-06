# Repository Layout

```text
.github/workflows/       read-only CI + guarded Pages publishing workflow
engine/ACTIVE_ENGINE     default profile marker (`v335`)
engine/build/            shared build + WebAssembly/bundle infrastructure
engine/c/zchezz_v335/    default released engine; NNU3
engine/c/zchezz_v334/    previous released engine; NNU3
engine/c/zchezz_v332/    previous released engine; NNU3
engine/c/zchezz_v331/    retained comparison baseline; NNU3
engine/c/zchezz_v328/    frozen NNU3 regression/comparison baseline (pre-v3.29)
engine/c/zchezz_v327/    frozen NNU3 regression/comparison baseline (uses posix_memalign: does not build with MinGW on Windows)
engine/c/zchezz_v510/    secondary supported engine; NNU4
engine/c/zchezz_v508/    previous secondary engine; NNU4
engine/c/zchezz_v605/    secondary supported engine; NNU5
engine/c/zchezz_v604/    previous secondary engine; NNU5
engine/c/zchezz_v507/    previous secondary engine; NNU4
engine/c/zchezz_v3xx/    retained historical v3 snapshots
engine/c/tools/          native v510-host self-play/arena/GA tooling
engine/c/tests/          C invariant harness
train/                   architecture-neutral data + family-specific NNUE code
tests/                   correctness/UCI/game/benchmark harnesses
experiments/run_experiment.py  canonical experiment runner (specs -> artifacts/experiments/<id>/<run>/)
experiments/specs/       declarative experiment specs (one JSON per experiment or suite)
experiments/patches/     candidate source patches applied to a base profile by specs
tools/                   repository checks, build verification, and publishing tools
tools/historical/        archived migration scripts, legacy campaigns, training variants, and checkpoint rebuild tools
utils/engine_profiles.py canonical profile + Stockfish resolution
utils/cliconf.py         small optional-override helper
utils/uci_score.py       UCI score parsing; converts every engine's score to White-relative
data/                   local datasets and manifests (ignored)
private/                local operator records (ignored)
data/CATALOG.md          local dataset catalog: origin, evaluator, engine that used it, future use (ignored)
docs/scripts.md          canonical script for each task
train/training_record.py lineage record written by train/run.py (checkpoints/<profile>/runs/)
data/_quarantine/        withheld files, created on demand; directories that start with `_` are never read (see docs/datasets.md)
train/labeling/audit_datasets.py  read-only label audit of every dataset file
artifacts/data_audit/    audit reports
artifacts/               generated test/evidence output (ignored)
artifacts/experiments/   one directory per experiment run; legacy_campaigns/ holds pre-runner output
artifacts/aux_head/      fast-head fits from train/train_aux_head.py
```

Operational entry points must work with no required CLI arguments and default safely to v335 unless the file is explicitly family-specific. `v328` and `v327` remain selectable only for explicit frozen-baseline regression work. Cross-family orchestration selects a profile and uses UCI process boundaries; `v510` remains the supported NNU4 line and `v605` the supported NNU5 line.

## Colab organization

All current cloud implementations reside under `colab/`.
Both Zchezz and Zquoridor use the same directory roles:

```text
colab/
  cli/                    terminal commands and artifact monitoring
  playwright/             reusable browser commands and monitoring
    diagnostics/          targeted historical inspection and repair scripts
  remote/                 implementations that execute inside a runtime
  notebooks/              notebook entry points
  config.py               public account slots and workload settings
  private.py              external local identity configuration
  layout.json             directory roles and compatibility map
```

The root Colab shell files forward to `remote/` for compatibility with existing
notebooks. They contain no training or self-play implementation. The shared
profile resolver selects the repository default for a bare remote run.
An explicit secondary profile remains available through the same interface.

Keep generated reports, local environments, and caches under `artifacts/`.
Keep transient scratch files under ignored `scratch/` rather than the repository
root. Existing engine and training experiments retain their current paths.
Frozen engine snapshots and agent configuration copies are intentional copies.
Their matching bytes do not authorize deletion.

Run `python tools/audit_repository.py` for source layout and duplicate classification.
Run `python -m colab.privacy_check` before staging cloud changes.
The source audit preserves historical copies and does not delete files.
Both reports exclude ignored local artifacts and Git history.
