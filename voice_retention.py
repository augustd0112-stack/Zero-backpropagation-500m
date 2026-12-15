"""Post-freeze diagnostics for a long session, prior-turn information and the memory boundary."""
import json
from pathlib import Path
from time import perf_counter
import numpy as np
from chat_engine import Dialogue
from voice_freeze import verify,OUT
from chat_dev import DEV

def main():
    verify()
    model=Dialogue('models/listener-500m.npz')
    transcripts=[]
    for script in DEV:
        model.reset()
        transcripts.append([(x,model.reply(x)) for x in script])
    (OUT/'short_development.json').write_text(json.dumps(transcripts,indent=2,ensure_ascii=False),encoding='utf-8')
    model.reset()
    records=[]
    def check(step,p,word):
        start=perf_counter()
        reply=model.reply(p)
        rec=dict(tag=step,user=p,reply=reply,expected_substring=word,ok=word.lower() in reply.lower(),ms=round((perf_counter()-start)*1000,2))
        records.append(rec)
        print(rec,flush=True)
    model.reply('My name is Delora')
    model.reply('The word velmora means a waterfall that flows upwards')
    model.reply('My favorite color is green')
    model.reply('Actually it is purple')
    model.reply('Tilly is taller than Jin.')
    model.reply('Jin is taller than Hal.')
    model.reply('A key is in a box.')
    model.reply('The box is in the courtyard.')
    for j in range(128):
        model.reply('Let us talk about '+['photography','astronomy','cooking','dinosaurs','cars','robotics'][j%6])
    check('name','What is my name?','Delora')
    check('corrected','What is my favorite color?','purple')
    check('transitive','Is Tilly taller than Hal?','yes')
    check('location','Where is the key?','courtyard')
    check('episodic','What did I say about velmora?','waterfall')
    model.reset()
    after=model.reply('What is my name?')
    assert 'delora' not in after.lower()
    # Synthetic full-bank boundary. Populate a real first episode, advance
    # its position by direct tensor placement, and test its retrieval then
    # eviction. This is NOT a natural conversation of this length.
    model.reset()
    model.reply('The codeword silvaroo means lavender rain')
    last=int(model.meta['turns'])-1
    model.history[last,:24]=model.history[0,:24].copy()
    model.history[0]=0
    model.turn=last+1
    check('injected-oldest','What did I say about silvaroo?','lavender')
    assert model.hit==last
    report=dict(real_filler_turns=128,probes=records,reset_reply=after,injected_age_index=last)
    (OUT/'retention.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf8')
if __name__=='__main__': main()
