"""Construct Zero-backpropagation-500m V8 from gates and language features."""
from pathlib import Path
import argparse
import json
import sys
import zipfile

root = Path(__file__).resolve().parents[1]
sys.path.insert(1, str(root))
import conversation
import chat_compile
import numpy as np


def main():
    assert Path(conversation.__file__).resolve().parent == Path(__file__).resolve().parent
    parser = argparse.ArgumentParser()
    parser.add_argument("--small", action="store_true")
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    if args.small:
        conversation.MODEL_NAME = 'Zero-backpropagation V8 small'
    data, m = chat_compile.compile_model(48 if args.small else 576, args.small)
    m["profile"] = "v8-small" if args.small else "v8-500m"
    m['display_name'] = conversation.MODEL_NAME
    data["meta"] = np.frombuffer(json.dumps(m, separators=(",", ":")).encode(), np.uint8)
    target = args.out or root / "models" / (m["profile"] + ".npz")
    with zipfile.ZipFile(target, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=1) as f:
        for key, x in data.items():
            with f.open(key + ".npy", "w", force_zip64=True) as z:
                np.lib.format.write_array(z, x, allow_pickle=False)
    print(target, m["parameters"], m["sections"], m["turns"], len(m["lex"]), flush=True)


if __name__ == "__main__":
    main()
