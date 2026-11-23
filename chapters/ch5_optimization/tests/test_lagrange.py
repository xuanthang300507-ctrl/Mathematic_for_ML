"""Kiểm thử cho module optim/lagrange.py (phần giải tích SymPy)."""
import json

import numpy as np

from optim.lagrange import (
    giai_bai_mau_lagrange,
    so_sanh_giai_tich_va_so,
    solve_lagrange_symbolic,
)


def test_lagrange_giai_tich_bai_mau():
    """Bài mẫu min x^2 + y^2 s.t. x + y = 1 phải ra x=(0.5, 0.5), lambda=-1, f=0.5."""
    kq = giai_bai_mau_lagrange()
    assert kq["thanh_cong"] is True
    ng = kq["nghiem_chinh"]
    assert np.allclose(ng["x"], [0.5, 0.5], atol=1e-12)
    assert np.allclose(ng["lambda"], [-1.0], atol=1e-12)
    assert np.isclose(ng["f"], 0.5, atol=1e-12)
    assert ng["x_bieu_tuong"] == {"x": "1/2", "y": "1/2"}
    assert ng["lambda_bieu_tuong"] == {"lam": "-1"}
    assert ng["f_bieu_tuong"] == "1/2"
    assert '"phuong_phap": "lagrange_giai_tich_sympy"' in json.dumps(kq, ensure_ascii=False)


def test_lagrange_giai_tich_nhieu_rang_buoc():
    """Kiểm tra bài 3 biến, 2 ràng buộc: min x^2 + y^2 + z^2 s.t. x+y+z=3, x-y=0."""
    kq = solve_lagrange_symbolic(
        "x**2 + y**2 + z**2",
        ["x + y + z = 3", "x - y = 0"],
        ["x", "y", "z"],
    )
    assert kq["thanh_cong"] is True
    ng = kq["nghiem_chinh"]
    assert np.allclose(ng["x"], [1.0, 1.0, 1.0], atol=1e-12)
    assert np.isclose(ng["f"], 3.0, atol=1e-12)


def test_lagrange_so_va_doi_chieu_bai_mau():
    """Newton-KKT trên bài mẫu khớp giải tích SymPy với sai khác < 1e-8."""
    ss = so_sanh_giai_tich_va_so()
    assert ss["ket_qua_so"]["thanh_cong"] is True
    assert ss["sai_khac_x"] < 1e-8
    assert ss["sai_khac_lambda"] < 1e-8
    assert ss["dat_nguong_1e_8"] is True
    assert '"phuong_phap": "so_sanh_lagrange_giai_tich_va_so"' in json.dumps(ss, ensure_ascii=False)


def test_lagrange_so_phi_tuyen():
    """Newton-KKT trên ràng buộc phi tuyến: min x + y s.t. x^2 + y^2 = 2."""
    ss = so_sanh_giai_tich_va_so(
        f_expr="x + y",
        constraints=["x**2 + y**2 = 2"],
        vars_list=["x", "y"],
        x0=[-1.5, -0.5],
        lam0=[1.0],
    )
    assert ss["ket_qua_so"]["thanh_cong"] is True
    assert np.allclose(ss["ket_qua_so"]["x"], [-1.0, -1.0], atol=1e-8)
    assert ss["dat_nguong_1e_8"] is True
