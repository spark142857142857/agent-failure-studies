"""Verify historical command reuse and replay all model decisions."""
import runpy
from pathlib import Path

ROOT=Path(__file__).resolve().parent
if __name__=="__main__":
    baseline=runpy.run_path(str(ROOT/"check_reuse.py"))
    baseline["baseline"]()
    baseline["ENGINE"]["main"](ROOT)
