"""Authored V8 component checks. Each case starts with a fresh chat."""


def cases():
    for first,second,city,other,new,musical in [
        ('Rina','Toby','Lima','Boston','Dublin','cello'),
        ('Uma','Niko','Paris','Hobart','London','flute'),
        ('Orla','Fynn','Torino','Berne','Quito','oboe')]:
        pair=[f'{first} lives in {city}.',f'{second} lives in {other}.']
        yield 'person keys',pair+[f'Where does {first} live?'],city
        yield 'person keys',pair+[f'Where does {first} live?',f'What about {second}?'],other
        yield 'inverse',pair+[f'Who lives in {city}?'],first
        yield 'inverse',pair+[f'Who lives in {other}?'],second
        changed=pair+[f'Actually she lives in {new} now.']
        yield 'revisions',changed+[f'Where does {second} live?'],new
        yield 'revisions',changed+['Where did she live before?'],other
        yield 'revisions',changed+[f'Where does {first} live?'],city
        yield 'revisions',changed+['Undo that.',f'Where does {second} live?'],other
        pair+=[f'{second} plays {musical}.']
        yield 'summaries',pair+[f'Tell me about {second}.'],musical
        yield 'summaries',pair+[f'Tell me about {second}.'],other
        yield 'person keys',pair+['What does he play?'],musical
        yield 'person keys',pair+[f'Forget everything about {first}.',f'Where does {second} live?'],other
        yield 'forget',pair+[f'Forget everything about {first}.',f'Where does {first} live?'],'cleared'
        yield 'confirmation',pair+[f'Does {second} play {musical}?'],'yes'
        yield 'possessive',[f"{first}'s favorite instrument is the {musical}.",f"What is {first}'s favorite instrument?"],musical
    for x,y,z in [('paint','read','pack'),('bake','walk','study'),('dance','sing','write')]:
        queue=[f'My tasks are {x}, {y} and {z}.']
        yield 'task list',queue+['What is next?'],x
        yield 'task list',queue+['Done.',"What's left?"],y
        yield 'task list',queue+['Done.','Done.','Undo that.',"What's next?"],y
        yield 'task list',queue+['Done.','Done.','Done.'],'complete'
        yield 'task list',queue+['Add stretch to the list.','What is on my list?'],'stretch'
        dag=queue+[f'{z.title()} before {x}.',f'{y.title()} after {x}.']
        yield 'precedence',dag+['What is next?'],z
        yield 'precedence',dag+[f'{z.title()} after {y}.'],'loop'
        yield 'precedence',dag+[f'Can I {y} now?'],x
        yield 'precedence',dag+[f'Can I {y} now?'],z
        yield 'precedence',dag+['Done.','What should I do next?'],x
        yield 'precedence',dag+['Done.','Done.','What should I do next?'],y
    for goal,reason,step in [('build a cardboard city','I like architecture','small part'),
                             ('practice guitar','my friend needs music','short section'),
                             ('write a detective story','I love mysteries','one line')]:
        context=[f'I want to {goal} because {reason}.','I only have 15 minutes.','I have a budget of $32.',
                 'All I have is paper and string.','My deadline is Friday.','I cannot use glue.']
        for key in [goal,'15 minutes','32 dollars','paper and string','Friday','glue']:
            yield 'project context',context+['What is my plan?'],key
        yield 'project context',context+['Why am I doing this?'],reason.split()[-1]
        yield 'project context',context+['Make that 12 minutes.','What are my constraints?'],'12 minutes'
        yield 'coaching',context+['Where should I start?'],step
        yield 'coaching',context+['Where should I start?'],'15 minutes'
    for i,verb in [('first','texture'),('second','lime'),('third','crunchy')]:
        yield 'choice memory',['Suggest three quick cold snacks.',f'Tell me about the {i} one.','Why?'],verb

