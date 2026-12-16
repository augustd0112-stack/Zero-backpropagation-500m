"""Recreate the sharing-only control using the untouched V8 Experimental sources."""
from pathlib import Path
import importlib.util as util
import sys
root=Path(__file__).resolve().parent
old=root.parent/'V8-Experimental'
# Load the new chart classes over the original compiler in a fresh process.
# The same 341 long-chart alternatives are used as the old control.
def load(name):
    spec=util.spec_from_file_location(name,root/'dialogue_v8'/(name+'.py'))
    mod=util.module_from_spec(spec)
    sys.modules[name]=mod
    spec.loader.exec_module(mod)
    return mod
if __name__=='__main__':
    if not old.is_dir():raise SystemExit('Place the original V8-Experimental folder next to V9 before recreating the sharing control.')
    sys.path[:0]=[str(old/'dialogue_v8'),str(old)]
    import compile_experimental
    shared=load('xsearch')
    shared.LAST_CUTS=341
    load('xbeam')
    compile_experimental.compile_experiment(root/'models/share.npz')

