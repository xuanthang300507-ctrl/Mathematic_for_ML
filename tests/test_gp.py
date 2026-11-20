"""Kiểm thử cho module optim/gp.py (Quy hoạch hình học bằng đổi biến log)."""
import json

import numpy as np

from optim.gp import Posynomial, giai_bai_toan_hinh_hop, solve_gp


def test_gp_hinh_hop_the_tich_8():
    """Hình hộp thể tích V = 8 phải cho kích thước (2, 2, 2) và diện tích S* = 24."""
    kq = giai_bai_toan_hinh_hop(8.0)
    assert kq["thanh_cong"] is True
    assert kq["kha_thi"] is True
    assert np.allclose(kq["x"], [2.0, 2.0, 2.0], atol=1e-5)
    assert np.isclose(kq["gia_tri_toi_uu"], 24.0, atol=1e-5)
    assert '"bai_toan": "quy_hoach_hinh_hoc"' in json.dumps(kq, ensure_ascii=False)


def test_gp_hinh_hop_the_tich_phan_so():
    """Hình hộp thể tích V = 27/8 cho cạnh (3/2, 3/2, 3/2) và diện tích S* = 27/2."""
    kq = giai_bai_toan_hinh_hop(27.0 / 8.0)
    assert kq["thanh_cong"] is True
    assert np.allclose(kq["x"], [1.5, 1.5, 1.5], atol=1e-5)
    assert np.isclose(kq["gia_tri_toi_uu"], 13.5, atol=1e-5)


def test_gp_co_rang_buoc_dang_thuc_monomial():
    """Kiểm tra GP có ràng buộc đẳng thức monomial: min x1 + x2 s.t. (1/4)*x1*x2 = 1 => (2, 2), f*=4."""
    kq = solve_gp(
        so_bien=2,
        muc_tieu=Posynomial([(1.0, [1.0, 0.0]), (1.0, [0.0, 1.0])]),
        rang_buoc_eq=[(0.25, [1.0, 1.0])],
    )
    assert kq["thanh_cong"] is True
    assert np.allclose(kq["x"], [2.0, 2.0], atol=1e-5)
    assert np.isclose(kq["gia_tri_toi_uu"], 4.0, atol=1e-5)
