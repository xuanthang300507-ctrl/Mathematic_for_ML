"""Kiểm thử cho module 'Áp dụng thực tế/vantai1.py' (vận tải cân bằng & mở)."""
import importlib.util
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
_PATH = ROOT / "Áp dụng thực tế" / "vantai1.py"
_SPEC = importlib.util.spec_from_file_location("vantai1", _PATH)
_MOD = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(_MOD)

giai_bai_toan_van_tai = _MOD.giai_bai_toan_van_tai
tao_cau_hinh_mac_dinh_can_bang = _MOD.tao_cau_hinh_mac_dinh_can_bang
tao_cau_hinh_mac_dinh_mo = _MOD.tao_cau_hinh_mac_dinh_mo
tao_cau_hinh_van_tai = _MOD.tao_cau_hinh_van_tai


def test_van_tai_mo_du_cung_bang_can_bang():
    """Vận tải mở dư cung (thêm điểm thu giả giá 0) có chi phí bằng đúng dạng cân bằng."""
    kq_mo = giai_bai_toan_van_tai(tao_cau_hinh_mac_dinh_mo())
    kq_cb = giai_bai_toan_van_tai(tao_cau_hinh_mac_dinh_can_bang())

    assert kq_mo["thanh_cong"] is True
    assert kq_cb["thanh_cong"] is True
    assert kq_mo["thong_tin_can_bang"]["loai_van_tai"] == "mo_du_cung"
    assert kq_mo["thong_tin_can_bang"]["loai_diem_gia"] == "diem_thu_gia"
    assert np.isclose(kq_mo["thong_tin_can_bang"]["gia_tri_gia"], 400.0)

    assert np.isclose(kq_mo["gia_tri_toi_uu"], 64000.0, atol=1e-6)
    assert np.isclose(kq_mo["gia_tri_toi_uu"], kq_cb["gia_tri_toi_uu"], atol=1e-6)
    assert kq_mo["kiem_tra_kha_thi"]["kha_thi"] is True
    assert kq_mo["nghiem_nguyen"] is True
    assert np.allclose(kq_mo["ma_tran_phuong_an_thuc"], [[800.0, 0.0], [0.0, 600.0]])
    assert '"ma_bai_toan": "van_tai"' in json.dumps(kq_mo, ensure_ascii=False)


def test_van_tai_mo_thieu_cung_them_kho_phat_gia():
    """Vận tải mở thiếu cung (sum a_i < sum b_j) tự thêm kho phát giả giá 0."""
    ch_mo = tao_cau_hinh_van_tai(
        nguon_cung=[300.0, 200.0],
        nhu_cau=[250.0, 250.0, 150.0],  # tổng cầu 650 > tổng cung 500 => thiếu 150
        ma_tran_chi_phi=[
            [10.0, 20.0, 30.0],
            [15.0, 10.0, 25.0],
        ],
    )
    ch_cb = tao_cau_hinh_van_tai(
        nguon_cung=[300.0, 200.0, 150.0],
        nhu_cau=[250.0, 250.0, 150.0],
        ma_tran_chi_phi=[
            [10.0, 20.0, 30.0],
            [15.0, 10.0, 25.0],
            [0.0, 0.0, 0.0],
        ],
    )
    kq_mo = giai_bai_toan_van_tai(ch_mo)
    kq_cb = giai_bai_toan_van_tai(ch_cb)

    assert kq_mo["thanh_cong"] is True
    assert kq_mo["thong_tin_can_bang"]["loai_van_tai"] == "mo_thieu_cung"
    assert kq_mo["thong_tin_can_bang"]["loai_diem_gia"] == "kho_phat_gia"
    assert np.isclose(kq_mo["thong_tin_can_bang"]["gia_tri_gia"], 150.0)
    assert np.isclose(kq_mo["gia_tri_toi_uu"], kq_cb["gia_tri_toi_uu"], atol=1e-6)
    assert kq_mo["kiem_tra_kha_thi"]["kha_thi"] is True
    assert kq_mo["nghiem_nguyen"] is True
