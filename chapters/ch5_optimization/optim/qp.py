"""Quy hoạch toàn phương (QP): đa giác lồi -> Gx <= h, giải QP và chiếu điểm lên đa diện.

Cơ sở toán học:
    1. Chuyển cạnh đa giác lồi (đỉnh ngược chiều kim đồng hồ v_i -> v_{i+1}) thành Gx <= h:
        - Vector cạnh:              e_i = v_{i+1} - v_i = (dx, dy)
        - Pháp tuyến hướng ngoài:   n_i = (dy, -dx)
        - Ràng buộc nửa không gian: n_i^T x <= n_i^T v_i

    2. Quy hoạch toàn phương (QP):
        min_x  (1/2) x^T P x + q^T x   s.t.   G x <= h,  A x = b   (P >= 0)

    3. Phép chiếu Euclid điểm p lên tập lồi C = {x | Gx <= h}:
        Pi_C(p) = argmin_{Gx <= h} [ (1/2) x^T I x - p^T x ]

Giới hạn:
    - `polygon_to_halfspaces` giả định tập đỉnh tạo thành đa giác lồi không tự cắt.
    - `cvxopt` là tuỳ chọn; nếu môi trường thiếu `cvxopt`, hệ thống tự dự phòng
      sang `scipy.optimize.minimize(method="SLSQP")`.
"""
from __future__ import annotations

import sys
import time
from pathlib import Path
from typing import Any, Sequence

import numpy as np
from numpy.typing import ArrayLike
from scipy.optimize import minimize

if __name__ == "__main__" and __package__ is None:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from optim.logger import get_logger, log_experiment
from optim.lp import check_feasible, drop_redundant_rows, solve_lp
from optim.result import OptResult
from optim.test_functions import (
    _dinh_dang_ma_tran,
    _dinh_dang_so,
    _dinh_dang_vector,
    _phan_tich_chuoi_diem,
)

_logger = get_logger("qp")


def polygon_to_halfspaces(vertices: Sequence[ArrayLike] | ArrayLike) -> dict[str, Any]:
    """Chuyển đa giác lồi 2D (danh sách đỉnh) thành biểu diễn nửa không gian Gx <= h.

    Nếu các đỉnh được truyền theo chiều kim đồng hồ (diện tích có dấu < 0),
    hàm tự động đảo thứ tự thành ngược chiều kim đồng hồ để pháp tuyến luôn hướng ra ngoài.
    """
    pts = np.asarray(vertices, dtype=float)
    if pts.ndim != 2 or pts.shape[1] != 2 or pts.shape[0] < 3:
        raise ValueError(f"Đa giác phải có ít nhất 3 đỉnh 2D (shape (k, 2)), nhận được {pts.shape}.")

    # Kiểm tra chiều bằng công thức Shoelace
    x_c, y_c = pts[:, 0], pts[:, 1]
    dien_tich_co_dau = 0.5 * float(np.sum(x_c * np.roll(y_c, -1) - np.roll(x_c, -1) * y_c))
    if abs(dien_tich_co_dau) <= 1e-12:
        raise ValueError("Các đỉnh đa giác thẳng hàng hoặc suy biến (diện tích ~ 0).")

    da_dao_chieu = False
    if dien_tich_co_dau < 0:
        pts = pts[::-1].copy()
        da_dao_chieu = True

    k = pts.shape[0]
    g_rows: list[np.ndarray] = []
    h_vals: list[float] = []
    for i in range(k):
        v_i = pts[i]
        v_next = pts[(i + 1) % k]
        dx, dy = float(v_next[0] - v_i[0]), float(v_next[1] - v_i[1])
        phap_tuyen = np.array([dy, -dx], dtype=float)
        chuan = float(np.linalg.norm(phap_tuyen))
        if chuan <= 1e-12:
            raise ValueError(f"Hai đỉnh liên tiếp {i} và {(i + 1) % k} trùng nhau.")
        phap_tuyen_don_vi = phap_tuyen / chuan
        g_rows.append(phap_tuyen_don_vi)
        h_vals.append(float(np.dot(phap_tuyen_don_vi, v_i)))

    g_mat = np.vstack(g_rows)
    h_vec = np.array(h_vals, dtype=float)

    _logger.info("Chuyển đa giác %d đỉnh -> G (%dx2), h (%d).", k, k, k)
    return {
        "so_dinh": k,
        "dinh_ccw": [[float(v) for v in row] for row in pts],
        "da_dao_chieu": da_dao_chieu,
        "G": [[float(v) for v in row] for row in g_mat],
        "h": [float(v) for v in h_vec],
    }


def in_polytope(
    x: ArrayLike,
    G: ArrayLike,
    h: ArrayLike,
    tol: float = 1e-6,
) -> bool:
    """Kiểm tra điểm x có nằm trong đa diện lồi {x : Gx <= h} với dung sai `tol` không."""
    kt = check_feasible(x, A_ub=G, b_ub=h, bounds=(None, None), tol=tol)
    return bool(kt["kha_thi"])


def _giai_qp_cvxopt(
    p_mat: np.ndarray,
    q_vec: np.ndarray,
    g_mat: np.ndarray | None,
    h_vec: np.ndarray | None,
    a_mat: np.ndarray | None,
    b_vec: np.ndarray | None,
) -> tuple[bool, np.ndarray | None, str]:
    """Nhánh giải QP bằng CVXOPT (ép kiểu 'd' và loại hàng đẳng thức phụ thuộc)."""
    import cvxopt  # type: ignore

    cvxopt.solvers.options["show_progress"] = False
    cvxopt.solvers.options["abstol"] = 1e-13
    cvxopt.solvers.options["reltol"] = 1e-13
    cvxopt.solvers.options["feastol"] = 1e-13
    n = q_vec.shape[0]
    p_cvx = cvxopt.matrix(p_mat, (n, n), "d")
    q_cvx = cvxopt.matrix(q_vec, (n, 1), "d")

    g_cvx = cvxopt.matrix(g_mat, g_mat.shape, "d") if (g_mat is not None and g_mat.shape[0] > 0) else None
    h_cvx = cvxopt.matrix(h_vec, (h_vec.shape[0], 1), "d") if (h_vec is not None and h_vec.shape[0] > 0) else None

    if a_mat is not None and b_vec is not None and a_mat.shape[0] > 0:
        a_rut, b_rut, _ = drop_redundant_rows(a_mat, b_vec)
        a_cvx = cvxopt.matrix(a_rut, a_rut.shape, "d") if a_rut.shape[0] > 0 else None
        b_cvx = cvxopt.matrix(b_rut, (b_rut.shape[0], 1), "d") if a_rut.shape[0] > 0 else None
    else:
        a_cvx = b_cvx = None

    res = cvxopt.solvers.qp(p_cvx, q_cvx, G=g_cvx, h=h_cvx, A=a_cvx, b=b_cvx)
    status = str(res.get("status", "unknown"))
    if status != "optimal" or res.get("x") is None:
        return False, None, f"CVXOPT QP thất bại (status={status})."
    return True, np.array(res["x"], dtype=float).reshape(-1), "CVXOPT QP optimal."


def solve_qp(
    P: ArrayLike,
    q: ArrayLike,
    G: ArrayLike | None = None,
    h: ArrayLike | None = None,
    A: ArrayLike | None = None,
    b: ArrayLike | None = None,
    solver: str = "scipy",
    tol: float = 1e-6,
) -> dict[str, Any]:
    """Giải bài toán Quy hoạch toàn phương min (1/2) x^T P x + q^T x s.t. Gx <= h, Ax = b.

    Luôn kiểm tra tính khả thi qua `check_feasible` với sai số <= `tol`.
    """
    t0 = time.perf_counter()
    p_mat = np.asarray(P, dtype=float)
    q_vec = np.asarray(q, dtype=float).reshape(-1)
    n = q_vec.shape[0]
    if p_mat.shape != (n, n):
        raise ValueError(f"Ma trận P phải có shape ({n}, {n}), nhận được {p_mat.shape}.")
    p_sym = 0.5 * (p_mat + p_mat.T)

    g_mat = None if G is None else np.asarray(G, dtype=float)
    h_vec = None if h is None else np.asarray(h, dtype=float).reshape(-1)
    a_mat = None if A is None else np.asarray(A, dtype=float)
    b_vec = None if b is None else np.asarray(b, dtype=float).reshape(-1)

    solver_su_dung = solver
    ly_do_du_phong = ""
    thanh_cong_solver = False
    x_nghiem: np.ndarray | None = None
    thong_bao = ""

    if solver == "cvxopt":
        try:
            thanh_cong_solver, x_nghiem, thong_bao = _giai_qp_cvxopt(
                p_sym, q_vec, g_mat, h_vec, a_mat, b_vec
            )
        except ImportError:
            solver_su_dung = "scipy_du_phong"
            ly_do_du_phong = "Môi trường chưa cài cvxopt, tự chuyển sang scipy (SLSQP)."
            _logger.warning(ly_do_du_phong)
    elif solver != "scipy":
        raise ValueError(f"Solver '{solver}' không hợp lệ (chọn 'scipy' hoặc 'cvxopt').")

    if solver_su_dung in ("scipy", "scipy_du_phong"):
        constraints: list[dict[str, Any]] = []
        if g_mat is not None and h_vec is not None and g_mat.shape[0] > 0:
            constraints.append(
                {
                    "type": "ineq",
                    "fun": lambda x, g=g_mat, hh=h_vec: hh - g @ x,
                    "jac": lambda _x, g=g_mat: -g,
                }
            )
        if a_mat is not None and b_vec is not None and a_mat.shape[0] > 0:
            constraints.append(
                {
                    "type": "eq",
                    "fun": lambda x, a=a_mat, bb=b_vec: a @ x - bb,
                    "jac": lambda _x, a=a_mat: a,
                }
            )

        res = minimize(
            fun=lambda x: 0.5 * float(x @ p_sym @ x) + float(np.dot(q_vec, x)),
            x0=np.zeros(n, dtype=float),
            jac=lambda x: p_sym @ x + q_vec,
            constraints=constraints,
            method="SLSQP",
            options={"ftol": 1e-12, "maxiter": 500},
        )
        thanh_cong_solver = bool(res.success and res.x is not None)
        x_nghiem = None if res.x is None else np.asarray(res.x, dtype=float)
        thong_bao = str(res.message)

    kt: dict[str, Any] | None = None
    f_val: float | None = None
    thanh_cong = False
    if thanh_cong_solver and x_nghiem is not None:
        kt = check_feasible(
            x_nghiem,
            A_ub=g_mat,
            b_ub=h_vec,
            A_eq=a_mat,
            b_eq=b_vec,
            bounds=(None, None),
            tol=tol,
        )
        f_val = 0.5 * float(x_nghiem @ p_sym @ x_nghiem) + float(np.dot(q_vec, x_nghiem))
        thanh_cong = bool(kt["kha_thi"])

    elapsed = time.perf_counter() - t0
    _logger.info(
        "Giải QP (%s): thanh_cong=%s, f*=%s, x=%s",
        solver_su_dung,
        thanh_cong,
        "None" if f_val is None else _dinh_dang_so(f_val),
        "None" if x_nghiem is None else _dinh_dang_vector(x_nghiem),
    )

    return {
        "bai_toan": "quy_hoach_toan_phuong",
        "thanh_cong": thanh_cong,
        "solver_yeu_cau": solver,
        "solver_su_dung": solver_su_dung,
        "ly_do_du_phong": ly_do_du_phong,
        "thong_bao": thong_bao,
        "x": None if x_nghiem is None else [float(v) for v in x_nghiem],
        "gia_tri_toi_uu": f_val,
        "kiem_tra_kha_thi": kt,
        "time_ms": round(1000.0 * elapsed, 3),
    }


def project_onto_polytope(
    p: ArrayLike,
    G: ArrayLike,
    h: ArrayLike,
    solver: str = "scipy",
    tol: float = 1e-6,
) -> dict[str, Any]:
    """Chiếu Euclid điểm p lên đa diện lồi C = {x : Gx <= h} bằng QP."""
    p_vec = np.asarray(p, dtype=float).reshape(-1)
    n = p_vec.shape[0]
    g_mat = np.asarray(G, dtype=float)
    h_vec = np.asarray(h, dtype=float).reshape(-1)

    kq_qp = solve_qp(P=np.eye(n, dtype=float), q=-p_vec, G=g_mat, h=h_vec, solver=solver, tol=tol)
    x_chieu = np.array(kq_qp["x"], dtype=float) if kq_qp["x"] is not None else None
    khoang_cach = float(np.linalg.norm(x_chieu - p_vec)) if x_chieu is not None else None
    nam_trong = in_polytope(x_chieu, g_mat, h_vec, tol=tol) if x_chieu is not None else False

    return {
        "bai_toan": "chieu_diem_len_da_dien",
        "p": [float(v) for v in p_vec],
        "thanh_cong": bool(kq_qp["thanh_cong"] and nam_trong),
        "x_chieu": kq_qp["x"],
        "khoang_cach": khoang_cach,
        "nam_trong_da_dien": nam_trong,
        "kiem_tra_kha_thi": kq_qp["kiem_tra_kha_thi"],
        "ket_qua_qp": kq_qp,
    }


def project_onto_polygon(
    p: ArrayLike,
    vertices: Sequence[ArrayLike] | ArrayLike,
    solver: str = "scipy",
    tol: float = 1e-6,
) -> dict[str, Any]:
    """Chuyển đa giác lồi thành Gx <= h rồi chiếu điểm p lên đa giác bằng QP."""
    hs = polygon_to_halfspaces(vertices)
    kq = project_onto_polytope(p, hs["G"], hs["h"], solver=solver, tol=tol)
    kq["da_giac"] = hs
    kq["cac_buoc"] = [
        {"buoc": 1, "tieu_de": "Chuyển đa giác thành Gx <= h", "G": hs["G"], "h": hs["h"]},
        {
            "buoc": 2,
            "tieu_de": "Giải QP chiếu điểm p lên Gx <= h",
            "x_chieu": kq["x_chieu"],
            "khoang_cach": kq["khoang_cach"],
            "nam_trong_da_dien": kq["nam_trong_da_dien"],
        },
    ]
    return kq


def projected_gradient_descent(
    f: Any,
    grad: Any,
    G: ArrayLike,
    h: ArrayLike,
    x0: ArrayLike,
    step_size: float = 0.2,
    tol: float = 1e-6,
    max_iter: int = 500,
    solver: str = "scipy",
    so_buoc_luu_vet: int = 50,
) -> OptResult:
    """Thuật toán Gradient chiếu (Projected Gradient Descent) trên đa diện C = {x : Gx <= h}.

    Công thức lặp:
        x^{(k+1)} = Pi_C( x^{(k)} - alpha * grad f(x^{(k)}) )
    Điều kiện dừng:
        ||(1 / alpha) * (x^{(k+1)} - x^{(k)})||_2 < tol  hoặc  k >= max_iter.

    Đầu vào:
        f: Hàm mục tiêu f(x) -> float.
        grad: Hàm gradient nabla f(x) -> np.ndarray.
        G, h: Đa diện lồi C = {x : Gx <= h}.
        x0: Điểm khởi tạo (nếu nằm ngoài C sẽ được chiếu vào C trước khi lặp).
        step_size: Bước nhảy alpha > 0.
        tol: Ngưỡng dừng theo gradient mapping.
        max_iter: Số vòng lặp tối đa.

    Đầu ra:
        `OptResult` với nghiệm nằm trong C (`in_polytope`) và `cac_buoc` JSON-serializable.
    """
    if step_size <= 0 or tol <= 0 or max_iter < 0:
        raise ValueError("`step_size` > 0, `tol` > 0 và `max_iter` >= 0.")

    t0 = time.perf_counter()
    g_mat = np.asarray(G, dtype=float)
    h_vec = np.asarray(h, dtype=float).reshape(-1)
    x = np.atleast_1d(np.asarray(x0, dtype=float)).copy()

    if not in_polytope(x, g_mat, h_vec, tol=1e-6):
        kq_proj0 = project_onto_polytope(x, g_mat, h_vec, solver=solver, tol=1e-6)
        if not kq_proj0["thanh_cong"] or kq_proj0["x_chieu"] is None:
            raise ValueError("Không thể chiếu điểm khởi tạo x0 lên đa diện C.")
        x = np.array(kq_proj0["x_chieu"], dtype=float)

    f_val = float(f(x))
    xs: list[np.ndarray] = [x.copy()]
    fs: list[float] = [f_val]
    gnorms: list[float] = [float(np.linalg.norm(grad(x)))]
    cac_buoc: list[dict[str, Any]] = [
        {"buoc": 0, "x": [float(v) for v in x], "f": f_val, "grad_mapping_norm": gnorms[0]}
    ]

    _logger.info(
        "Bắt đầu Projected GD: x0=%s, alpha=%s, tol=%.1e, max_iter=%d",
        _dinh_dang_vector(x),
        _dinh_dang_so(step_size),
        tol,
        max_iter,
    )

    converged = False
    message = "Đạt số vòng lặp tối đa."
    iters = 0

    for k in range(1, max_iter + 1):
        g_val = np.atleast_1d(np.asarray(grad(x), dtype=float))
        y_thu = x - step_size * g_val
        kq_proj = project_onto_polytope(y_thu, g_mat, h_vec, solver=solver, tol=1e-6)
        if not kq_proj["thanh_cong"] or kq_proj["x_chieu"] is None:
            message = f"Phép chiếu thất bại tại vòng {k}."
            converged = False
            break

        x_moi = np.array(kq_proj["x_chieu"], dtype=float)
        grad_map_norm = float(np.linalg.norm(x_moi - x) / step_size)
        f_moi = float(f(x_moi))

        x, f_val = x_moi, f_moi
        iters = k
        xs.append(x.copy())
        fs.append(f_val)
        gnorms.append(grad_map_norm)

        if len(cac_buoc) < so_buoc_luu_vet:
            cac_buoc.append(
                {
                    "buoc": k,
                    "x": [float(v) for v in x],
                    "f": f_val,
                    "grad_mapping_norm": grad_map_norm,
                }
            )

        if grad_map_norm < tol:
            converged = True
            message = f"Hội tụ sau {k} vòng lặp (||grad_mapping|| = {grad_map_norm:.3e} < {tol:.1e})."
            break

    elapsed = time.perf_counter() - t0
    _logger.info(
        "Kết thúc Projected GD: converged=%s, iters=%d, f*=%s, x*=%s, trong_C=%s",
        converged,
        iters,
        _dinh_dang_so(f_val),
        _dinh_dang_vector(x),
        in_polytope(x, g_mat, h_vec, tol=1e-6),
    )

    return OptResult(
        method="pgd",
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
            "step_size": float(step_size),
            "tol": float(tol),
            "max_iter": int(max_iter),
            "nam_trong_da_dien": in_polytope(x, g_mat, h_vec, tol=1e-6),
            "cac_buoc": cac_buoc,
        },
    )


def frank_wolfe(
    f: Any,
    grad: Any,
    G: ArrayLike,
    h: ArrayLike,
    x0: ArrayLike,
    buoc_nhay: str = "line_search",
    tol: float = 1e-6,
    max_iter: int = 500,
    solver: str = "scipy",
    so_buoc_luu_vet: int = 50,
) -> OptResult:
    """Thuật toán Frank–Wolfe (Conditional Gradient) trên tập lồi compact C = {x : Gx <= h}.

    Mỗi bước:
        1. LMO: giải LP con  s^{(k)} = argmin_{Gs <= h} grad f(x^{(k)})^T s.
        2. FW gap: g_k = grad f(x^{(k)})^T (x^{(k)} - s^{(k)}); dừng nếu g_k < tol.
        3. Cập nhật tổ hợp lồi: x^{(k+1)} = (1 - gamma_k) x^{(k)} + gamma_k s^{(k)}.

    Đầu vào:
        f, grad: Hàm mục tiêu và gradient.
        G, h: Đa diện lồi compact C = {x : Gx <= h}.
        x0: Điểm khởi tạo khả thi trong C.
        buoc_nhay: `'line_search'` (Armijo trên [0, 1]) hoặc `'diminishing'` (2 / (k + 2)).
        tol: Ngưỡng dừng theo Frank–Wolfe gap g_k < tol.
        max_iter: Số vòng lặp tối đa.

    Đầu ra:
        `OptResult` (`gnorms` lưu chuỗi FW gap g_k) và `cac_buoc` JSON-serializable.
    """
    if tol <= 0 or max_iter < 0:
        raise ValueError("`tol` > 0 và `max_iter` >= 0.")
    if buoc_nhay not in ("line_search", "diminishing"):
        raise ValueError("`buoc_nhay` phải là 'line_search' hoặc 'diminishing'.")

    t0 = time.perf_counter()
    g_mat = np.asarray(G, dtype=float)
    h_vec = np.asarray(h, dtype=float).reshape(-1)
    x = np.atleast_1d(np.asarray(x0, dtype=float)).copy()

    if not in_polytope(x, g_mat, h_vec, tol=1e-6):
        raise ValueError("Điểm khởi tạo x0 cho Frank–Wolfe phải nằm trong đa diện C (Gx <= h).")

    f_val = float(f(x))
    xs: list[np.ndarray] = [x.copy()]
    fs: list[float] = [f_val]
    fw_gaps: list[float] = []
    cac_buoc: list[dict[str, Any]] = []

    _logger.info(
        "Bắt đầu Frank–Wolfe: x0=%s, buoc_nhay=%s, tol=%.1e, max_iter=%d",
        _dinh_dang_vector(x),
        buoc_nhay,
        tol,
        max_iter,
    )

    converged = False
    message = "Đạt số vòng lặp tối đa."
    iters = 0

    for k in range(max_iter):
        g_val = np.atleast_1d(np.asarray(grad(x), dtype=float))
        kq_lp = solve_lp(c=g_val, A_ub=g_mat, b_ub=h_vec, bounds=(None, None), solver=solver)
        if not kq_lp["thanh_cong"] or kq_lp["x"] is None:
            message = f"LMO (LP con) thất bại tại vòng {k + 1} (đa diện có thể không bị chặn)."
            converged = False
            _logger.warning(message)
            break

        s_k = np.array(kq_lp["x"], dtype=float)
        d_k = s_k - x
        fw_gap = float(np.dot(g_val, x - s_k))
        fw_gaps.append(fw_gap)

        if fw_gap < tol:
            converged = True
            message = f"Hội tụ sau {k} vòng lặp (FW gap = {fw_gap:.3e} < {tol:.1e})."
            break

        if buoc_nhay == "diminishing":
            gamma = 2.0 / (k + 2.0)
        else:
            gamma = 1.0
            slope = float(np.dot(g_val, d_k))  # = -fw_gap <= 0
            for _ in range(30):
                x_thu = x + gamma * d_k
                if float(f(x_thu)) <= f_val + 1e-4 * gamma * slope:
                    break
                gamma *= 0.5

        x = x + gamma * d_k
        f_val = float(f(x))
        iters = k + 1
        xs.append(x.copy())
        fs.append(f_val)

        if len(cac_buoc) < so_buoc_luu_vet:
            cac_buoc.append(
                {
                    "buoc": iters,
                    "gamma": float(gamma),
                    "s_k": [float(v) for v in s_k],
                    "x": [float(v) for v in x],
                    "f": f_val,
                    "fw_gap": fw_gap,
                }
            )

    if not fw_gaps:
        fw_gaps.append(0.0)
    while len(fw_gaps) < len(xs):
        fw_gaps.append(fw_gaps[-1])

    elapsed = time.perf_counter() - t0
    _logger.info(
        "Kết thúc Frank–Wolfe: converged=%s, iters=%d, f*=%s, x*=%s, FW_gap=%.3e",
        converged,
        iters,
        _dinh_dang_so(f_val),
        _dinh_dang_vector(x),
        fw_gaps[-1],
    )

    return OptResult(
        method="frank_wolfe",
        x=x,
        f=f_val,
        xs=np.vstack(xs),
        fs=np.array(fs, dtype=float),
        gnorms=np.array(fw_gaps, dtype=float),
        iters=iters,
        converged=converged,
        time_s=elapsed,
        message=message,
        extra={
            "buoc_nhay": buoc_nhay,
            "tol": float(tol),
            "max_iter": int(max_iter),
            "nam_trong_da_dien": in_polytope(x, g_mat, h_vec, tol=1e-6),
            "cac_buoc": cac_buoc,
        },
    )


def chay_menu_terminal() -> None:
    """Menu 2 chế độ: (1) Test nhanh chiếu điểm lên hình vuông & tam giác, (2) Tự nhập."""
    while True:
        print("\n=== MENU QUY HOẠCH TOÀN PHƯƠNG (ĐA GIÁC -> Gx<=h & CHIẾU ĐIỂM) ===")
        print("1. Test nhanh chiếu điểm lên hình vuông [0,1]^2 và tam giác")
        print("2. Tự nhập đa giác lồi và điểm p cần chiếu (hỗ trợ phân số)")
        print("0. Thoát")
        chon = input("Chọn chế độ (0-2): ").strip()
        if chon == "0":
            print("Đã thoát menu QP.")
            break
        if chon == "1":
            hinh_vuong = [[0, 0], [1, 0], [1, 1], [0, 1]]
            kq1 = project_onto_polygon([3.0, 1.0], hinh_vuong)
            tam_giac = [[0, 0], [2, 0], [0, 2]]
            kq2 = project_onto_polygon([2.0, 2.0], tam_giac)
            log_experiment("qp_projection_quick", {"p1": [3, 1], "p2": [2, 2]}, {"x1": kq1["x_chieu"], "x2": kq2["x_chieu"]})
            for nhan, kq in [("Hình vuông [0,1]^2, p=[3, 1]", kq1), ("Tam giác, p=[2, 2]", kq2)]:
                print(f"\n--- {nhan} ---")
                print("  Ma trận G:")
                print(_dinh_dang_ma_tran(np.array(kq["da_giac"]["G"])))
                print(f"  Vector h   : {_dinh_dang_vector(np.array(kq['da_giac']['h']))}")
                print(f"  Hình chiếu : {_dinh_dang_vector(np.array(kq['x_chieu']))}")
                print(f"  Khoảng cách: {_dinh_dang_so(kq['khoang_cach'])} | Trong đa giác: {kq['nam_trong_da_dien']}")
        elif chon == "2":
            try:
                k = int(input("Nhập số đỉnh đa giác k (>= 3): ").strip())
                dinh = [
                    _phan_tich_chuoi_diem(input(f"  Đỉnh {i} (x y): ").strip(), 2)
                    for i in range(1, k + 1)
                ]
                p = _phan_tich_chuoi_diem(input("Nhập điểm p cần chiếu (x y): ").strip(), 2)
                kq = project_onto_polygon(p, dinh)
                print(f"\n  Hình chiếu : {_dinh_dang_vector(np.array(kq['x_chieu']))}")
                print(f"  Khoảng cách: {_dinh_dang_so(kq['khoang_cach'])} | Trong đa giác: {kq['nam_trong_da_dien']}")
            except ValueError as loi:
                print(f"Lỗi đầu vào: {loi}")
        else:
            print("Lựa chọn không hợp lệ, vui lòng chọn lại.")


if __name__ == "__main__":
    try:
        chay_menu_terminal()
    except (KeyboardInterrupt, EOFError):
        print("\nĐã thoát menu QP.")
