"""Development checks for the relation compiler. Run via py -3 -m dialogue_v6.dev_graph_frames."""
from .dev_graph import new_model

def suites():
    yield [
        ('Ola is much taller than Mar. Mar is taller than Kit.', ''),
        ('Between Kit and Ola, which person is taller?', 'ola'),
        ('Kit or Ola, who is shorter?', 'kit'),
        ('Which of Kit and Ola is shorter?', 'kit'),
        ('Who is the tallest in the group?', 'ola'),
        ('Who is shorter than Mar?', 'kit'),
        ('Is it true that Ola is taller than Kit?', 'yes'),
        ('Can you tell me which one is taller, Kit or Ola?', 'ola'),
        ('Is Ola or Kit shorter?', 'kit'),
        ("Who's taller, Ola or Kit?", 'ola'),
    ]
    yield [
        ('Ivy is older than Neal but younger than Orla.', ''),
        ('Who is the youngest of all three?', 'neal'),
        ('Which person is oldest?', 'orla'),
        ('Who is older, Orla or Neal?', 'orla'),
    ]
    yield [
        ('Rice costs more than beans. Peas cost less than beans.', ''),
        ('Which is less expensive, rice or peas?', 'peas'),
        ('Which is most expensive?', 'rice'),
    ]
    yield [
        ('Java must happen before clay. Clay should be completed before wash.', ''),
        ('Which task comes first?', 'java'),
        ('What comes after clay?', 'wash'),
        ('What comes earlier, clay or wash?', 'clay'),
        ('Does wash occur after Java?', 'yes'),
    ]
    yield [
        ('Jules picked up the necklace.', ''),
        ('She walked to the beach.', ''),
        ('She gave it to Mina.', ''),
        ('She went to the tower and then dropped it.', ''),
        ('Mina walked back to the beach.', ''),
        ('Where did Mina leave the necklace?', 'tower'),
        ('Where is Mina?', 'beach'),
        ('Who had the necklace before Mina?', 'jules'),
        ('Where was Mina before the beach?', 'tower'),
    ]
    yield [
        ('Anita went to the tower and picked up a pebble.', ''),
        ('She gave it to Niko, who went to the party.', ''),
        ('Who has it now?', 'niko'),
        ('Does Anita still have the pebble?', 'no'),
        ('Who had the pebble before that?', 'anita'),
        ('Where is the pebble?', 'party'),
    ]
    yield [
        ('A ring is hidden in a sock. Fay picked up the sock and went home to Dover.', ''),
        ('Who holds the ring?', 'fay'),
        ('What is the ring inside?', 'sock'),
        ('What is inside the sock?', 'ring'),
        ('Where is the ring?', 'dover'),
    ]
    yield [
        ("Rae is Sol's mother. Finn is Sol's dad. Sol is the father of Jo.", ''),
        ("Who is Sol's dad?", 'finn'),
        ("Who is Jo's grandmother?", 'rae'),
        ("Who is Jo's father's mother?", 'rae'),
        ('Who is the father of the father of Jo?', 'finn'),
        ('Who is the mother of Sol?', 'rae'),
        ('Is Finn an ancestor of Jo?', 'yes'),
        ('How is Rae related to Jo?', 'grandparent'),
        ('What is Jo to Finn?', 'grandchild'),
        ('How is Sol related to Jo?', 'father'),
        ('Who is the child of Sol?', 'jo'),
    ]
    yield [
        ('Mira and Rosa are sisters. Alex is the son of Rosa.', ''),
        ('Who is the aunt of Alex?', 'mira'),
        ("Who is Mira's nephew?", 'alex'),
        ('Who is the sibling of Rosa?', 'mira'),
        ('Is Alex the son of Rosa?', 'yes'),
    ]
    yield [
        ('Ari is a sparrow. Every sparrow is a bird. All birds can sing. No bird can swim.', ''),
        ('Would Ari be a bird?', 'yes'),
        ('Can Ari sing?', 'yes'),
        ('Is it true that Ari is a bird?', 'yes'),
        ('Can Ari swim?', 'no'),
        ('Is Ari not a bird?', 'no'),
    ]
    yield [
        ('A rose is red and fragile. Every fragile thing is delicate. All delicate things are not tough.', ''),
        ('Is the rose delicate?', 'yes'),('Is the rose tough?', 'no'),
        ('Is the rose red?', 'yes'),
    ]
    yield [
        ('Roo is in Lima. Roo moved to Cairo. Roo moved to Tokyo.', ''),
        ('Where was Roo before Cairo?', 'lima'),
        ('Where was Roo before?', 'cairo'),
        ("Where's Roo now?", 'tokyo'),
        ('Where was Roo at first?', 'lima'),
    ]
    yield [
        ('Fern handed the ticket to Amal. Amal gave it to Lu.', ''),
        ('Who had the ticket first?', 'fern'),
        ('Who has it now?', 'lu'),
        ('Who gave it to Amal?', 'fern'),
        ('Who held it before Lu?', 'amal'),
    ]
    yield [
        ('Dax put the comb inside a case. He placed it in a drawer.', ''),
        ('What is inside the drawer?', 'comb'),
        ('Where is the comb?', 'drawer'),
    ]
    yield [
        ('The kite is green. It is now purple.', ''),
        ('What color was the kite before?', 'green'),
        ('What color is the kite currently?', 'purple'),
    ]
if __name__=='__main__':
    reset,ask=new_model()
    failures=0
    checks=0
    for i,suite in enumerate(suites(),1):
        reset()
        for text,expected in suite:
            actual=ask(text)
            checks+=1
            if actual!=expected:
                print(i,'FAIL',text,repr(actual),'expected',repr(expected))
                failures+=1
    print('Checks',checks,'Failures',failures)
    assert not failures

