"""Kiểm thử cho module optim/lp.py (solve_lp, check_feasible, drop_redundant_rows)."""
import json

import numpy as np

from optim.lp import (
    check_feasible,
    drop_redundant_rows,
    recover_from_standard,
    solve_lp,
    to_standard_form,
)


def _kiem_tra_ngoai_le(loai_loi, ham_goi, *args, **kwargs):
    """Kiểm tra hàm gọi phải ném đúng loại ngoại lệ kỳ vọng."""
    try:
        ham_goi(*args, **kwargs)
    except loai_loi:
        return
    raise AssertionError(f"Kỳ vọng ngoại lệ {loai_loi.__name__} nhưng không xảy ra.")


def test_solve_lp_nho_va_kha_thi():
    """Giải bài LP nhỏ: min -3x1 - 5x2 s.t. x1<=4, 2x2<=12, 3x1+2x2<=18, x>=0 => x=(2,6), f=-36."""
    c = np.array([-3.0, -5.0])
    a_ub = np.array([[1.0, 0.0], [0.0, 2.0], [3.0, 2.0]])
    b_ub = np.array([4.0, 12.0, 18.0])

    kq = solve_lp(c, A_ub=a_ub, b_ub=b_ub, bounds=(0.0, None))
    assert kq["thanh_cong"] is True
    assert np.allclose(kq["x"], [2.0, 6.0], atol=1e-7)
    assert np.isclose(kq["gia_tri_toi_uu"], -36.0, atol=1e-7)
    assert kq["kiem_tra_kha_thi"]["kha_thi"] is True
    assert '"bai_toan": "quy_hoach_tuyen_tinh"' in json.dumps(kq, ensure_ascii=False)


def test_solve_lp_co_rang_buoc_dang_thuc():
    """Giải LP có ràng buộc đẳng thức x1 + x2 = 1 và cận phân số x1 >= 1/3."""
    c = np.array([2.0, 5.0])
    a_eq = np.array([[1.0, 1.0]])
    b_eq = np.array([1.0])
    kq = solve_lp(c, A_eq=a_eq, b_eq=b_eq, bounds=[(1.0 / 3.0, None), (0.0, None)])
    assert kq["thanh_cong"] is True
    assert np.allclose(kq["x"], [1.0, 0.0], atol=1e-7)
    assert np.isclose(kq["gia_tri_toi_uu"], 2.0, atol=1e-7)


def test_check_feasible_bat_duoc_nghiem_vi_pham():
    """Kiểm tra check_feasible bắt đúng cả 3 loại vi phạm: bất đẳng thức, đẳng thức, cận biến."""
    a_ub = np.array([[1.0, 1.0]])
    b_ub = np.array([4.0])
    a_eq = np.array([[1.0, -1.0]])
    b_eq = np.array([0.0])

    # Nghiệm hợp lệ: (2, 2)
    kt_dung = check_feasible([2.0, 2.0], A_ub=a_ub, b_ub=b_ub, A_eq=a_eq, b_eq=b_eq, bounds=(0.0, 5.0))
    assert kt_dung["kha_thi"] is True

    # Vi phạm bất đẳng thức: (3, 3) => x1+x2 = 6 > 4
    kt_ub = check_feasible([3.0, 3.0], A_ub=a_ub, b_ub=b_ub, A_eq=a_eq, b_eq=b_eq, bounds=(0.0, 5.0))
    assert kt_ub["kha_thi"] is False
    assert kt_ub["vi_pham_ub_max"] > 1.0

    # Vi phạm đẳng thức: (2, 1) => x1 - x2 = 1 != 0
    kt_eq = check_feasible([2.0, 1.0], A_ub=a_ub, b_ub=b_ub, A_eq=a_eq, b_eq=b_eq, bounds=(0.0, 5.0))
    assert kt_eq["kha_thi"] is False
    assert kt_eq["vi_pham_eq_max"] > 0.5

    # Vi phạm cận dưới: (-1, -1)
    kt_can = check_feasible([-1.0, -1.0], A_ub=a_ub, b_ub=b_ub, bounds=(0.0, 5.0))
    assert kt_can["kha_thi"] is False
    assert kt_can["vi_pham_can_duoi"] >= 1.0


def test_drop_redundant_rows():
    """Loại bỏ hàng phụ thuộc tuyến tính trong A_eq và báo lỗi khi mâu thuẫn."""
    a = np.array([[1.0, 1.0], [2.0, 2.0], [1.0, -1.0]])
    b = np.array([3.0, 6.0, 1.0])
    a_rut, b_rut, giu = drop_redundant_rows(a, b)
    assert a_rut.shape == (2, 2)
    assert giu == [0, 2]
    assert np.allclose(b_rut, [3.0, 1.0])

    # Hàng phụ thuộc nhưng vế phải mâu thuẫn: x1+x2=3 và 2x1+2x2=5
    _kiem_tra_ngoai_le(
        ValueError,
        drop_redundant_rows,
        np.array([[1.0, 1.0], [2.0, 2.0]]),
        np.array([3.0, 5.0]),
    )


def test_nhanh_cvxopt_du_phong_scipy():
    """Nhánh solver='cvxopt' vẫn chạy thành công (dùng cvxopt hoặc tự dự phòng scipy)."""
    c = np.array([-3.0, -5.0])
    a_ub = np.array([[1.0, 0.0], [0.0, 2.0], [3.0, 2.0]])
    b_ub = np.array([4.0, 12.0, 18.0])
    kq = solve_lp(c, A_ub=a_ub, b_ub=b_ub, solver="cvxopt")
    assert kq["thanh_cong"] is True
    assert np.allclose(kq["x"], [2.0, 6.0], atol=1e-7)


def test_to_standard_form_bien_bu_va_bien_tu_do():
    """Kiểm tra chuyển dạng chuẩn Az=b, z>=0 với biến bù và biến tự do."""
    # min x1 - x2 s.t. x1 + x2 <= 4, x1 >= 0, x2 tự do (nhưng chặn trên từ x1+x2<=4 và thêm x2 >= -2)
    c = np.array([1.0, 2.0])
    a_ub = np.array([[1.0, 1.0], [0.0, -1.0]])
    b_ub = np.array([4.0, 2.0])
    std = to_standard_form(c, A_ub=a_ub, b_ub=b_ub, bounds=[(0.0, None), (None, None)])

    assert std["so_bien_tu_do"] == 1
    assert std["so_bien_bu"] == 2
    assert std["so_bien_chuan"] == 5  # x1, x2+, x2-, s1, s2
    assert len(std["A_std"]) == 2
    assert len(std["A_std"][0]) == 5

    kq_std = solve_lp(
        std["c_std"],
        A_eq=std["A_std"],
        b_eq=std["b_std"],
        bounds=(0.0, None),
    )
    assert kq_std["thanh_cong"] is True
    x_khoi_phuc = recover_from_standard(kq_std["x"], std)
    assert np.allclose(x_khoi_phuc, [0.0, -2.0], atol=1e-6)
    assert np.isclose(kq_std["gia_tri_toi_uu"] + std["hang_so_muc_tieu"], -4.0, atol=1e-6)


def test_giai_lai_nha_xuat_ban_o_dang_chuan():
    """Giải lại Bài toán Nhà xuất bản ở dạng chuẩn Az=b, z>=0 phải ra đúng 64 000."""
    c = np.array([50.0, 80.0, 100.0, 40.0])
    a_eq = np.array([[1.0, 0.0, 1.0, 0.0], [0.0, 1.0, 0.0, 1.0]])
    b_eq = np.array([800.0, 600.0])
    a_ub = np.array([[1.0, 1.0, 0.0, 0.0], [0.0, 0.0, 1.0, 1.0]])
    b_ub = np.array([1000.0, 800.0])

    std = to_standard_form(c, A_ub=a_ub, b_ub=b_ub, A_eq=a_eq, b_eq=b_eq, bounds=(0.0, None))
    assert std["so_bien_bu"] == 2
    assert std["so_bien_chuan"] == 6  # 4 biến gốc + 2 biến bù

    kq = solve_lp(std["c_std"], A_eq=std["A_std"], b_eq=std["b_std"], bounds=(0.0, None))
    assert kq["thanh_cong"] is True
    x_goc = recover_from_standard(kq["x"], std)
    assert np.allclose(x_goc, [800.0, 0.0, 0.0, 600.0], atol=1e-6)
    assert np.isclose(kq["gia_tri_toi_uu"] + std["hang_so_muc_tieu"], 64000.0, atol=1e-6)
