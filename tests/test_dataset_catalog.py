"""Test the dataset manifest contract and the private catalog output."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from train.labeling import manifest as mf  # noqa: E402

def test_datasets_doc_covers_conventions():
    text = (ROOT / "docs" / "datasets.md").read_text(encoding="utf-8")
    for token in ("`cp`", "`result`", "`wdl`", "`target`", "320", "manifest.json",
                  "recorded", "owner", "inferred"):
        assert token in text, f"docs/datasets.md lacks {token}"


def test_catalog_is_private(tmp_path):
    doc = tmp_path / "artifacts" / "dataset_catalog.md"
    assert mf.update_catalog_doc([], doc)
    assert "0 datasets" in doc.read_text(encoding="utf-8")
    assert not mf.update_catalog_doc([], doc)
    assert mf.CATALOG_DOC.parent == ROOT / "artifacts"


def _parquet(tmp: Path, name: str, rows):
    pa = pytest.importorskip("pyarrow")
    pq = pytest.importorskip("pyarrow.parquet")
    d = tmp / name
    d.mkdir()
    pq.write_table(pa.table({"fen": [r[0] for r in rows], "cp": [r[1] for r in rows],
                             "result": [r[2] for r in rows]}), d / "chunk_0000.parquet")
    return d


def test_refresh_keeps_stronger_evidence(tmp_path):
    fen = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
    d = _parquet(tmp_path, "selfplay_cp_sf50k_res_filter_data20260101", [(fen, 10.0, 1.0), (fen, -5.0, None)])
    mf.write_manifest(d, provenance={"evaluator": "Stockfish 17", "played_by": "v335"}, evidence="recorded")
    m = mf.write_manifest(d)  # plain refresh must not downgrade recorded values
    m = json.loads(m.read_text(encoding="utf-8"))
    assert m["evaluator"] == "Stockfish 17" and m["evidence"]["evaluator"] == "recorded"
    assert m["played_by"] == "v335"
    assert m["eval_budget"] == "50k nodes" and m["evidence"]["eval_budget"] == "inferred"
    assert m["date"] == "2026-01-01"
    assert m["result_rate"] == 0.5
    assert m["result_distribution"] == {"white_wins": 1, "draws": 0, "black_wins": 0, "rows": 2}


def test_inference_never_invents_evaluator(tmp_path):
    fen = "8/8/8/8/8/8/8/K6k w - - 0 1"
    d = _parquet(tmp_path, "selfplay_v509_fixture", [(fen, 0.0, 0.5)])
    m = mf.build_manifest(d, previous={})
    assert m["evaluator"] == "unknown" and m["evidence"]["evaluator"] == "unknown"
    assert m["engine_version"] == "v509" and m["evidence"]["engine_version"] == "inferred"


def test_bare_run_is_read_only(tmp_path):
    import subprocess

    data = tmp_path / "data"
    data.mkdir()
    manifest = data / "fixture" / "manifest.json"
    manifest.parent.mkdir()
    manifest.write_text("{}", encoding="utf-8")
    before = manifest.stat().st_mtime_ns
    res = subprocess.run([sys.executable, str(ROOT / "train" / "labeling" / "manifest.py"),
                          "--data-root", str(data)], cwd=ROOT, capture_output=True, text=True, timeout=60)
    assert res.returncode == 0, res.stderr
    assert manifest.stat().st_mtime_ns == before
