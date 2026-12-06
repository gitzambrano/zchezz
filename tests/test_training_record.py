"""Contract: train/run.py records the exact inputs and output of every training run."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "train"))

import training_record as tr  # noqa: E402


def test_source_specs_reads_both_argument_forms():
    args = ["--epochs", "3", "--source", "kind=bin,path=a/*.bin,k=1.0", "--source=kind=parquet,path=b"]
    assert tr.source_specs(args) == ["kind=bin,path=a/*.bin,k=1.0", "kind=parquet,path=b"]


def test_record_lists_inputs_with_hashes_and_closes_with_checkpoint(tmp_path, monkeypatch):
    monkeypatch.setattr(tr, "ROOT", tmp_path)
    shard_dir = tmp_path / "data" / "example_set"
    shard_dir.mkdir(parents=True)
    shard = shard_dir / "part0.bin"
    shard.write_bytes(b"positions")
    (shard_dir / "notes.txt").write_text("ignored")
    ckpt_dir = tmp_path / "checkpoints" / "v335"

    path = tr.start_record("v335", "NNU3", ckpt_dir, ["--source", "kind=bin,path=data/example_set/*.bin,k=0.5"])
    record = json.loads(path.read_text(encoding="utf-8"))
    assert record["status"] == "running"
    (source,) = record["sources"]
    assert source["datasets"] == ["example_set"]
    assert source["options"] == {"k": "0.5"}
    assert source["files"] == [{"path": "data/example_set/part0.bin", "bytes": 9,
                                "sha256": hashlib.sha256(b"positions").hexdigest()}]

    produced = ckpt_dir / "nnu3_epoch001.pt"
    produced.write_bytes(b"weights")
    tr.finish_record(path, 0, produced)
    latest = json.loads((ckpt_dir / "latest.training.json").read_text(encoding="utf-8"))
    assert latest["status"] == "completed"
    assert latest["checkpoint"] == {"file": "nnu3_epoch001.pt", "sha256": hashlib.sha256(b"weights").hexdigest()}


def test_failed_run_does_not_replace_latest_record(tmp_path, monkeypatch):
    monkeypatch.setattr(tr, "ROOT", tmp_path)
    ckpt_dir = tmp_path / "checkpoints" / "v335"
    path = tr.start_record("v335", "NNU3", ckpt_dir, ["--source", "kind=bin,path=missing/*.bin"])
    tr.finish_record(path, 2, None)
    assert json.loads(path.read_text(encoding="utf-8"))["status"] == "failed"
    assert not (ckpt_dir / "latest.training.json").exists()
