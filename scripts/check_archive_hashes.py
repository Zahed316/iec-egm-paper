"""Verify Git's staged archive bytes before publishing."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess


ROOT = Path(__file__).resolve().parents[1]
REPLAY = "data/replay_inputs"
ORIGINALS = "data/qualified_sobol_v1/original_hashes.json"


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def main():
    staged = set(git("ls-files", "-z").decode().split("\0"))
    local_files = sorted(path for path in staged if path.startswith(
        ("data/.sobol_cache/", "data/qualified_sobol_work/")))
    if local_files:
        raise SystemExit(f"Local run artifacts are staged (first: {local_files[0]})")
    expected = {f"{REPLAY}/{name}": digest for name, digest in
                json.loads(git("show", f":{REPLAY}/manifest.json"))["sha256"].items()}
    expected.update({path: digest for path, digest in json.loads(git("show", f":{ORIGINALS}")).items()
                     if not path.startswith("data/.sobol_cache/")})
    missing = sorted(expected.keys() - staged)
    if missing:
        raise SystemExit(f"Archived paths missing from the Git index: {missing}")
    changed = [path for path, digest in expected.items()
               if sha256(git("show", f":{path}")).hexdigest() != digest]
    if changed:
        raise SystemExit(f"Staged archive checksum mismatch: {changed}")
    print(f"Verified {len(expected)} staged archive hashes.")


if __name__ == "__main__":
    main()
