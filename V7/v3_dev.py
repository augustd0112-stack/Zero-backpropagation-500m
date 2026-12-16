"""Public examples and isolated interaction checks. Not evaluation data."""
from pathlib import Path
from chat_engine import Dialogue
import json, sys
from voice_dev import STORIES, DEV

CHATS=[
['hey how are you doing','had a long day at school', 'im too tired to finish my project', 'can you just listen','my friends did not even show up','thanks'],
['I won a tournament today!', 'we were tied and I hit the last shot','my whole team started cheering','I am really proud'],
['I think I am going to build my own PC','I have two GPUs','what do you think?','would you pick speed or power?'],
['I chose the boat because I wanted to see the island','We met my brother on the beach.','why did I choose the boat?'],
['The train is faster but the bus is cheaper','I care about cost','why?','What about speed?'],
['I need help choosing between hiking or swimming','I love being in water','what about you?'],
['I was so nervous to present', 'it turned out great though', 'my friend helped with the slides','now I just need a break'],
['I am thinking about writing a story','It is about a boy who can read minds','what if he forgets how to do it?','what should I name the story?'],
['my cat is named Sky','she likes playing with paper','why does she do that?','what did I tell you about Sky?'],
['I like making games','the first one','why?','can you give me an example?'],
['Hi my name is Finley','I like music','What did I say I like?','I changed my mind actually I like art now','What is my name?'],
['I bought a new game yesterday','definitely a good surprise','i tried playing with my cousin but we couldnt figure it out','oh well lol'],
['i had such a fun day','Guess what happened','My friend showed up early for once','we went for a bike ride'],
['i want to chat about anything','can you tell me a story about a dog?','that was weird lol','what if dogs could talk?'],
['Hi, my name is Wrenley.', 'I like taking photos.', 'the first one','what is my name?','What is 87 + 6?'],
['What is the capital of France?','what is 3 times 9?','add 7','double it'],
['A is a bird. All birds are red.','Is A red?','Why?'],
['Echo is a glider. All gliders are nimble. No nimble things are heavy.', 'Is Echo heavy?'],
['I walked 5 steps north and 12 steps east. How far am I from my starting point?', 'What time is 95 minutes after 2:10 pm?', 'What weekday is 12 days after Thursday?'],
['I have 4 bags with 8 apples each. I give away 5. How many are left?', 'what is 18 percent of 150?', 'double that']
]
if __name__=='__main__':
    full='--full' in sys.argv
    model=Dialogue('models/v3-'+('500m' if full else 'small')+'.npz')
    logs=[]
    for i,conv in enumerate(CHATS+STORIES+DEV):
        model.reset()
        logs.append([[p,model.reply(p)] for p in conv])
        if not full and (len(sys.argv)==1 and i<len(CHATS) or str(i) in sys.argv):
            print('===',i)
            for p,r in logs[-1]: print(p,'=>',r)
    if full: Path('v3_results/development.json').write_text(json.dumps(logs,indent=2)+'\n',encoding='utf8')
    print('empty',sum(not r.strip() for d in logs for p,r in d))

