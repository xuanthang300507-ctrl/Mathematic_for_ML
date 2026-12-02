"""Kiểm thử cho module 'Áp dụng thực tế/vantai2-maucat.py' (Cắt thanh LP)."""
import importlib.util
import json
from pathlib import Path

import numpy as np

from optim.lp import check_feasible, recover_from_standard, solve_lp, to_standard_form

ROOT = Path(__file__).resolve().parent.parent
_PATH = ROOT / "Áp dụng thực tế" / "vantai2-maucat.py"
_SPEC = importlib.util.spec_from_file_location("vantai2_maucat", _PATH)
_MOD = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(_MOD)

giai_cat_thanh_lp = _MOD.giai_cat_thanh_lp
giai_cat_thanh_milp = _MOD.giai_cat_thanh_milp
liet_ke_mau_cat = _MOD.liet_ke_mau_cat
so_sanh_lp_va_milp = _MOD.so_sanh_lp_va_milp
tao_cau_hinh_cat_thanh = _MOD.tao_cau_hinh_cat_thanh


def test_liet_ke_mau_cat_toi_dai():
    """Với L=10, l=[4, 3, 2], có đúng 8 mẫu cắt tối đại hợp lệ."""
    kq = liet_ke_mau_cat(10.0, [4.0, 3.0, 2.0], chi_lay_toi_dai=True)
    assert kq["so_mau"] == 8
    for mau in kq["cac_mau"]:
        assert mau["tong_do_dai"] <= 10.0 + 1e-9
        assert 0.0 <= mau["phan_du"] < 2.0 - 1e-9


def test_giai_cat_thanh_lp_thoa_rang_buoc():
    """Nghiệm LP nới lỏng của bài cắt thanh phải thỏa A x >= d và qua check_feasible."""
    kq = giai_cat_thanh_lp()
    assert kq["thanh_cong"] is True
    assert kq["kiem_tra_kha_thi"]["kha_thi"] is True
    nhu_cau = np.array(kq["cau_hinh"]["nhu_cau"], dtype=float)
    san_luong = np.array(kq["san_luong_thuc_te"], dtype=float)
    assert np.all(san_luong >= nhu_cau - 1e-7)
    assert np.all(np.array(kq["x"], dtype=float) >= -1e-7)
    assert '"ma_bai_toan": "cat_thanh"' in json.dumps(kq, ensure_ascii=False)


def test_cat_thanh_lp_dang_chuan() -> None:
    """So với cận theo tổng chiều dài và kiểm tra cả hai dạng ràng buộc."""
    lp = giai_cat_thanh_lp()
    a = np.asarray(lp["ma_tran_a"])
    cau_hinh = lp["cau_hinh"]
    demand = np.asarray(cau_hinh["nhu_cau"])
    c = np.ones(a.shape[1])
    std = to_standard_form(c, A_ub=-a, b_ub=-demand)
    result = solve_lp(std["c_std"], A_eq=std["A_std"], b_eq=std["b_std"])

    assert result["thanh_cong"] is True
    z = np.asarray(result["x"])
    np.testing.assert_allclose(np.asarray(std["A_std"]) @ z, std["b_std"], atol=1e-7, rtol=0)
    assert z.min() >= -1e-7
    x = recover_from_standard(z, std)
    assert check_feasible(x, A_ub=-a, b_ub=-demand)["kha_thi"] is True

    total_length = np.dot(cau_hinh["chieu_dai_con"], demand)
    lower_bound = total_length / cau_hinh["chieu_dai_thanh_goc"]
    np.testing.assert_allclose(
        [np.sum(x), result["gia_tri_toi_uu"], lp["tong_so_thanh_lp"]],
        lower_bound, atol=1e-7, rtol=0,
    )


def test_cat_thanh_tuy_chinh():
    """Kiểm tra bài cắt thanh tùy chỉnh L=12, l=[5, 4], d=[10, 12]."""
    ch = tao_cau_hinh_cat_thanh(12.0, [5.0, 4.0], [10.0, 12.0])
    kq = giai_cat_thanh_lp(ch)
    assert kq["thanh_cong"] is True
    assert kq["kiem_tra_kha_thi"]["kha_thi"] is True
    assert np.all(np.array(kq["san_luong_thuc_te"]) >= np.array([10.0, 12.0]) - 1e-7)


def test_cat_thanh_milp_va_so_sanh_lp():
    """Nghiệm MILP phải nguyên, khả thi, và thỏa Z_LP* <= ceil(Z_LP*) <= Z_MILP*."""
    ss = so_sanh_lp_va_milp()
    kq_milp = ss["ket_qua_milp"]
    assert kq_milp["thanh_cong"] is True
    assert kq_milp["nghiem_nguyen"] is True
    assert kq_milp["kiem_tra_kha_thi"]["kha_thi"] is True
    assert ss["thoa_quan_he_can"] is True
    assert ss["z_milp"] >= ss["ceil_z_lp"] >= ss["z_lp"]
    assert ss["gap_phan_tram"] >= 0.0
    assert '"bai_toan": "so_sanh_cat_thanh_lp_milp"' in json.dumps(ss, ensure_ascii=False)
