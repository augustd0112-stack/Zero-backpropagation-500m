"""Independent row scan, parameter ledger and disk/activation costs."""
import numpy as np, json, ctypes as ct
from pathlib import Path
from v9_lock import sha
def measure(name):
    f=Path('models/'+name+'.npz')
    with np.load(f,allow_pickle=False) as a:
        m=json.loads(a['meta'].tobytes())
        block=a['blocks']
        rows=a['rows']
        b=np.zeros(5,'i8')
        lib=ct.CDLL(str(Path('build/x_count.dll').resolve()))
        lib.count_rows.argtypes=[ct.c_void_p,ct.c_int,ct.c_void_p]
        assert lib.count_rows(rows.ctypes.data,len(rows),b.ctypes.data)
        ages=a['ages']
        word=int(ages.sum())
        bank=(word*52+17*len(ages)+4648)
        assert a['attention'].size==bank
        latches=len(a['links'])
        assert latches==m['registers'] and sum(b[:4])==m['neurons'] and int(b[4])==m['synapses']
        n=int(sum(b))+bank+latches
        guards=int(((block[:,0].view('u4')>>5)>0).sum())
        assert n==m['parameters']==sum(m['sections'].values()) and n+guards<=500000000
        return dict(parameters=n,weights=int(b[4]),biases=int(sum(b[:4])),registers=latches,
             threshold=int(b[0]),mixed_threshold=int(b[1]),linear=int(b[2]),relu=int(b[3]),
             scheduling_masks=guards,including_masks=n+guards,episodic_bank=bank,
             activation_bytes=m['size'],history_bytes=len(ages)*96,retained_ids=word,
             age_lengths={str(k):int((ages==k).sum()) for k in np.unique(ages)},
             graph_transfer_bytes=m['core_bytes'],rows_bytes=rows.nbytes,bank_bytes=4*bank,
             metadata=m['sections'],compiler_additions=m.get('added'),sha256=sha(f),archive_bytes=f.stat().st_size)

if __name__=='__main__':
    control=measure('share')
    main=measure('v9')
    obj=dict(share=control,v9=main,
       savings=499960172-control['parameters'],
       net_additions=main['parameters']-control['parameters'],
       remaining=500000000-main['parameters'])
    Path('results/accounting.json').write_text(json.dumps(obj,indent=2))
    print('physical',main['parameters'],'with masks',main['including_masks'],'headroom',obj['remaining'])
