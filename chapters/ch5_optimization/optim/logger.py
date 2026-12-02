"""Logging thống nhất cho toàn dự án.

- Log văn bản:   logs/optim_YYYYMMDD.log  (+ in ra console)
- Log thực nghiệm (JSON Lines): logs/experiments.jsonl
  mỗi dòng = 1 lần chạy: thời gian, tên thí nghiệm, tham số, kết quả.
"""
from __future__ import annotations

import json
import logging
import os
import time
from pathlib import Path
from tempfile import gettempdir
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
LOG_DIR = (
    Path(gettempdir()) / "mathematic-for-ml-logs"
    if os.environ.get("VERCEL") == "1"
    else ROOT / "logs"
)
_CONFIGURED = False


def get_logger(name: str = "optim", level: int = logging.INFO) -> logging.Logger:
    """Trả về logger đã cấu hình (file + console), cấu hình đúng 1 lần."""
    global _CONFIGURED
    root = logging.getLogger("optim")
    if not _CONFIGURED:
        LOG_DIR.mkdir(exist_ok=True)
        fmt = logging.Formatter("%(asctime)s | %(levelname)-7s | %(name)s | %(message)s",
                                "%Y-%m-%d %H:%M:%S")
        fh = logging.FileHandler(LOG_DIR / f"optim_{time.strftime('%Y%m%d')}.log",
                                 encoding="utf-8")
        fh.setFormatter(fmt)
        sh = logging.StreamHandler()
        sh.setFormatter(fmt)
        root.addHandler(fh)
        root.addHandler(sh)
        root.setLevel(level)
        root.propagate = False
        _CONFIGURED = True
    return root if name == "optim" else logging.getLogger(f"optim.{name}")


def _jsonable(o: Any):
    if isinstance(o, np.ndarray):
        return o.tolist()
    if isinstance(o, (np.floating, np.integer)):
        return o.item()
    if isinstance(o, (np.bool_,)):
        return bool(o)
    return str(o)


def log_experiment(name: str, params: dict | None = None, results: dict | None = None) -> None:
    """Ghi 1 dòng JSON vào logs/experiments.jsonl."""
    LOG_DIR.mkdir(exist_ok=True)
    rec = {"time": time.strftime("%Y-%m-%d %H:%M:%S"), "experiment": name,
           "params": params or {}, "results": results or {}}
    with open(LOG_DIR / "experiments.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False, default=_jsonable) + "\n")
