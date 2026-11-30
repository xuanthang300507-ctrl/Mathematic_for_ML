"""Thuật toán tối ưu: Gradient Descent, Momentum (Heavy-ball, Nesterov) và Newton.

Cơ sở toán học:
    1. Gradient Descent (bước cố định, giảm dần, backtracking Armijo).
    2. Momentum (Heavy-ball Polyak, Nesterov NAG).
    3. Phương pháp Newton (giảm chấn & điều chuẩn):
       - Giải hệ tuyến tính H(x^{(k)}) d_N = -grad f(x^{(k)}) bằng `np.linalg.solve`
         (không dùng `inv`).
       - Nếu H không xác định dương, cộng điều chuẩn (H + tau * I) > 0 (Modified Newton).
       - Damped Newton: tìm alpha_k bằng Armijo backtracking bắt đầu từ alpha_0 = 1.

    Điều kiện dừng thống nhất:
        ||grad f(x^{(k)})||_2 < tol  (thường tol = 1e-6)  hoặc  k >= max_iter.

Giới hạn:
    - Newton thuần (`damped=False`) có thể phân kỳ khi khởi tạo xa nghiệm.
    - Trên hàm toàn phương lồi chặt, Newton hội tụ đúng sau 1 bước.
"""
from __future__ import annotations

import sys
import time
from pathlib import Path
from typing import Any, Callable

import numpy as np
from numpy.typing import ArrayLike

if __name__ == "__main__" and __package__ is None:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

if __package__:
    from .logger import get_logger, log_experiment
    from .result import OptResult
    from .test_functions import (
        DANH_SACH_HAM,
        HAM_TONG_BINH_PHUONG,
        HamThuNghiem,
        _dinh_dang_so,
        _dinh_dang_vector,
        _phan_tich_chuoi_diem,
    )
else:
    from optim.logger import get_logger, log_experiment
    from optim.result import OptResult
    from optim.test_functions import (
        DANH_SACH_HAM,
        HAM_TONG_BINH_PHUONG,
        HamThuNghiem,
        _dinh_dang_so,
        _dinh_dang_vector,
        _phan_tich_chuoi_diem,
    )

_logger = get_logger("descent")


def _chuan_bi_ham_gd(
    ham: HamThuNghiem | Callable[[np.ndarray], float],
    grad: Callable[[np.ndarray], np.ndarray] | None,
) -> tuple[Callable[[ArrayLike], float], Callable[[ArrayLike], np.ndarray], str]:
    """Chuẩn hoá hàm mục tiêu và gradient đầu vào cho các biến thể GD."""
    if isinstance(ham, HamThuNghiem):
        return ham.f, ham.grad, ham.ten
    if grad is None:
        raise ValueError("Khi truyền hàm f callable thuần, cần truyền kèm `grad`.")
    return ham, grad, getattr(ham, "__name__", "ham_tuy_chinh")


def _chay_gd_chung(
    method: str,
    ham: HamThuNghiem | Callable[[np.ndarray], float],
    x0: ArrayLike,
    grad: Callable[[np.ndarray], np.ndarray] | None,
    chon_buoc: Callable[[int, np.ndarray, float, np.ndarray, Callable], tuple[float, int]],
    tol: float,
    max_iter: int,
    so_buoc_luu_vet: int,
    extra_tham_so: dict[str, Any],
) -> OptResult:
    """Vòng lặp dùng chung cho GD bước cố định, giảm dần và backtracking."""
    if tol <= 0:
        raise ValueError("`tol` phải > 0.")
    if max_iter < 0:
        raise ValueError("`max_iter` phải >= 0.")

    ham_f, ham_grad, ten_ham = _chuan_bi_ham_gd(ham, grad)
    t0 = time.perf_counter()
    x = np.atleast_1d(np.asarray(x0, dtype=float)).copy()
    if x.ndim != 1:
        raise ValueError(f"Điểm khởi tạo x0 phải là vector 1D, nhận được shape {x.shape}.")

    f_val = float(ham_f(x))
    g_val = np.atleast_1d(np.asarray(ham_grad(x), dtype=float))
    gnorm = float(np.linalg.norm(g_val))

    xs: list[np.ndarray] = [x.copy()]
    fs: list[float] = [f_val]
    gnorms: list[float] = [gnorm]
    cac_buoc: list[dict[str, Any]] = [
        {"buoc": 0, "x": [float(v) for v in x], "f": f_val, "gnorm": gnorm}
    ]

    _logger.info(
        "Bắt đầu %s: hàm=%s, x0=%s, tol=%.1e, max_iter=%d",
        method,
        ten_ham,
        _dinh_dang_vector(x),
        tol,
        max_iter,
    )

    converged = gnorm < tol
    message = "Đã đạt điều kiện dừng ngay tại x0." if converged else "Đạt số vòng lặp tối đa."
    iters = 0
    tong_lan_thu_bt = 0

    for k in range(1, max_iter + 1):
        if converged:
            break
        alpha_k, so_thu_bt = chon_buoc(k, x, f_val, g_val, ham_f)
        tong_lan_thu_bt += so_thu_bt
        if alpha_k <= 0:
            message = "Backtracking không tìm được bước thỏa Armijo; dừng không hội tụ."
            break
        x_moi = x - alpha_k * g_val

        if not np.all(np.isfinite(x_moi)) or float(np.linalg.norm(x_moi)) > 1e150:
            message = f"Phân kỳ số học (x tràn hoặc NaN/Inf) tại vòng {k}."
            converged = False
            _logger.warning(message)
            break

        f_moi = float(ham_f(x_moi))
        g_moi = np.atleast_1d(np.asarray(ham_grad(x_moi), dtype=float))
        gnorm_moi = float(np.linalg.norm(g_moi))

        if not (np.isfinite(f_moi) and np.isfinite(gnorm_moi)):
            message = f"Phân kỳ số học (f hoặc grad không hữu hạn) tại vòng {k}."
            converged = False
            _logger.warning(message)
            break

        x, f_val, g_val, gnorm = x_moi, f_moi, g_moi, gnorm_moi
        iters = k
        xs.append(x.copy())
        fs.append(f_val)
        gnorms.append(gnorm)

        if len(cac_buoc) < so_buoc_luu_vet:
            cac_buoc.append(
                {
                    "buoc": k,
                    "alpha": float(alpha_k),
                    "x": [float(v) for v in x],
                    "f": f_val,
                    "gnorm": gnorm,
                }
            )

        if gnorm < tol:
            converged = True
            message = f"Hội tụ sau {k} vòng lặp (||grad f|| = {gnorm:.3e} < {tol:.1e})."
            break

    elapsed = time.perf_counter() - t0
    _logger.info(
        "Kết thúc %s (%s): converged=%s, iters=%d, f*=%s, ||grad||=%.3e",
        method,
        ten_ham,
        converged,
        iters,
        _dinh_dang_so(f_val),
        gnorm,
    )

    return OptResult(
        method=method,
        x=x,
        f=f_val,
        xs=np.vstack(xs),
        fs=np.array(fs, dtype=float),
        gnorms=np.array(gnorms, dtype=float),
        iters=iters,
        converged=converged,
        time_s=elapsed,
        message=message,
        extra={
            "ten_ham": ten_ham,
            "tol": float(tol),
            "max_iter": int(max_iter),
            "tong_lan_thu_bt": int(tong_lan_thu_bt),
            "cac_buoc": cac_buoc,
            **extra_tham_so,
        },
    )


def gradient_descent_fixed(
    ham: HamThuNghiem | Callable[[np.ndarray], float],
    x0: ArrayLike,
    grad: Callable[[np.ndarray], np.ndarray] | None = None,
    step_size: float = 0.1,
    tol: float = 1e-6,
    max_iter: int = 1000,
    so_buoc_luu_vet: int = 50,
) -> OptResult:
    """Gradient Descent với bước nhảy cố định `step_size`."""
    if step_size <= 0:
        raise ValueError("`step_size` phải > 0.")

    def _chon_buoc(_k, _x, _f, _g, _ham_f):
        return float(step_size), 0

    return _chay_gd_chung(
        method="gd_fixed",
        ham=ham,
        x0=x0,
        grad=grad,
        chon_buoc=_chon_buoc,
        tol=tol,
        max_iter=max_iter,
        so_buoc_luu_vet=so_buoc_luu_vet,
        extra_tham_so={"step_size": float(step_size)},
    )


def gradient_descent_diminishing(
    ham: HamThuNghiem | Callable[[np.ndarray], float],
    x0: ArrayLike,
    grad: Callable[[np.ndarray], np.ndarray] | None = None,
    alpha0: float = 0.5,
    kieu_giam: str = "sqrt",
    tol: float = 1e-6,
    max_iter: int = 5000,
    so_buoc_luu_vet: int = 50,
) -> OptResult:
    """Gradient Descent với bước giảm dần: alpha_k = alpha0 / sqrt(k) hoặc alpha0 / k."""
    if alpha0 <= 0:
        raise ValueError("`alpha0` phải > 0.")
    if kieu_giam not in ("sqrt", "linear"):
        raise ValueError("`kieu_giam` phải là 'sqrt' hoặc 'linear'.")

    def _chon_buoc(k, _x, _f, _g, _ham_f):
        alpha_k = alpha0 / np.sqrt(k) if kieu_giam == "sqrt" else alpha0 / k
        return float(alpha_k), 0

    return _chay_gd_chung(
        method="gd_diminishing",
        ham=ham,
        x0=x0,
        grad=grad,
        chon_buoc=_chon_buoc,
        tol=tol,
        max_iter=max_iter,
        so_buoc_luu_vet=so_buoc_luu_vet,
        extra_tham_so={"alpha0": float(alpha0), "kieu_giam": kieu_giam},
    )


def gradient_descent_backtracking(
    ham: HamThuNghiem | Callable[[np.ndarray], float],
    x0: ArrayLike,
    grad: Callable[[np.ndarray], np.ndarray] | None = None,
    alpha0: float = 1.0,
    beta: float = 0.5,
    c1: float = 1e-4,
    tol: float = 1e-6,
    max_iter: int = 1000,
    max_bt: int = 50,
    so_buoc_luu_vet: int = 50,
) -> OptResult:
    """GD Armijo: x_moi=x-alpha*grad, f_moi<=f-c1*alpha*||grad||².

    ham:R^p->R hoặc HamThuNghiem, x0(p,), grad:R^p->R^p; alpha0>0,
    beta,c1 thuộc (0,1), max_bt nguyên>0; sai cấu hình gây ValueError.
    Trả OptResult gồm nghiệm, quỹ đạo và trạng thái dừng L2<tol hoặc hết
    max_iter. Hết max_bt không có bước hợp lệ: giữ điểm cũ, converged=False.
    Mỗi vòng O(cost(grad)+max_bt*cost(f)+p), lưu O(max_iter*p).
    Không bảo đảm hội tụ toàn cục cho hàm không lồi hoặc gradient không đúng.
    """
    if alpha0 <= 0:
        raise ValueError("`alpha0` phải > 0.")
    if not (0.0 < beta < 1.0):
        raise ValueError("`beta` phải nằm trong (0, 1).")
    if not (0.0 < c1 < 1.0):
        raise ValueError("`c1` phải nằm trong (0, 1).")
    if not isinstance(max_bt, (int, np.integer)) or max_bt <= 0:
        raise ValueError("`max_bt` phải là số nguyên > 0.")

    def _chon_buoc(_k, x, f_val, g_val, ham_f):
        alpha = float(alpha0)
        gnorm_sq = float(np.dot(g_val, g_val))
        so_lan_thu = 0
        for _ in range(max_bt):
            so_lan_thu += 1
            x_thu = x - alpha * g_val
            if np.all(np.isfinite(x_thu)):
                f_thu = float(ham_f(x_thu))
                if np.isfinite(f_thu) and f_thu <= f_val - c1 * alpha * gnorm_sq:
                    return float(alpha), so_lan_thu
            alpha *= beta
        return 0.0, so_lan_thu

    return _chay_gd_chung(
        method="gd_backtracking",
        ham=ham,
        x0=x0,
        grad=grad,
        chon_buoc=_chon_buoc,
        tol=tol,
        max_iter=max_iter,
        so_buoc_luu_vet=so_buoc_luu_vet,
        extra_tham_so={"alpha0": float(alpha0), "beta": float(beta), "c1": float(c1)},
    )


def so_sanh_ba_kieu_buoc(
    ham: HamThuNghiem | Callable[[np.ndarray], float] = HAM_TONG_BINH_PHUONG,
    x0: ArrayLike = (3.0, -4.0),
    grad: Callable[[np.ndarray], np.ndarray] | None = None,
    step_fixed: float = 0.1,
    alpha0_dim: float = 0.5,
    alpha0_bt: float = 1.0,
    tol: float = 1e-6,
    max_iter: int = 2000,
) -> dict[str, Any]:
    """So sánh số vòng lặp của 3 kiểu bước GD trên cùng bài toán và điểm đầu x0."""
    kq_fixed = gradient_descent_fixed(ham, x0, grad=grad, step_size=step_fixed, tol=tol, max_iter=max_iter)
    kq_dim = gradient_descent_diminishing(ham, x0, grad=grad, alpha0=alpha0_dim, tol=tol, max_iter=max_iter)
    kq_bt = gradient_descent_backtracking(ham, x0, grad=grad, alpha0=alpha0_bt, tol=tol, max_iter=max_iter)

    bang = [kq.summary() for kq in (kq_fixed, kq_dim, kq_bt)]
    _logger.info("So sánh 3 kiểu bước GD: %s", bang)
    return {
        "ten_ham": kq_fixed.extra["ten_ham"],
        "x0": [float(v) for v in np.atleast_1d(np.asarray(x0, dtype=float))],
        "tol": float(tol),
        "bang_so_sanh": bang,
        "ket_qua": {"gd_fixed": kq_fixed, "gd_diminishing": kq_dim, "gd_backtracking": kq_bt},
    }


def _chay_momentum_chung(
    method: str,
    ham: HamThuNghiem | Callable[[np.ndarray], float],
    x0: ArrayLike,
    grad: Callable[[np.ndarray], np.ndarray] | None,
    step_size: float,
    beta: float,
    nesterov: bool,
    tol: float,
    max_iter: int,
    so_buoc_luu_vet: int,
) -> OptResult:
    """Vòng lặp dùng chung cho Heavy-ball Momentum (Polyak) và Nesterov (NAG)."""
    if step_size <= 0:
        raise ValueError("`step_size` phải > 0.")
    if not (0.0 <= beta < 1.0):
        raise ValueError("Hệ số quán tính `beta` phải nằm trong [0, 1).")
    if tol <= 0:
        raise ValueError("`tol` phải > 0.")
    if max_iter < 0:
        raise ValueError("`max_iter` phải >= 0.")

    ham_f, ham_grad, ten_ham = _chuan_bi_ham_gd(ham, grad)
    t0 = time.perf_counter()
    x = np.atleast_1d(np.asarray(x0, dtype=float)).copy()
    if x.ndim != 1:
        raise ValueError(f"Điểm khởi tạo x0 phải là vector 1D, nhận được shape {x.shape}.")

    x_truoc = x.copy()
    f_val = float(ham_f(x))
    g_val = np.atleast_1d(np.asarray(ham_grad(x), dtype=float))
    gnorm = float(np.linalg.norm(g_val))

    xs: list[np.ndarray] = [x.copy()]
    fs: list[float] = [f_val]
    gnorms: list[float] = [gnorm]
    cac_buoc: list[dict[str, Any]] = [
        {"buoc": 0, "x": [float(v) for v in x], "f": f_val, "gnorm": gnorm}
    ]

    _logger.info(
        "Bắt đầu %s: hàm=%s, x0=%s, alpha=%s, beta=%s, tol=%.1e",
        method,
        ten_ham,
        _dinh_dang_vector(x),
        _dinh_dang_so(step_size),
        _dinh_dang_so(beta),
        tol,
    )

    converged = gnorm < tol
    message = "Đã đạt điều kiện dừng ngay tại x0." if converged else "Đạt số vòng lặp tối đa."
    iters = 0

    for k in range(1, max_iter + 1):
        if converged:
            break
        dong_luong = beta * (x - x_truoc)
        if nesterov:
            y = x + dong_luong
            g_nhin_truoc = np.atleast_1d(np.asarray(ham_grad(y), dtype=float))
            x_moi = y - step_size * g_nhin_truoc
        else:
            x_moi = x - step_size * g_val + dong_luong

        if not np.all(np.isfinite(x_moi)) or float(np.linalg.norm(x_moi)) > 1e150:
            message = f"Phân kỳ số học (x tràn hoặc NaN/Inf) tại vòng {k}."
            converged = False
            _logger.warning(message)
            break

        f_moi = float(ham_f(x_moi))
        g_moi = np.atleast_1d(np.asarray(ham_grad(x_moi), dtype=float))
        gnorm_moi = float(np.linalg.norm(g_moi))

        if not (np.isfinite(f_moi) and np.isfinite(gnorm_moi)):
            message = f"Phân kỳ số học (f hoặc grad không hữu hạn) tại vòng {k}."
            converged = False
            _logger.warning(message)
            break

        x_truoc = x
        x, f_val, g_val, gnorm = x_moi, f_moi, g_moi, gnorm_moi
        iters = k
        xs.append(x.copy())
        fs.append(f_val)
        gnorms.append(gnorm)

        if len(cac_buoc) < so_buoc_luu_vet:
            cac_buoc.append(
                {
                    "buoc": k,
                    "x": [float(v) for v in x],
                    "f": f_val,
                    "gnorm": gnorm,
                }
            )

        if gnorm < tol:
            converged = True
            message = f"Hội tụ sau {k} vòng lặp (||grad f|| = {gnorm:.3e} < {tol:.1e})."
            break

    elapsed = time.perf_counter() - t0
    _logger.info(
        "Kết thúc %s (%s): converged=%s, iters=%d, f*=%s, ||grad||=%.3e",
        method,
        ten_ham,
        converged,
        iters,
        _dinh_dang_so(f_val),
        gnorm,
    )

    return OptResult(
        method=method,
        x=x,
        f=f_val,
        xs=np.vstack(xs),
        fs=np.array(fs, dtype=float),
        gnorms=np.array(gnorms, dtype=float),
        iters=iters,
        converged=converged,
        time_s=elapsed,
        message=message,
        extra={
            "ten_ham": ten_ham,
            "step_size": float(step_size),
            "beta": float(beta),
            "tol": float(tol),
            "max_iter": int(max_iter),
            "cac_buoc": cac_buoc,
        },
    )


def gradient_descent_heavy_ball(
    ham: HamThuNghiem | Callable[[np.ndarray], float],
    x0: ArrayLike,
    grad: Callable[[np.ndarray], np.ndarray] | None = None,
    step_size: float = 0.05,
    beta: float = 0.7,
    tol: float = 1e-6,
    max_iter: int = 1000,
    so_buoc_luu_vet: int = 50,
) -> OptResult:
    """Heavy-ball Momentum (Polyak): v^{(k+1)} = beta*v^{(k)} - alpha*grad f(x^{(k)})."""
    return _chay_momentum_chung(
        method="heavy_ball",
        ham=ham,
        x0=x0,
        grad=grad,
        step_size=step_size,
        beta=beta,
        nesterov=False,
        tol=tol,
        max_iter=max_iter,
        so_buoc_luu_vet=so_buoc_luu_vet,
    )


def gradient_descent_nesterov(
    ham: HamThuNghiem | Callable[[np.ndarray], float],
    x0: ArrayLike,
    grad: Callable[[np.ndarray], np.ndarray] | None = None,
    step_size: float = 0.05,
    beta: float = 0.7,
    tol: float = 1e-6,
    max_iter: int = 1000,
    so_buoc_luu_vet: int = 50,
) -> OptResult:
    """Nesterov Accelerated Gradient (NAG): nhìn trước y^{(k)} = x^{(k)} + beta*(x^{(k)} - x^{(k-1)})."""
    return _chay_momentum_chung(
        method="nesterov",
        ham=ham,
        x0=x0,
        grad=grad,
        step_size=step_size,
        beta=beta,
        nesterov=True,
        tol=tol,
        max_iter=max_iter,
        so_buoc_luu_vet=so_buoc_luu_vet,
    )


def _giai_huong_newton(
    ma_tran_h: np.ndarray,
    g_val: np.ndarray,
    dieu_chuan: bool = True,
) -> tuple[np.ndarray, float]:
    """Giải (H + tau*I) d = -g bằng `np.linalg.solve`; trả về (d, tau)."""
    h_sym = 0.5 * (ma_tran_h + ma_tran_h.T)
    n = h_sym.shape[0]
    tau = 0.0
    tri_rieng_min = float(np.linalg.eigvalsh(h_sym)[0])

    if dieu_chuan and tri_rieng_min <= 1e-12:
        tau = max(1e-6, -tri_rieng_min + 1e-3)

    for _ in range(25):
        h_chinh = h_sym + tau * np.eye(n, dtype=float)
        try:
            d = np.linalg.solve(h_chinh, -g_val)
            if not dieu_chuan or float(np.dot(g_val, d)) < 0.0:
                return d, float(tau)
        except np.linalg.LinAlgError:
            if not dieu_chuan:
                raise
        if not dieu_chuan:
            break
        tau = 1e-3 if tau == 0.0 else tau * 10.0

    # Dự phòng hướng giảm dốc nhất nếu điều chuẩn vẫn không tạo hướng giảm
    return -g_val.copy(), float(tau)


def newton_method(
    ham: HamThuNghiem | Callable[[np.ndarray], float],
    x0: ArrayLike,
    grad: Callable[[np.ndarray], np.ndarray] | None = None,
    hess: Callable[[np.ndarray], np.ndarray] | None = None,
    damped: bool = True,
    alpha0: float = 1.0,
    beta: float = 0.5,
    c1: float = 1e-4,
    tol: float = 1e-6,
    max_iter: int = 100,
    max_bt: int = 40,
    so_buoc_luu_vet: int = 50,
) -> OptResult:
    """Phương pháp Newton (dùng `np.linalg.solve`, có giảm chấn Armijo và điều chuẩn).

    Đầu vào:
        ham: Đối tượng `HamThuNghiem` (có `kha_vi_bac_2=True`) hoặc callable f(x).
        x0: Điểm khởi tạo ban đầu trong R^n.
        grad, hess: Hàm tính gradient và Hessian (bắt buộc nếu `ham` là callable).
        damped: True = Damped Newton (Armijo backtracking + điều chuẩn tau*I khi H không PD);
                False = Newton thuần (alpha=1, không điều chuẩn).
        tol: Ngưỡng dừng ||grad f(x)||_2 < tol (mặc định 1e-6).
        max_iter: Số vòng lặp tối đa (mặc định 100).

    Đầu ra:
        `OptResult` chứa nghiệm, quỹ đạo, thông tin giảm chấn/điều chuẩn và `cac_buoc`.
    """
    if isinstance(ham, HamThuNghiem):
        if not ham.kha_vi_bac_2 or ham.hess is None:
            raise ValueError(f"Hàm '{ham.ten}' không khả vi bậc 2 nên không chạy được Newton.")
        ham_f, ham_grad, ham_hess, ten_ham = ham.f, ham.grad, ham.hess, ham.ten
    else:
        if grad is None or hess is None:
            raise ValueError("Khi truyền f callable thuần, cần truyền đủ cả `grad` và `hess`.")
        ham_f, ham_grad, ham_hess = ham, grad, hess
        ten_ham = getattr(ham, "__name__", "ham_tuy_chinh")

    if tol <= 0 or max_iter < 0:
        raise ValueError("`tol` phải > 0 và `max_iter` phải >= 0.")

    t0 = time.perf_counter()
    x = np.atleast_1d(np.asarray(x0, dtype=float)).copy()
    if x.ndim != 1:
        raise ValueError(f"x0 phải là vector 1D, nhận được shape {x.shape}.")

    f_val = float(ham_f(x))
    g_val = np.atleast_1d(np.asarray(ham_grad(x), dtype=float))
    gnorm = float(np.linalg.norm(g_val))

    xs: list[np.ndarray] = [x.copy()]
    fs: list[float] = [f_val]
    gnorms: list[float] = [gnorm]
    cac_buoc: list[dict[str, Any]] = [
        {"buoc": 0, "x": [float(v) for v in x], "f": f_val, "gnorm": gnorm}
    ]

    method_name = "newton_damped" if damped else "newton_pure"
    _logger.info(
        "Bắt đầu %s: hàm=%s, x0=%s, tol=%.1e, max_iter=%d",
        method_name,
        ten_ham,
        _dinh_dang_vector(x),
        tol,
        max_iter,
    )

    converged = gnorm < tol
    message = "Đã đạt điều kiện dừng ngay tại x0." if converged else "Đạt số vòng lặp tối đa."
    iters = 0

    for k in range(1, max_iter + 1):
        if converged:
            break
        h_val = np.asarray(ham_hess(x), dtype=float)
        try:
            d_n, tau = _giai_huong_newton(h_val, g_val, dieu_chuan=damped)
        except np.linalg.LinAlgError:
            message = f"Hessian suy biến tại vòng {k} (Newton thuần không giải được)."
            converged = False
            _logger.warning(message)
            break

        if not np.all(np.isfinite(d_n)):
            message = f"Hướng Newton chứa NaN/Inf tại vòng {k}."
            converged = False
            _logger.warning(message)
            break

        newton_dec_sq = float(-np.dot(g_val, d_n))
        alpha_k = float(alpha0)
        if damped:
            slope = float(np.dot(g_val, d_n))
            for _ in range(max_bt):
                x_thu = x + alpha_k * d_n
                if np.all(np.isfinite(x_thu)):
                    f_thu = float(ham_f(x_thu))
                    if np.isfinite(f_thu) and f_thu <= f_val + c1 * alpha_k * slope:
                        break
                alpha_k *= beta

        x_moi = x + alpha_k * d_n
        if not np.all(np.isfinite(x_moi)) or float(np.linalg.norm(x_moi)) > 1e150:
            message = f"Phân kỳ số học (x tràn hoặc NaN/Inf) tại vòng {k}."
            converged = False
            _logger.warning(message)
            break

        f_moi = float(ham_f(x_moi))
        g_moi = np.atleast_1d(np.asarray(ham_grad(x_moi), dtype=float))
        gnorm_moi = float(np.linalg.norm(g_moi))

        if not (np.isfinite(f_moi) and np.isfinite(gnorm_moi)):
            message = f"Phân kỳ số học (f hoặc grad không hữu hạn) tại vòng {k}."
            converged = False
            _logger.warning(message)
            break

        x, f_val, g_val, gnorm = x_moi, f_moi, g_moi, gnorm_moi
        iters = k
        xs.append(x.copy())
        fs.append(f_val)
        gnorms.append(gnorm)

        if len(cac_buoc) < so_buoc_luu_vet:
            cac_buoc.append(
                {
                    "buoc": k,
                    "alpha": float(alpha_k),
                    "tau": float(tau),
                    "newton_decrement_sq": newton_dec_sq,
                    "x": [float(v) for v in x],
                    "f": f_val,
                    "gnorm": gnorm,
                }
            )

        if gnorm < tol:
            converged = True
            message = f"Hội tụ sau {k} vòng lặp (||grad f|| = {gnorm:.3e} < {tol:.1e})."
            break

    elapsed = time.perf_counter() - t0
    _logger.info(
        "Kết thúc %s (%s): converged=%s, iters=%d, f*=%s, ||grad||=%.3e",
        method_name,
        ten_ham,
        converged,
        iters,
        _dinh_dang_so(f_val),
        gnorm,
    )

    return OptResult(
        method=method_name,
        x=x,
        f=f_val,
        xs=np.vstack(xs),
        fs=np.array(fs, dtype=float),
        gnorms=np.array(gnorms, dtype=float),
        iters=iters,
        converged=converged,
        time_s=elapsed,
        message=message,
        extra={
            "ten_ham": ten_ham,
            "damped": bool(damped),
            "tol": float(tol),
            "max_iter": int(max_iter),
            "cac_buoc": cac_buoc,
        },
    )


def _in_ket_qua_gd(ket_qua: OptResult) -> None:
    """In tóm tắt kết quả GD bước cố định ra terminal (hỗ trợ phân số)."""
    print(f"\n--- KẾT QUẢ GRADIENT DESCENT ({ket_qua.method}) ---")
    print(f"  Hàm         : {ket_qua.extra.get('ten_ham', '')}")
    print(f"  Hội tụ      : {ket_qua.converged} ({ket_qua.message})")
    print(f"  Số vòng lặp : {ket_qua.iters}")
    print(f"  Nghiệm x*   : {_dinh_dang_vector(ket_qua.x)}")
    print(f"  f(x*)       : {_dinh_dang_so(ket_qua.f)}")
    print(f"  ||grad f||  : {ket_qua.gnorms[-1]:.3e}")


def chay_menu_terminal() -> None:
    """Menu 2 chế độ: (1) Test nhanh so sánh 3 kiểu bước, (2) Tự nhập tham số."""
    cac_ham_kha_vi = [h for h in DANH_SACH_HAM.values() if h.kha_vi_bac_2]
    while True:
        print("\n=== MENU GRADIENT DESCENT (CỐ ĐỊNH / GIẢM DẦN / BACKTRACKING) ===")
        print("1. Test nhanh so sánh 3 kiểu bước trên x1^2 + x2^2 (x0=[3, -4])")
        print("2. Tự chọn hàm, phương pháp và nhập tham số")
        print("0. Thoát")
        chon = input("Chọn chế độ (0-2): ").strip()
        if chon == "0":
            print("Đã thoát menu Gradient Descent.")
            break
        if chon == "1":
            ss = so_sanh_ba_kieu_buoc()
            log_experiment("gd_3_step_sizes_quick", {"ham": ss["ten_ham"], "x0": ss["x0"]}, {"bang": ss["bang_so_sanh"]})
            print("\n--- BẢNG SO SÁNH 3 KIỂU BƯỚC GD ---")
            for dong in ss["bang_so_sanh"]:
                print(
                    f"  {dong['method']:<16} | iters={dong['iters']:<4} | "
                    f"converged={str(dong['converged']):<5} | f*={_dinh_dang_so(dong['f_final'])} | "
                    f"||grad||={dong['gnorm_final']:.2e}"
                )
        elif chon == "2":
            for idx, ham in enumerate(cac_ham_kha_vi, start=1):
                print(f"  {idx}. {ham.ten} ({ham.cong_thuc}, {ham.so_chieu} biến)")
            chon_h = input(f"Chọn hàm (1-{len(cac_ham_kha_vi)}): ").strip()
            if not chon_h.isdigit() or not (1 <= int(chon_h) <= len(cac_ham_kha_vi)):
                print("Lựa chọn hàm không hợp lệ.")
                continue
            ham = cac_ham_kha_vi[int(chon_h) - 1]
            try:
                x0 = _phan_tich_chuoi_diem(
                    input(f"Nhập x0 ({ham.so_chieu} số, hỗ trợ phân số): ").strip(),
                    ham.so_chieu,
                )
                alpha = float(_phan_tich_chuoi_diem(input("Nhập bước nhảy alpha (vd: 1/10 hoặc 0.1): ").strip(), 1)[0])
                tol = float(input("Nhập tol (vd: 1e-6): ").strip())
                max_iter = int(input("Nhập max_iter (vd: 1000): ").strip())
                kq = gradient_descent_fixed(ham, x0=x0, step_size=alpha, tol=tol, max_iter=max_iter)
                log_experiment("gd_fixed_custom", {"ham": ham.ten, "alpha": alpha}, kq.summary())
                _in_ket_qua_gd(kq)
            except ValueError as loi:
                print(f"Lỗi đầu vào: {loi}")
        else:
            print("Lựa chọn không hợp lệ, vui lòng chọn lại.")


if __name__ == "__main__":
    try:
        chay_menu_terminal()
    except (KeyboardInterrupt, EOFError):
        print("\nĐã thoát menu Gradient Descent.")
