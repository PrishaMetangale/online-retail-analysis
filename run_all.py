import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
for step in ["download_data", "clean", "load_db", "analysis", "territories"]:
    print(f"\n== {step}")
    subprocess.run([sys.executable, str(ROOT / "src" / f"{step}.py")], check=True)
