"""Manual probes after the third freeze. Record both successes and mistakes."""
from v6_eval import save
from v5_engine import Dialogue
from v6_freeze import verify

def run():
    lock=verify()
    path='models/v6-500m.npz'
    net=Dialogue(path)
    exercises=[
        [('A farmer gets 3 eggs every morning from each of his 8 hens. He sells the eggs for $2 each. How much does he earn in a week?', '336'), ('double that','672')],
        [('What is 12.5% of 64?', '8')],
        [('I have 97 silver washers. I gave 6 to each of 7 neighbors. How many washers do I have left?', '55')],
        [('Pens cost $9 each while markers cost $4 each. I bought 12 markers and 5 pens. What is the total cost?', '93')],
        [('I have 260 lanterns. I donate 20% and then 25% of what remains. How many lanterns are left?', '156')],
        [('How much is 13 times 19?', '247')]
    ]
    groups=[]
    for ex in exercises:
        net.reset()
        log=[]
        for q,key in ex:
            reply=net.reply(q)
            log.append(dict(prompt=q,key=key,reply=reply,ok=reply==key,arithmetic=net.last_reasoning))
        groups.append(log)
    save('examples',dict(model=lock['sha256'][path],manual_examples=groups))
    print([(r['reply'],r['arithmetic'][:100]) for group in groups for r in group])
if __name__=='__main__':run()

