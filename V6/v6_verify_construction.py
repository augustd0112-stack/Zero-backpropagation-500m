"""Rebuild Neural Lego V6 using the frozen Python sources and NumPy alone.

Use --small for the short check, or --out-dir models to keep verified archives.
The reference bytes used Windows x64, CPython 3.12.10, NumPy 2.5.1 and zlib
1.3.1. Different runtimes can change .npy headers or ZIP compression. Preserve
the original source line endings. A byte mismatch always fails verification.

The compiler runs in an empty working directory populated only with checked
sources. The audit hook catches ordinary Python socket calls and reads of
common data and model files. Native code can bypass it. This demonstration
checks reproducibility and cannot establish the history of the source code.
"""

import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import zlib

import numpy as np


ROOT = Path(__file__).resolve().parent
FREEZE_SHA256 = "43a0576aa4c4f3425b4da8c775e5d5e644e178ddb78ff80f2ac709f3b54cf9ae"
SOURCES = """
circuits.py arithmetic.py language.py knowledge.py build.py order.py engine.py
chat_tech.py chat_world.py chat_tech_more.py chat_world_more.py
""".split()

# -I excludes the checkout, user site and PYTHONPATH. The frozen compiler
# adds its own parent directory after dialogue_v6 on the import path.
LAUNCHER = """
import os, runpy, sys
from pathlib import Path

def guard(event, args):
    if event.startswith('socket.') or event in ('subprocess.Popen', 'os.system'):
        raise RuntimeError('unexpected compiler operation: ' + event)
    if event == 'open' and isinstance(args[0], (str, bytes)):
        name = Path(os.fsdecode(args[0]))
        if name.suffix.lower() in ('.json', '.jsonl', '.csv', '.npy', '.npz',
                                  '.pt', '.gguf', '.safetensors', '.onnx'):
            if name != Path(sys.argv[2]) or not args[2] & os.O_TRUNC:
                raise RuntimeError('unexpected compiler input: ' + str(name))

sys.addaudithook(guard)
sys.path.insert(0, str(Path('dialogue_v6').resolve()))
runpy.run_path('dialogue_v6/compile_v6.py', run_name='__main__')
"""


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def checked_sources(hashes):
    names = SOURCES + sorted(
        name for name in hashes
        if name.startswith("dialogue_v6/") and name.endswith(".py")
        and not Path(name).name.startswith("dev_")
    )
    sources = {}
    for name in names:
        data = (ROOT / name).read_bytes()
        if hashlib.sha256(data).hexdigest() != hashes[name]:
            raise ValueError(f"SHA-256 mismatch for {name}. Check source line endings.")
        sources[name] = data
    return sources


def recount(path, expected):
    with np.load(path, allow_pickle=False) as archive:
        links = archive["links"]
        if links.shape != (expected["registers"], 3):
            raise ValueError("Invalid register link table")
        ages = archive["ages"]
        attention = archive["attention"].size
        if attention != 816 * int(ages.sum()) + 25 * len(ages):
            raise ValueError("Invalid attention bank size")

        # Each gate has [destination, threshold, fan-in] followed by
        # fan-in pairs of [source, weight]. Only thresholds and weights count.
        rows = memoryview(archive["rows"])
        pos = neurons = synapses = 0
        while pos < len(rows):
            fan_in = rows[pos + 2]
            if fan_in < 0:
                raise ValueError("Negative gate fan-in")
            pos += 3 + 2 * fan_in
            neurons += 1
            synapses += fan_in
        if pos != len(rows) or (neurons, synapses) != (expected["neurons"], expected["synapses"]):
            raise ValueError("Gate counts differ from freeze")
        total = neurons + synapses + len(links) + attention
        if total != expected["parameters"]:
            raise ValueError(f"Counted {total:,} parameters, expected {expected['parameters']:,}")
        return total


def keep(path, out_dir, checksum):
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / path.name
    try:
        with target.open("xb") as output, path.open("rb") as source:
            shutil.copyfileobj(source, output)
    except FileExistsError:
        if digest(target) != checksum:
            raise ValueError(f"Refusing to overwrite a different file at {target}")
        print(f"Already verified {target}")
    else:
        print(f"Saved {target}")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--small", action="store_true", help="Build only v6-small")
    parser.add_argument("--out-dir", type=Path, help="Keep verified archives in this directory")
    args = parser.parse_args()
    raw = (ROOT / "v6_results/freeze.json").read_bytes()
    if hashlib.sha256(raw).hexdigest() != FREEZE_SHA256:
        raise ValueError("SHA-256 mismatch for v6_results/freeze.json. Check line endings.")
    freeze = json.loads(raw)
    sources = checked_sources(freeze["sha256"])
    print(f"Python {sys.version.split()[0]}, NumPy {np.__version__}, zlib {zlib.ZLIB_RUNTIME_VERSION}")
    print(f"Verified {len(sources)} compiler sources against the V6 freeze.")
    profiles = ["v6-small"] if args.small else ["v6-small", "v6-500m"]
    for profile in profiles:
        with tempfile.TemporaryDirectory(prefix="lego-v6-") as tmp:
            work = Path(tmp)
            (work / "dialogue_v6").mkdir()
            for name, data in sources.items():
                (work / name).write_bytes(data)
            path = work / (profile + ".npz")
            cmd = [sys.executable, "-I", "-B", "-c", LAUNCHER, "--out", path.name]
            if profile == "v6-small":
                cmd.append("--small")
            print(f"Constructing {profile} ...", flush=True)
            subprocess.run(cmd, cwd=work, check=True, stdout=subprocess.DEVNULL)
            actual = digest(path)
            expected = freeze["sha256"]["models/" + path.name]
            print(f"{profile} SHA-256 {actual}", flush=True)
            if actual != expected:
                raise ValueError(f"Expected {expected}. See --help for reference runtime versions.")
            total = recount(path, freeze["models"][profile])
            print(f"PASS {profile}  {total:,} parameters", flush=True)
            if args.out_dir is not None:
                keep(path, args.out_dir, actual)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        sys.exit(f"Verification failed: {exc}")

