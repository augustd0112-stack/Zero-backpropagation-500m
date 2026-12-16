"""Replay the same authored development checks on the original V8 model."""
import sys
from pathlib import Path
src=Path('../V8').resolve()
sys.path.insert(0,str(src))
import x_development
import v8_radeon
assert src==Path(v8_radeon.__file__).parent
sys.argv[1:]=['../../V8/models/v8-500m']
x_development.main()
