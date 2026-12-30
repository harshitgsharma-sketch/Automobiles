import os, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[1]
os.chdir(ROOT)  # the build scripts use paths relative to the repository root
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "scripts" / "sales"))
