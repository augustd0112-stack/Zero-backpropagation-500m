"""Entry point for desktop, console and packaged smoke testing."""
from pathlib import Path
import sys
import json
import time
import argparse
import traceback
from chat_engine import Dialogue,ROOT

def smoke(path, name="Neural Lego", display_reply=None):
    # A hidden real Tk client, including its queue and worker, without
    # interacting with the user's screen or reading any saved conversation.
    import tkinter as tk
    from chat_window import _Chat
    root=tk.Tk()
    root.withdraw()
    view=_Chat(root,path,name,display_reply)
    def wait():
        deadline=time.monotonic()+90
        while time.monotonic()<deadline:
            root.update()
            if view.state=='failed': raise RuntimeError(view.history.get('1.0','end'))
            if view.state=='ready': return
            time.sleep(.02)
        raise TimeoutError('UI did not return to ready state')
    try:
        wait()
        info={'model':view.details.get(),'turns':[]}
        if display_reply:
            assert root.title() == view.heading.cget('text') == name
            info['name']=root.title()
            view.draft.insert('1.0','What is your name?')
            view.submit()
            wait()
            info['introduction']=view.last_reply
            assert name in view.last_reply and name+'\n' in view.history.get('1.0','end')
            view.new_chat()
            wait()
        for line in ['Hi, my name is Wrenley.', 'I like taking photos.', 'the first one','what is my name?','What is 87 + 6?']:
            view.draft.insert('1.0',line)
            view.submit()
            wait()
            info['turns'].append([line,view.last_reply])
            assert view.last_reply
        assert 'wrenley' in view.last_reply.lower() or 'wrenley' in info['turns'][-2][1].lower()
        assert view.last_reply=='93'
        view.new_chat()
        wait()
        assert not view.history.get('1.0','end').strip()
        view.draft.insert('1.0','what is my name?')
        view.submit()
        wait()
        info['after_reset']=view.last_reply
        assert 'wrenley' not in view.last_reply.lower()
        return info
    finally:
        view.close()

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--model',type=Path,default=ROOT/'models'/'chat-500m.npz')
    ap.add_argument('--terminal',action='store_true')
    ap.add_argument('--test-client',type=Path)
    args=ap.parse_args()
    path=args.model.resolve()
    if args.test_client:
        try:
            out=smoke(path)
        except Exception:
            out={'error':traceback.format_exc()}
        args.test_client.write_text(json.dumps(out,indent=2),encoding='utf8')
        return
    if args.terminal:
        bot=Dialogue(path)
        while True:
            try: line=input('You > ' if sys.stdin.isatty() else '').strip()
            except (EOFError,KeyboardInterrupt): break
            if line==':quit': break
            if line==':new':
                bot.reset()
            elif line:
                try: print(bot.reply(line),flush=True)
                except ValueError as e: print(e,file=sys.stderr)
    else:
        from chat_window import launch
        launch(path)
if __name__=='__main__': main()
