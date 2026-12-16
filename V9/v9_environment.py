"""Record compiler versions and the GPU chosen by the actual runtime."""
import platform,sys,json,zlib,psutil
from pathlib import Path
import numpy
from v8_radeon import device,load_cl
ctx,board=device()
cl=load_cl()
dev=ctx.devices[0]
info=dict(os=platform.system(),release=platform.release(),machine=platform.machine(),
        python=sys.version,numpy=numpy.__version__,zlib=zlib.ZLIB_RUNTIME_VERSION,pyopencl=cl.VERSION_TEXT,
        board=board,device=dev.name,driver=dev.driver_version,platform=dev.platform.name,
        compute_units=dev.max_compute_units,vram_bytes=dev.global_mem_size,
        logical_processors=psutil.cpu_count(),process_mask=psutil.Process().cpu_affinity())
print(info)
Path('results/environment.json').write_text(json.dumps(info,indent=2))

