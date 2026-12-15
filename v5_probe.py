"""Developer-only free form transcripts from a compact archive."""
import sys
from v5_engine import Dialogue
if __name__=='__main__':
    d=Dialogue(sys.argv[1])
    for line in sys.stdin:
        d.reset()
        for turn in line.strip().split('|'):
            if turn:
                print(turn,'=>',d.reply(turn),flush=True)
