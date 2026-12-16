import sys,pickle,time
from pathlib import Path
sys.path[:0]=['dialogue_v8','.']
import chat_compile
st=time.perf_counter()
source=chat_compile.core()
print('Core ready',time.perf_counter()-st,flush=True)
with open('build/compiled.tmp','wb') as f:pickle.dump(source,f,protocol=5)
Path('build/compiled.tmp').replace('build/compiled.core')
