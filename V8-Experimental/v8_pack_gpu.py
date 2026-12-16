"""Build the offline hybrid executable on Windows x64 with PyInstaller."""
import sys, shutil, tempfile
from pathlib import Path
from importlib.metadata import distribution
from PyInstaller.__main__ import run

def main(stage):
    private=Path('..','.gpu').resolve()
    search=[]
    if (private/'pyopencl').is_dir():
        # Keep PyInstaller and its NumPy DLL hook on the same wheel.
        for source in private.iterdir():
            if not source.name.startswith(('pyopencl','pytools','siphash24','platformdirs','typing_extensions')):
                continue
            if source.is_dir():shutil.copytree(source,stage/source.name,ignore=shutil.ignore_patterns('__pycache__'))
            else:shutil.copyfile(source,stage/source.name)
        sys.path.append(str(stage))
        search=['--paths',str(stage)]
    dist=distribution('pyopencl')
    libs=Path(dist.locate_file('pyopencl.libs'))
    if not libs.is_dir():
        raise RuntimeError('Use the Windows x64 wheel of PyOpenCL')
    args=['--noconfirm','--onefile','--console','--name','Zero-backpropagation-500m-V8-Experimental',
        '--add-binary','turn.dll;.', '--add-binary','build/ggraph.dll;build',
        '--add-data','models/v8x.npz;models',*search,
        '--copy-metadata','pyopencl','--copy-metadata','pytools',
        '--collect-data','pyopencl','--hidden-import','pyopencl._cl',
        '--hidden-import','siphash24']
    for path in sorted(libs.glob('*.dll')):
        args.extend(['--add-binary',str(path)+';pyopencl.libs'])
    args.extend(sys.argv[1:])
    run([*args,'v8_radeon.py'])

if __name__=='__main__':
    with tempfile.TemporaryDirectory(prefix='lego-ocl-') as stage:
        main(Path(stage))
