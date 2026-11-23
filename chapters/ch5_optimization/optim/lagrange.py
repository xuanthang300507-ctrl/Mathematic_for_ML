"""Phương pháp nhân tử Lagrange – Giải tích (SymPy) và Giải số (Newton trên hệ KKT).

Cơ sở toán học (quy ước AI_RULES.md: L = f + lambda^T h):
    1. Bài toán tối ưu có ràng buộc đẳng thức:
        min_x  f(x)   s.t.   h_i(x) = 0  (i = 1, ..., m)
       L(x, lambda) = f(x) + lambda^T h(x).

    2. Hệ phi tuyến KKT dạng F(x, lambda) = 0:
        F(x, lambda) = [ nabla f(x) + J_h(x)^T lambda ;  h(x) ] = 0

    3. Hệ tuyến tính Newton cho bước nhảy (Delta x, Delta lambda):
        [ nabla^2_{xx} L    J_h(x)^T ] [ Delta x      ] = - [ nabla f(x) + J_h(x)^T lambda ]
        [ J_h(x)            0        ] [ Delta lambda ]     [ h(x)                         ]
       (Giải bằng `np.linalg.solve`, không dùng `inv`.)

Giới hạn:
    - Phần giải tích SymPy có thể không tìm được nghiệm đóng với hệ phi tuyến phức tạp.
    - Newton trên hệ KKT cần điểm khởi tạo đủ gần nghiệm và ma trận KKT không suy biến.
"""
from __future__ import annotations

import sys
import time
from pathlib import Path
from typing import Any, Callable, Sequence

import numpy as np
from numpy.typing import ArrayLike
import sympy as sp

if __name__ == "__main__" and __package__ is None:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from optim.logger import get_logger, log_experiment
from optim.test_functions import _dinh_dang_ma_tran, _dinh_dang_so, _dinh_dang_vector

_logger = get_logger("lagrange")


def _chuan_hoa_rang_buoc(expr_hoac_chuoi: sp.Expr | str, locals_map: dict[str, sp.Symbol]) -> sp.Expr:
    """Chuyển ràng buộc (hỗ trợ cả dạng 'x + y = 1' hoặc 'x + y - 1') thành biểu thức h(x) = 0."""
    if isinstance(expr_hoac_chuoi, sp.Expr):
        return expr_hoac_chuoi
    chuoi = str(expr_hoac_chuoi).strip()
    if "=" in chuoi:
        cac_ve = chuoi.split("=")
        if len(cac_ve) != 2:
            raise ValueError(f"Ràng buộc đẳng thức không hợp lệ: '{chuoi}'.")
        ve_trai = sp.sympify(cac_ve[0], locals=locals_map)
        ve_phai = sp.sympify(cac_ve[1], locals=locals_map)
        return sp.simplify(ve_trai - ve_phai)
    return sp.sympify(chuoi, locals=locals_map)


def solve_lagrange_symbolic(
    f_expr: sp.Expr | str,
    constraints: Sequence[sp.Expr | str],
    vars_list: Sequence[sp.Symbol | str] | None = None,
) -> dict[str, Any]:
    """Giải bài toán tối ưu có ràng buộc đẳng thức bằng nhân tử Lagrange (SymPy).

    Đầu vào:
        f_expr: Biểu thức hàm mục tiêu f(x) (SymPy Expr hoặc chuỗi).
        constraints: Danh sách ràng buộc đẳng thức h_i(x) = 0 (hỗ trợ chuỗi có dấu '=').
        vars_list: Danh sách biến quyết định x (nếu None sẽ tự suy ra từ biểu thức).

    Đầu ra:
        Từ điển JSON-serializable gồm hàm Lagrangian, từng đạo hàm riêng,
        nghiệm biểu tượng (phân số/căn thức), giá trị số thực và `cac_buoc` cho HTML.
    """
    if not constraints:
        raise ValueError("Cần ít nhất 1 ràng buộc đẳng thức h_i(x) = 0.")

    locals_map: dict[str, sp.Symbol] = {}
    x_syms: list[sp.Symbol] = []
    if vars_list is not None:
        for v in vars_list:
            sym = v if isinstance(v, sp.Symbol) else sp.Symbol(str(v).strip(), real=True)
            x_syms.append(sym)
            locals_map[sym.name] = sym

    f_sym = f_expr if isinstance(f_expr, sp.Expr) else sp.sympify(str(f_expr), locals=locals_map)
    h_syms = [_chuan_hoa_rang_buoc(c, locals_map) for c in constraints]

    if not x_syms:
        tat_ca_sym = set(f_sym.free_symbols)
        for h_s in h_syms:
            tat_ca_sym |= set(h_s.free_symbols)
        x_syms = sorted(tat_ca_sym, key=lambda s: s.name)

    m = len(h_syms)
    if m == 1:
        lam_syms = [sp.Symbol("lam", real=True)]
    else:
        lam_syms = [sp.Symbol(f"lam_{i + 1}", real=True) for i in range(m)]

    lagrangian = sp.expand(f_sym + sum(lam * h for lam, h in zip(lam_syms, h_syms)))

    dao_ham_x = [sp.diff(lagrangian, x_s) for x_s in x_syms]
    dao_ham_lam = [sp.diff(lagrangian, l_s) for l_s in lam_syms]
    he_pt = dao_ham_x + dao_ham_lam
    all_vars = x_syms + lam_syms

    _logger.info("=== BẮT ĐẦU GIẢI LAGRANGE GIẢI TÍCH (SYMPY) ===")
    _logger.info("Bước 1 - Hàm Lagrangian: L = %s", str(lagrangian))
    for s, dh in zip(all_vars, he_pt):
        _logger.info("Bước 2 - dL/d(%s) = %s = 0", s.name, str(dh))

    nghiem_raw = sp.solve(he_pt, all_vars, dict=True)
    cac_nghiem: list[dict[str, Any]] = []

    for sol in nghiem_raw:
        x_bieu_tuong = {x_s.name: str(sp.simplify(sol.get(x_s, x_s))) for x_s in x_syms}
        lam_bieu_tuong = {l_s.name: str(sp.simplify(sol.get(l_s, l_s))) for l_s in lam_syms}

        f_tai_nghiem = sp.simplify(f_sym.subs(sol))
        try:
            x_so = [float(sp.N(sol[x_s])) for x_s in x_syms]
            lam_so = [float(sp.N(sol[l_s])) for l_s in lam_syms]
            f_so = float(sp.N(f_tai_nghiem))
        except (TypeError, ValueError):
            x_so = []
            lam_so = []
            f_so = float("nan")

        cac_nghiem.append(
            {
                "x_bieu_tuong": x_bieu_tuong,
                "lambda_bieu_tuong": lam_bieu_tuong,
                "f_bieu_tuong": str(f_tai_nghiem),
                "x": x_so,
                "lambda": lam_so,
                "f": f_so,
            }
        )

    nghiem_chinh = cac_nghiem[0] if cac_nghiem else None
    if nghiem_chinh is not None:
        _logger.info(
            "Bước 3 - Nghiệm giải tích: x*=%s, lambda*=%s, f*=%s",
            nghiem_chinh["x_bieu_tuong"],
            nghiem_chinh["lambda_bieu_tuong"],
            nghiem_chinh["f_bieu_tuong"],
        )
    else:
        _logger.warning("SymPy không tìm thấy nghiệm dừng đóng cho hệ phương trình.")

    cac_buoc = [
        {
            "buoc": 1,
            "tieu_de": "Thiết lập hàm Lagrangian (L = f + lambda^T h)",
            "f": str(f_sym),
            "h": [str(h_s) for h_s in h_syms],
            "lagrangian": str(lagrangian),
        },
        {
            "buoc": 2,
            "tieu_de": "Lập hệ điều kiện dừng bậc 1 (đạo hàm riêng bằng 0)",
            "he_phuong_trinh": [
                {"bien": v.name, "bieu_thuc": f"{sp.simplify(eq)} = 0"}
                for v, eq in zip(all_vars, he_pt)
            ],
        },
        {
            "buoc": 3,
            "tieu_de": "Giải hệ điều kiện dừng",
            "so_nghiem": len(cac_nghiem),
            "cac_nghiem": cac_nghiem,
        },
    ]

    return {
        "phuong_phap": "lagrange_giai_tich_sympy",
        "quy_uoc_lagrangian": "L = f + lambda^T h",
        "bien": [s.name for s in x_syms],
        "nhan_tu": [s.name for s in lam_syms],
        "ham_lagrangian": str(lagrangian),
        "thanh_cong": nghiem_chinh is not None,
        "cac_nghiem": cac_nghiem,
        "nghiem_chinh": nghiem_chinh,
        "cac_buoc": cac_buoc,
        "gioi_han": (
            "Giải tích SymPy tìm điểm dừng bậc 1; chưa kiểm tra điều kiện đủ bậc 2 "
            "và có thể không giải đóng được với hệ phi tuyến phức tạp."
        ),
    }


def giai_bai_mau_lagrange() -> dict[str, Any]:
    """Giải bài mẫu chuẩn: min x^2 + y^2 s.t. x + y = 1."""
    x, y = sp.symbols("x y", real=True)
    return solve_lagrange_symbolic(x ** 2 + y ** 2, [x + y - 1], [x, y])


def solve_lagrange_numeric(
    f: Callable[[np.ndarray], float],
    grad_f: Callable[[np.ndarray], np.ndarray],
    hess_L: Callable[[np.ndarray, np.ndarray], np.ndarray],
    h_func: Callable[[np.ndarray], np.ndarray],
    jac_h: Callable[[np.ndarray], np.ndarray],
    x0: ArrayLike,
    lam0: ArrayLike | None = None,
    tol: float = 1e-10,
    max_iter: int = 50,
    so_buoc_luu_vet: int = 30,
) -> dict[str, Any]:
    """Giải số hệ KKT bằng phương pháp Newton-Raphson (dùng `np.linalg.solve`).

    Đầu vào:
        f: Hàm mục tiêu f(x) -> float.
        grad_f: Gradient nabla f(x) -> shape (n,).
        hess_L: Hessian của Lagrangian nabla^2_{xx} L(x, lam) -> shape (n, n).
        h_func: Vector ràng buộc đẳng thức h(x) -> shape (m,).
        jac_h: Ma trận Jacobian J_h(x) -> shape (m, n).
        x0: Điểm khởi tạo của biến x.
        lam0: Điểm khởi tạo của nhân tử lambda (mặc định vector 0).
        tol: Ngưỡng dừng ||F(x, lam)||_2 < tol (mặc định 1e-10).
        max_iter: Số vòng lặp tối đa (mặc định 50).

    Đầu ra:
        Từ điển JSON-serializable gồm `x`, `lambda`, `f`, `iters`, `fnorm`, `cac_buoc`.
    """
    t0 = time.perf_counter()
    x = np.atleast_1d(np.asarray(x0, dtype=float)).copy()
    n = x.shape[0]
    h0 = np.atleast_1d(np.asarray(h_func(x), dtype=float))
    m = h0.shape[0]
    lam = np.zeros(m, dtype=float) if lam0 is None else np.atleast_1d(np.asarray(lam0, dtype=float)).copy()
    if lam.shape != (m,):
        raise ValueError(f"lam0 phải có shape ({m},), nhận được {lam.shape}.")

    def _tinh_F(x_v: np.ndarray, l_v: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        g_v = np.atleast_1d(np.asarray(grad_f(x_v), dtype=float))
        h_v = np.atleast_1d(np.asarray(h_func(x_v), dtype=float))
        jh_v = np.atleast_2d(np.asarray(jac_h(x_v), dtype=float))
        f_kkt = np.concatenate([g_v + jh_v.T @ l_v, h_v])
        return f_kkt, h_v, jh_v

    f_kkt, h_val, jh_val = _tinh_F(x, lam)
    fnorm = float(np.linalg.norm(f_kkt))
    cac_buoc: list[dict[str, Any]] = [
        {"buoc": 0, "x": [float(v) for v in x], "lambda": [float(v) for v in lam], "fnorm": fnorm}
    ]

    _logger.info(
        "Bắt đầu Newton-KKT: n=%d, m=%d, x0=%s, lam0=%s, ||F0||=%.3e",
        n,
        m,
        _dinh_dang_vector(x),
        _dinh_dang_vector(lam),
        fnorm,
    )

    converged = fnorm < tol
    message = "Đã đạt điều kiện dừng ngay tại x0." if converged else "Đạt số vòng lặp tối đa."
    iters = 0

    for k in range(1, max_iter + 1):
        if converged:
            break
        h_xx = np.asarray(hess_L(x, lam), dtype=float)
        kkt = np.block([
            [h_xx, jh_val.T],
            [jh_val, np.zeros((m, m), dtype=float)],
        ])
        try:
            delta = np.linalg.solve(kkt, -f_kkt)
        except np.linalg.LinAlgError:
            message = f"Ma trận KKT suy biến tại vòng {k}."
            converged = False
            _logger.warning(message)
            break

        dx, dlam = delta[:n], delta[n:]
        alpha = 1.0
        for _ in range(25):
            x_thu = x + alpha * dx
            lam_thu = lam + alpha * dlam
            f_thu, _, _ = _tinh_F(x_thu, lam_thu)
            if float(np.linalg.norm(f_thu)) <= (1.0 - 1e-4 * alpha) * fnorm:
                break
            alpha *= 0.5

        x = x + alpha * dx
        lam = lam + alpha * dlam
        f_kkt, h_val, jh_val = _tinh_F(x, lam)
        fnorm = float(np.linalg.norm(f_kkt))
        iters = k

        if len(cac_buoc) < so_buoc_luu_vet:
            cac_buoc.append(
                {
                    "buoc": k,
                    "alpha": float(alpha),
                    "x": [float(v) for v in x],
                    "lambda": [float(v) for v in lam],
                    "fnorm": fnorm,
                    "ma_tran_kkt": [[float(v) for v in hang] for hang in kkt],
                }
            )

        if fnorm < tol:
            converged = True
            message = f"Hội tụ sau {k} vòng lặp (||F(x, lam)|| = {fnorm:.3e} < {tol:.1e})."
            break

    f_val = float(f(x))
    elapsed = time.perf_counter() - t0
    _logger.info(
        "Kết thúc Newton-KKT: converged=%s, iters=%d, x=%s, lam=%s, ||F||=%.3e",
        converged,
        iters,
        _dinh_dang_vector(x),
        _dinh_dang_vector(lam),
        fnorm,
    )

    return {
        "phuong_phap": "newton_kkt",
        "thanh_cong": converged,
        "message": message,
        "iters": iters,
        "x": [float(v) for v in x],
        "lambda": [float(v) for v in lam],
        "f": f_val,
        "fnorm": fnorm,
        "time_ms": round(1000.0 * elapsed, 3),
        "cac_buoc": cac_buoc,
        "gioi_han": "Newton-KKT cần điểm khởi tạo đủ gần nghiệm và ma trận KKT khả nghịch.",
    }


def _bien_dich_ham_tu_sympy(
    f_expr: sp.Expr | str,
    constraints: Sequence[sp.Expr | str],
    vars_list: Sequence[sp.Symbol | str],
) -> tuple[Callable, Callable, Callable, Callable, Callable]:
    """Biên dịch biểu thức SymPy thành các hàm NumPy (f, grad_f, hess_L, h_func, jac_h)."""
    locals_map: dict[str, sp.Symbol] = {}
    x_syms: list[sp.Symbol] = []
    for v in vars_list:
        sym = v if isinstance(v, sp.Symbol) else sp.Symbol(str(v).strip(), real=True)
        x_syms.append(sym)
        locals_map[sym.name] = sym

    f_sym = f_expr if isinstance(f_expr, sp.Expr) else sp.sympify(str(f_expr), locals=locals_map)
    h_syms = [_chuan_hoa_rang_buoc(c, locals_map) for c in constraints]
    m = len(h_syms)
    lam_syms = [sp.Symbol("lam", real=True)] if m == 1 else [sp.Symbol(f"lam_{i+1}", real=True) for i in range(m)]
    lag_sym = f_sym + sum(l * h for l, h in zip(lam_syms, h_syms))

    grad_sym = sp.Matrix([sp.diff(f_sym, s) for s in x_syms])
    h_mat_sym = sp.Matrix(h_syms)
    jac_sym = h_mat_sym.jacobian(x_syms)
    hess_l_sym = sp.hessian(lag_sym, x_syms)

    f_num = sp.lambdify(x_syms, f_sym, "numpy")
    grad_num = sp.lambdify(x_syms, grad_sym, "numpy")
    h_num = sp.lambdify(x_syms, h_mat_sym, "numpy")
    jac_num = sp.lambdify(x_syms, jac_sym, "numpy")
    hess_l_num = sp.lambdify([*x_syms, *lam_syms], hess_l_sym, "numpy")

    return (
        lambda x: float(f_num(*x)),
        lambda x: np.asarray(grad_num(*x), dtype=float).reshape(-1),
        lambda x, l: np.asarray(hess_l_num(*x, *l), dtype=float),
        lambda x: np.asarray(h_num(*x), dtype=float).reshape(-1),
        lambda x: np.asarray(jac_num(*x), dtype=float),
    )


def so_sanh_giai_tich_va_so(
    f_expr: sp.Expr | str = "x**2 + y**2",
    constraints: Sequence[sp.Expr | str] = ("x + y = 1",),
    vars_list: Sequence[sp.Symbol | str] = ("x", "y"),
    x0: ArrayLike = (2.0, -1.0),
    lam0: ArrayLike | None = None,
    tol: float = 1e-10,
) -> dict[str, Any]:
    """Đối chiếu Lagrange giải tích (SymPy) và Lagrange số (Newton-KKT)."""
    kq_sym = solve_lagrange_symbolic(f_expr, constraints, vars_list)
    f_fn, grad_fn, hess_l_fn, h_fn, jac_fn = _bien_dich_ham_tu_sympy(f_expr, constraints, vars_list)
    kq_num = solve_lagrange_numeric(f_fn, grad_fn, hess_l_fn, h_fn, jac_fn, x0=x0, lam0=lam0, tol=tol)

    ng_sym = kq_sym["nghiem_chinh"]
    sai_khac_x = float("nan")
    sai_khac_lambda = float("nan")
    sai_khac_f = float("nan")
    dat_nguong = False

    if ng_sym is not None and kq_num["thanh_cong"]:
        # Nếu có nhiều nghiệm dừng, chọn nghiệm giải tích gần nghiệm số nhất
        x_num = np.array(kq_num["x"], dtype=float)
        lam_num = np.array(kq_num["lambda"], dtype=float)
        ng_gan_nhat = min(
            kq_sym["cac_nghiem"],
            key=lambda s: float(np.linalg.norm(np.array(s["x"]) - x_num)),
        )
        sai_khac_x = float(np.linalg.norm(x_num - np.array(ng_gan_nhat["x"], dtype=float)))
        sai_khac_lambda = float(np.linalg.norm(lam_num - np.array(ng_gan_nhat["lambda"], dtype=float)))
        sai_khac_f = float(abs(kq_num["f"] - ng_gan_nhat["f"]))
        dat_nguong = bool(sai_khac_x < 1e-8 and sai_khac_lambda < 1e-8)
        ng_sym = ng_gan_nhat

    _logger.info(
        "Đối chiếu Giải tích vs Số: ||dx||=%.3e, ||dlam||=%.3e, đạt < 1e-8: %s",
        sai_khac_x,
        sai_khac_lambda,
        dat_nguong,
    )

    return {
        "phuong_phap": "so_sanh_lagrange_giai_tich_va_so",
        "ket_qua_giai_tich": kq_sym,
        "nghiem_giai_tich_doi_chieu": ng_sym,
        "ket_qua_so": kq_num,
        "sai_khac_x": sai_khac_x,
        "sai_khac_lambda": sai_khac_lambda,
        "sai_khac_f": sai_khac_f,
        "dat_nguong_1e_8": dat_nguong,
    }


def _in_ket_qua_lagrange(ket_qua: dict[str, Any]) -> None:
    """In từng bước giải Lagrange giải tích ra terminal."""
    print("\n=== NHÂN TỬ LAGRANGE (GIẢI TÍCH SYMPY) ===")
    for b in ket_qua["cac_buoc"]:
        print(f"\n[Bước {b['buoc']}] {b['tieu_de']}")
        if b["buoc"] == 1:
            print(f"  f(x)       = {b['f']}")
            print(f"  h(x) = 0   : {b['h']}")
            print(f"  L(x, lam)  = {b['lagrangian']}")
        elif b["buoc"] == 2:
            for pt in b["he_phuong_trinh"]:
                print(f"  dL/d({pt['bien']}) : {pt['bieu_thuc']}")
        elif b["buoc"] == 3:
            if not b["cac_nghiem"]:
                print("  Không tìm thấy nghiệm đóng.")
            for idx, sol in enumerate(b["cac_nghiem"], start=1):
                print(f"  Nghiệm #{idx}:")
                print(f"    x*      = {sol['x_bieu_tuong']}  (số: {[_dinh_dang_so(v) for v in sol['x']]})")
                print(f"    lambda* = {sol['lambda_bieu_tuong']}  (số: {[_dinh_dang_so(v) for v in sol['lambda']]})")
                print(f"    f*      = {sol['f_bieu_tuong']}")


def chay_menu_terminal() -> None:
    """Menu 2 chế độ: (1) Test nhanh bài mẫu min x^2+y^2 s.t. x+y=1, (2) Tự nhập."""
    while True:
        print("\n=== MENU NHÂN TỬ LAGRANGE (GIẢI TÍCH SYMPY) ===")
        print("1. Test nhanh bài mẫu: min x^2 + y^2  s.t.  x + y = 1")
        print("2. Tự nhập hàm mục tiêu f(x) và ràng buộc đẳng thức h_i(x) = 0")
        print("0. Thoát")
        chon = input("Chọn chế độ (0-2): ").strip()
        if chon == "0":
            print("Đã thoát menu Lagrange.")
            break
        if chon == "1":
            ss = so_sanh_giai_tich_va_so()
            kq = ss["ket_qua_giai_tich"]
            ng = ss["nghiem_giai_tich_doi_chieu"]
            kq_num = ss["ket_qua_so"]
            log_experiment(
                "lagrange_compare_quick",
                {"bai_toan": "min x^2+y^2 s.t. x+y=1"},
                {
                    "sai_khac_x": ss["sai_khac_x"],
                    "sai_khac_lambda": ss["sai_khac_lambda"],
                    "dat_nguong_1e_8": ss["dat_nguong_1e_8"],
                },
            )
            _in_ket_qua_lagrange(kq)
            print("\n--- BẢNG ĐỐI CHIẾU GIẢI TÍCH VS SỐ (NEWTON-KKT) ---")
            print(f"  Giải tích : x*={ng['x_bieu_tuong']}, lambda*={ng['lambda_bieu_tuong']}, f*={ng['f_bieu_tuong']}")
            print(
                f"  Số (KKT)  : iters={kq_num['iters']}, x*={_dinh_dang_vector(np.array(kq_num['x']))}, "
                f"lambda*={_dinh_dang_vector(np.array(kq_num['lambda']))}, f*={_dinh_dang_so(kq_num['f'])}"
            )
            print(
                f"  Sai khác  : ||x_num - x_sym||_2 = {ss['sai_khac_x']:.3e}, "
                f"||lam_num - lam_sym||_2 = {ss['sai_khac_lambda']:.3e} (đạt < 1e-8: {ss['dat_nguong_1e_8']})"
            )
        elif chon == "2":
            try:
                ds_bien = [b.strip() for b in input("Nhập các biến cách nhau bởi dấu phẩy (vd: x, y): ").split(",") if b.strip()]
                f_str = input("Nhập biểu thức f(x) (vd: x**2 + y**2): ").strip()
                m = int(input("Nhập số ràng buộc đẳng thức m (>= 1): ").strip())
                rbs = [input(f"  Nhập ràng buộc #{i} (vd: x + y = 1): ").strip() for i in range(1, m + 1)]
                kq = solve_lagrange_symbolic(f_str, rbs, ds_bien or None)
                _in_ket_qua_lagrange(kq)
            except (ValueError, sp.SympifyError) as loi:
                print(f"Lỗi đầu vào: {loi}")
        else:
            print("Lựa chọn không hợp lệ, vui lòng chọn lại.")


if __name__ == "__main__":
    try:
        chay_menu_terminal()
    except (KeyboardInterrupt, EOFError):
        print("\nĐã thoát menu Lagrange.")
