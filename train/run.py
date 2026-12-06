#!/usr/bin/env python3
"""Select an NNUE trainer for the requested engine profile and record the run's lineage.

Every training run writes `checkpoints/<profile>/runs/<UTC>.json` (see
`train/training_record.py`): the exact `--source` inputs with SHA-256, the Git
commit and, on success, the produced checkpoint. `latest.training.json` sits
next to `latest.pt` and names the data that trained it.
"""
from __future__ import annotations
import argparse, shutil, subprocess, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT/'utils')); sys.path.insert(0,str(ROOT/'train'))
from engine_profiles import DEFAULT_PROFILE, profile
from training_record import finish_record, start_record
PROFILE=DEFAULT_PROFILE
def _bootstrap(p):
    if not p.latest_checkpoint.is_file():
        cmd=[sys.executable,str(p.importer)]
        if p.weights.is_file(): cmd.extend(['--src',str(p.weights),'--dst',str(p.latest_checkpoint)])
        subprocess.run(cmd,cwd=ROOT,check=False)
def _refresh_latest(p):
    """Copy the newest completed checkpoint to latest.pt and return it (None when absent)."""
    pts=[x for x in p.checkpoint_dir.glob('*.pt') if x.name!='latest.pt']
    if not pts: return None
    newest=max(pts,key=lambda x:x.stat().st_mtime_ns); tmp=p.latest_checkpoint.with_suffix('.pt.tmp'); shutil.copy2(newest,tmp); tmp.replace(p.latest_checkpoint)
    return newest
def main():
    ap=argparse.ArgumentParser(description=__doc__); ap.add_argument('--profile',default=PROFILE); ap.add_argument('--show-config',action='store_true'); a,rest=ap.parse_known_args(); p=profile(a.profile)
    if a.show_config: print(f'profile={p.name}\nformat={p.network_format}\ntrainer={p.trainer}\ncheckpoint={p.latest_checkpoint}\nrecords={p.checkpoint_dir / "runs"}'); return 0
    inspection_flags = {"--help", "-h", "--self-test", "--list-sources"}
    if inspection_flags.intersection(rest):
        return subprocess.run([sys.executable, str(p.trainer), *rest], cwd=ROOT).returncode
    if not any(arg == "--source" or arg.startswith("--source=") for arg in rest):
        ap.error("Pass --source for each approved training input.")
    _bootstrap(p)
    record=start_record(p.name,p.network_format,p.checkpoint_dir,rest)
    print(f'training record: {record}')
    cmd=[sys.executable,str(p.trainer),'--checkpoint-source',str(p.latest_checkpoint),'--ckpt-dir',str(p.checkpoint_dir),*rest]; rc=subprocess.run(cmd,cwd=ROOT).returncode
    newest=_refresh_latest(p) if rc==0 else None
    finish_record(record,rc,newest)
    return rc
if __name__=='__main__': raise SystemExit(main())
