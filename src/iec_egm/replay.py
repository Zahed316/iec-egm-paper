"""Read-only, hash-checked inputs of the manuscript's historical replay."""
import hashlib
import json
from pathlib import Path


def inputs(root: Path) -> Path:
    folder = root / 'data/replay_inputs'
    record = json.loads((folder/'manifest.json').read_text())
    for name, expected in record['sha256'].items():
        if hashlib.sha256((folder/name).read_bytes()).hexdigest() != expected:
            raise ValueError(f'Archived input changed: {name}')
    return folder
