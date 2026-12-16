"""Build the experimental V8 variant from compiler sources only."""
import sys, json, zipfile, time, argparse, hashlib
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(1,str(root))
import conversation,chat_compile
import numpy as np

def compile_experiment(path,core=None):
    st=time.perf_counter()
    data,m=chat_compile.compile_model(saved=core)
    m['profile']='v8-experimental'
    m['display_name']=conversation.MODEL_NAME
    data['meta']=np.frombuffer(json.dumps(m,separators=(',',':')).encode(),np.uint8)
    print('compiled',m['parameters'],m['sections'],len(m['lex']),'in',time.perf_counter()-st,flush=True)
    assert m['parameters']<=500_000_000 and m['sections']['turn_attention_and_registers']==22166164
    path.parent.mkdir(exist_ok=True,parents=True)
    with zipfile.ZipFile(path,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=1) as f:
        for k,x in data.items():
            with f.open(k+'.npy','w',force_zip64=True) as z:
                np.lib.format.write_array(z,x,allow_pickle=False)
    with path.open('rb') as fd:digest=hashlib.file_digest(fd,'sha256').hexdigest()
    print(path,digest,time.perf_counter()-st,flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--out',type=Path,default=root/'models/v8x.npz')
    compile_experiment(p.parse_args().out)

