"""Pin the construction, immutable archives and scoring protocol before testing."""
from pathlib import Path
from chat_freeze import model
from freeze import digest
import json
OUT=Path('v8_results')
LOCK=OUT/'freeze.json'
TESTS='2f8778f22b5fc9e89bc38471600f7b713fb2d4efb259aad3974b79fd13aeac41'
OLD='b4a609edad2e767fb47e64663ba33837a0638c6c8b8aad1f49b3ac586832a8af'
def inputs():
    names='''models/v8-small.npz models/v8-500m.npz models/v7-500m.npz v5_blind.py v5_eval.py v5_engine.py v8_eval.py v8_unseen.py v8.py v8_window.py v8_client.py v8_properties.py v8_development.py v8_examples.py v8_rebuild.py v8_dialogues.py v8_witness_check.py v8_context.py v8_retention.py v5_properties.py v5_check.py
    v4_blind.py v5_easy.py v3_blind.py v3_stress.py v3_bbh.py v3_gsm.py holdout.py challenge.py v5_results/bbh_checksums.json v7_results/freeze.json v8_paths.py v8_topics.py v8_external.py v8_baselines.py v8_coverage.py v8_fresh.py v8_transfer.py v8_finaltest.py v8_finalblind.py
    circuits.py arithmetic.py language.py order.py graph.py knowledge.py build.py engine.py
    kernel.c turn_kernel.c turn.dll chat_engine.py chat_tech.py chat_world.py chat_tech_more.py chat_world_more.py'''.split()
    names+=sorted(x.as_posix() for x in Path("dialogue_v8").glob("*.py") if not x.name.startswith("dev_"))
    names += ['v7_results/v7-500m-'+suite+'.json' for suite in ('gsm','svamp','bbh','stress','legacy','previous','regression','reasoning','chat','easy')]
    names += ['dialogue_v8/dev_'+p+'.py' for p in ('story6','math','enrich6','shares6','rates6','accounts','netstory','partitions','factors','temporal','rational','binding','implicit','conservation','timeline7','finance7','rational7','chart7','affine7','scope7','logic8','companion8','words8','focus8','continuation8')]
    return names
def verify():
    data=json.loads(LOCK.read_bytes())
    assert set(inputs())==set(data['sha256'])
    assert data['sha256']['v5_blind.py']==TESTS and data['sha256']['models/v7-500m.npz']==OLD
    for p,h in data['sha256'].items():
        if digest(p)!=h:raise RuntimeError('Changed after freeze: '+p)
    return data
if __name__=='__main__':
    if not LOCK.exists():
        hashes={k:digest(k) for k in inputs()}
        assert hashes['v5_blind.py']==TESTS and hashes['models/v7-500m.npz']==OLD
        counts={k:model(k) for k in ('v8-small','v8-500m')}
        assert counts['v8-500m']['parameters']==500_000_000
        OUT.mkdir(exist_ok=True)
        with LOCK.open("x",encoding='utf8') as f:json.dump(dict(sha256=hashes,models=counts),f,indent=2)
    print({k:m['parameters'] for k,m in verify()['models'].items()})

