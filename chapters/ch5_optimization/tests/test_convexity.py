"""Kiểm thử cho module optim/convexity.py (Bước 2, 3 & 4)."""
import json

import numpy as np

from optim.convexity import (
    check_by_definition,
    check_by_hessian,
    check_by_sylvester,
    so_sanh_hai_phuong_phap,
)
from optim.test_functions import (
    DANH_SACH_HAM,
    HAM_MU_EXP,
    HAM_TICH_HAI_BIEN,
    HAM_TONG_BINH_PHUONG,
)


def test_tich_hai_bien_bi_bac_bo():
    """Hàm x1 * x2 không lồi nên phải bị bác bỏ khi lấy mẫu cặp điểm."""
    kq = check_by_definition(HAM_TICH_HAI_BIEN, so_mau=300, seed=42)
    assert kq["co_vi_pham"] is True
    assert kq["ket_luan"] == "khong_loi"
    assert kq["phan_vi_du"] is not None
    pv = kq["phan_vi_du"]
    assert pv["ve_trai"] - pv["ve_phai"] > kq["epsilon"]


def test_tong_binh_phuong_khong_bi_bac_bo():
    """Hàm x1^2 + x2^2 lồi nên không bị bác bỏ theo định nghĩa Jensen."""
    kq = check_by_definition(HAM_TONG_BINH_PHUONG, so_mau=300, seed=42)
    assert kq["co_vi_pham"] is False
    assert kq["ket_luan"] == "khong_phat_hien_vi_pham"
    assert kq["phan_vi_du"] is None


def test_ham_mu_exp_khong_bi_bac_bo():
    """Hàm exp(x) lồi nên không bị bác bỏ theo định nghĩa Jensen."""
    kq = check_by_definition(HAM_MU_EXP, so_mau=300, seed=42)
    assert kq["co_vi_pham"] is False
    assert kq["ket_luan"] == "khong_phat_hien_vi_pham"


def test_tai_lap_va_tuan_tu_hoa_json():
    """Cùng seed cho kết quả giống hệt và dữ liệu trả về serialize được sang JSON."""
    kq1 = check_by_definition(HAM_TICH_HAI_BIEN, so_mau=100, seed=7)
    kq2 = check_by_definition(HAM_TICH_HAI_BIEN, so_mau=100, seed=7)
    assert kq1 == kq2
    chuoi_json = json.dumps(kq1, ensure_ascii=False)
    assert '"phuong_phap": "dinh_nghia_jensen"' in chuoi_json


def test_ham_callable_tuy_chinh():
    """Hỗ trợ truyền trực tiếp hàm callable f(x) kèm số chiều."""
    # -x^2 là hàm lõm (không lồi) -> phải bị bác bỏ
    kq = check_by_definition(lambda x: -float(np.sum(x ** 2)), so_chieu=2, so_mau=100, seed=1)
    assert kq["co_vi_pham"] is True


def test_hessian_khop_dinh_nghia_tren_ba_ham():
    """Kết quả check_by_hessian phải khớp check_by_definition trên các hàm khả vi bậc 2."""
    for ham in DANH_SACH_HAM.values():
        kq_dn = check_by_definition(ham, so_mau=200, seed=42)
        kq_hs = check_by_hessian(ham, so_mau=50, seed=42)
        if ham.kha_vi_bac_2:
            assert kq_hs["co_vi_pham"] == kq_dn["co_vi_pham"]
        else:
            assert kq_hs["ket_luan"] == "khong_ap_dung_khong_c2"


def test_hessian_chi_tiet_tung_ham():
    """Kiểm tra phân loại PD, bất định và cấu trúc JSON của check_by_hessian."""
    kq_tong = check_by_hessian(HAM_TONG_BINH_PHUONG, so_mau=20, seed=42)
    assert kq_tong["ket_luan"] == "loi_chat_tren_tap_mau"
    assert np.isclose(kq_tong["lambda_min_toan_cuc"], 2.0)

    kq_tich = check_by_hessian(HAM_TICH_HAI_BIEN, so_mau=20, seed=42)
    assert kq_tich["ket_luan"] == "khong_loi"
    assert kq_tich["phan_vi_du"] is not None
    assert kq_tich["phan_vi_du"]["phan_loai"] == "bat_dinh"
    assert np.allclose(kq_tich["phan_vi_du"]["tri_rieng"], [-1.0, 1.0])
    assert len(kq_tich["phan_vi_du"]["hessian"]) == 2
    assert len(kq_tich["phan_vi_du"]["hessian"][0]) == 2

    kq_exp = check_by_hessian(HAM_MU_EXP, so_mau=20, seed=42)
    assert kq_exp["ket_luan"] == "loi_chat_tren_tap_mau"
    assert kq_exp["lambda_min_toan_cuc"] > 0.0

    # Đảm bảo serialize được sang JSON cho HTML
    assert '"phuong_phap": "hessian_tri_rieng"' in json.dumps(kq_tich, ensure_ascii=False)


def test_hessian_psd_co_tri_rieng_bang_khong():
    """Ma trận PSD có trị riêng bằng 0 (vd: f(x1, x2) = x1^2) cho kết luận loi_tren_tap_mau."""
    kq = check_by_hessian(
        lambda x: np.array([[2.0, 0.0], [0.0, 0.0]]),
        so_chieu=2,
        cac_diem=[np.array([1.0, 2.0])],
    )
    assert kq["co_vi_pham"] is False
    assert kq["ket_luan"] == "loi_tren_tap_mau"
    assert kq["cac_buoc"][0]["phan_loai"] == "nua_xac_dinh_duong"


def test_sylvester_phan_vi_du_bat_buoc():
    """Phản ví dụ bắt buộc: [[0, 0], [0, -1]] có Delta_1=Delta_2=0 nhưng I={2} có det=-1 < 0 => KHÔNG PSD."""
    h = np.array([[0.0, 0.0], [0.0, -1.0]])
    kq = check_by_sylvester(h)
    assert kq["la_pd"] is False
    assert kq["la_psd"] is False
    assert kq["phan_loai"] == "khong_psd"
    assert [m["det"] for m in kq["dinh_thuc_dan_dau"]] == [0.0, 0.0]
    assert kq["phan_vi_du_psd"] is not None
    assert kq["phan_vi_du_psd"]["tap_chi_so"] == [2]
    assert np.isclose(kq["phan_vi_du_psd"]["det"], -1.0)
    assert kq["so_con_chinh"] == 3
    assert '"phuong_phap": "sylvester"' in json.dumps(kq, ensure_ascii=False)


def test_sylvester_pd_va_psd():
    """Kiểm tra tiêu chuẩn Sylvester cho ma trận PD và ma trận PSD thật sự."""
    h_pd = np.array([[2.0, -1.0], [-1.0, 2.0]])
    kq_pd = check_by_sylvester(h_pd)
    assert kq_pd["la_pd"] is True
    assert kq_pd["la_psd"] is True
    assert kq_pd["phan_loai"] == "xac_dinh_duong"

    h_psd = np.array([[1.0, 1.0], [1.0, 1.0]])
    kq_psd = check_by_sylvester(h_psd)
    assert kq_psd["la_pd"] is False
    assert kq_psd["la_psd"] is True
    assert kq_psd["phan_loai"] == "nua_xac_dinh_duong"


def test_bang_so_sanh_hai_phuong_phap_khop_ly_thuyet():
    """Kiểm tra bảng so sánh trên >= 6 hàm (7 hàm) đều khớp lý thuyết."""
    kq = so_sanh_hai_phuong_phap(so_mau_dinh_nghia=200, so_mau_hessian=100, seed=42)
    assert kq["so_luong_ham"] == 7
    assert kq["tat_ca_khop_ly_thuyet"] is True
    theo_ten = {d["ten_ham"]: d for d in kq["bang_so_sanh"]}
    assert theo_ten["tri_tuyet_doi"]["hessian_ket_luan"] == "khong_ap_dung_khong_c2"
    assert theo_ten["binh_phuong_tong_hai_bien"]["hessian_ket_luan"] == "loi_tren_tap_mau"
    assert theo_ten["ham_sin"]["hessian_ket_luan"] == "khong_loi"
    assert '"phuong_phap": "so_sanh_hai_phuong_phap"' in json.dumps(kq, ensure_ascii=False)
