"""Pin the construction, immutable archives and scoring protocol before testing."""
from pathlib import Path
from chat_freeze import model
from freeze import digest
import json
OUT=Path('v7_results')
LOCK=OUT/'freeze.json'
TESTS='2f8778f22b5fc9e89bc38471600f7b713fb2d4efb259aad3974b79fd13aeac41'
OLD='f8b395b3924a4fb93022f1b05b272abb8cad84bfab00c1838117150829479e61'
def inputs():
    names='''models/v7-small.npz models/v7-500m.npz models/v6-500m.npz v5_blind.py v5_eval.py v5_engine.py v7_eval.py v7_unseen.py v7.py v7_window.py v7_client.py v7_properties.py v7_development.py v7_examples.py v7_rebuild.py v7_witness_check.py v7_context.py v7_retention.py v5_properties.py v5_check.py
    v4_blind.py v5_easy.py v3_blind.py v3_stress.py v3_bbh.py v3_gsm.py holdout.py challenge.py v5_results/bbh_checksums.json v6_results/freeze.json v7_paths.py v7_topics.py v7_baselines.py v7_coverage.py v7_fresh.py v7_transfer.py v7_finaltest.py v7_finalblind.py
    circuits.py arithmetic.py language.py order.py graph.py knowledge.py build.py engine.py
    kernel.c turn_kernel.c turn.dll chat_engine.py chat_tech.py chat_world.py chat_tech_more.py chat_world_more.py'''.split()
    names+=sorted(x.as_posix() for x in Path("dialogue_v7").glob("*.py") if not x.name.startswith("dev_"))
    names += ['v6_results/v6-500m-'+suite+'.json' for suite in ('gsm','svamp','bbh','stress','legacy','previous','regression','reasoning','chat','easy')]
    names += ['dialogue_v7/dev_'+p+'.py' for p in ('story6','math','enrich6','shares6','rates6','accounts','netstory','partitions','factors','temporal','rational','binding','implicit','conservation','timeline7','finance7','rational7','chart7','affine7','scope7')]
    return names
def verify():
    data=json.loads(LOCK.read_bytes())
    assert set(inputs())==set(data['sha256'])
    assert data['sha256']['v5_blind.py']==TESTS and data['sha256']['models/v6-500m.npz']==OLD
    for p,h in data['sha256'].items():
        if digest(p)!=h:raise RuntimeError('Changed after freeze: '+p)
    return data
if __name__=='__main__':
    if not LOCK.exists():
        hashes={k:digest(k) for k in inputs()}
        assert hashes['v5_blind.py']==TESTS and hashes['models/v6-500m.npz']==OLD
        counts={k:model(k) for k in ('v7-small','v7-500m')}
        assert counts['v7-500m']['parameters']==500_000_000
        OUT.mkdir(exist_ok=True)
        with LOCK.open("x",encoding='utf8') as f:json.dump(dict(sha256=hashes,models=counts),f,indent=2)
    print({k:m['parameters'] for k,m in verify()['models'].items()})

