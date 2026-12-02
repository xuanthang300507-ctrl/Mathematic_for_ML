from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pytest
from scipy.linalg import null_space

from chapters.ch2_vector_spaces.src.vector_spaces import (
    characteristic_poly_coeffs,
    eigenspace_basis,
    inner_product,
    linear_map_matrix_between_bases,
    matrix_trace,
    change_linear_map_basis,
    change_of_basis_matrix,
    cholesky_decompose,
    extract_basis_and_dim,
    frobenius_norm,
    gram_schmidt_orthonormal,
    image_and_kernel_basis,
    is_linearly_independent,
    is_positive_definite_sylvester,
    linear_map_standard_matrix,
    matrix_power_via_diag,
    orthogonal_diagonalize_symmetric,
    pca_from_scratch,
    plot_unit_balls_r2,
    unit_ball_r2,
    vector_norm,
)


def test_linear_independence_and_basis():
    indep = np.array([[1.0, 0.0, 1.0], [0.0, 1.0, 1.0]])
    assert is_linearly_independent(indep) is True

    dep = np.array([[1.0, 2.0, 3.0], [2.0, 4.0, 6.0], [1.0, 1.0, 0.0]])
    assert is_linearly_independent(dep) is False
    basis, dim = extract_basis_and_dim(dep)
    assert dim == 2
    assert basis.shape == (2, 3)


def test_norms_and_unit_ball():
    x = np.array([3.0, -4.0])
    assert np.isclose(vector_norm(x, ord=2), 5.0)
    assert np.isclose(vector_norm(x, ord="inf"), 4.0)
    assert np.isclose(vector_norm(x, ord=1), 7.0)

    A = np.array([[1.0, 2.0], [2.0, 1.0]])
    assert np.isclose(frobenius_norm(A), np.linalg.norm(A, ord="fro"))

    for ord_val in [1, 2, 4, "inf"]:
        xs, ys = unit_ball_r2(ord=ord_val, num_points=64)
        assert xs.shape == ys.shape
        assert len(xs) >= 4


def test_change_of_basis_r3():
    B = np.array([[1.0, 1.0, 0.0], [1.0, 0.0, 1.0], [0.0, 1.0, 1.0]])
    S = np.eye(3)
    P_b_to_s = change_of_basis_matrix(B, S)
    u_S = np.array([2.0, 3.0, 5.0])
    u_B_from_fn = P_b_to_s @ u_S
    u_B_ref = np.linalg.solve(B, u_S)
    assert np.allclose(u_B_from_fn, u_B_ref, atol=1e-8)


@pytest.mark.parametrize("n", [2, 3, 4])
def test_gram_schmidt_and_qr_oracle(n):
    rng = np.random.default_rng(42 + n)
    A = rng.normal(size=(n, n))
    A = A + 3.0 * np.eye(n)
    Q_rows = gram_schmidt_orthonormal(A)
    Q = Q_rows.T
    assert np.allclose(Q.T @ Q, np.eye(n), atol=1e-8)

    q_ref, _ = np.linalg.qr(A.T)
    proj_self = Q @ (Q.T @ A.T)
    proj_ref = q_ref @ (q_ref.T @ A.T)
    assert np.allclose(proj_self, proj_ref, atol=1e-8)


def test_linear_map_im_ker_and_similarity():
    def f(v):
        x, y, z = v
        return np.array([2 * x, x + y, x - y, x + z], dtype=float)

    M = linear_map_standard_matrix(f, dim_in=3)
    assert M.shape == (4, 3)

    im_b, ker_b = image_and_kernel_basis(M)
    assert im_b.shape[1] + ker_b.shape[1] == 3
    if ker_b.shape[1] > 0:
        assert np.allclose(M @ ker_b, np.zeros((4, ker_b.shape[1])), atol=1e-8)

    ns = null_space(M)
    assert ker_b.shape[1] == ns.shape[1]

    S_sym = np.array([[3.0, -2.0, 0.0], [-2.0, 3.0, 0.0], [0.0, 0.0, 5.0]])
    P = np.array([[1.0, 1.0, 0.0], [0.0, 1.0, 1.0], [1.0, 0.0, 1.0]])
    S_prime = change_linear_map_basis(S_sym, P)
    assert np.allclose(P @ S_prime @ np.linalg.inv(P), S_sym, atol=1e-8)


@pytest.mark.parametrize("size", [2, 3, 4])
def test_orthogonal_diag_and_cholesky(size):
    rng = np.random.default_rng(100 + size)
    X = rng.normal(size=(size, size))
    A = X.T @ X + 2.0 * np.eye(size)

    assert is_positive_definite_sylvester(A) is True
    L = cholesky_decompose(A)
    assert np.allclose(L @ L.T, A, atol=1e-8)
    assert np.allclose(L, np.linalg.cholesky(A), atol=1e-8)

    P, D = orthogonal_diagonalize_symmetric(A)
    assert np.allclose(P.T @ P, np.eye(size), atol=1e-7)
    assert np.allclose(P @ D @ P.T, A, atol=1e-7)
    assert np.isclose(np.trace(A), np.sum(np.diag(D)), atol=1e-7)
    assert np.isclose(np.linalg.det(A), np.prod(np.diag(D)), atol=1e-6)

    A_pow2 = matrix_power_via_diag(A, 2)
    assert np.allclose(A_pow2, A @ A, atol=1e-6)


@pytest.mark.parametrize("angle", [0.0, 0.37])
@pytest.mark.parametrize("scale", [1.0, 1e-12])
def test_orthogonal_diag_nearly_repeated_eigenvalues(angle: float, scale: float) -> None:
    c, s = np.cos(angle), np.sin(angle)
    rotation = np.array([[c, -s], [s, c]])
    A = scale * (rotation @ np.diag([1.0, 1.0000005]) @ rotation.T)
    original = A.copy()

    P, D = orthogonal_diagonalize_symmetric(A)

    np.testing.assert_array_equal(A, original)
    np.testing.assert_allclose(P.T @ P, np.eye(2), rtol=0, atol=1e-12)
    np.testing.assert_allclose(P @ (D / scale) @ P.T, A / scale, rtol=0, atol=1e-10)
    np.testing.assert_allclose(
        np.diag(D) / scale, np.linalg.eigvalsh(A / scale), rtol=0, atol=1e-10
    )


def test_non_positive_definite_raises():
    non_pd = np.array([[-1.0, 0.0], [0.0, 2.0]])
    assert is_positive_definite_sylvester(non_pd) is False
    with pytest.raises(ValueError):
        cholesky_decompose(non_pd)


def test_pca_from_scratch():
    rng = np.random.default_rng(7)
    z1 = rng.normal(0.0, 3.0, size=(80, 1))
    z2 = rng.normal(0.0, 0.5, size=(80, 1))
    X = np.hstack([z1 + z2, z1 - z2, 0.5 * z1])
    proj, comps, var_k = pca_from_scratch(X, k=2)
    assert proj.shape == (80, 2)
    assert comps.shape == (3, 2)
    assert np.allclose(comps.T @ comps, np.eye(2), atol=1e-7)
    assert var_k[0] >= var_k[1]


def test_lecture_example_gram_schmidt_r3():
    A = np.array([[1.0, 1.0, 1.0], [1.0, 1.0, 0.0], [0.0, 1.0, 1.0]])
    Q = gram_schmidt_orthonormal(A).T
    q_ref, _ = np.linalg.qr(A.T)

    assert np.allclose(Q.T @ Q, np.eye(3), atol=1e-8)
    assert np.allclose(Q @ Q.T, q_ref @ q_ref.T, atol=1e-8)


def test_lecture_example_orthogonal_diag_matrix_b():
    B = np.array([[3.0, -2.0, 0.0], [-2.0, 3.0, 0.0], [0.0, 0.0, 5.0]])
    P, D = orthogonal_diagonalize_symmetric(B)

    assert np.allclose(P.T @ P, np.eye(3), atol=1e-8)
    assert np.allclose(P @ D @ P.T, B, atol=1e-8)
    assert np.isclose(np.trace(B), 11.0)
    assert np.isclose(np.linalg.det(B), 25.0)


def test_hermitian_cholesky_and_zero_leading_minor():
    H = np.array([[4 + 0j, 1 - 1j], [1 + 1j, 3 + 0j]])
    assert is_positive_definite_sylvester(H) is True
    L = cholesky_decompose(H)
    assert np.allclose(L @ L.conj().T, H, atol=1e-8)

    zero_leading_minor = np.array([[0.0, 1.0], [1.0, 0.0]])
    assert is_positive_definite_sylvester(zero_leading_minor) is False
    with pytest.raises(ValueError):
        cholesky_decompose(zero_leading_minor)


def test_plot_unit_balls_r2():
    image_path = Path("chapters/ch2_vector_spaces/.tmp_unit_balls.png")
    fig: plt.Figure | None = None
    try:
        fig = plot_unit_balls_r2(
            ords=[1, 2, 4, "inf"],
            save_path=image_path,
            num_points=64,
        )

        assert image_path.exists()
        assert image_path.stat().st_size > 0
    finally:
        if fig is not None:
            plt.close(fig)
        image_path.unlink(missing_ok=True)


def test_inner_product_trace_charpoly_and_eigenspace():
    u = np.array([1.0, 2.0, -1.0])
    v = np.array([3.0, 0.0, 4.0])
    assert np.isclose(inner_product(u, v), -1.0)

    G = np.array([[2.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 3.0]])
    assert np.isclose(inner_product(u, v, G=G), -6.0)

    B = np.array([[3.0, -2.0, 0.0], [-2.0, 3.0, 0.0], [0.0, 0.0, 5.0]])
    assert np.isclose(matrix_trace(B), 11.0)

    coeffs = characteristic_poly_coeffs(B)
    roots = np.sort(np.real(np.roots(coeffs)))
    assert np.allclose(roots, np.array([1.0, 5.0, 5.0]), atol=1e-7)

    ker_5 = eigenspace_basis(B, lam=5.0)
    assert ker_5.shape[1] == 2
    assert np.allclose((B - 5.0 * np.eye(3)) @ ker_5, np.zeros((3, 2)), atol=1e-7)


def test_linear_map_between_bases_and_p2_derivative():
    A_D = np.array([[0.0, 1.0, 0.0], [0.0, 0.0, 2.0], [0.0, 0.0, 0.0]])
    im_b, ker_b = image_and_kernel_basis(A_D)
    assert im_b.shape[1] == 2
    assert ker_b.shape[1] == 1
    assert im_b.shape[1] + ker_b.shape[1] == 3

    B_in = np.array([[1.0, 1.0, 1.0], [0.0, 1.0, 1.0], [0.0, 0.0, 1.0]])
    B_out = np.array([[1.0, 0.0, 1.0], [1.0, 1.0, 0.0], [0.0, 1.0, 1.0]])
    M_bases = linear_map_matrix_between_bases(A_D, B_in, B_out)

    x_coord_in = np.array([2.0, -1.0, 3.0])
    y_coord_out_fn = M_bases @ x_coord_in
    y_coord_out_ref = np.linalg.solve(B_out, A_D @ (B_in @ x_coord_in))
    assert np.allclose(y_coord_out_fn, y_coord_out_ref, atol=1e-8)


def test_eigh_oracle_and_2x2_3x3_sylvester_examples():
    S_2x2 = np.array([[5.0, 2.0], [2.0, 2.0]])
    assert is_positive_definite_sylvester(S_2x2) is True
    L_2x2 = cholesky_decompose(S_2x2)
    assert np.allclose(L_2x2 @ L_2x2.T, S_2x2, atol=1e-8)

    S_3x3_not_pd = np.array([[2.0, 1.0, 0.0], [1.0, 2.0, 0.0], [0.0, 0.0, -1.0]])
    assert is_positive_definite_sylvester(S_3x3_not_pd) is False
    with pytest.raises(ValueError):
        cholesky_decompose(S_3x3_not_pd)

    B = np.array([[3.0, -2.0, 0.0], [-2.0, 3.0, 0.0], [0.0, 0.0, 5.0]])
    _, D = orthogonal_diagonalize_symmetric(B)
    w_ref, _ = np.linalg.eigh(B)
    assert np.allclose(np.sort(np.diag(D)), np.sort(w_ref), atol=1e-7)

