"""Terminal and desktop clients for Zero-backpropagation-500m V3."""
import sys, argparse, json
from pathlib import Path
from chat_engine import Dialogue, ROOT
from v3_identity import NAME, display_name, display_reply

def main():
    p=argparse.ArgumentParser(description=NAME)
    p.add_argument('--version', action='version', version=NAME)
    p.add_argument('--model',type=Path,default=ROOT/'models'/'v3-500m.npz')
    p.add_argument('--window',action='store_true')
    p.add_argument('--terminal',action='store_true')
    p.add_argument('--test-client',type=Path)
    opts=p.parse_args()
    name=display_name(opts.model)
    if opts.test_client:
        from chat import smoke
        report=smoke(opts.model, name, display_reply)
        opts.test_client.write_text(json.dumps(report,indent=2),encoding='utf-8')
        return
    if opts.window or (sys.stdin is None and not opts.terminal):
        from chat_window import launch
        launch(opts.model, name, display_reply)
        return
    interactive=sys.stdin.isatty()
    if interactive:
        print(f'{name}  |  Offline text chat\nOpening the local neural network...',flush=True)
    model=Dialogue(opts.model)
    if interactive:
        print(f"{model.meta['parameters']:,} fixed parameters  |  :new clears this chat  |  :quit exits\n")
    while True:
        try:
            turn=input('You > ' if interactive else '').strip()
        except (KeyboardInterrupt,EOFError):
            break
        if turn==':quit':break
        if turn==':new':
            model.reset()
            if interactive: print('Chat cleared.\n')
        elif turn:
            try: print((f'{name} > ' if interactive else '')+display_reply(model.reply(turn),name),flush=True)
            except ValueError as err: print(err, file=sys.stderr)
if __name__=='__main__': main()
