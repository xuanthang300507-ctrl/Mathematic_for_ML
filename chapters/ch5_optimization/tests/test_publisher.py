"""Kiểm thử cho Bài toán Nhà xuất bản trong thư mục 'Áp dụng thực tế'."""
import importlib.util
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
_PATH = ROOT / "Áp dụng thực tế" / "bai_toan_nha_xuat_ban.py"
_SPEC = importlib.util.spec_from_file_location("bai_toan_nha_xuat_ban", _PATH)
_MOD = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(_MOD)

giai_bai_toan_nha_xuat_ban = _MOD.giai_bai_toan_nha_xuat_ban
tao_cau_hinh_tu_tham_so = _MOD.tao_cau_hinh_tu_tham_so
tao_cau_hinh_tong_quat = _MOD.tao_cau_hinh_tong_quat


def test_nha_xuat_ban_khop_nghiem_tay():
    """Bài Nhà xuất bản chuẩn phải ra x=(800, 0, 0, 600), chi phí 64 000 và khả thi."""
    kq = giai_bai_toan_nha_xuat_ban()
    assert kq["thanh_cong"] is True
    assert np.allclose(kq["x"], [800.0, 0.0, 0.0, 600.0], atol=1e-6)
    assert np.isclose(kq["gia_tri_toi_uu"], 64000.0, atol=1e-6)
    assert kq["kiem_tra_kha_thi"]["kha_thi"] is True
    assert kq["nghiem_nguyen"] is True
    assert kq["khop_nghiem_tay"] is True
    assert len(kq["cac_buoc"]) == 5
    # Đảm bảo serialize được sang JSON cho HTML host
    assert '"ma_bai_toan": "nha_xuat_ban"' in json.dumps(kq, ensure_ascii=False)


def test_nha_xuat_ban_tham_so_tuy_chinh():
    """Kiểm tra giải bài toán với tham số tùy chỉnh."""
    ch = tao_cau_hinh_tu_tham_so(
        nhu_cau_a=100.0,
        nhu_cau_b=100.0,
        ton_kho_c=150.0,
        ton_kho_d=150.0,
        don_gia=[10.0, 20.0, 30.0, 5.0],
    )
    kq = giai_bai_toan_nha_xuat_ban(ch)
    assert kq["thanh_cong"] is True
    assert kq["kiem_tra_kha_thi"]["kha_thi"] is True
    assert np.allclose(kq["x"], [100.0, 0.0, 0.0, 100.0], atol=1e-6)
    assert np.isclose(kq["gia_tri_toi_uu"], 1500.0, atol=1e-6)


def test_nha_xuat_ban_mo_rong_2x3():
    """Kiểm tra trường hợp tổng quát 2 NXB x 3 đích đến (6 biến)."""
    ch = tao_cau_hinh_tong_quat(
        ton_kho=[500.0, 600.0],
        nhu_cau=[300.0, 400.0, 200.0],
        ma_tran_don_gia=[
            [10.0, 30.0, 50.0],
            [40.0, 20.0, 10.0],
        ],
    )
    kq = giai_bai_toan_nha_xuat_ban(ch)
    assert kq["thanh_cong"] is True
    assert kq["kiem_tra_kha_thi"]["kha_thi"] is True
    assert kq["nghiem_nguyen"] is True
    assert len(kq["x"]) == 6
    assert len(kq["ma_tran_phuong_an"]) == 2
    assert len(kq["ma_tran_phuong_an"][0]) == 3
    # NXB_1 -> Dich_1 (300*10=3000), NXB_2 -> Dich_2 (400*20=8000) & Dich_3 (200*10=2000) => 13000
    assert np.isclose(kq["gia_tri_toi_uu"], 13000.0, atol=1e-6)
