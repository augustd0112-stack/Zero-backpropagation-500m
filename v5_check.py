"""Check independent execution schedules and development interactions, strictly offline."""
from pathlib import Path
import json,sys,copy,time,statistics
import numpy as np
from v5_engine import Dialogue
from v3_dev import CHATS
from voice_dev import STORIES,DEV

PROBES=[
    ['My code is winter.','My dog is Ben.','Change my code to violet.','What was my code before?', 'What is my code?'],
    ['The term solval means clouds in winter.','What does solval mean?'],
    ['Rin has a drum. Sid has a notebook.','Sid and Rin trade items.','Who has the drum?','What does Rin have?'],
    ['Sort alphabetically: blossom leaf petal apple blossom', 'How many times does l appear in lollipop?', 'How many consonants in sleeping?'],
    ['What is the square root of 841?', 'What is the square root of 30?','How many minutes are in 5 days?'],
    ['My name is Rowan','What is your name?','What is my name?','Call me Fox now.','How are you?'],
    ['I have to move to a different school tomorrow.','I just want to vent.','I have known my class for years.','thanks for listening'],
    ['I have some paint left.','I used up 8 liters and have 6 left. How much did I have originally?'],
    ['Zaina is older than Piri. Piri is older than Dara.','Which of Dara and Zaina is younger?','Is Zaina older than Dara?'],
    ['I walk north 3 steps, turn right and walk 4 steps. How far am I from the starting point?'],
    ['(4 + 19) * (6 - 2)','add 11','double that'],
    ['I need ideas for a story about a castle.','how should it end?'],
    ['I am planning to build a robot.','It should carry my lunch.','What is my project?'],
    ['Is there a comet in the sky?','I have a cat called Jupiter','Can you make up a story about it?','what next?'],
]

def run(path,dest,quick=False):
    net=Dialogue(path)
    dense=copy.copy(net)
    dense.dense=True
    records=[]
    speed=[[],[]]
    for convo in PROBES+([] if quick else CHATS+STORIES+DEV):
        net.reset()
        dense.reset()
        rows=[]
        for p in convo:
            got=[]
            for i,d in enumerate([net,dense]):
                start=time.perf_counter()
                got.append(d.reply(p))
                speed[i].append(1000*(time.perf_counter()-start))
            assert got[0]==got[1],(p,got)
            for field in ['prior','context','history']:
                assert np.array_equal(getattr(net,field),getattr(dense,field)),(p,field)
            assert dense.hit==net.hit
            rows.append([p,got[0]])
        records.append(rows)
    summary=dict(turns=len(speed[0]),dialogs=len(records),mismatches=0,
                 median_sparse_ms=statistics.median(speed[0]),median_dense_ms=statistics.median(speed[1]))
    print(summary,flush=True)
    Path(dest).write_text(json.dumps(dict(summary=summary,records=records),indent=2)+'\n')
if __name__=='__main__':run(sys.argv[1],sys.argv[2],'--quick' in sys.argv)

