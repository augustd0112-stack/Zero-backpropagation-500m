"""Compile packed V8 without upgrades, or leave only non-math upgrades.
The original V8 sources must be adjacent for the 'base' comparison."""
import sys, argparse
from pathlib import Path
sys.path[:0]=['dialogue_v8','.']
import chat_compile,compile_experimental as xp
def run(mode,core=None):
    if 'measure' in sys.modules:del sys.modules['measure']
    import importlib.util as iu
    earlier=iu.spec_from_file_location('measure',Path('../V8/dialogue_v8/measure.py'))
    sys.modules['measure']=iu.module_from_spec(earlier)
    earlier.loader.exec_module(sys.modules['measure'])
    if mode=='base':
        for name in ('logic8','companion8','arbiter7','conversation'):
            spec=iu.spec_from_file_location(name,Path('../V8/dialogue_v8')/(name+'.py'))
            module=iu.module_from_spec(spec)
            sys.modules[name]=module
            spec.loader.exec_module(module)
        module.MODEL_NAME=xp.conversation.MODEL_NAME
    elif mode=='other':
        import arbiter7
        arbiter7.MODULES=tuple(x for x in arbiter7.MODULES if not x.startswith('x'))
    else:raise ValueError(mode)
    xp.compile_experiment(Path('models')/(mode+'.npz'),core)
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('mode',choices=['other','base'])
    run(parser.parse_args().mode)
