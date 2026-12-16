"""Public multi-turn probes used for architectural debugging."""
from chat_engine import Dialogue
import sys,json
from pathlib import Path
DEV=[
['hello', 'pretty good','how are you?', 'what can you do?', 'bye'],
["hey i'm Robin", 'I like photography','the first one','why?', 'give me an example', 'what is my name?', 'what do i like?', 'what did i say about photography?'],
['I want to build a robot', 'I only have a few hours', 'yeah', 'and then?', 'what was my plan?'],
['My favorite color is blue', 'actually it is red', "what's my favorite color?",'my cat is named Miso','she is very funny','What is my cat called?', 'I live in new york','where do I live?'],
['lets talk about black holes','what do you think?','tell me more','something else','I love reading','can we go back to the previous topic?','tell me more'],
['hello, my name is Cody.','I have two dogs','my dog is called Roxy','where do you think she went?','I moved to Miami','Where do I live?','Actually I live in Oslo now','what city do I live in?'],
['Hey whats up','not great','I am feeling sad about school','yes','I failed a test','ugh','i just need someone to listen','thank you'],
['Let us talk about flimberstones','They are blue stones that float in water','Why do you think they float?', 'what did I tell you about flimberstones?'],
['I am making a game called Skyreef','It has flying islands','what about dragons?','I want to add a dragon','Any ideas?','what did i say about islands?'],
['Can you help me decide between biking and swimming?','the second one','why?', 'I like both though'],
['I had pizza for dinner','i like sushi','What do I like?','actually I prefer curry','what do i like now?'],
['My name is Amber','no call me Alex', 'who am i?','i have a pet snake named Speedy', 'what is his name?', 'what did I just say?', 'what was my name again?'],
['a is taller than b','b is taller than c','is a taller than c?', '17 plus 3','8/0','Blue implies cold. Jem is blue.', 'why is jem cold?'],
['Hey','Want to talk about space?', 'the stars','they are cool','what if people could live on them?', 'and you?', 'I do not know','thanks'],
['what do you think about AI?','what about you?','ok','I love minecraft', 'What should I build?', 'I want to play with friends','why?'],
['I had a really rough day','I lost a game','can we talk about something else?','do you like ice cream?'],
['hi how are you','fine','whats your name?','I am bored','surprise me','i dont know','can you just talk to me?'],
['A key is in a box.','The box is in the hall.','Where is the key?', 'The box is in the attic.','where is the key?'],
['my project is called Driftwood', 'I have three days to finish it', 'do you remember my project?'],
['Sprok is a new instrument I invented','it plays like a violin','can you remember what I said about Sprok?'],
['I enjoy coding','I hate math', 'what do I like?','what do I hate?','what do you remember about me?']]
if __name__=='__main__':
    m=Dialogue('models/chat-small.npz')
    for n,turns in enumerate(DEV):
        if len(sys.argv)>1 and str(n) not in sys.argv[1:]: continue
        m.reset()
        print('---',n)
        for p in turns: print(p,'=>',m.reply(p))
