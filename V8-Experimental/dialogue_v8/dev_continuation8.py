"""Arithmetic dialogue development only. Score the final answer exactly."""
def cases():
    for i in range(5):
        x,y,z=14+i,3+i,9+i
        yield 'revision',[f'{x} + {y}',f'use {z} instead of {x}'],str(z+y)
        yield 'revision',[f'{x} * {y}',f'replace {y} with {z}'],str(x*z)
        yield 'revision',[f'{x} - {y}',f'what if the second number was {z}?'],str(x-z)
        yield 'replay',[f'{x} + {y}','repeat your last answer'],str(x+y)
        yield 'reverse',[f'{x} + {y}',f'subtract that from {x*y}'],str(x*y-x-y)
        yield 'undo',[f'{x} + {y}',f'add {z} to that','undo that'],str(x+y)
        yield 'two undo',[f'{x} + {y}',f'add {z} to that','double that','undo that','undo that'],str(x+y)
        yield 'chain',[f'{x} + {y}',f'multiply that by {y} and then subtract {z}'],str((x+y)*y-z)
        yield 'chain',[f'{x} - {y}',f'add {z} to that then multiply by {y} then subtract {x}'],str((x-y+z)*y-x)
        yield 'chain',[f'{x} * {y}',f'divide that by {y} then add {z}'],str(x+z)
        yield 'square',[f'{x} - {y}','square the result'],str((x-y)**2)
        yield 'prior',[f'{x} + {y}','double that','what was the previous result?'],str(x+y)
