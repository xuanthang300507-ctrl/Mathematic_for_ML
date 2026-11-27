"""Kiểm thử cho module optim/qp.py (đa giác -> Gx <= h, QP, chiếu điểm)."""
import json

import numpy as np

from optim.qp import (
    frank_wolfe,
    in_polytope,
    polygon_to_halfspaces,
    project_onto_polygon,
    projected_gradient_descent,
    solve_qp,
)


def test_polygon_to_halfspaces_va_in_polytope():
    """Chuyển hình vuông đơn vị thành Gx <= h (kể cả khi truyền đỉnh theo chiều kim đồng hồ)."""
    vuong_ccw = [[0, 0], [1, 0], [1, 1], [0, 1]]
    vuong_cw = [[0, 0], [0, 1], [1, 1], [1, 0]]

    hs1 = polygon_to_halfspaces(vuong_ccw)
    hs2 = polygon_to_halfspaces(vuong_cw)
    assert hs1["da_dao_chieu"] is False
    assert hs2["da_dao_chieu"] is True

    for hs in (hs1, hs2):
        g_mat, h_vec = hs["G"], hs["h"]
        assert in_polytope([0.5, 0.5], g_mat, h_vec) is True
        assert in_polytope([1.0, 0.0], g_mat, h_vec) is True
        assert in_polytope([1.5, 0.5], g_mat, h_vec) is False


def test_chieu_diem_khop_vi_du_tay():
    """Kiểm tra chiếu điểm lên hình vuông và tam giác khớp kết quả tính tay."""
    vuong = [[0, 0], [1, 0], [1, 1], [0, 1]]
    kq1 = project_onto_polygon([3.0, 1.0], vuong)
    assert kq1["thanh_cong"] is True
    assert np.allclose(kq1["x_chieu"], [1.0, 1.0], atol=1e-6)
    assert np.isclose(kq1["khoang_cach"], 2.0, atol=1e-6)

    # Điểm nằm sẵn bên trong -> khoảng cách = 0
    kq_trong = project_onto_polygon([0.25, 0.75], vuong)
    assert np.allclose(kq_trong["x_chieu"], [0.25, 0.75], atol=1e-6)
    assert np.isclose(kq_trong["khoang_cach"], 0.0, atol=1e-6)

    # Tam giác (0,0), (2,0), (0,2): chiếu (2,2) xuống cạnh huyền x+y=2 => (1,1), khoảng cách sqrt(2)
    tam_giac = [[0, 0], [2, 0], [0, 2]]
    kq2 = project_onto_polygon([2.0, 2.0], tam_giac)
    assert kq2["thanh_cong"] is True
    assert np.allclose(kq2["x_chieu"], [1.0, 1.0], atol=1e-6)
    assert np.isclose(kq2["khoang_cach"], np.sqrt(2.0), atol=1e-6)
    assert '"bai_toan": "chieu_diem_len_da_dien"' in json.dumps(kq2, ensure_ascii=False)


def test_solve_qp_nhanh_cvxopt_du_phong_scipy():
    """Nhánh solver='cvxopt' của solve_qp chạy được (tự dự phòng scipy nếu thiếu cvxopt)."""
    kq = solve_qp(
        P=np.eye(2),
        q=np.array([-3.0, -1.0]),
        G=np.array([[1.0, 0.0], [0.0, 1.0], [-1.0, 0.0], [0.0, -1.0]]),
        h=np.array([1.0, 1.0, 0.0, 0.0]),
        solver="cvxopt",
    )
    assert kq["thanh_cong"] is True
    assert kq["solver_su_dung"] == "cvxopt"
    assert np.allclose(kq["x"], [1.0, 1.0], atol=1e-6)

    # Đối chiếu CVXOPT với SciPy trên cả bài có ràng buộc đẳng thức
    kq_eq_cvx = solve_qp(
        P=np.eye(2),
        q=np.zeros(2),
        A=np.array([[1.0, 1.0], [2.0, 2.0]]),
        b=np.array([1.0, 2.0]),
        solver="cvxopt",
    )
    kq_eq_sci = solve_qp(
        P=np.eye(2),
        q=np.zeros(2),
        A=np.array([[1.0, 1.0]]),
        b=np.array([1.0]),
        solver="scipy",
    )
    assert kq_eq_cvx["thanh_cong"] is True
    assert np.allclose(kq_eq_cvx["x"], kq_eq_sci["x"], atol=1e-6)


def test_projected_gradient_descent_khop_qp():
    """Nghiệm Projected GD trên tam giác khớp chính xác với nghiệm từ solve_qp."""
    tam_giac = [[0, 0], [2, 0], [0, 2]]
    hs = polygon_to_halfspaces(tam_giac)
    g_mat, h_vec = np.array(hs["G"]), np.array(hs["h"])

    # min (1/2) x^T x - [3, 2]^T x  trên tam giác (0,0)-(2,0)-(0,2)
    kq_qp = solve_qp(P=np.eye(2), q=np.array([-3.0, -2.0]), G=g_mat, h=h_vec)
    kq_pgd = projected_gradient_descent(
        f=lambda x: 0.5 * float(np.dot(x, x)) - float(np.dot([3.0, 2.0], x)),
        grad=lambda x: x - np.array([3.0, 2.0]),
        G=g_mat,
        h=h_vec,
        x0=[0.0, 0.0],
        step_size=0.5,
        tol=1e-6,
        max_iter=200,
    )
    assert kq_pgd.converged is True
    assert kq_pgd.extra["nam_trong_da_dien"] is True
    assert np.allclose(kq_pgd.x, kq_qp["x"], atol=1e-5)


def test_frank_wolfe_tien_ve_nghiem_qp():
    """Frank-Wolfe (không cần phép chiếu) tiến về đúng nghiệm QP và luôn khả thi."""
    tam_giac = [[0, 0], [2, 0], [0, 2]]
    hs = polygon_to_halfspaces(tam_giac)
    g_mat, h_vec = np.array(hs["G"]), np.array(hs["h"])

    kq_qp = solve_qp(P=np.eye(2), q=np.array([-3.0, -2.0]), G=g_mat, h=h_vec)
    kq_fw = frank_wolfe(
        f=lambda x: 0.5 * float(np.dot(x, x)) - float(np.dot([3.0, 2.0], x)),
        grad=lambda x: x - np.array([3.0, 2.0]),
        G=g_mat,
        h=h_vec,
        x0=[0.0, 0.0],
        buoc_nhay="line_search",
        tol=1e-6,
        max_iter=300,
    )
    assert kq_fw.extra["nam_trong_da_dien"] is True
    assert np.allclose(kq_fw.x, kq_qp["x"], atol=1e-3)
    assert kq_fw.fs[-1] <= kq_fw.fs[0]
    assert '"buoc_nhay": "line_search"' in json.dumps(kq_fw.extra, ensure_ascii=False)
