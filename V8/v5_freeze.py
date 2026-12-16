"""Pin the construction, immutable archives and scoring protocol before testing."""
from pathlib import Path
from chat_freeze import model
from freeze import digest
import json
OUT=Path('v5_results')
LOCK=OUT/'freeze.json'
TESTS='2f8778f22b5fc9e89bc38471600f7b713fb2d4efb259aad3974b79fd13aeac41'
OLD='37c8606db2b92819fff016c9714d4d78df7467dea4d47ae817a9581e709c4b4b'
def inputs():
    names='''models/v5-small.npz models/v5-500m.npz models/v4-500m.npz v5_blind.py v5_eval.py v5_engine.py
    v4_blind.py v5_easy.py v3_blind.py v3_stress.py v3_bbh.py v3_gsm.py holdout.py challenge.py v5_results/bbh_checksums.json
    circuits.py arithmetic.py language.py order.py graph.py knowledge.py build.py engine.py
    kernel.c turn_kernel.c turn.dll chat_engine.py chat_tech.py chat_world.py chat_tech_more.py chat_world_more.py'''.split()
    names+=sorted(x.as_posix() for x in Path("dialogue_v5").glob("*.py") if not x.name.startswith("dev_"))
    return names
def verify():
    data=json.loads(LOCK.read_bytes())
    assert set(inputs())==set(data['sha256'])
    assert data['sha256']['v5_blind.py']==TESTS and data['sha256']['models/v4-500m.npz']==OLD
    for p,h in data['sha256'].items():
        if digest(p)!=h:raise RuntimeError('Changed after freeze: '+p)
    return data
if __name__=='__main__':
    if not LOCK.exists():
        hashes={k:digest(k) for k in inputs()}
        assert hashes['v5_blind.py']==TESTS and hashes['models/v4-500m.npz']==OLD
        counts={k:model(k) for k in ('v5-small','v5-500m')}
        assert counts['v5-500m']['parameters']==500_000_000
        OUT.mkdir(exist_ok=True)
        with LOCK.open("x",encoding='utf8') as f:json.dump(dict(sha256=hashes,models=counts),f,indent=2)
    print(verify()['models'])

