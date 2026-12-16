"""Offline development scenarios for dialogue circuitry. No benchmark input."""
from pathlib import Path
import sys
sys.path.insert(1,str(Path(__file__).resolve().parents[1]))
from v5_engine import Dialogue
scenarios = [
 ["I'm bored, what should I do?","I want something quiet and creative","What if I have no supplies?","Why would you pick that?"],
 ["Give me three ideas for activities for a rainy day.","The second one sounds good, how do we play?","What about the first one?","Give me another idea."],
 ["I want a quick vegetarian snack.","No cooking.","How do I make that?","Could we do something sweet instead?"],
 ["I'm looking for a gift for my aunt.","Something I can give for free.","Tell me more about it.","Why that one?"],
 ["Could you recommend a game for six friends?","No equipment or screens!","Something quiet instead.","How do we do it?"],
 ["I need a drawing idea","Can you give me a second option?","what if I don't have paper?"],
 ["What can we do outside without spending money?","Actually now it's raining","Only have ten minutes too.","Keep it simple"],
 ["I'm feeling pretty down today.","I was left out of a trip by my best friend.","No advice please.","It really hurts."],
 ["I have a science presentation tomorrow and I'm really nervous.","I am scared I might forget what to say.","How should I prepare?","Can we practice now?"],
 ["I got picked for the school play!","I'm excited but also nervous.","I don't know how I'll remember my lines.","Any advice?"],
 ["Could you help me write a polite note asking my neighbor to keep the noise down?","Less formal.","Make it shorter.","Mention the baby is sleeping."],
 ["Help me tell my friend I can't go to her party on Saturday because I'm working.","Can you make it warmer?","Could you suggest Sunday instead?","Just one sentence."],
 ["My sister and I had a fight.","I raised my voice and I feel bad.","Help me apologize.","Don't make excuses."],
 ["I finally finished painting a mural.","It took me four weeks.","I hate the colors now.","Should I start over?"],
 ["I keep putting off my math homework","I have only twenty minutes.","Can you break that into steps?","What if I get stuck?"],
 ["my best friend is moving to another city","we used to play chess all the time","I'm going to miss him","what can i say to him?"],
 ["How are you?","I'm doing okay.","I might start learning a new language.","Where should I start?"],
 ["What do you think makes a good story?","Can you give me an example?","What if it was set in a forest?","How would you end it?"],
 ["I have a little yellow robot named Comet.","Can you write a short story about it?","Give it a funny ending.","What would you call it?"],
 ["I was walking by the river this morning and found a tiny glass bottle.","It had a note inside!","I can't read it.","It looks like a map."],
 ["Talk to me about anything.","What else?","That's boring","Change the subject."],
 ["I'm stuck choosing between biking and walking.","I want to get there quickly.","Is there a downside?","What about if it's raining?"],
 ["I'd love to learn piano but I don't have a lot of time","Can you help me make a practice plan?","Only fifteen minutes","What should I do tomorrow?"],
 ["Can you help me name my new pet lizard?","I like space. Give me three names.","Which one is your favorite?","Something funnier."],
]
if __name__=='__main__':
    net=Dialogue(sys.argv[1] if len(sys.argv)>1 else 'models/dev-chat5.npz')
    for j,rows in enumerate(scenarios):
        if len(sys.argv)>2 and str(j) not in sys.argv[2:]: continue
        net.reset()
        print('\n',j)
        for text in rows:
            answer=net.reply(text)
            print(text, '=>',answer, '|',net.last_reasoning.replace('\n','/'))


def check_plans(path):
    import re
    net=Dialogue(path)
    n=0
    for budget in range(4,124):
        net.reset()
        out=net.reply(f'Can you help me plan {budget} minutes of piano practice?')
        steps=net.last_reasoning
        matches=re.search(r'(\d+) \+ (\d+) \+ (\d+) = (\d+)',steps)
        if not matches: raise AssertionError((budget,out,steps))
        a,b,h,shown=map(int,matches.groups())
        assert shown==budget==a+b+h and a==h==budget//4 and b>0
        assert [int(k) for k in re.findall(r'(\d+) minute',out)]==[a,b,h],out
        n+=1
    print(n,'time allocation and output checks passed')
if __name__=='__main__' and '--check' in sys.argv:
    check_plans(sys.argv[1])

