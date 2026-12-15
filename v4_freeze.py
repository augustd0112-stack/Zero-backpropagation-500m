"""Pin the construction, immutable archives and scoring protocol before testing."""
from pathlib import Path
from chat_freeze import model
from freeze import digest
import json
OUT=Path('v4_results')
LOCK=OUT/'freeze.json'
TESTS='16d60576c3f2704b98597346fcbfbe29ff6397c3802672fb749d100743123094'
OLD='ed76af9e66edf48a9079806afc2d544221252f8b4941ff617ff0bb88fd9dc8f9'
def inputs():
    names='''models/v4-small.npz models/v4-500m.npz models/v3-500m.npz v4_blind.py v4_eval.py v4_engine.py
    v3_blind.py v3_stress.py v3_bbh.py v3_gsm.py holdout.py challenge.py v4_results/bbh_checksums.json
    circuits.py arithmetic.py language.py order.py graph.py knowledge.py build.py engine.py
    kernel.c turn_kernel.c turn.dll chat_engine.py chat_tech.py chat_world.py chat_tech_more.py chat_world_more.py'''.split()
    names+=sorted(x.as_posix() for x in Path("dialogue_v4").glob("*.py") if not x.name.startswith("dev_"))
    return names
def verify():
    data=json.loads(LOCK.read_bytes())
    assert set(inputs())==set(data['sha256'])
    assert data['sha256']['v4_blind.py']==TESTS and data['sha256']['models/v3-500m.npz']==OLD
    for p,h in data['sha256'].items():
        if digest(p)!=h:raise RuntimeError('Changed after freeze: '+p)
    return data
if __name__=='__main__':
    if not LOCK.exists():
        hashes={k:digest(k) for k in inputs()}
        assert hashes['v4_blind.py']==TESTS and hashes['models/v3-500m.npz']==OLD
        counts={k:model(k) for k in ('v4-small','v4-500m')}
        assert counts['v4-500m']['parameters']==500_000_000
        OUT.mkdir(exist_ok=True)
        with LOCK.open("x",encoding='utf8') as f:json.dump(dict(sha256=hashes,models=counts),f,indent=2)
    print(verify()['models'])

