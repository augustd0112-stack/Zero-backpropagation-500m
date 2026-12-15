from chat_engine import Dialogue
from chat_dev import DEV
from pathlib import Path
import json,sys

STORIES=[
 ["hi", "today was kind of a mess", "we missed the bus", "then my dad came to pick me up", "it was funny in the end"],
 ["I went on a hike", "I saw a mountain goat", "it came right up to my backpack", "lol it just wanted snacks"],
 ["I started a painting yesterday", "I was trying to get the clouds right", "the colors look amazing now", "i want to hang it in my room"],
 ["I was thinking about building a castle", "my cousin has some ideas", "he wants to add a moat", "the moat has to be huge"],
 ["I bought a new telescope", "I can see the moon now", "we took it to our campsite", "it made my day"],
 ["I don't want any advice just listen", "my phone stopped working", "its really frustrating", "now what do I do?"],
 ["hey i just want to chat", "nice weather today", "my mom took me out for ice cream", "we tried the peanut butter flavor"],
 ["let's talk about computers", "i built a gaming pc", "my gpu is crazy fast", "i play minecraft on it", "what should i play next?"],
 ["i am designing a game called Myth", "it has a secret kingdom", "the kingdom is in the sky", "what about its name?"],
 ["I am tired", "can we talk about dogs?", "tell me more", "can we talk about something else?"],
 ["i have a friend named Kairo","he got me a cool new keyboard","it has pink lights","remember my friend?"],
 ["how are you","I am fine","i wish i could travel the universe", "what about you?"]]
if __name__=="__main__":
    bot=Dialogue("models/listener-"+("500m" if "--full" in sys.argv else "small")+".npz")
    records=[]
    for conversation in STORIES + DEV:
        bot.reset()
        records.append([[prompt,bot.reply(prompt)] for prompt in conversation])
        if "--full" not in sys.argv:
            print("-----")
            for p,r in records[-1]: print(p,'=>',r)
    assert all(r for items in records for p,r in items)
    if "--full" in sys.argv:
        Path("voice_results/development.json").write_text(json.dumps(records,indent=2)+"\n",encoding="utf-8")
