"""Prompt an offline Neural Lego archive in one-shot or interactive mode."""
import argparse
from pathlib import Path
import sys
from engine import Network,ROOT

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('prompt',nargs='*')
    ap.add_argument('--model',default='core',help='seed, syntax, core, wide, long, atlas or path to a .npz archive')
    ap.add_argument('--info',action='store_true',help='show model dimensions')
    a=ap.parse_args()
    path=Path(a.model)
    if path.suffix!='.npz':
        path=Path('models')/(a.model+'.npz')
        if not path.exists(): path=ROOT/path
    if not path.exists(): ap.error('Missing archive '+str(path))
    model=Network(path)
    m=model.meta
    if a.info or not a.prompt and sys.stdin.isatty():
        print(f"Neural Lego / {m['profile']}    {m['parameters']:,} parameters    {m['edges']} fact slots")
    if a.prompt:
        try: print(model.predict(' '.join(a.prompt)))
        except ValueError as ex: ap.error(str(ex))
        return
    if a.info: return
    if sys.stdin.isatty():
        print('Try these prompts')
        print('  solve 4x + 5 = 17')
        print('  passive past: the painter draws a bird')
        print('  Glim is red. Red implies warm. Why is Glim warm?')
        print('Each line starts fresh. Use :keep followed by facts to prepend them to later lines.')
        print('Use :clear to clear saved text or :quit to exit.')
    context=[]
    while True:
        try: text=input('> ' if sys.stdin.isatty() else '').strip()
        except (KeyboardInterrupt,EOFError): break
        if not text: continue
        if text==':quit': break
        if text==':clear':
            context.clear()
            continue
        if text.startswith(':keep '):
            context.append(text[6:])
            continue
        try: print(model.predict(' '.join(context+[text])),flush=True)
        except ValueError as e: print(str(e),file=sys.stderr)

if __name__=='__main__': main()
