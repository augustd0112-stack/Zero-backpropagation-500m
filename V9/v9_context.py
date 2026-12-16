"""Post-freeze input boundary checks. Distinguish acceptance from useful recall."""
import json
import time
from v9_lock import verify
from pathlib import Path
OUT=Path("results")
from v8_radeon import RadeonDialogue
from engine import TOKEN,CHARS

def main():
    verify()
    net=RadeonDialogue('models/v9.npz',require=True)
    history=[]
    prefix='Nara is taller than Fred. Fred is taller than Zeln.'
    query='Is Nara taller than Zeln?'
    count=lambda s:len(TOKEN.findall(s.translate(CHARS)))
    for n,expected in [(n,expected) for n in (64,512,1536,3072,4096,8192) for expected in ('yes','no')]+[(8193,None)]:
        net.reset()
        q=query if expected!='no' else 'Is Zeln taller than Nara?'
        filler='rain '*(n-count(prefix)-count(q)-1)
        msg=prefix+' '+filler+'. '+q
        assert count(msg)==n
        a=time.perf_counter()
        try:
            reply=net.reply(msg)
            accepted=True
        except ValueError as exc:
            reply=str(exc)
            accepted=False
        history.append(dict(tokens=n,query=q,accepted=accepted,output=reply,expected=expected,
                            exact=reply.strip().casefold()==expected if expected else None,
                            seconds=time.perf_counter()-a))
        print(history[-1],flush=True)
    assert [r['accepted'] for r in history]==[True]*12+[False]
    (OUT/'context.json').write_text(json.dumps(dict(board=net.board,model_sha256=verify()['sha256']['models/v9.npz'],prefix=prefix,filler='rain',query=query,rows=history),indent=2)+'\n')
if __name__=='__main__': main()
