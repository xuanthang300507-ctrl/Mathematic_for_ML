"""Kết quả chuẩn của mọi thuật toán lặp (để so sánh công bằng)."""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np


@dataclass
class OptResult:
    method: str
    x: np.ndarray
    f: float
    xs: np.ndarray                      # quỹ đạo (k+1, n)
    fs: np.ndarray                      # f(x_k)
    gnorms: np.ndarray                  # ||grad f(x_k)|| (hoặc FW gap)
    iters: int
    converged: bool
    time_s: float = 0.0
    message: str = ""
    extra: dict = field(default_factory=dict)

    def summary(self) -> dict:
        return {"method": self.method, "iters": self.iters, "converged": self.converged,
                "f_final": float(self.f), "gnorm_final": float(self.gnorms[-1]) if len(self.gnorms) else float("nan"),
                "time_ms": round(1000 * self.time_s, 3)}
