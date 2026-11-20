"""Kiểm thử cho module 'Áp dụng thực tế/thuyendao.py' (Con thuyền - Đảo)."""
import importlib.util
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
_PATH = ROOT / "Áp dụng thực tế" / "thuyendao.py"
_SPEC = importlib.util.spec_from_file_location("thuyendao", _PATH)
_MOD = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(_MOD)

giai_hai_mien_loi = _MOD.giai_hai_mien_loi
giai_thuyen_den_dao_tu_dinh = _MOD.giai_thuyen_den_dao_tu_dinh
giai_thuyen_den_dao_tu_gh = _MOD.giai_thuyen_den_dao_tu_gh
tao_cau_hinh_mac_dinh = _MOD.tao_cau_hinh_mac_dinh


def test_thuyen_dao_mac_dinh():
    """Giải cấu hình mẫu giả định a=(6, 4) tới đảo tứ giác [(1,1),(4,1),(4,3),(2,4)]."""
    ch = tao_cau_hinh_mac_dinh()
    kq = giai_thuyen_den_dao_tu_dinh(ch["vi_tri_thuyen"], ch["dinh_dao"])
    assert kq["thanh_cong"] is True
    assert kq["nam_trong_da_dien"] is True
    assert kq["kiem_tra_kha_thi"]["kha_thi"] is True
    assert kq["khoang_cach"] > 0.0
    assert '"ma_bai_toan": "thuyen_dao"' in json.dumps(kq, ensure_ascii=False)


def test_thuyen_dao_dang_gh_truc_tiep():
    """Giải dạng Gx <= h trực tiếp: đảo là [0, 2]^2, thuyền tại (5, 1) => x*=(2, 1), d*=3."""
    g = np.array([[1.0, 0.0], [-1.0, 0.0], [0.0, 1.0], [0.0, -1.0]])
    h = np.array([2.0, 0.0, 2.0, 0.0])
    kq = giai_thuyen_den_dao_tu_gh([5.0, 1.0], g, h)
    assert kq["thanh_cong"] is True
    assert np.allclose(kq["x_cap_bo"], [2.0, 1.0], atol=1e-6)
    assert np.isclose(kq["khoang_cach"], 3.0, atol=1e-6)


def test_thuyen_dao_hai_mien_loi():
    """Khoảng cách giữa hình vuông [0,1]^2 và [3,4]x[0,1] phải bằng 2."""
    c1 = [[0, 0], [1, 0], [1, 1], [0, 1]]
    c2 = [[3, 0], [4, 0], [4, 1], [3, 1]]
    kq = giai_hai_mien_loi(c1, c2)
    assert kq["thanh_cong"] is True
    assert np.isclose(kq["khoang_cach"], 2.0, atol=1e-6)
