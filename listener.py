"""Launch the second network with the same offline client."""
import sys
from chat import main, ROOT

if __name__ == "__main__":
    if "--model" not in sys.argv:
        sys.argv[1:1] = ["--model", str(ROOT / "models" / "listener-500m.npz")]
    main()
