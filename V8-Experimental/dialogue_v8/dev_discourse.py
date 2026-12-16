"""Manually authored development exercises, kept out of all compiler imports."""
from pathlib import Path
import sys
sys.path.insert(1,str(Path(__file__).resolve().parents[1]))
from v5_engine import Dialogue
data=[
["My aunt is visiting on Saturday.","I want to text her to see if she wants to hang out.","Can you make it shorter?","maybe less formal"],
["I forgot my sister's birthday.","Can you help me write an apology?","make it warmer","just one sentence please"],
["Can you ask my coworker to cover my shift?","make it professional.","more casual"],
["I'm sad that my friend is moving away.","we used to bake brownies together.","what should i say to her?","shorter and less cheesy"],
["I need to cancel dinner with my cousin.","Could you draft a quick message?","Can you make it a little nicer?"],
["I have a fantasy novel about a witch who collects keys.","Can you come up with a title?","Another one, funnier","What about an opening line?"],
["Write a short story about a lighthouse and a fox.","Go on","can we make the ending happier?"],
["I really want to get into gardening but I only have a balcony.","I have no money for it.","What can I do first?","What if there isn't much sun?"],
["I am trying to learn piano","I've got about twenty minutes after dinner.","What should I practice?","I only know two songs."],
["I want to plan a picnic this weekend.","It might rain, though.","There are four of us.","How do we keep it cheap?"],
["I made a tiny robot yesterday.","It can pick up a marble.","Now I want to make it bigger.","I'm worried it's going to fall over."],
["Hey, how's it going?","I had a pretty weird day at school.","My teacher thought I was asleep, but I was just thinking.","Kinda embarrassing honestly."],
["I can't believe I got the part in the play!","I was terrified at the audition.","Now I have to memorize all those lines.","How do I start?"],
["Can I just vent for a minute?","My friend bailed on me right before the concert.","I had already bought my ticket.","I don't want advice. I just feel a bit silly."],
["I've been missing my dog lately.","He used to sleep on my feet.","It was so cute.","How do I stop feeling sad?"],
["There was a red squirrel in my garden today.","It ran straight up my leg.","Then it just sat there.","I was trying not to laugh."],
["My name is Beatrice.","I live in Rome.","I like taking photos.","the first","what did I tell you about me?"],
["I don't want to go to my friend's graduation because I have a test.","I feel guilty","What should I do?","I want to tell her I can't come."],
["I can't decide between a movie night and going bowling","I want to have a chance to talk.","So what would you pick?"],
["I have two hours free and I'm bored.","I want to do something creative.","What if we make up a new game together?"],
["I started drawing again after two years.","My hands feel rusty.","Can you suggest a quick exercise?","Another one?"],
["My grandma used to keep a blue tin full of buttons.","I found it under a chair.","It still smells like lavender.","I want to write her a little note."],
]
if __name__=='__main__':
    model=Dialogue('build/discourse-dev.npz')
    print(model.meta['parameters'],len(model.out),len(model.context))
    for i,conv in enumerate(data):
        if len(sys.argv)>1 and str(i) not in sys.argv[1:]: continue
        print(i)
        model.reset()
        for q in conv:
            print(q,'=>',model.reply(q))

