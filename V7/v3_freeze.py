"""Verify that the inference artifacts are the ones evaluated."""
import json
from pathlib import Path
from chat_freeze import digest, model
OUT=Path("v3_results")
LOCK=OUT/"freeze.json"
TESTS="12abd07169b68ab26e3a51586392671b769babb79be37292c7bcf56f95690cd6"
OLD="62164a59ce0318af0dc364505aae4709958f14c81ddb5be0ecb0287bc72b77c9"
def verify():
    data=json.loads(LOCK.read_text())
    assert data['sha256']['v3_blind.py']==TESTS
    assert data['sha256']['models/listener-500m.npz']==OLD
    for k,v in data['sha256'].items():
        if digest(k)!=v: raise RuntimeError(f"Changed after freeze: {k}")
    return data
if __name__=="__main__":
    if not LOCK.exists():
        paths="models/v3-small.npz models/v3-500m.npz models/listener-500m.npz v3_blind.py v3_eval.py v3_gsm.py v3_bbh.py chat_compile.py circuits.py arithmetic.py language.py knowledge.py build.py order.py chat_engine.py engine.py turn_kernel.c kernel.c turn.dll chat_tech.py chat_world.py chat_tech_more.py chat_world_more.py".split()
        paths+=sorted(x.as_posix() for x in Path("dialogue_v3").glob("*.py") if not x.name.startswith('dev_'))
        hashes={p:digest(p) for p in paths}
        assert hashes["v3_blind.py"]==TESTS and hashes['models/listener-500m.npz']==OLD
        counts={p:model(p) for p in ("v3-small","v3-500m")}
        assert counts["v3-500m"]["parameters"]==500_000_000
        OUT.mkdir(exist_ok=True)
        LOCK.write_text(json.dumps(dict(sha256=hashes,models=counts),indent=2)+"\n")
    print(verify()["models"]["v3-500m"])

