import sys,pickle
from pathlib import Path
sys.path[:0]=['dialogue_v8','.']
import compile_experimental as xp
import arbiter7
if 'other' in sys.argv:
    arbiter7.MODULES=tuple(x for x in arbiter7.MODULES if not x.startswith('x'))
if 'dry' in sys.argv:
    arbiter7.MODULES=tuple(x for x in arbiter7.MODULES if x!='xsearch')
with open('build/compiled.core','rb') as f:core=pickle.load(f)
if 'pilot' in sys.argv:
    import logic8,discourse9
    logic8.WORLDS=1
    discourse9.NFACT=12
    core[0].preflight=True
xp.compile_experiment(Path('models/'+sys.argv[1]+'.npz'),core)

