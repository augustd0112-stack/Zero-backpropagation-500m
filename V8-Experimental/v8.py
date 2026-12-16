"""Terminal and desktop clients for Zero-backpropagation-500m V8 Experimental."""
import sys, argparse, json
from pathlib import Path
from v5_engine import Dialogue, ROOT

NAME = "Zero-backpropagation-500m V8 Experimental"

def terminal(path, name, think=None, jsonl=False):
    if not sys.stdout.isatty() and hasattr(sys.stdout,'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    interactive = sys.stdin.isatty() and sys.stdout.isatty() and not jsonl
    show_steps = interactive if think is None else think
    last_steps = ""
    if interactive:
        print(f'{name}  |  Offline text chat\nOpening the local neural network...', flush=True)
    model = Dialogue(path)
    if interactive:
        print(f"{model.meta['parameters']:,} fixed parameters  |  :new clears this chat  |  :quit exits")
        print(":think on / :think off toggles reasoning  |  :why reviews the last steps\n")
    while True:
        try:
            turn = input('You > ' if interactive else '').strip()
        except (KeyboardInterrupt, EOFError):
            break
        if turn == ':quit':
            break
        if turn == ':new':
            model.reset()
            last_steps = ""
            if interactive:
                print('Chat cleared.\n')
        elif turn in (':think on', ':think off'):
            show_steps = turn == ':think on'
            if interactive:
                print('Reasoning on.' if show_steps else 'Reasoning off.')
        elif turn == ':why':
            if jsonl:
                print(json.dumps(dict(content="", reasoning_content=last_steps)), flush=True)
            else:
                print(last_steps or 'No reasoning available for the last reply.', flush=True)
        elif turn:
            try:
                answer = model.reply(turn)
            except ValueError as err:
                print(err, file=sys.stderr)
                continue
            last_steps = getattr(model, 'last_reasoning', '') or ''
            if jsonl:
                print(json.dumps(dict(content=answer, reasoning_content=last_steps)), flush=True)
                continue
            label = f'{name} > ' if interactive else ''
            if show_steps and last_steps:
                print('Reasoning')
                for line in last_steps.splitlines():
                    print(f'  {line}')
                label = '\n' + (label or 'Answer > ')
            print(label + answer, flush=True)

def main():
    p=argparse.ArgumentParser(description=NAME)
    p.add_argument('--version', action='version', version=NAME)
    p.add_argument('--model',type=Path,default=ROOT/'models'/'v8x.npz')
    p.add_argument('--window',action='store_true')
    p.add_argument('--terminal',action='store_true')
    p.add_argument('--think', action=argparse.BooleanOptionalAction, default=None,
                   help='Show reasoning when available (default on in interactive chat).')
    p.add_argument('--json', action='store_true',
                   help='Write JSON Lines with content and reasoning_content for every reply.')
    p.add_argument('--test-client',type=Path)
    opts=p.parse_args()
    import numpy as np
    with np.load(opts.model,allow_pickle=False) as f:
        name=json.loads(f['meta'].tobytes()).get('display_name',opts.model.stem)
    if opts.test_client:
        from v8_client import smoke
        report=smoke(opts.model, name)
        opts.test_client.write_text(json.dumps(report,indent=2),encoding='utf-8')
        return
    if opts.window or (sys.stdin is None and not opts.terminal and not opts.json):
        from v8_window import launch
        launch(opts.model, name, expanded=opts.think is not False)
        return
    terminal(opts.model, name, opts.think, opts.json)
if __name__=='__main__': main()
