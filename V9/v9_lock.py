"""Freeze all compiler sources, inference, tests and numerical weights."""
from pathlib import Path
import sys,json,hashlib,datetime
def sha(path):
    with open(path,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
target=Path('results/locked.json')
def paths():
    files=sorted(Path('dialogue_v8').glob('*.py'))
    files.extend(Path(p) for p in '''circuits.py arithmetic.py graph.py knowledge.py build.py order.py language.py 
    chat_engine.py chat_tech.py chat_world.py chat_world_more.py chat_tech_more.py engine.py v5_engine.py
    v8.py v8_radeon.py v8_radeon_graph.py kernel.c turn_kernel.c turn.dll build/ggraph.c build/ggraph.dll
    v8_window.py v8_client.py v9_eval.py x_fresh.py v9_lock.py v9_sealed.py v8_sealed.py v8_external.py v8_eval.py
    v5_eval.py v3_gsm.py v5_easy.py v5_blind.py v3_stress.py x_parity.py x_development.py
    x_arith_test.py x_memory.py dev_xlogic.py dev_xcomparative.py v9_cell_check.py dev_v9math.py v9_dev.py models/v9.npz'''.split())
    return files
def verify(digest=None):
    d=json.loads(target.read_text())
    for name,source in d['sha256'].items():
        check=digest if digest and name=='models/v9.npz' else sha(name)
        if check!=source:raise ValueError('Changed '+name)
    return d
if __name__=='__main__':
    if sys.argv[1:]==['--seal']:
        if target.exists():raise FileExistsError('Freeze already exists')
        obj={p.as_posix():sha(p) for p in paths()}
        target.write_text(json.dumps(dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),sha256=obj),indent=2))
    print(verify()['sha256']['models/v9.npz'])
