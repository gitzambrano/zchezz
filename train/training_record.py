"""Write the lineage record of one training run.

`train/run.py` calls `start_record` before the trainer starts and
`finish_record` after it exits. Each run writes
`checkpoints/<profile>/runs/<UTC timestamp>.json` with the profile, the Git
commit and dirty state, the exact trainer arguments, every `--source` with the
files it matched (repository-relative path, bytes, SHA-256) and, on success,
the produced checkpoint and its SHA-256. A successful run also copies the
record to `checkpoints/<profile>/latest.training.json`, next to `latest.pt`.

The record answers "which data trained this checkpoint" without reading the
checkpoint. `checkpoints/` is ignored by Git, so records stay with the private
checkpoint archive. Dataset names are public in `docs/dataset-catalog.md`.
"""
from __future__ import annotations

import glob
import hashlib
import json
import os
import subprocess
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SUFFIX = {"parquet": ".parquet", "bin": ".bin"}


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _display(path: Path) -> str:
    """Return a repository-relative POSIX path when possible, else the file name only."""
    try:
        return path.resolve().relative_to(ROOT).as_posix()
    except ValueError:
        return path.name


def parse_source(spec: str) -> dict[str, str]:
    """Parse `kind=bin,path=data/x/*.bin,k=1.0` into a dict, the trainer's own syntax."""
    out: dict[str, str] = {}
    for part in spec.split(","):
        if "=" in part:
            key, value = part.split("=", 1)
            out[key.strip()] = value.strip()
    return out


def source_specs(args: list[str]) -> list[str]:
    """Return every `--source` value from trainer arguments in order."""
    specs: list[str] = []
    for i, arg in enumerate(args):
        if arg == "--source" and i + 1 < len(args):
            specs.append(args[i + 1])
        elif arg.startswith("--source="):
            specs.append(arg.split("=", 1)[1])
    return specs


def matched_files(spec: dict[str, str]) -> list[Path]:
    """Resolve a source the way the trainers do: a directory, a file or a glob."""
    pattern = spec.get("path") or spec.get("glob") or ""
    suffix = SUFFIX.get(spec.get("kind", ""), "")
    base = Path(pattern) if os.path.isabs(pattern) else ROOT / pattern
    if base.is_dir():
        files = base.rglob(f"*{suffix}")
    else:
        files = (Path(p) for p in glob.glob(str(base), recursive=True))
    return sorted(p for p in files if p.is_file() and (not suffix or p.suffix == suffix))


def _git() -> dict[str, object]:
    def run(*cmd: str) -> str:
        r = subprocess.run(["git", *cmd], cwd=ROOT, capture_output=True, text=True)
        return r.stdout.strip() if r.returncode == 0 else ""
    return {"commit": run("rev-parse", "HEAD") or "unknown", "dirty": bool(run("status", "--porcelain"))}


def _datasets(files: list[Path]) -> list[str]:
    """Name the dataset of each file: its directory under data/, else its parent directory name.

    Only the directory name is kept, so an absolute Drive or local path never enters the record.
    """
    names = set()
    for f in files:
        parts = Path(_display(f)).parts
        if len(parts) > 1 and parts[0] == "data":
            names.add(parts[1])
        else:
            names.add(f.parent.name)
    return sorted(names)


def start_record(profile_name: str, network_format: str, checkpoint_dir: Path,
                 trainer_args: list[str], hash_inputs: bool = True) -> Path:
    """Write the record before training starts and return its path."""
    now = datetime.now(timezone.utc)
    sources = []
    for raw in source_specs(trainer_args):
        spec = parse_source(raw)
        files = matched_files(spec)
        sources.append({
            "spec": raw,
            "kind": spec.get("kind"),
            "options": {k: v for k, v in spec.items() if k not in ("kind", "path", "glob")},
            "datasets": _datasets(files),
            "files": [{"path": _display(f), "bytes": f.stat().st_size,
                       "sha256": _sha256(f) if hash_inputs else None} for f in files],
        })
    record = {
        "schema": "zchezz-training-run/1",
        "profile": profile_name,
        "network_format": network_format,
        "started_utc": now.isoformat(timespec="seconds"),
        "git": _git(),
        "trainer_args": trainer_args,
        "sources": sources,
        "status": "running",
    }
    runs = checkpoint_dir / "runs"
    runs.mkdir(parents=True, exist_ok=True)
    path = runs / f"{now.strftime('%Y%m%dT%H%M%SZ')}.json"
    path.write_text(json.dumps(record, indent=1, ensure_ascii=False), encoding="utf-8")
    return path


def finish_record(record_path: Path, returncode: int, checkpoint: Path | None) -> None:
    """Close the record with the outcome; on success also refresh latest.training.json."""
    record = json.loads(record_path.read_text(encoding="utf-8"))
    record["finished_utc"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    record["returncode"] = returncode
    record["status"] = "completed" if returncode == 0 else "failed"
    if returncode == 0 and checkpoint is not None and checkpoint.is_file():
        record["checkpoint"] = {"file": checkpoint.name, "sha256": _sha256(checkpoint)}
    text = json.dumps(record, indent=1, ensure_ascii=False)
    record_path.write_text(text, encoding="utf-8")
    if record["status"] == "completed":
        latest = record_path.parent.parent / "latest.training.json"
        tmp = latest.with_suffix(".json.tmp")
        tmp.write_text(text, encoding="utf-8")
        tmp.replace(latest)
