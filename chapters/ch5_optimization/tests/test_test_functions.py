"""Kiểm thử cho module optim/test_functions.py (Bước 1)."""
import numpy as np

from optim.test_functions import (
    DANH_SACH_HAM,
    HAM_BINH_PHUONG_TONG_HAI_BIEN,
    HAM_LUY_THUA_BAC_BON,
    HAM_MU_EXP,
    HAM_SIN,
    HAM_TICH_HAI_BIEN,
    HAM_TONG_BINH_PHUONG,
    HAM_TRI_TUYET_DOI,
    _dinh_dang_so,
    _phan_tich_chuoi_diem,
    lay_ham_thu_nghiem,
)


def _xap_xi_grad_sai_phan(ham, diem: np.ndarray, h: float = 1e-6) -> np.ndarray:
    """Tính gradient gần đúng bằng sai phân trung tâm để đối chiếu."""
    n = len(diem)
    grad_so = np.zeros(n, dtype=float)
    for i in range(n):
        buoc = np.zeros(n, dtype=float)
        buoc[i] = h
        grad_so[i] = (ham.f(diem + buoc) - ham.f(diem - buoc)) / (2.0 * h)
    return grad_so


def _xap_xi_hess_sai_phan(ham, diem: np.ndarray, h: float = 1e-5) -> np.ndarray:
    """Tính Hessian gần đúng bằng sai phân trung tâm trên grad để đối chiếu."""
    n = len(diem)
    hess_so = np.zeros((n, n), dtype=float)
    for i in range(n):
        buoc = np.zeros(n, dtype=float)
        buoc[i] = h
        hess_so[:, i] = (ham.grad(diem + buoc) - ham.grad(diem - buoc)) / (2.0 * h)
    return hess_so


def test_tong_binh_phuong_tai_mot_diem():
    """Kiểm tra f, grad, hess của x1^2 + x2^2 tại điểm (3, -4)."""
    diem = np.array([3.0, -4.0])
    assert np.isclose(HAM_TONG_BINH_PHUONG.f(diem), 25.0)
    assert np.allclose(HAM_TONG_BINH_PHUONG.grad(diem), [6.0, -8.0])
    assert np.allclose(HAM_TONG_BINH_PHUONG.hess(diem), [[2.0, 0.0], [0.0, 2.0]])


def test_tich_hai_bien_tai_mot_diem():
    """Kiểm tra f, grad, hess của x1 * x2 tại điểm (2, -5)."""
    diem = np.array([2.0, -5.0])
    assert np.isclose(HAM_TICH_HAI_BIEN.f(diem), -10.0)
    assert np.allclose(HAM_TICH_HAI_BIEN.grad(diem), [-5.0, 2.0])
    assert np.allclose(HAM_TICH_HAI_BIEN.hess(diem), [[0.0, 1.0], [1.0, 0.0]])


def test_ham_mu_exp_tai_mot_diem():
    """Kiểm tra f, grad, hess của exp(x) tại x = 1.5 (và dạng số vô hướng)."""
    x = 1.5
    gia_tri_dung = np.exp(1.5)
    assert np.isclose(HAM_MU_EXP.f([x]), gia_tri_dung)
    assert np.isclose(HAM_MU_EXP.f(x), gia_tri_dung)
    assert np.allclose(HAM_MU_EXP.grad([x]), [gia_tri_dung])
    assert np.allclose(HAM_MU_EXP.hess([x]), [[gia_tri_dung]])


def test_doi_chieu_sai_phan_huu_han():
    """Đối chiếu grad và hess giải tích với sai phân hữu hạn cho các hàm khả vi bậc 2."""
    diem_mau = {
        "tong_binh_phuong": np.array([1.2, -0.7]),
        "tich_hai_bien": np.array([-2.3, 1.5]),
        "ham_mu_exp": np.array([0.8]),
        "luy_thua_bac_bon": np.array([-1.25]),
        "binh_phuong_tong_hai_bien": np.array([0.6, -1.4]),
        "ham_sin": np.array([0.75]),
    }
    for ten, diem in diem_mau.items():
        ham = lay_ham_thu_nghiem(ten)
        assert np.allclose(ham.grad(diem), _xap_xi_grad_sai_phan(ham, diem), atol=1e-6)
        assert np.allclose(ham.hess(diem), _xap_xi_hess_sai_phan(ham, diem), atol=1e-6)


def test_bon_ham_moi_tai_diem():
    """Kiểm tra 4 hàm mới: x^4, (x1+x2)^2, |x|, sin(x)."""
    assert np.isclose(HAM_LUY_THUA_BAC_BON.f([2.0]), 16.0)
    assert np.allclose(HAM_LUY_THUA_BAC_BON.hess([0.0]), [[0.0]])

    assert np.isclose(HAM_BINH_PHUONG_TONG_HAI_BIEN.f([1.0, 2.0]), 9.0)
    assert np.allclose(HAM_BINH_PHUONG_TONG_HAI_BIEN.hess([1.0, 2.0]), [[2.0, 2.0], [2.0, 2.0]])

    assert np.isclose(HAM_TRI_TUYET_DOI.f([-3.5]), 3.5)
    assert np.allclose(HAM_TRI_TUYET_DOI.grad([-3.5]), [-1.0])
    assert HAM_TRI_TUYET_DOI.kha_vi_bac_2 is False
    assert HAM_TRI_TUYET_DOI.hess is None

    assert np.isclose(HAM_SIN.f([np.pi / 2]), 1.0)
    assert np.allclose(HAM_SIN.hess([np.pi / 2]), [[-1.0]])


def _kiem_tra_ngoai_le(loai_loi, ham_goi, *args):
    """Kiểm tra hàm gọi phải ném đúng loại ngoại lệ kỳ vọng."""
    try:
        ham_goi(*args)
    except loai_loi:
        return
    raise AssertionError(f"Kỳ vọng ngoại lệ {loai_loi.__name__} nhưng không xảy ra.")


def test_loi_sai_so_chieu_va_ten():
    """Kiểm tra báo lỗi rõ ràng khi sai số chiều hoặc sai tên hàm."""
    assert len(DANH_SACH_HAM) == 7
    _kiem_tra_ngoai_le(ValueError, HAM_TONG_BINH_PHUONG.f, [1.0, 2.0, 3.0])
    _kiem_tra_ngoai_le(ValueError, HAM_MU_EXP.grad, [1.0, 2.0])
    _kiem_tra_ngoai_le(KeyError, lay_ham_thu_nghiem, "khong_ton_tai")


def test_phan_tich_chuoi_nhap_terminal():
    """Kiểm tra hàm phân tích chuỗi tọa độ (số thực và phân số) nhập từ terminal."""
    assert np.allclose(_phan_tich_chuoi_diem("3 -4", 2), [3.0, -4.0])
    assert np.allclose(_phan_tich_chuoi_diem("3, -4", 2), [3.0, -4.0])
    assert np.allclose(_phan_tich_chuoi_diem("1/2 -3/4", 2), [0.5, -0.75])
    assert np.allclose(_phan_tich_chuoi_diem("1/3", 1), [1.0 / 3.0])
    assert np.allclose(_phan_tich_chuoi_diem("1.5", 1), [1.5])
    _kiem_tra_ngoai_le(ValueError, _phan_tich_chuoi_diem, "1 2 3", 2)
    _kiem_tra_ngoai_le(ValueError, _phan_tich_chuoi_diem, "abc 2", 2)
    _kiem_tra_ngoai_le(ValueError, _phan_tich_chuoi_diem, "1/0 2", 2)


def test_dinh_dang_phan_so_khi_xuat():
    """Kiểm tra xuất kết quả dạng phân số khi là số hữu tỉ và giữ số thực với số vô tỉ."""
    assert _dinh_dang_so(0.5) == "1/2"
    assert _dinh_dang_so(-0.75) == "-3/4"
    assert _dinh_dang_so(1.0 / 3.0) == "1/3"
    assert _dinh_dang_so(25.0) == "25"
    assert _dinh_dang_so(0.0) == "0"
    assert "/" not in _dinh_dang_so(float(np.exp(1.0)))
