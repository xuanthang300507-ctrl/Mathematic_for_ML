"""Local Web Server điều phối toàn bộ bài tập lớn Toán cho Máy học (Chương 1-6 & Phần C).

Kiến trúc "Ổ cắm" (Socket/Adapter) + Xuất từng bước ma trận song song cho Ch1, Ch2, Ch3.
"""
from __future__ import annotations

import importlib.util
import json
import os
import sys
import traceback
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Callable

import numpy as np

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

CH5_DIR = ROOT / "chapters" / "chapter 5 raw"
if not CH5_DIR.exists():
    CH5_DIR = ROOT / "chapters" / "ch5_optimization"


def _load_ch5_web_handler():
    if not CH5_DIR.exists():
        return None
    if str(CH5_DIR) not in sys.path:
        sys.path.insert(0, str(CH5_DIR))
    ws_path = CH5_DIR / "scripts" / "web_server.py"
    if not ws_path.exists():
        return None
    spec = importlib.util.spec_from_file_location("ch5_web_server", ws_path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod._handle_api


_CH5_API = _load_ch5_web_handler()


def _r(arr: np.ndarray, dec: int = 4) -> list[Any]:
    return np.round(arr, dec).tolist()


def _gauss_jordan_pair_steps(left_in: np.ndarray, right_in: np.ndarray, left_name: str, right_name: str) -> tuple[list[dict[str, Any]], np.ndarray | None]:
    """Khử Gauss-Jordan trên ma trận ghép (L | R) -> (I | X), ghi lại từng bước song song."""
    L = np.array(left_in, dtype=float, copy=True)
    R = np.array(right_in, dtype=float, copy=True)
    n = L.shape[0]
    steps: list[dict[str, Any]] = [
        {
            "title": f"Bước 0: Lập ma trận ghép ({left_name} | {right_name})",
            "desc": "Đặt hai ma trận đứng song song để biến đổi sơ cấp theo hàng đồng thời.",
            "pair": {"left_label": left_name, "left": _r(L), "right_label": right_name, "right": _r(R)},
        }
    ]
    tol = 1e-10
    for col in range(n):
        piv = col + int(np.argmax(np.abs(L[col:, col])))
        if abs(L[piv, col]) <= tol:
            steps.append({
                "title": f"Dừng tại cột {col + 1}: Pivot bằng 0",
                "desc": "Ma trận suy biến (không khả nghịch).",
                "pair": {"left_label": left_name, "left": _r(L), "right_label": right_name, "right": _r(R)},
            })
            return steps, None
        if piv != col:
            L[[col, piv]] = L[[piv, col]]
            R[[col, piv]] = R[[piv, col]]
            steps.append({
                "title": f"Cột {col + 1}: Hoán vị hàng H{col + 1} ↔ H{piv + 1}",
                "desc": f"Chọn phần tử trụ lớn nhất |{L[col, col]:.4g}| đưa lên hàng {col + 1}.",
                "pair": {"left_label": left_name, "left": _r(L), "right_label": right_name, "right": _r(R)},
            })
        piv_val = L[col, col]
        if abs(piv_val - 1.0) > tol:
            L[col, :] = L[col, :] / piv_val
            R[col, :] = R[col, :] / piv_val
            steps.append({
                "title": f"Cột {col + 1}: Chuẩn hóa hàng H{col + 1} ← H{col + 1} / ({piv_val:.4g})",
                "desc": f"Đưa phần tử trụ ({col + 1}, {col + 1}) về 1.",
                "pair": {"left_label": left_name, "left": _r(L), "right_label": right_name, "right": _r(R)},
            })
        changed = False
        ops: list[str] = []
        for r in range(n):
            if r != col and abs(L[r, col]) > tol:
                factor = L[r, col]
                L[r, :] = L[r, :] - factor * L[col, :]
                R[r, :] = R[r, :] - factor * R[col, :]
                ops.append(f"H{r + 1} ← H{r + 1} - ({factor:.4g})·H{col + 1}")
                changed = True
        if changed:
            steps.append({
                "title": f"Cột {col + 1}: Khử các phần tử khác 0 ở cột {col + 1}",
                "desc": "; ".join(ops),
                "pair": {"left_label": left_name, "left": _r(L), "right_label": right_name, "right": _r(R)},
            })
    return steps, R


def _load_ch1():
    ch1_nested = ROOT / "chapters" / "ch1_linear_algebra" / "ch1_linear_algebra"
    if str(ch1_nested) not in sys.path:
        sys.path.insert(0, str(ch1_nested))
    from src.determinant_elimination import determinant_elimination
    from src.inverse_gauss_jordan import inverse_gauss_jordan
    from src.matrix_rank import matrix_rank

    return {
        "determinant_elimination": determinant_elimination,
        "inverse_gauss_jordan": inverse_gauss_jordan,
        "matrix_rank": matrix_rank,
    }


def _load_ch2():
    from chapters.ch2_vector_spaces.src.vector_spaces import (
        change_of_basis_matrix,
        cholesky_decompose,
        gram_schmidt_orthonormal,
        is_positive_definite_sylvester,
        orthogonal_diagonalize_symmetric,
        pca_from_scratch,
        unit_ball_r2,
    )

    return {
        "change_of_basis_matrix": change_of_basis_matrix,
        "gram_schmidt_orthonormal": gram_schmidt_orthonormal,
        "orthogonal_diagonalize_symmetric": orthogonal_diagonalize_symmetric,
        "is_positive_definite_sylvester": is_positive_definite_sylvester,
        "cholesky_decompose": cholesky_decompose,
        "pca_from_scratch": pca_from_scratch,
        "unit_ball_r2": unit_ball_r2,
    }


def _load_ch3():
    from chapters.ch3_matrix_calculus.src.chapter3_matrix_calculus import (
        linear_regression_gradient,
        linear_regression_loss,
        numerical_gradient_central,
        numerical_gradient_forward,
        numerical_hessian,
    )

    return {
        "numerical_gradient_central": numerical_gradient_central,
        "numerical_gradient_forward": numerical_gradient_forward,
        "numerical_hessian": numerical_hessian,
        "linear_regression_loss": linear_regression_loss,
        "linear_regression_gradient": linear_regression_gradient,
    }


def _load_ch4():
    ch4_dir = ROOT / "chapters" / "ch4_probability"
    if not ch4_dir.exists():
        return None
    return None


def _load_ch5():
    if not CH5_DIR.exists():
        return None
    if str(CH5_DIR) not in sys.path:
        sys.path.insert(0, str(CH5_DIR))

    from optim.convexity import check_by_hessian
    from optim.descent import gradient_descent_fixed, newton_method
    from optim.ml_logistic import giai_bai_toan_logistic_l2, giai_bai_toan_lp_2_bien
    from optim.test_functions import HAM_TONG_BINH_PHUONG

    return {
        "check_by_hessian": check_by_hessian,
        "gradient_descent_fixed": gradient_descent_fixed,
        "newton_method": newton_method,
        "giai_bai_toan_logistic_l2": giai_bai_toan_logistic_l2,
        "giai_bai_toan_lp_2_bien": giai_bai_toan_lp_2_bien,
        "HAM_TONG_BINH_PHUONG": HAM_TONG_BINH_PHUONG,
    }


def _load_ch6():
    from chapters.ch6_estimation.src.estimators import beta_bernoulli_map, normal_mle
    from chapters.ch6_estimation.src.intervals import mean_interval
    from chapters.ch6_estimation.src.regression import ols_line

    return {
        "normal_mle": normal_mle,
        "beta_bernoulli_map": beta_bernoulli_map,
        "mean_interval": mean_interval,
        "ols_line": ols_line,
    }


def _load_integration():
    integ_dir = ROOT / "integration"
    if not integ_dir.exists():
        return None
    return None


def _probe_socket(loader: Callable[[], Any]) -> tuple[bool, Any, str | None]:
    try:
        mods = loader()
        if mods is None:
            return False, None, "Chưa có mã nguồn trong ổ cắm này."
        return True, mods, None
    except Exception as exc:
        return False, None, str(exc)


CHAPTER_META: list[dict[str, Any]] = [
    {"id": "ch1", "title": "1. Ma trận – Định thức", "path": "chapters/ch1_linear_algebra", "loader": _load_ch1},
    {"id": "ch2", "title": "2. Không gian vector & Ánh xạ", "path": "chapters/ch2_vector_spaces", "loader": _load_ch2},
    {"id": "ch3", "title": "3. Giải tích ma trận", "path": "chapters/ch3_matrix_calculus", "loader": _load_ch3},
    {"id": "ch4", "title": "4. Tổ hợp & Xác suất", "path": "chapters/ch4_probability", "loader": _load_ch4},
    {"id": "ch5", "title": "5. Các bài toán tối ưu", "path": str(CH5_DIR.relative_to(ROOT)), "loader": _load_ch5},
    {"id": "ch6", "title": "6. Đặc trưng mẫu & Ước lượng", "path": "chapters/ch6_estimation", "loader": _load_ch6},
    {"id": "integration", "title": "Phần C: Tích hợp", "path": "integration/", "loader": _load_integration},
]


def _run_action(chapter_id: str, action: str, payload: dict[str, Any]) -> dict[str, Any]:
    meta = next((m for m in CHAPTER_META if m["id"] == chapter_id), None)
    if meta is None:
        return {"status": "error", "message": f"Không tìm thấy chương '{chapter_id}'."}

    connected, mods, err = _probe_socket(meta["loader"])
    if not connected:
        return {
            "status": "socket_empty",
            "chapter": chapter_id,
            "expected_path": meta["path"],
            "message": f"Ổ cắm '{meta['title']}' đang trống ({err}). Đặt code vào '{meta['path']}' và nối trong web_server.py để chạy.",
        }

    if chapter_id == "ch1":
        A = np.array(payload.get("matrix", [[1, 2, -1], [1, 2, 1], [2, 3, 0]]), dtype=float)
        det_val = float(mods["determinant_elimination"](A))
        rk = int(mods["matrix_rank"](A))
        inv_res: Any = None
        steps: list[dict[str, Any]] = []
        if A.shape[0] == A.shape[1]:
            steps, _ = _gauss_jordan_pair_steps(A, np.eye(A.shape[0]), "A", "I")
            if abs(det_val) > 1e-10:
                inv_res = _r(mods["inverse_gauss_jordan"](A), 6)
        return {
            "status": "ok",
            "matrix": _r(A),
            "det": det_val,
            "det_numpy": float(np.linalg.det(A)) if A.shape[0] == A.shape[1] else None,
            "rank": rk,
            "inverse_gj": inv_res,
            "steps": steps,
        }

    if chapter_id == "ch2":
        if action == "change_basis":
            B = np.array(payload.get("B", [[1, 1, 0], [1, 0, 1], [0, 1, 1]]), dtype=float)
            S = np.array(payload.get("S", np.eye(3)), dtype=float)
            P_ref = mods["change_of_basis_matrix"](B, S)
            steps, _ = _gauss_jordan_pair_steps(B, S, "B*", "S*")
            return {"status": "ok", "P_b_to_s": _r(P_ref, 6), "steps": steps}

        if action == "gram_schmidt":
            V = np.array(payload.get("vectors", [[1, 1, 1], [1, 1, 0], [0, 1, 1]]), dtype=float)
            Q_final = mods["gram_schmidt_orthonormal"](V)
            q_list: list[np.ndarray] = []
            steps: list[dict[str, Any]] = []
            for idx, v in enumerate(V):
                proj = np.zeros_like(v, dtype=float)
                proj_terms: list[str] = []
                for j, q in enumerate(q_list):
                    c = float(np.dot(v, q))
                    proj = proj + c * q
                    proj_terms.append(f"({c:.4g})·q{j + 1}")
                u = v - proj
                nrm = float(np.linalg.norm(u))
                q_new = u / nrm
                q_list.append(q_new)
                steps.append({
                    "title": f"Bước {idx + 1}: Trực chuẩn hóa v{idx + 1}",
                    "desc": (
                        f"u{idx + 1} = v{idx + 1}"
                        + (f" - [{' + '.join(proj_terms)}]" if proj_terms else "")
                        + f"; ||u{idx + 1}||₂ = {nrm:.4g}; q{idx + 1} = u{idx + 1} / {nrm:.4g}"
                    ),
                    "pair": {
                        "left_label": f"v{idx + 1} → u{idx + 1} (trước & sau trừ chiếu)",
                        "left": _r(np.vstack([v, u])),
                        "right_label": f"Ma trận Q (tới bước {idx + 1})",
                        "right": _r(np.array(q_list)),
                    },
                })
            return {"status": "ok", "Q": _r(Q_final, 6), "QtQ": _r(Q_final @ Q_final.T, 8), "steps": steps}

        if action == "diag_cholesky":
            B = np.array(payload.get("matrix", [[5, 2], [2, 2]]), dtype=float)
            P, D = mods["orthogonal_diagonalize_symmetric"](B)
            is_pd = bool(mods["is_positive_definite_sylvester"](B))
            L_final = mods["cholesky_decompose"](B) if is_pd else None
            n = B.shape[0]
            steps: list[dict[str, Any]] = []
            for k in range(1, n + 1):
                sub = B[:k, :k]
                det_k = float(np.linalg.det(sub))
                steps.append({
                    "title": f"Sylvester Δ{k}: Định thức con chính cấp {k}",
                    "desc": f"Δ{k} = det(A[:{k}, :{k}]) = {det_k:.4g} " + ("> 0 (đạt)" if det_k > 0 else "≤ 0 (không xác định dương)"),
                    "pair": {"left_label": f"Ma trận con A[:{k}, :{k}]", "left": _r(sub), "right_label": "Ma trận gốc A", "right": _r(B)},
                })
            if is_pd and L_final is not None:
                L_prog = np.zeros_like(B)
                for i in range(n):
                    for j in range(i + 1):
                        L_prog[i, j] = L_final[i, j]
                    steps.append({
                        "title": f"Cholesky hàng {i + 1}: Tính các phần tử L[{i + 1}, 1..{i + 1}]",
                        "desc": f"L[{i + 1},{i + 1}] = sqrt(A[{i + 1},{i + 1}] - sum L[{i + 1},k]²)",
                        "pair": {"left_label": "Ma trận A", "left": _r(B), "right_label": f"Ma trận tam giác dưới L (hàng 1..{i + 1})", "right": _r(L_prog)},
                    })
            return {
                "status": "ok",
                "eigenvalues": _r(np.diag(D), 6),
                "P": _r(P, 6),
                "is_positive_definite": is_pd,
                "cholesky_L": _r(L_final, 6) if L_final is not None else None,
                "steps": steps,
            }

        if action == "unit_balls":
            balls = {}
            for o in [1, 2, 4, "inf"]:
                xs, ys = mods["unit_ball_r2"](ord=o, num_points=120)
                balls[str(o)] = {"x": _r(xs, 4), "y": _r(ys, 4)}
            return {"status": "ok", "balls": balls}

        if action == "pca_demo":
            X = np.array(payload.get("X", [[2, 0, 1], [0, 2, -1], [-2, 0, -1], [0, -2, 1]]), dtype=float)
            k = int(payload.get("k", 2))
            mean_x = np.mean(X, axis=0, keepdims=True)
            centered = X - mean_x
            cov = (centered.T @ centered) / (X.shape[0] - 1)
            proj, comps, var = mods["pca_from_scratch"](X, k=k)
            steps = [
                {
                    "title": "Bước 1: Chuẩn hóa dữ liệu (trừ trung bình mẫu)",
                    "desc": f"Trung bình mẫu μ = {_r(mean_x.ravel())}",
                    "pair": {"left_label": "Dữ liệu gốc X", "left": _r(X), "right_label": "X - μ (đã tâm hóa)", "right": _r(centered)},
                },
                {
                    "title": "Bước 2: Lập ma trận hiệp phương sai Σ & Chéo hóa trực giao",
                    "desc": f"Σ = (X_cᵀ X_c)/(n-1), top-{k} trị riêng = {_r(var)}",
                    "pair": {"left_label": "Ma trận hiệp phương sai Σ", "left": _r(cov), "right_label": f"Thành phần chính P_{k}", "right": _r(comps)},
                },
                {
                    "title": "Bước 3: Chiếu dữ liệu lên không gian con k chiều",
                    "desc": "Z = X_c · P_k",
                    "pair": {"left_label": "X_c (4×3)", "left": _r(centered), "right_label": f"Tọa độ chiếu Z (4×{k})", "right": _r(proj)},
                },
            ]
            return {"status": "ok", "explained_variance": _r(var, 6), "components": _r(comps, 6), "projected": _r(proj, 6), "steps": steps}

    if chapter_id == "ch3":
        if action == "grad_hessian":
            x = np.array(payload.get("x", [1.0, 2.0]), dtype=float)
            delta = 1e-5
            f = lambda v: float(v[0] ** 2 - 2.0 * v[0] * v[1] + 2.0 * v[1] ** 2)
            g_c = mods["numerical_gradient_central"](f, x, delta=delta)
            g_f = mods["numerical_gradient_forward"](f, x, delta=delta)
            H = mods["numerical_hessian"](f, x)
            g_exact = np.array([2.0 * x[0] - 2.0 * x[1], -2.0 * x[0] + 4.0 * x[1]])

            steps: list[dict[str, Any]] = []
            for i in range(len(x)):
                e_i = np.zeros_like(x)
                e_i[i] = delta
                xp, xm = x + e_i, x - e_i
                fp, fm = f(xp), f(xm)
                steps.append({
                    "title": f"Gradient thành phần ∂f/∂x{i + 1} (sai phân trung tâm, δ = {delta})",
                    "desc": f"[f(x+δe{i + 1}) - f(x-δe{i + 1})] / (2δ) = ({fp:.6f} - {fm:.6f}) / {2 * delta} = {g_c[i]:.6f} (giải tích: {g_exact[i]:.6f})",
                    "pair": {"left_label": f"x + δe{i + 1}", "left": _r(xp.reshape(1, -1), 6), "right_label": f"x - δe{i + 1}", "right": _r(xm.reshape(1, -1), 6)},
                })
            steps.append({
                "title": "Bước cuối: Tổng hợp Gradient & Ma trận Hessian H(x)",
                "desc": "H_{ij} ≈ [∂f(x+δe_j)/∂x_i - ∂f(x-δe_j)/∂x_i] / (2δ)",
                "pair": {"left_label": "Gradient [Trung tâm | Giải tích]", "left": _r(np.vstack([g_c, g_exact]), 6), "right_label": "Ma trận Hessian H(x)", "right": _r(H, 6)},
            })
            return {
                "status": "ok",
                "x": x.tolist(),
                "f": f(x),
                "grad_central": _r(g_c, 6),
                "grad_forward": _r(g_f, 6),
                "grad_exact": _r(g_exact, 6),
                "err_central": float(np.linalg.norm(g_c - g_exact)),
                "err_forward": float(np.linalg.norm(g_f - g_exact)),
                "hessian": _r(H, 6),
                "steps": steps,
            }
        if action == "linear_reg_grad":
            X = np.array([[1.0, 1.0], [1.0, 2.0], [1.0, 3.0]])
            y = np.array([2.0, 4.0, 6.0])
            w = np.array(payload.get("w", [0.0, 1.0]), dtype=float)
            pred = X @ w
            err_vec = pred - y
            loss = float(mods["linear_regression_loss"](X, y, w))
            grad = mods["linear_regression_gradient"](X, y, w)
            steps = [
                {
                    "title": "Bước 1: Tính dự đoán X·w và vector sai số r = X·w - y",
                    "desc": f"L(w) = ||Xw - y||₂² = {loss:.6f}",
                    "pair": {"left_label": "Ma trận thiết kế X (3×2)", "left": _r(X), "right_label": "[y | Xw | Xw - y]", "right": _r(np.column_stack([y, pred, err_vec]))},
                },
                {
                    "title": "Bước 2: Nhân chuyển vị ∇L(w) = 2 Xᵀ (Xw - y)",
                    "desc": f"∇L(w) = {_r(grad)}",
                    "pair": {"left_label": "Xᵀ (2×3)", "left": _r(X.T), "right_label": "∇L(w) (2×1)", "right": _r(grad.reshape(-1, 1))},
                },
            ]
            return {"status": "ok", "w": w.tolist(), "loss": round(loss, 6), "grad": _r(grad, 6), "steps": steps}

    if chapter_id == "ch5":
        if action == "lp_2d":
            return {"status": "ok", **mods["giai_bai_toan_lp_2_bien"]()}
        if action == "logistic_l2":
            lam = float(payload.get("lam", 0.1))
            return {"status": "ok", **mods["giai_bai_toan_logistic_l2"](lam=lam)}

    if chapter_id == "ch6":
        if action == "mle_ci":
            x = np.array(payload.get("samples", [10.2, 9.8, 10.5, 10.1, 9.9, 10.4]), dtype=float)
            mu, s2 = mods["normal_mle"](x)
            ci = mods["mean_interval"](x, confidence=0.95)
            return {"status": "ok", "n": int(len(x)), "mu_mle": round(float(mu), 6), "sigma2_mle": round(float(s2), 6), "ci_95": [round(float(ci[0]), 6), round(float(ci[1]), 6)]}
        if action == "ols_demo":
            x = np.array(payload.get("x", [1, 2, 3, 4, 5]), dtype=float)
            y = np.array(payload.get("y", [2.1, 3.9, 6.2, 7.8, 10.1]), dtype=float)
            a, b = mods["ols_line"](x, y)
            return {"status": "ok", "x": x.tolist(), "y": y.tolist(), "intercept_a": round(float(a), 6), "slope_b": round(float(b), 6)}
        if action == "map_demo":
            m = int(payload.get("m", 7))
            n = int(payload.get("n", 10))
            alpha = float(payload.get("alpha", 2.0))
            beta = float(payload.get("beta", 2.0))
            modes = mods["beta_bernoulli_map"](m, n, alpha=alpha, beta=beta)
            modes_list = [round(float(v), 6) for v in modes]
            theta_map_val = modes_list[0] if len(modes_list) == 1 else modes_list
            return {"status": "ok", "m": m, "n": n, "alpha": alpha, "beta": beta, "theta_mle": round(m / n, 6) if n > 0 else None, "theta_map": theta_map_val}

    return {"status": "error", "message": f"Action '{action}' chưa được hỗ trợ cho '{chapter_id}'."}


class ReusableServer(ThreadingHTTPServer):
    allow_reuse_address = True


class AppHandler(BaseHTTPRequestHandler):
    def _send_json(self, code: int, data: Any) -> None:
        raw = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self) -> None:
        if self.path in ("/", "/index.html"):
            html = (ROOT / "index.html").read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(html)))
            self.end_headers()
            self.wfile.write(html)
            return

        if self.path in ("/ch5/main.html", "/main.html") and (CH5_DIR / "main.html").exists():
            html = (CH5_DIR / "main.html").read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(html)))
            self.end_headers()
            self.wfile.write(html)
            return

        if self.path == "/api/sockets":
            sockets = []
            for meta in CHAPTER_META:
                connected, _, err = _probe_socket(meta["loader"])
                sockets.append(
                    {
                        "id": meta["id"],
                        "title": meta["title"],
                        "path": meta["path"],
                        "connected": connected,
                        "note": "Sẵn sàng" if connected else (err or "Ổ cắm trống"),
                    }
                )
            self._send_json(200, {"sockets": sockets})
            return

        self._send_json(404, {"error": "Not found"})

    def do_POST(self) -> None:
        length = int(self.headers.get("Content-Length", "0"))
        body = json.loads(self.rfile.read(length).decode("utf-8") or "{}")

        if self.path != "/api/run" and _CH5_API is not None:
            try:
                self._send_json(200, _CH5_API(self.path, body))
                return
            except Exception as exc:
                self._send_json(400, {"error": str(exc)})
                return

        if self.path != "/api/run":
            self._send_json(404, {"error": "Not found"})
            return

        try:
            res = _run_action(body.get("chapter", ""), body.get("action", ""), body.get("payload", {}))
            self._send_json(200, res)
        except Exception as exc:
            self._send_json(500, {"status": "error", "message": str(exc), "trace": traceback.format_exc()})

    def log_message(self, fmt: str, *args: Any) -> None:
        return


def main() -> None:
    port = int(os.environ.get("PORT", "8080"))
    server = ReusableServer(("127.0.0.1", port), AppHandler)
    print(f"Server đang chạy tại: http://127.0.0.1:{port}")
    server.serve_forever()


if __name__ == "__main__":
    main()
