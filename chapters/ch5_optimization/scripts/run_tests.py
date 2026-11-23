"""Chạy tests/ mà không cần pytest:  python scripts/run_tests.py
(Nếu đã có pytest, dùng `pytest -q` cho tiện.)"""
import importlib.util
import sys
import traceback
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import warnings

import numpy as np

warnings.filterwarnings("ignore")
np.seterr(all="ignore")
passed = failed = 0
for f in sorted((ROOT / "tests").glob("test_*.py")):
    spec = importlib.util.spec_from_file_location(f.stem, f)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    for name in sorted(n for n in dir(mod) if n.startswith("test_")):
        try:
            getattr(mod, name)()
            passed += 1
            print(f"PASS {f.stem}::{name}")
        except Exception:
            failed += 1
            print(f"FAIL {f.stem}::{name}")
            traceback.print_exc()
print(f"\n{passed} passed, {failed} failed")
sys.exit(1 if failed else 0)
