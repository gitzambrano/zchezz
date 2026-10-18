"""Central configuration and worker registry for Colab automation in Zchezz.

This module defines worker profiles, notebook URLs, CDP ports, and the resilient
bootloader template executed on Google Colab virtual machines.
"""

from pathlib import Path
from typing import Dict, Any, List

# Resilient Python bootloaders executed inside the Colab cell when needed.
ZQUORIDOR_BOOTLOADER_TEMPLATE = """from google.colab import drive
import os

if not os.path.exists('/content/drive/MyDrive'):
    drive.mount('/content/drive')

if not os.path.exists('/content/zquoridor'):
    !git clone https://github.com/gitzambrano/zquoridor.git /content/zquoridor

%cd /content/zquoridor
!git pull origin main
!bash build/build_selfplay.sh
!python tools/selfplay/run_colab_worker.py --worker-id {worker_id} --drive-dir {drive_dir} --positions {positions}
"""

BOOTLOADER_TEMPLATE = """from google.colab import drive
import os

if not os.path.exists('/content/drive/MyDrive'):
    drive.mount('/content/drive')

if not os.path.exists('/content/Zchezz'):
    !git clone https://github.com/gitzambrano/zchezz.git /content/Zchezz

%cd /content/Zchezz
!git pull origin main
!pip -q install python-chess numpy
!make -C /content/Zchezz/engine/build TOOLS_ENGINE={profile} ENGINE={profile} STATIC_FLAG="" selfplay native
!PROFILE={profile} ACCOUNT_ID={account_id} TARGET_POSITIONS=20000000 NODES=5000 MOVETIME=50 bash colab/run_selfplay_colab.sh
"""

V507_BOOTLOADER_TEMPLATE = """from google.colab import drive
import os

if not os.path.exists('/content/drive/MyDrive'):
    drive.mount('/content/drive')

if not os.path.exists('/content/Zchezz'):
    !git clone https://github.com/gitzambrano/zchezz.git /content/Zchezz

%cd /content/Zchezz
!git pull origin main
!pip -q install python-chess numpy
!make -C /content/Zchezz/engine/build TOOLS_ENGINE=v507 ENGINE=v507 STATIC_FLAG="" selfplay native
!PROFILE=v507 ACCOUNT_ID=1 TARGET_POSITIONS=40000000 MOVETIME=200 MOVETIME_FINAL=50 MOVETIME_PLIES=60 MOVETIME_DECAY=linear NODES=0 TEMPERATURE=1.2 TEMP_DECAY=linear TEMP_PLIES=60 TEMP_FINAL=0.02 RANDOM_PLIES=0 bash colab/run_selfplay_colab.sh
"""

TRAINING_BOOTLOADER_TEMPLATE = """from google.colab import drive
import os

if not os.path.exists('/content/drive/MyDrive'):
    drive.mount('/content/drive')

if not os.path.exists('/content/Zchezz'):
    !git clone https://github.com/gitzambrano/zchezz.git /content/Zchezz

%cd /content/Zchezz
!git fetch origin main
!git reset --hard origin/main
!pip -q install python-chess numpy torch
!PROFILE={profile} EPOCHS=100 LR=1e-5 ETA_MIN=1e-7 K=0.1 bash colab/run_train_colab.sh
"""

# Worker configurations for distributed Google Colab self-play generation in Zchezz & Zquoridor.
WORKERS: Dict[int, Dict[str, Any]] = {
    1: {
        "name": "Colab 1 (Zquoridor)",
        "worker_id": 1,
        "project": "zquoridor",
        "account": 'worker-1@example.invalid',
        "profile_dir": str(Path.home() / ".config/colab-cli/browser-profiles/worker-1"),
        "notebook_url": 'https://colab.research.google.com/drive/NOTEBOOK_ID_1',
        "cdp_port": 9001,
        "target_keywords": ["run_colab_worker.py", "selfplay_central", "zquoridor"],
        "target_shard_prefix": "c1_",
        "drive_dir": "/content/drive/MyDrive/zquoridor_data/selfplay_central",
        "positions": "tools/external/openings_center_rush_sound_5k.jsonl",
        "bootloader_template": ZQUORIDOR_BOOTLOADER_TEMPLATE,
    },
    2: {
        "name": "Colab 2 (Zquoridor)",
        "worker_id": 2,
        "project": "zquoridor",
        "account": 'worker-2@example.invalid',
        "profile_dir": str(Path.home() / ".config/colab-cli/browser-profiles/worker-2"),
        "notebook_url": 'https://colab.research.google.com/drive/NOTEBOOK_ID_2',
        "cdp_port": 9002,
        "target_keywords": ["run_colab_worker.py", "selfplay_irregular", "zquoridor"],
        "target_shard_prefix": "c2_",
        "drive_dir": "/content/drive/MyDrive/zquoridor_data/selfplay_irregular",
        "positions": "tools/external/openings_irregular_bank.jsonl",
        "bootloader_template": ZQUORIDOR_BOOTLOADER_TEMPLATE,
    },
    3: {
        "name": "Colab 3",
        "worker_id": 3,
        "profile": "v507",
        "account_id": 3,
        "account": 'worker-3@example.invalid',
        "profile_dir": str(Path.home() / ".config/colab-cli/browser-profiles/worker-3"),
        "notebook_url": 'https://colab.research.google.com/drive/NOTEBOOK_ID_3',
        "cdp_port": 9003,
        "target_keywords": ["Remessa 2", "private_source_084", "zchezz", "run_selfplay_colab.sh", "run_colab_worker.py"],
        "target_shard_prefix": "sp_v507_a3_",
        "bootloader_template": BOOTLOADER_TEMPLATE,
    },
    4: {
        "name": "Colab 4",
        "worker_id": 4,
        "profile": "v507",
        "account_id": 4,
        "account": 'worker-4@example.invalid',
        "profile_dir": str(Path.home() / ".config/colab-cli/browser-profiles/worker-4"),
        "notebook_url": 'https://colab.research.google.com/drive/NOTEBOOK_ID_4',
        "cdp_port": 9004,
        "target_keywords": ["Remessa 2", "private_source_084", "zchezz", "run_selfplay_colab.sh", "run_colab_worker.py"],
        "target_shard_prefix": "sp_v507_a4_",
        "bootloader_template": BOOTLOADER_TEMPLATE,
    },
    5: {
        "name": "Colab 5",
        "worker_id": 5,
        "profile": "v507",
        "account_id": 5,
        "account": 'worker-5@example.invalid',
        "profile_dir": str(Path.home() / ".config/colab-cli/browser-profiles/worker-5"),
        "notebook_url": 'https://colab.research.google.com/drive/NOTEBOOK_ID_5',
        "cdp_port": 9005,
        "target_keywords": ["Remessa 2", "private_source_084", "zchezz", "run_selfplay_colab.sh", "run_colab_worker.py"],
        "target_shard_prefix": "sp_v507_a5_",
        "bootloader_template": BOOTLOADER_TEMPLATE,
    },
    6: {
        "name": "Colab 6 (v331)",
        "worker_id": 6,
        "profile": "v331",
        "account_id": 2,
        "account": 'worker-6@example.invalid',
        "profile_dir": str(Path.home() / ".config/colab-cli/browser-profiles/worker-6"),
        "notebook_url": 'https://colab.research.google.com/drive/NOTEBOOK_ID_6',
        "cdp_port": 9331,
        "target_keywords": ["Remessa 2", "sp_v331_r2", "zchezz", "run_selfplay_colab.sh"],
        "target_shard_prefix": "sp_v331_r2",
        "bootloader_template": BOOTLOADER_TEMPLATE,
    },
    7: {
        "name": "Colab 7 (v507)",
        "worker_id": 7,
        "profile": "v507",
        "account_id": 1,
        "account": 'worker-7@example.invalid',
        "profile_dir": str(Path.home() / ".config/colab-cli/browser-profiles/worker-7"),
        "notebook_url": 'https://colab.research.google.com/drive/NOTEBOOK_ID_7',
        "cdp_port": 9507,
        "target_keywords": ["Remessa 2", "sp_v507_r2", "zchezz", "run_selfplay_colab.sh"],
        "target_shard_prefix": "sp_v507_r2",
        "bootloader_template": V507_BOOTLOADER_TEMPLATE,
    },
}

# Aliases mapping account IDs or numeric/string keys to canonical integer IDs
WORKER_ALIASES: Dict[Any, int] = {
    1: 1,
    "1": 1,
    "c1": 1,
    "colab1": 1,
    2: 2,
    "2": 2,
    "c2": 2,
    "colab2": 2,
    3: 3,
    "3": 3,
    "c3": 3,
    "colab3": 3,
    4: 4,
    "4": 4,
    "c4": 4,
    "colab4": 4,
    5: 5,
    "5": 5,
    "c5": 5,
    "colab5": 5,
    6: 6,
    "6": 6,
    "c6": 6,
    "colab6": 6,
    "v331": 6,
    "zchezz": 6,
    'worker-6': 6,
    7: 7,
    "7": 7,
    "c7": 7,
    "colab7": 7,
    "v507": 7,
    "zbrain": 7,
    'worker-7': 7,
}


def resolve_worker_key(key: Any) -> int:
    """Normalize input worker identifier to canonical integer worker ID."""
    if key in WORKER_ALIASES:
        return WORKER_ALIASES[key]
    key_str = str(key).strip().lower()
    if key_str in WORKER_ALIASES:
        return WORKER_ALIASES[key_str]
    try:
        val = int(key_str)
        if val in WORKERS:
            return val
    except ValueError:
        pass
    raise ValueError(f"Unknown worker identifier: {key}. Supported: {list(WORKERS.keys())}")


def get_all_worker_keys() -> List[int]:
    """Return all canonical worker IDs."""
    return list(WORKERS.keys())



from colab.private import apply_accounts
apply_accounts(WORKERS, 'zchezz')
