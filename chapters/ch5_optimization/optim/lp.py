"""Quy hoạch tuyến tính (LP): giải bằng `scipy.optimize.linprog` (có nhánh CVXOPT)
và kiểm tra tính khả thi số học `check_feasible`.

Cơ sở toán học:
    Dạng bài toán Quy hoạch tuyến tính tổng quát:
        min_x  c^T x
        s.t.   A_ub * x <= b_ub   (ràng buộc bất đẳng thức)
               A_eq * x =  b_eq   (ràng buộc đẳng thức)
               l <= x <= u        (cận dưới và cận trên của biến)

    Điều kiện khả thi số học với dung sai tol (mặc định 1e-7):
        - max(A_ub * x - b_ub) <= tol
        - ||A_eq * x - b_eq||_inf <= tol
        - min(x - l) >= -tol  và  max(x - u) <= tol

Giới hạn:
    - CVXOPT là thư viện tuỳ chọn; nếu môi trường chưa cài `cvxopt`, nhánh
      `solver="cvxopt"` sẽ tự động dự phòng sang `scipy` (HiGHS) và ghi cảnh báo.
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Any, Sequence

import numpy as np
from numpy.typing import ArrayLike
from scipy.optimize import linprog

if __name__ == "__main__" and __package__ is None:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from optim.logger import get_logger, log_experiment
from optim.test_functions import (
    _dinh_dang_ma_tran,
    _dinh_dang_so,
    _dinh_dang_vector,
    _phan_tich_chuoi_diem,
)

_logger = get_logger("lp")


def _chuan_hoa_can(
    bounds: Sequence[tuple[float | None, float | None]] | tuple[float | None, float | None] | None,
    so_bien: int,
) -> list[tuple[float | None, float | None]]:
    """Chuẩn hoá tham số `bounds` thành danh sách độ dài `so_bien`."""
    if bounds is None:
        return [(0.0, None)] * so_bien
    if (
        isinstance(bounds, tuple)
        and len(bounds) == 2
        and (bounds[0] is None or isinstance(bounds[0], (int, float, np.number)))
        and (bounds[1] is None or isinstance(bounds[1], (int, float, np.number)))
    ):
        lo = None if bounds[0] is None else float(bounds[0])
        hi = None if bounds[1] is None else float(bounds[1])
        return [(lo, hi)] * so_bien
    danh_sach = list(bounds)
    if len(danh_sach) != so_bien:
        raise ValueError(
            f"Số lượng cận biến ({len(danh_sach)}) không khớp số biến ({so_bien})."
        )
    ket_qua: list[tuple[float | None, float | None]] = []
    for lo, hi in danh_sach:
        lo_f = None if lo is None else float(lo)
        hi_f = None if hi is None else float(hi)
        if lo_f is not None and hi_f is not None and lo_f > hi_f:
            raise ValueError(f"Cận dưới ({lo_f}) lớn hơn cận trên ({hi_f}).")
        ket_qua.append((lo_f, hi_f))
    return ket_qua


def drop_redundant_rows(
    ma_tran_a: ArrayLike,
    vector_b: ArrayLike,
    tol: float = 1e-10,
) -> tuple[np.ndarray, np.ndarray, list[int]]:
    """Loại bỏ các hàng phụ thuộc tuyến tính trong hệ đẳng thức A x = b (cho CVXOPT).

    Đầu vào:
        ma_tran_a: Ma trận hệ số đẳng thức shape (m, n).
        vector_b: Vector vế phải shape (m,).
        tol: Ngưỡng kiểm tra độc lập tuyến tính và tính nhất quán của hệ.

    Đầu ra:
        (A_rut_gon, b_rut_gon, chi_so_giu_lai)
    Ngoại lệ:
        ValueError nếu một hàng phụ thuộc tuyến tính nhưng mâu thuẫn về vế phải b.
    """
    a = np.asarray(ma_tran_a, dtype=float)
    b = np.asarray(vector_b, dtype=float).reshape(-1)
    if a.ndim != 2:
        raise ValueError(f"A_eq phải là ma trận 2D, nhận được shape {a.shape}.")
    if a.shape[0] != b.shape[0]:
        raise ValueError(
            f"Số hàng của A_eq ({a.shape[0]}) không khớp độ dài b_eq ({b.shape[0]})."
        )
    if a.shape[0] == 0:
        return a, b, []

    chi_so_giu: list[int] = []
    for i in range(a.shape[0]):
        hang = a[i : i + 1, :]
        if not chi_so_giu:
            if np.linalg.norm(hang) > tol:
                chi_so_giu.append(i)
            elif abs(b[i]) > tol:
                raise ValueError(f"Hàng đẳng thức {i} là 0*x = {b[i]} != 0 (vô nghiệm).")
            continue

        a_hien_tai = a[chi_so_giu, :]
        hang_moi = np.vstack([a_hien_tai, hang])
        if np.linalg.matrix_rank(hang_moi, tol=tol) > len(chi_so_giu):
            chi_so_giu.append(i)
        else:
            # Kiểm tra tính nhất quán: tìm hệ số tổ hợp tuyến tính alpha sao cho A_hien_tai^T alpha = hang^T
            alpha, _, _, _ = np.linalg.lstsq(a_hien_tai.T, hang.T, rcond=None)
            b_du_doan = float((a_hien_tai @ a_hien_tai.T).shape[0] and np.dot(alpha.ravel(), b[chi_so_giu]))
            if abs(b_du_doan - b[i]) > 1e-7:
                raise ValueError(
                    f"Ràng buộc đẳng thức hàng {i} phụ thuộc tuyến tính nhưng mâu thuẫn vế phải."
                )

    return a[chi_so_giu, :], b[chi_so_giu], chi_so_giu


def check_feasible(
    x: ArrayLike,
    A_ub: ArrayLike | None = None,
    b_ub: ArrayLike | None = None,
    A_eq: ArrayLike | None = None,
    b_eq: ArrayLike | None = None,
    bounds: Sequence[tuple[float | None, float | None]] | tuple[float | None, float | None] | None = (0.0, None),
    tol: float = 1e-7,
) -> dict[str, Any]:
    """Kiểm tra tính khả thi số học của nghiệm x với dung sai `tol`.

    Kiểm tra:
        - max(A_ub @ x - b_ub) <= tol
        - ||A_eq @ x - b_eq||_inf <= tol
        - min(x - l) >= -tol và max(x - u) <= tol

    Đầu ra:
        Từ điển JSON-serializable gồm `kha_thi`, các giá trị vi phạm và chi tiết.
    """
    vec_x = np.asarray(x, dtype=float).reshape(-1)
    n = vec_x.shape[0]
    chi_tiet: list[str] = []

    vi_pham_ub_max = 0.0
    if A_ub is not None and b_ub is not None:
        a_ub = np.asarray(A_ub, dtype=float)
        b_ub_vec = np.asarray(b_ub, dtype=float).reshape(-1)
        if a_ub.shape != (b_ub_vec.shape[0], n):
            raise ValueError(
                f"Kích thước A_ub {a_ub.shape} không khớp b_ub {b_ub_vec.shape} và x ({n},)."
            )
        if a_ub.shape[0] > 0:
            du_ub = a_ub @ vec_x - b_ub_vec
            vi_pham_ub_max = float(np.max(du_ub))
            if vi_pham_ub_max > tol:
                chi_tiet.append(
                    f"Vi phạm bất đẳng thức A_ub x <= b_ub: max(Ax - b) = {vi_pham_ub_max:.3e} > {tol:.1e}"
                )

    vi_pham_eq_max = 0.0
    if A_eq is not None and b_eq is not None:
        a_eq = np.asarray(A_eq, dtype=float)
        b_eq_vec = np.asarray(b_eq, dtype=float).reshape(-1)
        if a_eq.shape != (b_eq_vec.shape[0], n):
            raise ValueError(
                f"Kích thước A_eq {a_eq.shape} không khớp b_eq {b_eq_vec.shape} và x ({n},)."
            )
        if a_eq.shape[0] > 0:
            du_eq = np.abs(a_eq @ vec_x - b_eq_vec)
            vi_pham_eq_max = float(np.max(du_eq))
            if vi_pham_eq_max > tol:
                chi_tiet.append(
                    f"Vi phạm đẳng thức A_eq x = b_eq: ||Ax - b||_inf = {vi_pham_eq_max:.3e} > {tol:.1e}"
                )

    can_chuan = _chuan_hoa_can(bounds, n)
    vi_pham_can_duoi = 0.0
    vi_pham_can_tren = 0.0
    for i, (lo, hi) in enumerate(can_chuan):
        if lo is not None and vec_x[i] - lo < -tol:
            do_lech = float(lo - vec_x[i])
            vi_pham_can_duoi = max(vi_pham_can_duoi, do_lech)
            chi_tiet.append(f"Biến x[{i}] = {vec_x[i]:.6g} < cận dưới {lo} (lệch {do_lech:.3e})")
        if hi is not None and vec_x[i] - hi > tol:
            do_lech = float(vec_x[i] - hi)
            vi_pham_can_tren = max(vi_pham_can_tren, do_lech)
            chi_tiet.append(f"Biến x[{i}] = {vec_x[i]:.6g} > cận trên {hi} (lệch {do_lech:.3e})")

    vi_pham_lon_nhat = max(
        max(0.0, vi_pham_ub_max),
        vi_pham_eq_max,
        vi_pham_can_duoi,
        vi_pham_can_tren,
    )
    kha_thi = len(chi_tiet) == 0
    return {
        "kha_thi": kha_thi,
        "tol": float(tol),
        "vi_pham_ub_max": vi_pham_ub_max,
        "vi_pham_eq_max": vi_pham_eq_max,
        "vi_pham_can_duoi": vi_pham_can_duoi,
        "vi_pham_can_tren": vi_pham_can_tren,
        "vi_pham_lon_nhat": float(vi_pham_lon_nhat),
        "chi_tiet_vi_pham": chi_tiet,
    }


def _giai_bang_cvxopt(
    c: np.ndarray,
    A_ub: np.ndarray | None,
    b_ub: np.ndarray | None,
    A_eq: np.ndarray | None,
    b_eq: np.ndarray | None,
    can_chuan: list[tuple[float | None, float | None]],
) -> tuple[bool, np.ndarray | None, str]:
    """Nhánh giải LP bằng CVXOPT (ép kiểu 'd' và loại hàng đẳng thức phụ thuộc)."""
    import cvxopt  # type: ignore

    cvxopt.solvers.options["show_progress"] = False
    cvxopt.solvers.options["abstol"] = 1e-10
    cvxopt.solvers.options["reltol"] = 1e-10
    cvxopt.solvers.options["feastol"] = 1e-10
    n = c.shape[0]
    cac_hang_g: list[np.ndarray] = []
    cac_gia_tri_h: list[np.ndarray] = []

    if A_ub is not None and b_ub is not None and A_ub.shape[0] > 0:
        cac_hang_g.append(A_ub)
        cac_gia_tri_h.append(b_ub)

    for i, (lo, hi) in enumerate(can_chuan):
        if lo is not None:
            hang = np.zeros((1, n), dtype=float)
            hang[0, i] = -1.0
            cac_hang_g.append(hang)
            cac_gia_tri_h.append(np.array([-lo], dtype=float))
        if hi is not None:
            hang = np.zeros((1, n), dtype=float)
            hang[0, i] = 1.0
            cac_hang_g.append(hang)
            cac_gia_tri_h.append(np.array([hi], dtype=float))

    if not cac_hang_g:
        g_mat = np.zeros((0, n), dtype=float)
        h_vec = np.zeros((0,), dtype=float)
    else:
        g_mat = np.vstack(cac_hang_g)
        h_vec = np.concatenate(cac_gia_tri_h)

    c_cvx = cvxopt.matrix(c, (n, 1), "d")
    g_cvx = cvxopt.matrix(g_mat, g_mat.shape, "d")
    h_cvx = cvxopt.matrix(h_vec, (h_vec.shape[0], 1), "d")

    if A_eq is not None and b_eq is not None and A_eq.shape[0] > 0:
        a_rut, b_rut, _ = drop_redundant_rows(A_eq, b_eq)
        a_cvx = cvxopt.matrix(a_rut, a_rut.shape, "d") if a_rut.shape[0] > 0 else None
        b_cvx = cvxopt.matrix(b_rut, (b_rut.shape[0], 1), "d") if a_rut.shape[0] > 0 else None
    else:
        a_cvx = None
        b_cvx = None

    ket_qua = cvxopt.solvers.lp(c_cvx, g_cvx, h_cvx, A=a_cvx, b=b_cvx)
    trang_thai = str(ket_qua.get("status", "unknown"))
    if trang_thai != "optimal" or ket_qua.get("x") is None:
        return False, None, f"CVXOPT không tìm thấy nghiệm tối ưu (status={trang_thai})."
    x_nghiem = np.array(ket_qua["x"], dtype=float).reshape(-1)
    return True, x_nghiem, "CVXOPT giải thành công (optimal)."


def solve_lp(
    c: ArrayLike,
    A_ub: ArrayLike | None = None,
    b_ub: ArrayLike | None = None,
    A_eq: ArrayLike | None = None,
    b_eq: ArrayLike | None = None,
    bounds: Sequence[tuple[float | None, float | None]] | tuple[float | None, float | None] | None = (0.0, None),
    solver: str = "scipy",
    tol: float = 1e-7,
) -> dict[str, Any]:
    """Giải bài toán Quy hoạch tuyến tính min c^T x và kiểm tra khả thi bằng `check_feasible`.

    Đầu vào:
        c: Vector hệ số hàm mục tiêu shape (n,).
        A_ub, b_ub: Ràng buộc bất đẳng thức A_ub x <= b_ub.
        A_eq, b_eq: Ràng buộc đẳng thức A_eq x = b_eq.
        bounds: Cận dưới/trên của biến (mặc định `(0.0, None)`, tức x >= 0).
        solver: `'scipy'` (mặc định, HiGHS) hoặc `'cvxopt'` (có dự phòng sang `scipy`
            nếu môi trường chưa cài `cvxopt`).
        tol: Dung sai kiểm tra khả thi `check_feasible` (mặc định 1e-7).

    Đầu ra:
        Từ điển JSON-serializable gồm `thanh_cong`, `x`, `gia_tri_toi_uu`,
        `kiem_tra_kha_thi`, `cac_buoc` và thông tin solver.
    """
    c_vec = np.asarray(c, dtype=float).reshape(-1)
    n = c_vec.shape[0]
    if n == 0:
        raise ValueError("Vector mục tiêu `c` không được rỗng.")

    a_ub = None if A_ub is None else np.asarray(A_ub, dtype=float)
    b_ub_vec = None if b_ub is None else np.asarray(b_ub, dtype=float).reshape(-1)
    a_eq = None if A_eq is None else np.asarray(A_eq, dtype=float)
    b_eq_vec = None if b_eq is None else np.asarray(b_eq, dtype=float).reshape(-1)
    can_chuan = _chuan_hoa_can(bounds, n)

    if (a_ub is None) != (b_ub_vec is None):
        raise ValueError("Cần truyền đủ cả `A_ub` và `b_ub`.")
    if (a_eq is None) != (b_eq_vec is None):
        raise ValueError("Cần truyền đủ cả `A_eq` và `b_eq`.")

    cac_buoc: list[dict[str, Any]] = [
        {
            "buoc": 1,
            "ten": "chuan_hoa_bai_toan",
            "so_bien": n,
            "so_rang_buoc_ub": 0 if a_ub is None else int(a_ub.shape[0]),
            "so_rang_buoc_eq": 0 if a_eq is None else int(a_eq.shape[0]),
        }
    ]

    _logger.info(
        "Bắt đầu giải LP: n=%d, m_ub=%d, m_eq=%d, solver=%s",
        n,
        cac_buoc[0]["so_rang_buoc_ub"],
        cac_buoc[0]["so_rang_buoc_eq"],
        solver,
    )

    solver_su_dung = solver
    ly_do_du_phong = ""
    thanh_cong_solver = False
    x_nghiem: np.ndarray | None = None
    thong_bao = ""

    if solver == "cvxopt":
        try:
            thanh_cong_solver, x_nghiem, thong_bao = _giai_bang_cvxopt(
                c_vec, a_ub, b_ub_vec, a_eq, b_eq_vec, can_chuan
            )
        except ImportError:
            solver_su_dung = "scipy_du_phong"
            ly_do_du_phong = "Môi trường chưa cài cvxopt, tự động chuyển sang scipy (HiGHS)."
            _logger.warning(ly_do_du_phong)
    elif solver != "scipy":
        raise ValueError(f"Solver '{solver}' không được hỗ trợ (chọn 'scipy' hoặc 'cvxopt').")

    if solver_su_dung in ("scipy", "scipy_du_phong"):
        res = linprog(
            c=c_vec,
            A_ub=a_ub,
            b_ub=b_ub_vec,
            A_eq=a_eq,
            b_eq=b_eq_vec,
            bounds=can_chuan,
            method="highs",
        )
        thanh_cong_solver = bool(res.success and res.x is not None)
        x_nghiem = None if res.x is None else np.asarray(res.x, dtype=float)
        thong_bao = str(res.message)

    cac_buoc.append(
        {
            "buoc": 2,
            "ten": "giai_lp",
            "solver_su_dung": solver_su_dung,
            "thanh_cong_solver": thanh_cong_solver,
            "thong_bao": thong_bao,
        }
    )

    kiem_tra_kt: dict[str, Any] | None = None
    gia_tri_toi_uu: float | None = None
    thanh_cong = False

    if thanh_cong_solver and x_nghiem is not None:
        kiem_tra_kt = check_feasible(
            x_nghiem,
            A_ub=a_ub,
            b_ub=b_ub_vec,
            A_eq=a_eq,
            b_eq=b_eq_vec,
            bounds=can_chuan,
            tol=tol,
        )
        gia_tri_toi_uu = float(np.dot(c_vec, x_nghiem))
        thanh_cong = bool(kiem_tra_kt["kha_thi"])
        cac_buoc.append(
            {
                "buoc": 3,
                "ten": "kiem_tra_kha_thi",
                "kha_thi": kiem_tra_kt["kha_thi"],
                "vi_pham_lon_nhat": kiem_tra_kt["vi_pham_lon_nhat"],
            }
        )
        _logger.info(
            "Giải LP xong (%s): thanh_cong=%s, f*=%s, x=%s, kha_thi=%s (max_vi_pham=%.2e)",
            solver_su_dung,
            thanh_cong,
            _dinh_dang_so(gia_tri_toi_uu),
            _dinh_dang_vector(x_nghiem),
            kiem_tra_kt["kha_thi"],
            kiem_tra_kt["vi_pham_lon_nhat"],
        )
    else:
        _logger.warning("Giải LP thất bại (%s): %s", solver_su_dung, thong_bao)

    return {
        "bai_toan": "quy_hoach_tuyen_tinh",
        "thanh_cong": thanh_cong,
        "solver_yeu_cau": solver,
        "solver_su_dung": solver_su_dung,
        "ly_do_du_phong": ly_do_du_phong,
        "thong_bao": thong_bao,
        "x": None if x_nghiem is None else [float(v) for v in x_nghiem],
        "gia_tri_toi_uu": gia_tri_toi_uu,
        "kiem_tra_kha_thi": kiem_tra_kt,
        "cac_buoc": cac_buoc,
        "gioi_han": (
            "Nhánh CVXOPT là tuỳ chọn; nếu thiếu thư viện `cvxopt`, hệ thống tự "
            "dùng `scipy.optimize.linprog` (HiGHS) thay thế."
        ),
    }


def to_standard_form(
    c: ArrayLike,
    A_ub: ArrayLike | None = None,
    b_ub: ArrayLike | None = None,
    A_eq: ArrayLike | None = None,
    b_eq: ArrayLike | None = None,
    bounds: Sequence[tuple[float | None, float | None]] | tuple[float | None, float | None] | None = (0.0, None),
) -> dict[str, Any]:
    """Chuyển bài toán LP tổng quát về dạng chuẩn: min c_std^T z + const, A_std z = b_std, z >= 0.

    Xử lý:
        - Biến có cận dưới hữu hạn l_j: đặt y_j = x_j - l_j >= 0 (nếu có cả u_j thì thêm y_j <= u_j - l_j).
        - Biến chỉ có cận trên u_j: đặt y_j = u_j - x_j >= 0.
        - Biến tự do (None, None): tách x_j = x_j^+ - x_j^- với x_j^+, x_j^- >= 0.
        - Ràng buộc bất đẳng thức A_ub x <= b_ub: thêm biến bù s_k >= 0 để thành A_ub x + s = b_ub.

    Đầu ra:
        Từ điển JSON-serializable gồm `c_std`, `A_std` (khối chữ nhật), `b_std`,
        `hang_so_muc_tieu`, `ten_bien_chuan`, `so_bien_bu`, `so_bien_tu_do`,
        `anh_xa_bien` (để khôi phục x từ z) và `cac_buoc`.
    """
    c_vec = np.asarray(c, dtype=float).reshape(-1)
    n = c_vec.shape[0]
    if n == 0:
        raise ValueError("Vector mục tiêu `c` không được rỗng.")

    a_ub = np.zeros((0, n), dtype=float) if A_ub is None else np.asarray(A_ub, dtype=float)
    b_ub_vec = np.zeros((0,), dtype=float) if b_ub is None else np.asarray(b_ub, dtype=float).reshape(-1)
    a_eq = np.zeros((0, n), dtype=float) if A_eq is None else np.asarray(A_eq, dtype=float)
    b_eq_vec = np.zeros((0,), dtype=float) if b_eq is None else np.asarray(b_eq, dtype=float).reshape(-1)
    can_chuan = _chuan_hoa_can(bounds, n)

    if a_ub.shape != (b_ub_vec.shape[0], n):
        raise ValueError(f"Kích thước A_ub {a_ub.shape} không khớp b_ub {b_ub_vec.shape} và n={n}.")
    if a_eq.shape != (b_eq_vec.shape[0], n):
        raise ValueError(f"Kích thước A_eq {a_eq.shape} không khớp b_eq {b_eq_vec.shape} và n={n}.")

    # Bước 1: Xử lý cận biến và tách biến tự do
    cac_cot_ub: list[np.ndarray] = []
    cac_cot_eq: list[np.ndarray] = []
    cac_c_moi: list[float] = []
    ten_bien_chuan: list[str] = []
    anh_xa_bien: list[dict[str, Any]] = []
    hang_so_muc_tieu = 0.0
    b_ub_moi = b_ub_vec.copy()
    b_eq_moi = b_eq_vec.copy()

    rang_buoc_can_tren: list[tuple[int, float]] = []
    so_bien_tu_do = 0

    for j, (lo, hi) in enumerate(can_chuan):
        col_ub = a_ub[:, j]
        col_eq = a_eq[:, j]
        if lo is not None:
            # x_j = y_j + lo, y_j >= 0
            idx_moi = len(cac_c_moi)
            cac_cot_ub.append(col_ub)
            cac_cot_eq.append(col_eq)
            cac_c_moi.append(float(c_vec[j]))
            ten_bien_chuan.append(f"x{j + 1}" if lo == 0.0 else f"y{j + 1} (x{j + 1} - {_dinh_dang_so(lo)})")
            anh_xa_bien.append({"goc": j, "kieu": "dich_can_duoi", "lo": lo, "chi_so": [idx_moi]})
            if lo != 0.0:
                hang_so_muc_tieu += float(c_vec[j] * lo)
                b_ub_moi = b_ub_moi - col_ub * lo
                b_eq_moi = b_eq_moi - col_eq * lo
            if hi is not None:
                rang_buoc_can_tren.append((idx_moi, float(hi - lo)))
        elif hi is not None:
            # x_j = hi - y_j, y_j >= 0
            idx_moi = len(cac_c_moi)
            cac_cot_ub.append(-col_ub)
            cac_cot_eq.append(-col_eq)
            cac_c_moi.append(float(-c_vec[j]))
            ten_bien_chuan.append(f"y{j + 1} ({_dinh_dang_so(hi)} - x{j + 1})")
            anh_xa_bien.append({"goc": j, "kieu": "dao_can_tren", "hi": hi, "chi_so": [idx_moi]})
            hang_so_muc_tieu += float(c_vec[j] * hi)
            b_ub_moi = b_ub_moi - col_ub * hi
            b_eq_moi = b_eq_moi - col_eq * hi
        else:
            # Biến tự do: x_j = x_j^+ - x_j^-, cả hai >= 0
            so_bien_tu_do += 1
            idx_duong = len(cac_c_moi)
            cac_cot_ub.append(col_ub)
            cac_cot_eq.append(col_eq)
            cac_c_moi.append(float(c_vec[j]))
            ten_bien_chuan.append(f"x{j + 1}+")

            idx_am = len(cac_c_moi)
            cac_cot_ub.append(-col_ub)
            cac_cot_eq.append(-col_eq)
            cac_c_moi.append(float(-c_vec[j]))
            ten_bien_chuan.append(f"x{j + 1}-")

            anh_xa_bien.append({"goc": j, "kieu": "tu_do", "chi_so": [idx_duong, idx_am]})

    n_y = len(cac_c_moi)
    a_ub_y = np.column_stack(cac_cot_ub) if a_ub.shape[0] > 0 else np.zeros((0, n_y), dtype=float)
    a_eq_y = np.column_stack(cac_cot_eq) if a_eq.shape[0] > 0 else np.zeros((0, n_y), dtype=float)

    # Bổ sung ràng buộc y_j <= hi - lo nếu biến bị chặn 2 đầu
    if rang_buoc_can_tren:
        a_them = np.zeros((len(rang_buoc_can_tren), n_y), dtype=float)
        b_them = np.zeros((len(rang_buoc_can_tren),), dtype=float)
        for r_idx, (col_idx, rhs_val) in enumerate(rang_buoc_can_tren):
            a_them[r_idx, col_idx] = 1.0
            b_them[r_idx] = rhs_val
        a_ub_y = np.vstack([a_ub_y, a_them])
        b_ub_moi = np.concatenate([b_ub_moi, b_them])

    # Bước 2: Thêm biến bù s >= 0 cho toàn bộ hàng bất đẳng thức
    so_bien_bu = int(a_ub_y.shape[0])
    m_eq_goc = int(a_eq_y.shape[0])
    n_tong = n_y + so_bien_bu
    m_tong = m_eq_goc + so_bien_bu

    a_std = np.zeros((m_tong, n_tong), dtype=float)
    b_std = np.zeros((m_tong,), dtype=float)
    c_std = np.zeros((n_tong,), dtype=float)
    c_std[:n_y] = np.array(cac_c_moi, dtype=float)

    if m_eq_goc > 0:
        a_std[:m_eq_goc, :n_y] = a_eq_y
        b_std[:m_eq_goc] = b_eq_moi
    if so_bien_bu > 0:
        a_std[m_eq_goc:, :n_y] = a_ub_y
        a_std[m_eq_goc:, n_y:] = np.eye(so_bien_bu, dtype=float)
        b_std[m_eq_goc:] = b_ub_moi
        for k in range(so_bien_bu):
            ten_bien_chuan.append(f"s{k + 1} (biến bù)")

    _logger.info(
        "Chuyển về dạng chuẩn Az=b, z>=0: %d biến gốc -> %d biến chuẩn (biến tự do tách=%d, biến bù=%d), %d ràng buộc.",
        n,
        n_tong,
        so_bien_tu_do,
        so_bien_bu,
        m_tong,
    )
    if m_tong > 0:
        _logger.info("Ma trận dạng chuẩn A_std (%dx%d):\n%s", m_tong, n_tong, _dinh_dang_ma_tran(a_std))

    cac_buoc = [
        {
            "buoc": 1,
            "tieu_de": "Xử lý cận biến và tách biến tự do",
            "so_bien_goc": n,
            "so_bien_tu_do": so_bien_tu_do,
            "so_bien_sau_xu_ly_can": n_y,
            "hang_so_muc_tieu": float(hang_so_muc_tieu),
        },
        {
            "buoc": 2,
            "tieu_de": "Thêm biến bù cho ràng buộc bất đẳng thức",
            "so_bien_bu": so_bien_bu,
            "ten_bien_chuan": ten_bien_chuan,
        },
        {
            "buoc": 3,
            "tieu_de": "Ma trận dạng chuẩn A_std z = b_std, z >= 0",
            "c_std": [float(v) for v in c_std],
            "A_std": [[float(v) for v in hang] for hang in a_std],
            "b_std": [float(v) for v in b_std],
        },
    ]

    return {
        "bai_toan": "chuyen_dang_chuan_lp",
        "so_bien_goc": n,
        "so_bien_chuan": n_tong,
        "so_rang_buoc_chuan": m_tong,
        "so_bien_bu": so_bien_bu,
        "so_bien_tu_do": so_bien_tu_do,
        "hang_so_muc_tieu": float(hang_so_muc_tieu),
        "ten_bien_chuan": ten_bien_chuan,
        "c_std": [float(v) for v in c_std],
        "A_std": [[float(v) for v in hang] for hang in a_std],
        "b_std": [float(v) for v in b_std],
        "anh_xa_bien": anh_xa_bien,
        "cac_buoc": cac_buoc,
    }


def recover_from_standard(z: ArrayLike, thong_tin_chuan: dict[str, Any]) -> list[float]:
    """Khôi phục nghiệm x của bài toán gốc từ nghiệm z >= 0 của dạng chuẩn."""
    z_vec = np.asarray(z, dtype=float).reshape(-1)
    x_goc = [0.0] * int(thong_tin_chuan["so_bien_goc"])
    for muc in thong_tin_chuan["anh_xa_bien"]:
        j = int(muc["goc"])
        kieu = muc["kieu"]
        chi_so = muc["chi_so"]
        if kieu == "dich_can_duoi":
            x_goc[j] = float(z_vec[chi_so[0]] + muc["lo"])
        elif kieu == "dao_can_tren":
            x_goc[j] = float(muc["hi"] - z_vec[chi_so[0]])
        elif kieu == "tu_do":
            x_goc[j] = float(z_vec[chi_so[0]] - z_vec[chi_so[1]])
    return x_goc


def _in_ket_qua_lp(ket_qua: dict[str, Any]) -> None:
    """In kết quả LP ra terminal (hỗ trợ phân số)."""
    print(f"\n--- KẾT QUẢ QUY HOẠCH TUYẾN TÍNH ({ket_qua['solver_su_dung']}) ---")
    print(f"  Thành công  : {ket_qua['thanh_cong']}")
    print(f"  Thông báo   : {ket_qua['thong_bao']}")
    if ket_qua["x"] is not None:
        print(f"  Nghiệm x*   : {_dinh_dang_vector(np.array(ket_qua['x']))}")
        print(f"  Giá trị c^T x*: {_dinh_dang_so(ket_qua['gia_tri_toi_uu'])}")
    if ket_qua["kiem_tra_kha_thi"] is not None:
        kt = ket_qua["kiem_tra_kha_thi"]
        print(f"  Khả thi     : {kt['kha_thi']} (vi phạm max = {kt['vi_pham_lon_nhat']:.2e})")


def chay_menu_terminal() -> None:
    """Menu 2 chế độ: (1) Test nhanh bài toán LP mẫu, (2) Người dùng tự nhập bài toán LP."""
    while True:
        print("\n=== MENU QUY HOẠCH TUYẾN TÍNH (LP) ===")
        print("1. Test nhanh bài toán LP mẫu (min -3x1 - 5x2, 3 ràng buộc <=, x >= 0)")
        print("2. Tự nhập bài toán LP (hỗ trợ phân số)")
        print("0. Thoát")
        chon = input("Chọn chế độ (0-2): ").strip()
        if chon == "0":
            print("Đã thoát menu LP.")
            break
        if chon == "1":
            c = np.array([-3.0, -5.0])
            a_ub = np.array([[1.0, 0.0], [0.0, 2.0], [3.0, 2.0]])
            b_ub = np.array([4.0, 12.0, 18.0])
            print("\nMa trận ràng buộc A_ub (3x2):")
            print(_dinh_dang_ma_tran(a_ub))
            kq = solve_lp(c, A_ub=a_ub, b_ub=b_ub, bounds=(0.0, None), solver="scipy")
            log_experiment(
                "lp_quick_test",
                {"n": 2, "m_ub": 3},
                {"thanh_cong": kq["thanh_cong"], "gia_tri_toi_uu": kq["gia_tri_toi_uu"], "x": kq["x"]},
            )
            _in_ket_qua_lp(kq)
        elif chon == "2":
            try:
                n = int(input("Nhập số biến n: ").strip())
                c = _phan_tich_chuoi_diem(input(f"Nhập vector c ({n} số): ").strip(), n)
                m_ub = int(input("Nhập số ràng buộc bất đẳng thức (A_ub x <= b_ub, nhập 0 nếu không có): ").strip())
                a_ub = b_ub = None
                if m_ub > 0:
                    hang_ub = []
                    gia_tri_b_ub = []
                    for i in range(1, m_ub + 1):
                        hang_ub.append(_phan_tich_chuoi_diem(input(f"  Dòng {i} của A_ub ({n} số): ").strip(), n))
                        gia_tri_b_ub.append(float(_phan_tich_chuoi_diem(input(f"  b_ub[{i}]: ").strip(), 1)[0]))
                    a_ub = np.vstack(hang_ub)
                    b_ub = np.array(gia_tri_b_ub, dtype=float)
                m_eq = int(input("Nhập số ràng buộc đẳng thức (A_eq x = b_eq, nhập 0 nếu không có): ").strip())
                a_eq = b_eq = None
                if m_eq > 0:
                    hang_eq = []
                    gia_tri_b_eq = []
                    for i in range(1, m_eq + 1):
                        hang_eq.append(_phan_tich_chuoi_diem(input(f"  Dòng {i} của A_eq ({n} số): ").strip(), n))
                        gia_tri_b_eq.append(float(_phan_tich_chuoi_diem(input(f"  b_eq[{i}]: ").strip(), 1)[0]))
                    a_eq = np.vstack(hang_eq)
                    b_eq = np.array(gia_tri_b_eq, dtype=float)
                kq = solve_lp(c, A_ub=a_ub, b_ub=b_ub, A_eq=a_eq, b_eq=b_eq)
                _in_ket_qua_lp(kq)
            except ValueError as loi:
                print(f"Lỗi đầu vào: {loi}")
        else:
            print("Lựa chọn không hợp lệ, vui lòng chọn lại.")


if __name__ == "__main__":
    try:
        chay_menu_terminal()
    except (KeyboardInterrupt, EOFError):
        print("\nĐã thoát menu LP.")
