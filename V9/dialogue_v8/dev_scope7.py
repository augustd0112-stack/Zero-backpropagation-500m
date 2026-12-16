"""Development contrasts for bindings, repeated updates and coverage."""
def examples(n=2):
    for a in range(n):
        x,y,z,w=5+a,13+a*2,3+a,7+a
        yield 'distributed damage',f'We have {x} boxes of {y} bulbs each. In each box, {z} bulbs were broken. How many good bulbs are left?',x*(y-z)
        yield 'single damage',f'We have {x} boxes of {y} bulbs each. In total, {z} bulbs were broken. How many good bulbs are left?',x*y-z
        yield 'distributed count',f'There are {x} bags containing {y} pears each. In each bag {z} pears are bad. How many pears are bad?',x*z
        yield 'assigned damage',f'Mia has {x} boxes with {y} bottles each. She removed {z} bottles from each box. How many bottles remain?',x*(y-z)
        yield 'compound lots',f'A chef bought {x} boxes of {y} lemons and {z} bags of {w} lemons. How many lemons did the chef buy?',x*y+z*w
        yield 'spare stock',f'There are {y} markers. {z} markers went missing. Another {x} markers were added. How many markers remain?',y-z+x
        yield 'debits',f'Kai had {x} boxes of {y} clips each. He gave away {z} clips and lost {w} clips. How many clips were left?',x*y-z-w
        yield 'savings',f'I need ${x*y} to buy a bike. I have ${x} and can save ${w} a week. How many weeks will it take to reach my goal?',(x*y-x+w-1)//w
        yield 'savings order',f'Kim has ${x} saved for a computer. She earns ${z} per week. How many weeks until she can afford the ${x*y} computer?',(x*y-x+z-1)//z
        yield 'complete batch',f'Leo has {y} cookies. How many more cookies does he need to fill boxes of {x} exactly?',(-y)%x
        yield 'complete after sum',f'Lisa has {y} cards and buys {w} more. How many more cards to fill packs of {z} with no leftovers?',(-y-w)%z
        yield 'complete after loss',f'Lisa has {y} cards and gives {x} away. How many more cards does she need to fill packs of {w} exactly?',(x-y)%w

