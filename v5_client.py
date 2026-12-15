"""Hidden Tk smoke test for the V5 launcher."""
import time

def smoke(path, name):
    # A hidden real Tk client, including its queue and worker, without
    # interacting with the user's screen or reading any saved conversation.
    import tkinter as tk
    from v5_window import _Chat
    root=tk.Tk()
    root.withdraw()
    view=_Chat(root,path,name)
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
        assert 'wrenley' in info['turns'][-2][1].lower()
        assert view.last_reply=='93'
        previous = dict(view.sections)
        view.draft.insert('1.0','(8 + 2) * 7')
        view.submit()
        wait()
        assert view.last_reply == '70'
        info['calculation'] = dict(content=view.last_reply, reasoning_content=view.last_reasoning)
        if view.last_reasoning:
            assert len(view.sections) == len(previous)+1
            tag = next(reversed(view.sections))
            button = view.sections[tag]
            hist = view.history
            def visible(start, end):
                return hist.tk.call(hist, 'get', '-displaychars', start, end)
            start, end = hist.tag_ranges(tag)
            assert visible(start, end).rstrip() == view.last_reasoning.rstrip()
            assert 'Reasoning' in button.cget('text')
            button.invoke()
            assert not visible(start, end)
            assert visible(end, 'end').strip() == '70'
            for old in previous:
                assert visible(*hist.tag_ranges(old)).strip()
            button.invoke()
            assert visible(start, end).rstrip() == view.last_reasoning.rstrip()
            info['reasoning_toggle'] = True
        else:
            assert previous == view.sections
            info['reasoning_toggle'] = None
        view.new_chat()
        wait()
        assert not view.history.get('1.0','end').strip()
        assert not (view.sections or view.history.window_names() or view.last_reasoning or view.last_reply)
        view.draft.insert('1.0','what is my name?')
        view.submit()
        wait()
        info['after_reset']=view.last_reply
        assert 'wrenley' not in view.last_reply.lower()
        return info
    finally:
        view.close()
