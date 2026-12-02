from __future__ import annotations

from pathlib import Path
from typing import Callable

import matplotlib.pyplot as plt
import numpy as np


def matrix_rank_rows(vectors: np.ndarray, tol: float = 1e-10) -> int:
    """Tính hạng của hệ vector (mỗi hàng là một vector) bằng khử Gauss về bậc thang."""
    M = np.array(vectors, dtype=float, copy=True)
    if M.ndim == 1:
        M = M.reshape(1, -1)
    if M.ndim != 2:
        raise ValueError("Đầu vào phải là mảng 1D hoặc 2D.")
    rows, cols = M.shape
    r = 0
    for c in range(cols):
        pivot_row = None
        for i in range(r, rows):
            if abs(M[i, c]) > tol:
                pivot_row = i
                break
        if pivot_row is None:
            continue
        if pivot_row != r:
            M[[r, pivot_row]] = M[[pivot_row, r]]
        pivot_val = M[r, c]
        M[r, c:] = M[r, c:] / pivot_val
        for i in range(rows):
            if i != r and abs(M[i, c]) > tol:
                M[i, c:] = M[i, c:] - M[i, c] * M[r, c:]
        r += 1
        if r == rows:
            break
    return r


def is_linearly_independent(vectors: np.ndarray, tol: float = 1e-10) -> bool:
    """Kiểm tra hệ vector (mỗi hàng là 1 vector) có độc lập tuyến tính hay không."""
    V = np.array(vectors, dtype=float)
    if V.ndim != 2 or V.shape[0] == 0:
        raise ValueError("Cần hệ vector 2D không rỗng.")
    m, _ = V.shape
    return matrix_rank_rows(V, tol=tol) == m


def extract_basis_and_dim(spanning_set: np.ndarray, tol: float = 1e-10) -> tuple[np.ndarray, int]:
    """Trích một cơ sở độc lập tuyến tính từ tập sinh (mỗi hàng là 1 vector) và trả về số chiều."""
    S = np.array(spanning_set, dtype=float)
    if S.ndim != 2:
        raise ValueError("Tập sinh phải là mảng 2D.")
    basis: list[np.ndarray] = []
    current_rank = 0
    for vec in S:
        candidate = np.vstack(basis + [vec]) if basis else vec.reshape(1, -1)
        new_rank = matrix_rank_rows(candidate, tol=tol)
        if new_rank > current_rank:
            basis.append(vec.astype(float, copy=True))
            current_rank = new_rank
    if not basis:
        return np.empty((0, S.shape[1]), dtype=float), 0
    return np.array(basis, dtype=float), len(basis)


def vector_norm(x: np.ndarray, ord: float | str = 2) -> float:
    """Tính chuẩn vector ||x||_2, ||x||_inf, hoặc ||x||_p (p >= 1)."""
    v = np.asarray(x, dtype=float).ravel()
    if v.size == 0:
        raise ValueError("Vector không được rỗng.")
    if ord == "inf" or ord == np.inf:
        return float(np.max(np.abs(v)))
    if isinstance(ord, (int, float)):
        if ord == 2:
            return float(np.sqrt(np.sum(v * v)))
        if ord < 1:
            raise ValueError("Bậc chuẩn p phải >= 1 để đảm bảo tính chuẩn.")
        return float(np.sum(np.abs(v) ** ord) ** (1.0 / ord))
    raise ValueError("Tham số ord không hợp lệ.")


def frobenius_norm(A: np.ndarray) -> float:
    """Tính chuẩn Frobenius ||A||_F = sqrt(sum |a_ij|^2)."""
    M = np.asarray(A)
    if M.ndim != 2:
        raise ValueError("Đầu vào phải là ma trận 2D.")
    return float(np.sqrt(np.sum(np.abs(M) ** 2)))


def unit_ball_r2(ord: float | str = 2, num_points: int = 361) -> tuple[np.ndarray, np.ndarray]:
    """Sinh tọa độ biên hình cầu đơn vị {x in R^2 : ||x|| <= 1} theo chuẩn 2, inf hoặc p."""
    if num_points < 8:
        raise ValueError("num_points phải >= 8.")
    if ord == "inf" or ord == np.inf:
        xs = np.array([1.0, 1.0, -1.0, -1.0, 1.0])
        ys = np.array([1.0, -1.0, -1.0, 1.0, 1.0])
        return xs, ys
    if isinstance(ord, (int, float)):
        if ord == 2:
            theta = np.linspace(0.0, 2.0 * np.pi, num_points)
            return np.cos(theta), np.sin(theta)
        if ord < 1:
            raise ValueError("Bậc chuẩn p phải >= 1.")
        theta = np.linspace(0.0, 2.0 * np.pi, num_points)
        c, s = np.cos(theta), np.sin(theta)
        denom = (np.abs(c) ** ord + np.abs(s) ** ord) ** (1.0 / ord)
        return c / denom, s / denom
    raise ValueError("Tham số ord không hợp lệ.")


def change_of_basis_matrix(B_cols: np.ndarray, S_cols: np.ndarray, tol: float = 1e-10) -> np.ndarray:
    """
    Tìm ma trận A từ phép biến đổi hàng (B_cols | S_cols) -> (I | A).
    Quy ước tọa độ là [u]_B = A @ [u]_S, với B_cols và S_cols là các ma trận
    cột cơ sở trong cùng hệ tọa độ.
    """
    B = np.array(B_cols, dtype=float)
    S = np.array(S_cols, dtype=float)
    if B.ndim != 2 or S.ndim != 2 or B.shape != S.shape or B.shape[0] != B.shape[1]:
        raise ValueError("B_cols và S_cols phải là hai ma trận vuông cùng kích thước n x n.")
    n = B.shape[0]
    if matrix_rank_rows(B.T, tol=tol) < n or matrix_rank_rows(S.T, tol=tol) < n:
        raise ValueError("Ít nhất một hệ cột không phải cơ sở đầy đủ (phụ thuộc tuyến tính).")

    aug = np.hstack([B.copy(), S.copy()])
    for col in range(n):
        pivot_row = col + int(np.argmax(np.abs(aug[col:, col])))
        if abs(aug[pivot_row, col]) <= tol:
            raise ValueError("Gặp pivot suy biến khi đổi cơ sở.")
        if pivot_row != col:
            aug[[col, pivot_row]] = aug[[pivot_row, col]]
        pivot = aug[col, col]
        aug[col, :] = aug[col, :] / pivot
        for r in range(n):
            if r != col:
                aug[r, :] = aug[r, :] - aug[r, col] * aug[col, :]

    A = aug[:, n:]
    return A


def gram_schmidt_orthonormal(vectors: np.ndarray, tol: float = 1e-10) -> np.ndarray:
    """
    Trực chuẩn hóa hệ vector độc lập tuyến tính (mỗi hàng là 1 vector) bằng Gram-Schmidt.
    Trả về ma trận Q kích thước (k, d) với các hàng trực chuẩn.
    """
    V = np.array(vectors, dtype=float)
    if V.ndim != 2 or V.shape[0] == 0:
        raise ValueError("Đầu vào phải là mảng 2D không rỗng.")
    Q_rows: list[np.ndarray] = []
    for v in V:
        proj = np.zeros_like(v, dtype=float)
        for q in Q_rows:
            proj = proj + float(np.dot(v, q)) * q
        u = v - proj
        norm_u = vector_norm(u, ord=2)
        if norm_u <= tol:
            raise ValueError("Hệ vector phụ thuộc tuyến tính hoặc suy biến.")
        Q_rows.append(u / norm_u)
    return np.array(Q_rows, dtype=float)


def linear_map_standard_matrix(f: Callable[[np.ndarray], np.ndarray], dim_in: int) -> np.ndarray:
    """Lập ma trận biểu diễn ánh xạ tuyến tính f: R^n -> R^m trong cơ sở chính tắc (dạng cột)."""
    if dim_in <= 0:
        raise ValueError("dim_in phải dương.")
    cols: list[np.ndarray] = []
    for j in range(dim_in):
        e_j = np.zeros(dim_in, dtype=float)
        e_j[j] = 1.0
        img = np.asarray(f(e_j), dtype=float).ravel()
        cols.append(img)
    return np.column_stack(cols)


def image_and_kernel_basis(A: np.ndarray, tol: float = 1e-10) -> tuple[np.ndarray, np.ndarray]:
    """
    Với ma trận A kích thước (m, n) ứng với ánh xạ tuyến tính R^n -> R^m:
    - Trả về cơ sở Im(A) (các cột độc lập của A, shape (m, r))
    - Trả về cơ sở Ker(A) (các vector nghiệm của Ax = 0, shape (n, k))
    Thỏa mãn dim(Im A) + dim(Ker A) = n.
    """
    M = np.array(A, dtype=float, copy=True)
    if M.ndim != 2:
        raise ValueError("A phải là ma trận 2D.")
    m, n = M.shape

    im_cols: list[np.ndarray] = []
    current_rank = 0
    for j in range(n):
        col_vec = M[:, j]
        cand = np.column_stack(im_cols + [col_vec]) if im_cols else col_vec.reshape(-1, 1)
        rk = matrix_rank_rows(cand.T, tol=tol)
        if rk > current_rank:
            im_cols.append(col_vec)
            current_rank = rk
    im_basis = np.column_stack(im_cols) if im_cols else np.empty((m, 0), dtype=float)

    rref = M.copy()
    pivot_cols: list[int] = []
    row = 0
    for col in range(n):
        if row >= m:
            break
        piv = row + int(np.argmax(np.abs(rref[row:, col])))
        if abs(rref[piv, col]) <= tol:
            continue
        if piv != row:
            rref[[row, piv]] = rref[[piv, row]]
        rref[row, :] = rref[row, :] / rref[row, col]
        for r in range(m):
            if r != row and abs(rref[r, col]) > tol:
                rref[r, :] = rref[r, :] - rref[r, col] * rref[row, :]
        pivot_cols.append(col)
        row += 1

    free_cols = [c for c in range(n) if c not in pivot_cols]
    ker_vecs: list[np.ndarray] = []
    for fc in free_cols:
        vec = np.zeros(n, dtype=float)
        vec[fc] = 1.0
        for r_idx, p_col in enumerate(pivot_cols):
            vec[p_col] = -rref[r_idx, fc]
        ker_vecs.append(vec)

    ker_basis = np.column_stack(ker_vecs) if ker_vecs else np.empty((n, 0), dtype=float)
    return im_basis, ker_basis


def change_linear_map_basis(A: np.ndarray, P_cols: np.ndarray) -> np.ndarray:
    """Đổi cơ sở cho ma trận tự đồng cấu A trên không gian n chiều: A' = P^{-1} A P."""
    M = np.asarray(A, dtype=float)
    P = np.asarray(P_cols, dtype=float)
    if M.ndim != 2 or M.shape[0] != M.shape[1] or P.shape != M.shape:
        raise ValueError("A và P phải là ma trận vuông cùng kích thước.")
    P_inv = np.linalg.inv(P)
    return P_inv @ M @ P


def orthogonal_diagonalize_symmetric(A: np.ndarray, tol: float = 1e-10) -> tuple[np.ndarray, np.ndarray]:
    """Dùng phép quay Jacobi để tìm A ≈ P D P^T với P trực giao.

    D chứa các trị riêng theo thứ tự tăng dần. tol là dung sai tương đối
    theo phần tử có trị tuyệt đối lớn nhất của A.
    """
    M = np.asarray(A)
    if M.ndim != 2 or M.shape[0] != M.shape[1]:
        raise ValueError("Ma trận phải vuông.")
    if np.iscomplexobj(M) or not np.isfinite(tol) or tol <= 0:
        raise ValueError("Ma trận phải thực và tol phải dương, hữu hạn.")
    M = np.asarray(M, dtype=float)
    if not np.all(np.isfinite(M)):
        raise ValueError("Các phần tử của ma trận phải hữu hạn.")
    n = M.shape[0]
    P = np.eye(n)
    scale = np.max(np.abs(M), initial=0.0)
    if scale == 0:
        return P, np.zeros_like(M)
    M = M / scale
    if not np.allclose(M, M.T, rtol=0, atol=tol):
        raise ValueError("Ma trận phải đối xứng thực để chéo hóa trực giao.")
    M = (M + M.T) / 2
    threshold = max(tol / n, np.finfo(float).eps)

    for _ in range(50):
        rotated = False
        for p in range(n - 1):
            for q in range(p + 1, n):
                off = M[p, q]
                if abs(off) <= threshold:
                    continue
                rotated = True
                # Chọn góc |theta| <= pi/4 để tránh triệt tiêu số khi tính tan(theta).
                half_gap = (M[q, q] - M[p, p]) / 2
                tangent = off / (abs(half_gap) + np.hypot(half_gap, off))
                if half_gap < 0:
                    tangent = -tangent
                cosine = 1 / np.hypot(1, tangent)
                sine = tangent * cosine

                col_p, col_q = M[:, p].copy(), M[:, q].copy()
                M[p, :] = M[:, p] = cosine * col_p - sine * col_q
                M[q, :] = M[:, q] = sine * col_p + cosine * col_q
                M[p, p] = col_p[p] - tangent * off
                M[q, q] = col_q[q] + tangent * off
                M[p, q] = M[q, p] = 0
                p_vec, q_vec = P[:, p].copy(), P[:, q].copy()
                P[:, p] = cosine * p_vec - sine * q_vec
                P[:, q] = sine * p_vec + cosine * q_vec
        if not rotated:
            eigvals = np.diag(M)
            order = np.argsort(eigvals)
            return P[:, order], np.diag(eigvals[order] * scale)
    raise ValueError("Phép quay Jacobi chưa hội tụ sau 50 lượt.")


def matrix_power_via_diag(A: np.ndarray, k: int) -> np.ndarray:
    """Tính lũy thừa A^k (k nguyên >= 0) của ma trận đối xứng thực qua chéo hóa trực giao P D^k P^T."""
    if not isinstance(k, (int, np.integer)) or k < 0:
        raise ValueError("Số mũ k phải là số nguyên không âm.")
    M = np.asarray(A, dtype=float)
    n = M.shape[0]
    if k == 0:
        return np.eye(n, dtype=float)
    P, D = orthogonal_diagonalize_symmetric(M)
    d_pow = np.diag(np.diag(D) ** k)
    return P @ d_pow @ P.T


def is_positive_definite_sylvester(A: np.ndarray, tol: float = 1e-12) -> bool:
    """Kiểm tra ma trận đối xứng/Hermitian xác định dương bằng tiêu chuẩn định thức con chính Sylvester."""
    M = np.asarray(A)
    if M.ndim != 2 or M.shape[0] != M.shape[1]:
        raise ValueError("Ma trận phải vuông.")
    if not np.allclose(M, M.conj().T, atol=tol):
        return False
    n = M.shape[0]
    for k in range(1, n + 1):
        sub = M[:k, :k]
        det_k = np.linalg.det(sub)
        if np.real(det_k) <= tol or abs(np.imag(det_k)) > tol:
            return False
    return True


def cholesky_decompose(A: np.ndarray, tol: float = 1e-12) -> np.ndarray:
    """
    Tự cài khai triển Cholesky: A = L @ L^H cho ma trận Hermitian/đối xứng xác định dương.
    Trả về ma trận tam giác dưới L.
    """
    M = np.asarray(A)
    if M.ndim != 2 or M.shape[0] != M.shape[1]:
        raise ValueError("Ma trận phải vuông.")
    if not is_positive_definite_sylvester(M, tol=tol):
        raise ValueError("Ma trận không xác định dương.")

    is_complex = np.iscomplexobj(M)
    dtype = np.complex128 if is_complex else np.float64
    M_c = M.astype(dtype, copy=False)
    n = M_c.shape[0]
    L = np.zeros((n, n), dtype=dtype)

    for i in range(n):
        for j in range(i + 1):
            s = np.vdot(L[j, :j], L[i, :j]) if is_complex else float(np.dot(L[i, :j], L[j, :j]))
            if i == j:
                val = np.real(M_c[i, i] - s)
                if val <= tol:
                    raise ValueError("Ma trận không xác định dương (suy biến số học).")
                L[i, j] = np.sqrt(val)
            else:
                L[i, j] = (M_c[i, j] - s) / L[j, j]
    return L


def pca_from_scratch(X: np.ndarray, k: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """
    PCA từ đầu:
    - X có shape (n_samples, n_features)
    - Trả về (X_proj, components, explained_variance) với components shape (n_features, k).
    """
    data = np.asarray(X, dtype=float)
    if data.ndim != 2:
        raise ValueError("X phải là ma trận 2D (n_samples, n_features).")
    n, d = data.shape
    if n < 2 or not (1 <= k <= d):
        raise ValueError("Cần n >= 2 và 1 <= k <= số chiều đặc trưng.")

    centered = data - np.mean(data, axis=0, keepdims=True)
    cov = (centered.T @ centered) / (n - 1)
    P, D = orthogonal_diagonalize_symmetric(cov)
    eigvals = np.diag(D)
    order = np.argsort(eigvals)[::-1]
    eigvals_sorted = eigvals[order]
    P_sorted = P[:, order]

    components = P_sorted[:, :k]
    X_proj = centered @ components
    return X_proj, components, eigvals_sorted[:k]


def plot_unit_balls_r2(
    ords: list[float | str] | None = None,
    save_path: str | Path | None = None,
    num_points: int = 361,
) -> plt.Figure:
    """Vẽ biên các hình cầu đơn vị trong R^2 theo những chuẩn được chọn."""
    if ords is None:
        ords = [1.0, 2.0, 4.0, "inf"]

    fig, ax = plt.subplots()
    for ord_val in ords:
        xs, ys = unit_ball_r2(ord=ord_val, num_points=num_points)
        ord_label = str(ord_val) if isinstance(ord_val, str) else f"{ord_val:g}"
        ax.plot(xs, ys, label=f"||x||_{ord_label}")

    ax.set_aspect("equal")
    ax.set_xlabel("x_1")
    ax.set_ylabel("x_2")
    ax.legend()

    if save_path is not None:
        fig.savefig(save_path, bbox_inches="tight")

    return fig

def inner_product(
    u: np.ndarray,
    v: np.ndarray,
    G: np.ndarray | None = None,
    tol: float = 1e-12,
) -> float | complex:
    is_complex = np.iscomplexobj(u) or np.iscomplexobj(v) or (G is not None and np.iscomplexobj(G))
    dtype = np.complex128 if is_complex else np.float64

    vec_u = np.asarray(u, dtype=dtype).ravel()
    vec_v = np.asarray(v, dtype=dtype).ravel()
    if vec_u.size == 0 or vec_u.shape != vec_v.shape:
        raise ValueError("Hai vector phai khac rong va cung so chieu.")

    if G is None:
        val = np.vdot(vec_v, vec_u) if is_complex else float(np.dot(vec_u, vec_v))
        return complex(val) if is_complex else float(np.real(val))

    gram = np.asarray(G, dtype=dtype)
    if gram.ndim != 2 or gram.shape[0] != gram.shape[1] or gram.shape[0] != vec_u.size:
        raise ValueError("Ma tran G phai vuong va cung chieu voi vector.")
    if not is_positive_definite_sylvester(gram, tol=tol):
        raise ValueError("Ma tran trong so G phai xac dinh duong.")

    quad = vec_u.conj().T @ gram @ vec_v if is_complex else float(vec_u.T @ gram @ vec_v)
    return complex(quad) if is_complex else float(np.real(quad))

def matrix_trace(A: np.ndarray) -> float | complex:
    """Tính vết của ma trận vuông A: tr(A) = sum_{i=1}^n a_{ii}."""
    M = np.asarray(A)
    if M.ndim != 2 or M.shape[0] != M.shape[1] or M.shape[0] == 0:
        raise ValueError("Ma trận phải vuông và khác rỗng.")
    dtype = np.complex128 if np.iscomplexobj(M) else np.float64
    M_c = M.astype(dtype, copy=False)
    tr = sum(M_c[i, i] for i in range(M_c.shape[0]))
    return complex(tr) if dtype == np.complex128 else float(np.real(tr))


def characteristic_poly_coeffs(A: np.ndarray) -> np.ndarray:
    """
    Trả về hệ số đa thức đặc trưng p(lambda) = det(A - lambda * I) theo bậc giảm dần
    (tương thích thứ tự của np.poly / np.roots).
    """
    M = np.asarray(A, dtype=np.float64)
    if M.ndim != 2 or M.shape[0] != M.shape[1] or M.shape[0] == 0:
        raise ValueError("Ma trận phải vuông và khác rỗng.")
    return np.asarray(np.poly(M), dtype=np.float64)


def eigenspace_basis(A: np.ndarray, lam: float, tol: float = 1e-8) -> np.ndarray:
    """
    Tìm cơ sở của không gian riêng N_lambda = Ker(A - lambda * I) cho ma trận vuông A.
    Trả về ma trận cột kích thước (n, k) với k là số chiều hình học của N_lambda.
    """
    M = np.asarray(A, dtype=np.float64)
    if M.ndim != 2 or M.shape[0] != M.shape[1] or M.shape[0] == 0:
        raise ValueError("Ma trận phải vuông và khác rỗng.")
    n = M.shape[0]
    _, ker = image_and_kernel_basis(M - float(lam) * np.eye(n, dtype=np.float64), tol=tol)
    return ker


def _solve_linear_system_gauss(C: np.ndarray, B: np.ndarray, tol: float = 1e-10) -> np.ndarray:
    """Giải hệ phương trình tuyến tính C X = B bằng khử Gauss–Jordan (dùng cho đổi cơ sở ánh xạ)."""
    M = np.array(C, dtype=np.float64, copy=True)
    rhs = np.array(B, dtype=np.float64, copy=True)
    if M.ndim != 2 or M.shape[0] != M.shape[1]:
        raise ValueError("Ma trận hệ số C phải vuông.")
    if rhs.ndim == 1:
        rhs = rhs.reshape(-1, 1)
    if rhs.shape[0] != M.shape[0]:
        raise ValueError("Kích thước vế phải không khớp với ma trận hệ số.")

    n = M.shape[0]
    aug = np.hstack([M, rhs])
    for col in range(n):
        piv = col + int(np.argmax(np.abs(aug[col:, col])))
        if abs(aug[piv, col]) <= tol:
            raise ValueError("Ma trận cơ sở suy biến hoặc phụ thuộc tuyến tính.")
        if piv != col:
            aug[[col, piv]] = aug[[piv, col]]
        aug[col, :] = aug[col, :] / aug[col, col]
        for r in range(n):
            if r != col and abs(aug[r, col]) > tol:
                aug[r, :] = aug[r, :] - aug[r, col] * aug[col, :]
    return aug[:, n:]


def linear_map_matrix_between_bases(
    A_std: np.ndarray,
    B_in_cols: np.ndarray,
    B_out_cols: np.ndarray,
    tol: float = 1e-10,
) -> np.ndarray:
    """
    Tìm ma trận biểu diễn của ánh xạ tuyến tính f (có ma trận chính tắc A_std kích thước m x n)
    từ cơ sở đầu vào B_in_cols (kích thước n x n) sang cơ sở đầu ra B_out_cols (kích thước m x m).
    Với [x]_{B_in} là tọa độ input theo B_in, tọa độ output theo B_out là:
    [f(x)]_{B_out} = M_{B_out <- B_in} @ [x]_{B_in}, trong đó M = B_out^{-1} @ A_std @ B_in.
    """
    A = np.asarray(A_std, dtype=np.float64)
    B_in = np.asarray(B_in_cols, dtype=np.float64)
    B_out = np.asarray(B_out_cols, dtype=np.float64)

    if A.ndim != 2 or B_in.ndim != 2 or B_out.ndim != 2:
        raise ValueError("A_std, B_in_cols và B_out_cols phải là ma trận 2D.")
    m, n = A.shape
    if B_in.shape != (n, n) or B_out.shape != (m, m):
        raise ValueError("Kích thước các ma trận cơ sở không tương thích với ma trận ánh xạ.")
    if matrix_rank_rows(B_in.T, tol=tol) < n or matrix_rank_rows(B_out.T, tol=tol) < m:
        raise ValueError("Hệ cột cơ sở đầu vào hoặc đầu ra phụ thuộc tuyến tính.")

    mapped_in_std = A @ B_in
    return _solve_linear_system_gauss(B_out, mapped_in_std, tol=tol)
