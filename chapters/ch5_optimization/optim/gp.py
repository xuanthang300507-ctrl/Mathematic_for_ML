"""Quy hoạch hình học (Geometric Programming – GP) bằng đổi biến logarit.

Cơ sở toán học:
    1. Dạng chuẩn GP gốc (không lồi trên x > 0):
        min_{x > 0}  f_0(x)
        s.t.         f_i(x) <= 1   (posynomial)
                     g_j(x) =  1   (monomial)
       với Monomial g(x) = c * prod x_i^{a_i} (c > 0) và
       Posynomial f(x) = sum_{k=1..K} c_k * prod x_i^{a_{ki}} (c_k > 0).

    2. Đổi biến logarit y_i = ln(x_i) <=> x_i = exp(y_i), b_k = ln(c_k):
        - ln f(e^y) = logsumexp_k (a_k^T y + b_k)   (hàm lồi!)
        - ln g(e^y) = a^T y + b = 0                 (ràng buộc tuyến tính!)

    3. Kiểm chứng kinh điển (hình hộp thể tích V = 8):
        min 2wh + 2wd + 2hd   s.t.  8 * w^{-1} h^{-1} d^{-1} <= 1
        => w* = h* = d* = 2, S* = 24.

Giới hạn:
    - Mọi hệ số c_k trong posynomial/monomial phải dương chặt (> 0) và biến x > 0.
    - Giải số trên không gian logarit bằng SLSQP nên độ chính xác phụ thuộc dung sai hội tụ.
"""
from __future__ import annotations

import sys
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Sequence

import numpy as np
from numpy.typing import ArrayLike
from scipy.optimize import minimize
from scipy.special import logsumexp

if __name__ == "__main__" and __package__ is None:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from optim.logger import get_logger, log_experiment
from optim.test_functions import _dinh_dang_so, _dinh_dang_vector, _phan_tich_chuoi_diem

_logger = get_logger("gp")


@dataclass(frozen=True)
class Posynomial:
    """Biểu diễn hàm Posynomial: sum_k c_k * prod_i x_i^{a_{ki}} với c_k > 0."""

    cac_so_hang: list[tuple[float, list[float]]]

    def danh_gia(self, x: ArrayLike) -> float:
        """Tính giá trị f(x) trực tiếp tại x > 0."""
        x_vec = np.asarray(x, dtype=float).reshape(-1)
        if np.any(x_vec <= 0):
            raise ValueError("Biến của GP phải dương chặt (x > 0).")
        tong = 0.0
        for c_k, a_k in self.cac_so_hang:
            tong += float(c_k) * float(np.prod(x_vec ** np.asarray(a_k, dtype=float)))
        return float(tong)


def _chuan_hoa_posynomial(
    p: Posynomial | Sequence[tuple[float, Sequence[float]]],
    so_bien: int,
) -> tuple[np.ndarray, np.ndarray]:
    """Chuyển posynomial thành ma trận mũ A (K, n) và vector b = ln(c) (K,)."""
    so_hang = p.cac_so_hang if isinstance(p, Posynomial) else list(p)
    if not so_hang:
        raise ValueError("Posynomial phải có ít nhất 1 số hạng.")
    a_rows: list[np.ndarray] = []
    b_vals: list[float] = []
    for c_k, a_k in so_hang:
        c_val = float(c_k)
        if c_val <= 0:
            raise ValueError(f"Hệ số c_k trong posynomial phải > 0, nhận được {c_val}.")
        a_vec = np.asarray(a_k, dtype=float).reshape(-1)
        if a_vec.shape != (so_bien,):
            raise ValueError(f"Vector số mũ phải có độ dài {so_bien}, nhận được {a_vec.shape}.")
        a_rows.append(a_vec)
        b_vals.append(float(np.log(c_val)))
    return np.vstack(a_rows), np.array(b_vals, dtype=float)


def _lse_va_grad(a_mat: np.ndarray, b_vec: np.ndarray, y: np.ndarray) -> tuple[float, np.ndarray]:
    """Tính logsumexp(A y + b) và gradient giải tích A^T softmax(A y + b)."""
    z = a_mat @ y + b_vec
    lse = float(logsumexp(z))
    w = np.exp(z - lse)
    grad = a_mat.T @ w
    return lse, grad


def solve_gp(
    so_bien: int,
    muc_tieu: Posynomial | Sequence[tuple[float, Sequence[float]]],
    rang_buoc_ub: Sequence[Posynomial | Sequence[tuple[float, Sequence[float]]]] | None = None,
    rang_buoc_eq: Sequence[tuple[float, Sequence[float]]] | None = None,
    x0: ArrayLike | None = None,
    tol: float = 1e-7,
) -> dict[str, Any]:
    """Giải bài toán Quy hoạch hình học (GP) bằng đổi biến log y = ln(x).

    Đầu vào:
        so_bien: Số biến dương x > 0.
        muc_tieu: Posynomial f_0(x) cần cực tiểu hoá.
        rang_buoc_ub: Danh sách posynomial f_i(x) <= 1.
        rang_buoc_eq: Danh sách monomial (c_j, a_j) với ràng buộc c_j * prod x^{a_j} = 1.
        x0: Điểm khởi tạo ban đầu > 0 (mặc định [1, ..., 1]).
        tol: Dung sai kiểm tra khả thi trên miền gốc.

    Đầu ra:
        Từ điển JSON-serializable gồm `x`, `y_log`, `gia_tri_toi_uu`, `kha_thi`, `cac_buoc`.
    """
    t0 = time.perf_counter()
    a0, b0 = _chuan_hoa_posynomial(muc_tieu, so_bien)
    ds_ub = [_chuan_hoa_posynomial(p, so_bien) for p in (rang_buoc_ub or [])]

    a_eq_rows: list[np.ndarray] = []
    b_eq_vals: list[float] = []
    for c_j, a_j in (rang_buoc_eq or []):
        c_val = float(c_j)
        if c_val <= 0:
            raise ValueError("Hệ số monomial trong ràng buộc đẳng thức phải > 0.")
        a_vec = np.asarray(a_j, dtype=float).reshape(-1)
        if a_vec.shape != (so_bien,):
            raise ValueError(f"Vector mũ monomial phải có độ dài {so_bien}.")
        a_eq_rows.append(a_vec)
        b_eq_vals.append(float(-np.log(c_val)))

    y0 = np.zeros(so_bien, dtype=float) if x0 is None else np.log(np.asarray(x0, dtype=float).reshape(-1))

    constraints: list[dict[str, Any]] = []
    for a_i, b_i in ds_ub:
        constraints.append(
            {
                "type": "ineq",
                "fun": lambda y, am=a_i, bv=b_i: -_lse_va_grad(am, bv, y)[0],
                "jac": lambda y, am=a_i, bv=b_i: -_lse_va_grad(am, bv, y)[1],
            }
        )
    if a_eq_rows:
        a_eq_mat = np.vstack(a_eq_rows)
        b_eq_vec = np.array(b_eq_vals, dtype=float)
        constraints.append(
            {
                "type": "eq",
                "fun": lambda y, am=a_eq_mat, bv=b_eq_vec: am @ y - bv,
                "jac": lambda _y, am=a_eq_mat: am,
            }
        )

    _logger.info("Bắt đầu giải GP (đổi biến log): n=%d, m_ub=%d, m_eq=%d", so_bien, len(ds_ub), len(a_eq_rows))

    res = minimize(
        fun=lambda y: _lse_va_grad(a0, b0, y)[0],
        x0=y0,
        jac=lambda y: _lse_va_grad(a0, b0, y)[1],
        constraints=constraints,
        method="SLSQP",
        options={"ftol": 1e-12, "maxiter": 500},
    )

    thanh_cong = False
    x_star: list[float] | None = None
    y_star: list[float] | None = None
    f_star: float | None = None
    kha_thi = False

    if res.success and res.x is not None:
        y_vec = np.asarray(res.x, dtype=float)
        x_vec = np.exp(y_vec)
        y_star = [float(v) for v in y_vec]
        x_star = [float(v) for v in x_vec]
        f_star = float(np.exp(_lse_va_grad(a0, b0, y_vec)[0]))

        ub_ok = all(float(np.exp(_lse_va_grad(am, bv, y_vec)[0])) <= 1.0 + tol for am, bv in ds_ub)
        eq_ok = True
        if a_eq_rows:
            eq_ok = bool(np.all(np.abs(np.vstack(a_eq_rows) @ y_vec - np.array(b_eq_vals)) <= tol))
        kha_thi = bool(np.all(x_vec > 0) and ub_ok and eq_ok)
        thanh_cong = kha_thi

    elapsed = time.perf_counter() - t0
    _logger.info(
        "Kết thúc GP: thanh_cong=%s, f*=%s, x*=%s",
        thanh_cong,
        "None" if f_star is None else _dinh_dang_so(f_star),
        "None" if x_star is None else _dinh_dang_vector(np.array(x_star)),
    )

    cac_buoc = [
        {
            "buoc": 1,
            "tieu_de": "Đổi biến logarit y_i = ln(x_i) đưa về hàm lồi Log-Sum-Exp",
            "so_bien": so_bien,
            "so_rang_buoc_ub": len(ds_ub),
            "so_rang_buoc_eq": len(a_eq_rows),
        },
        {
            "buoc": 2,
            "tieu_de": "Giải bài toán lồi trên không gian y",
            "y_log": y_star,
            "thanh_cong_solver": bool(res.success),
        },
        {
            "buoc": 3,
            "tieu_de": "Biến đổi ngược x* = exp(y*) và kiểm tra khả thi",
            "x": x_star,
            "gia_tri_toi_uu": f_star,
            "kha_thi": kha_thi,
        },
    ]

    return {
        "bai_toan": "quy_hoach_hinh_hoc",
        "thanh_cong": thanh_cong,
        "thong_bao": str(res.message),
        "y_log": y_star,
        "x": x_star,
        "gia_tri_toi_uu": f_star,
        "kha_thi": kha_thi,
        "time_ms": round(1000.0 * elapsed, 3),
        "cac_buoc": cac_buoc,
        "gioi_han": "Hệ số c_k phải dương chặt (> 0) và biến nghiệm x > 0.",
    }


def giai_bai_toan_hinh_hop(the_tich: float = 8.0) -> dict[str, Any]:
    """Tối thiểu hoá diện tích toàn phần 2(wh + wd + hd) của hình hộp thể tích V."""
    if the_tich <= 0:
        raise ValueError("Thể tích V phải > 0.")
    muc_tieu = Posynomial(
        [
            (2.0, [1.0, 1.0, 0.0]),
            (2.0, [1.0, 0.0, 1.0]),
            (2.0, [0.0, 1.0, 1.0]),
        ]
    )
    rang_buoc = [Posynomial([(float(the_tich), [-1.0, -1.0, -1.0])])]
    kq = solve_gp(so_bien=3, muc_tieu=muc_tieu, rang_buoc_ub=rang_buoc)
    kq["the_tich"] = float(the_tich)
    return kq


def chay_menu_terminal() -> None:
    """Menu 2 chế độ: (1) Test nhanh hộp thể tích V=8 -> S*=24, (2) Tự nhập V."""
    while True:
        print("\n=== MENU QUY HOẠCH HÌNH HỌC (ĐỔI BIẾN LOG) ===")
        print("1. Test nhanh bài toán tối thiểu diện tích hộp thể tích V = 8 (S* = 24)")
        print("2. Tự nhập thể tích V > 0 (hỗ trợ phân số, vd: 27/8)")
        print("0. Thoát")
        chon = input("Chọn chế độ (0-2): ").strip()
        if chon == "0":
            print("Đã thoát menu GP.")
            break
        if chon in ("1", "2"):
            try:
                v_val = 8.0 if chon == "1" else float(_phan_tich_chuoi_diem(input("Nhập thể tích V > 0: ").strip(), 1)[0])
                kq = giai_bai_toan_hinh_hop(v_val)
                log_experiment("gp_box_volume", {"V": v_val}, {"x": kq["x"], "S_star": kq["gia_tri_toi_uu"]})
                print(f"\n--- KẾT QUẢ HÌNH HỘP THỂ TÍCH V = {_dinh_dang_so(v_val)} ---")
                print(f"  Thành công    : {kq['thanh_cong']} (khả thi: {kq['kha_thi']})")
                print(f"  Kích thước x* : {_dinh_dang_vector(np.array(kq['x']))}")
                print(f"  Diện tích S*  : {_dinh_dang_so(kq['gia_tri_toi_uu'])}")
            except ValueError as loi:
                print(f"Lỗi đầu vào: {loi}")
        else:
            print("Lựa chọn không hợp lệ, vui lòng chọn lại.")


if __name__ == "__main__":
    try:
        chay_menu_terminal()
    except (KeyboardInterrupt, EOFError):
        print("\nĐã thoát menu GP.")
