"""Bài toán Vận tải cân bằng và Vận tải mở (thêm điểm thu giả / kho phát giả).

Cơ sở toán học:
    1. Bài toán Vận tải cân bằng (sum a_i = sum b_j):
        min_x  sum_{i=1..m} sum_{j=1..n} c_{ij} * x_{ij}
        s.t.   sum_{j=1..n} x_{ij} = a_i   (với i = 1..m — nguồn cung tại kho i)
               sum_{i=1..m} x_{ij} = b_j   (với j = 1..n — nhu cầu tại điểm j)
               x_{ij} >= 0

    2. Xử lý bài toán Vận tải mở (sum a_i != sum b_j):
        - Nếu sum a_i > sum b_j: thêm điểm thu giả j = n + 1 với
          b_{n+1} = sum a_i - sum b_j và c_{i, n+1} = 0.
        - Nếu sum a_i < sum b_j: thêm kho phát giả i = m + 1 với
          a_{m+1} = sum b_j - sum a_i và c_{m+1, j} = 0.

Giới hạn:
    - Giải bằng LP liên tục (`solve_lp`); với nguồn cung và nhu cầu nguyên,
      ma trận ràng buộc vận tải hoàn toàn đơn mô-đun nên nghiệm tự động nguyên.
    - Trong bài vận tải mở thiếu cung (sum a_i < sum b_j), lượng hàng từ "kho phát giả"
      chính là phần nhu cầu chưa được đáp ứng thực tế.
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from optim.logger import get_logger, log_experiment
from optim.lp import solve_lp
from optim.test_functions import (
    _dinh_dang_ma_tran,
    _dinh_dang_so,
    _dinh_dang_vector,
    _phan_tich_chuoi_diem,
)

_logger = get_logger("vantai1")


def tao_cau_hinh_van_tai(
    nguon_cung: list[float],
    nhu_cau: list[float],
    ma_tran_chi_phi: list[list[float]],
    ten_kho: list[str] | None = None,
    ten_diem_thu: list[str] | None = None,
    ten_bai_toan: str = "Bài toán Vận tải",
) -> dict[str, Any]:
    """Tạo cấu hình bài toán Vận tải m kho x n điểm thu (JSON-serializable)."""
    m = len(nguon_cung)
    n = len(nhu_cau)
    if m == 0 or n == 0:
        raise ValueError("Số kho (m) và số điểm thu (n) phải >= 1.")
    if any(float(v) < 0 for v in nguon_cung) or any(float(v) < 0 for v in nhu_cau):
        raise ValueError("Nguồn cung và nhu cầu phải không âm.")

    chi_phi = np.asarray(ma_tran_chi_phi, dtype=float)
    if chi_phi.shape != (m, n):
        raise ValueError(
            f"Ma trận chi phí phải có kích thước ({m}, {n}), nhận được {chi_phi.shape}."
        )

    ds_kho = [f"Kho_{i + 1}" for i in range(m)] if ten_kho is None else list(ten_kho)
    ds_diem = [f"Diem_{j + 1}" for j in range(n)] if ten_diem_thu is None else list(ten_diem_thu)
    if len(ds_kho) != m or len(ds_diem) != n:
        raise ValueError("Độ dài `ten_kho` hoặc `ten_diem_thu` không khớp m, n.")

    return {
        "ma_bai_toan": "van_tai",
        "ten_bai_toan": ten_bai_toan,
        "so_kho_goc": m,
        "so_diem_goc": n,
        "ten_kho": ds_kho,
        "ten_diem_thu": ds_diem,
        "nguon_cung": [float(v) for v in nguon_cung],
        "nhu_cau": [float(v) for v in nhu_cau],
        "ma_tran_chi_phi": [[float(v) for v in hang] for hang in chi_phi],
    }


def tao_cau_hinh_mac_dinh_mo() -> dict[str, Any]:
    """Cấu hình mẫu vận tải mở (dư cung: 1000+800=1800 > 800+600=1400)."""
    return tao_cau_hinh_van_tai(
        nguon_cung=[1000.0, 800.0],
        nhu_cau=[800.0, 600.0],
        ma_tran_chi_phi=[[50.0, 80.0], [100.0, 40.0]],
        ten_kho=["C", "D"],
        ten_diem_thu=["A", "B"],
        ten_bai_toan="Bài toán Vận tải mở (dư cung 1800 > 1400)",
    )


def tao_cau_hinh_mac_dinh_can_bang() -> dict[str, Any]:
    """Cấu hình mẫu vận tải cân bằng tương ứng (thêm điểm thu giả 400, giá 0)."""
    return tao_cau_hinh_van_tai(
        nguon_cung=[1000.0, 800.0],
        nhu_cau=[800.0, 600.0, 400.0],
        ma_tran_chi_phi=[[50.0, 80.0, 0.0], [100.0, 40.0, 0.0]],
        ten_kho=["C", "D"],
        ten_diem_thu=["A", "B", "Diem_gia"],
        ten_bai_toan="Bài toán Vận tải cân bằng (tổng cung = tổng cầu = 1800)",
    )


def can_bang_bai_toan_van_tai(cau_hinh: dict[str, Any], tol: float = 1e-9) -> dict[str, Any]:
    """Kiểm tra cân bằng cung-cầu và tự động thêm điểm thu giả hoặc kho phát giả."""
    a = list(cau_hinh["nguon_cung"])
    b = list(cau_hinh["nhu_cau"])
    c_mat = np.asarray(cau_hinh["ma_tran_chi_phi"], dtype=float)
    ten_kho = list(cau_hinh["ten_kho"])
    ten_diem = list(cau_hinh["ten_diem_thu"])

    m_goc, n_goc = len(a), len(b)
    tong_cung = float(sum(a))
    tong_cau = float(sum(b))
    chenh_lech = tong_cung - tong_cau

    if abs(chenh_lech) <= tol:
        loai_van_tai = "can_bang"
        loai_diem_gia = "khong_co"
        gia_tri_gia = 0.0
        c_cb = c_mat
    elif chenh_lech > tol:
        loai_van_tai = "mo_du_cung"
        loai_diem_gia = "diem_thu_gia"
        gia_tri_gia = float(chenh_lech)
        b.append(gia_tri_gia)
        ten_diem.append("Diem_thu_gia")
        cot_khong = np.zeros((m_goc, 1), dtype=float)
        c_cb = np.hstack([c_mat, cot_khong])
    else:
        loai_van_tai = "mo_thieu_cung"
        loai_diem_gia = "kho_phat_gia"
        gia_tri_gia = float(-chenh_lech)
        a.append(gia_tri_gia)
        ten_kho.append("Kho_phat_gia")
        hang_khong = np.zeros((1, n_goc), dtype=float)
        c_cb = np.vstack([c_mat, hang_khong])

    return {
        "loai_van_tai": loai_van_tai,
        "loai_diem_gia": loai_diem_gia,
        "gia_tri_gia": gia_tri_gia,
        "tong_cung_goc": tong_cung,
        "tong_cau_goc": tong_cau,
        "so_kho_cb": len(a),
        "so_diem_cb": len(b),
        "ten_kho_cb": ten_kho,
        "ten_diem_cb": ten_diem,
        "nguon_cung_cb": [float(v) for v in a],
        "nhu_cau_cb": [float(v) for v in b],
        "ma_tran_chi_phi_cb": [[float(v) for v in hang] for hang in c_cb],
    }


def giai_bai_toan_van_tai(
    cau_hinh: dict[str, Any] | None = None,
    solver: str = "scipy",
) -> dict[str, Any]:
    """Giải bài toán Vận tải (cân bằng hoặc mở) theo từng bước, trả về dict JSON-serializable."""
    ch = tao_cau_hinh_mac_dinh_mo() if cau_hinh is None else cau_hinh
    m_goc = int(ch["so_kho_goc"])
    n_goc = int(ch["so_diem_goc"])

    cb = can_bang_bai_toan_van_tai(ch)
    m_cb = cb["so_kho_cb"]
    n_cb = cb["so_diem_cb"]
    so_bien = m_cb * n_cb

    c_mat = np.asarray(cb["ma_tran_chi_phi_cb"], dtype=float)
    c_vec = c_mat.reshape(-1)

    # Xây dựng A_eq (m_cb + n_cb) x (m_cb * n_cb)
    a_eq = np.zeros((m_cb + n_cb, so_bien), dtype=float)
    # m_cb hàng đầu: tổng xuất từ mỗi kho i = a_i
    for i in range(m_cb):
        a_eq[i, i * n_cb : (i + 1) * n_cb] = 1.0
    # n_cb hàng sau: tổng nhận tại mỗi điểm j = b_j
    for j in range(n_cb):
        for i in range(m_cb):
            a_eq[m_cb + j, i * n_cb + j] = 1.0

    b_eq = np.array(cb["nguon_cung_cb"] + cb["nhu_cau_cb"], dtype=float)

    _logger.info(
        "=== BẮT ĐẦU GIẢI VẬN TẢI: %s | loại=%s | cung=%s, cầu=%s ===",
        ch["ten_bai_toan"],
        cb["loai_van_tai"],
        _dinh_dang_so(cb["tong_cung_goc"]),
        _dinh_dang_so(cb["tong_cau_goc"]),
    )
    if cb["loai_diem_gia"] != "khong_co":
        _logger.info(
            "Bước 1 - Thêm %s với lượng = %s và đơn giá = 0.",
            cb["loai_diem_gia"],
            _dinh_dang_so(cb["gia_tri_gia"]),
        )
    _logger.info("Bước 2 - Ma trận A_eq (%dx%d):\n%s", m_cb + n_cb, so_bien, _dinh_dang_ma_tran(a_eq))
    _logger.info("Bước 2 - Vector b_eq = %s", _dinh_dang_vector(b_eq))

    kq_lp = solve_lp(
        c=c_vec,
        A_eq=a_eq,
        b_eq=b_eq,
        bounds=(0.0, None),
        solver=solver,
        tol=1e-7,
    )

    cac_buoc: list[dict[str, Any]] = [
        {
            "buoc": 1,
            "tieu_de": "Kiểm tra cân bằng cung - cầu và xử lý điểm giả",
            "loai_van_tai": cb["loai_van_tai"],
            "loai_diem_gia": cb["loai_diem_gia"],
            "gia_tri_gia": cb["gia_tri_gia"],
            "tong_cung_goc": cb["tong_cung_goc"],
            "tong_cau_goc": cb["tong_cau_goc"],
            "ma_tran_chi_phi_cb": cb["ma_tran_chi_phi_cb"],
        },
        {
            "buoc": 2,
            "tieu_de": "Thiết lập hệ phương trình đẳng thức A_eq x = b_eq",
            "A_eq": [[float(v) for v in hang] for hang in a_eq],
            "b_eq": [float(v) for v in b_eq],
            "c": [float(v) for v in c_vec],
        },
        {
            "buoc": 3,
            "tieu_de": "Giải quy hoạch tuyến tính (LP)",
            "solver_su_dung": kq_lp["solver_su_dung"],
            "thanh_cong_solver": kq_lp["thanh_cong"],
            "x": kq_lp["x"],
            "gia_tri_toi_uu": kq_lp["gia_tri_toi_uu"],
        },
    ]

    ma_tran_day_du: list[list[float]] | None = None
    ma_tran_thuc: list[list[float]] | None = None
    nghiem_nguyen = False

    if kq_lp["thanh_cong"] and kq_lp["x"] is not None:
        x_mat = np.array(kq_lp["x"], dtype=float).reshape(m_cb, n_cb)
        nghiem_nguyen = bool(np.allclose(x_mat, np.round(x_mat), atol=1e-6))
        ma_tran_day_du = [[float(v) for v in hang] for hang in x_mat]
        ma_tran_thuc = [[float(v) for v in hang] for hang in x_mat[:m_goc, :n_goc]]

        cac_buoc.append(
            {
                "buoc": 4,
                "tieu_de": "Kiểm tra khả thi và tách ma trận phương án thực",
                "kiem_tra_kha_thi": kq_lp["kiem_tra_kha_thi"],
                "nghiem_nguyen": nghiem_nguyen,
                "ma_tran_phuong_an_day_du": ma_tran_day_du,
                "ma_tran_phuong_an_thuc": ma_tran_thuc,
            }
        )
        _logger.info(
            "Bước 4 - Chi phí tối ưu = %s, khả thi = %s, nguyên = %s.",
            _dinh_dang_so(kq_lp["gia_tri_toi_uu"]),
            kq_lp["kiem_tra_kha_thi"]["kha_thi"],
            nghiem_nguyen,
        )

    return {
        "ma_bai_toan": ch["ma_bai_toan"],
        "ten_bai_toan": ch["ten_bai_toan"],
        "cau_hinh_goc": ch,
        "thong_tin_can_bang": cb,
        "thanh_cong": kq_lp["thanh_cong"],
        "solver_su_dung": kq_lp["solver_su_dung"],
        "x": kq_lp["x"],
        "ma_tran_phuong_an_day_du": ma_tran_day_du,
        "ma_tran_phuong_an_thuc": ma_tran_thuc,
        "gia_tri_toi_uu": kq_lp["gia_tri_toi_uu"],
        "kiem_tra_kha_thi": kq_lp["kiem_tra_kha_thi"],
        "nghiem_nguyen": nghiem_nguyen,
        "cac_buoc": cac_buoc,
        "gioi_han": (
            "Giải bằng LP liên tục; với bài vận tải thiếu cung, phần từ kho phát giả "
            "biểu thị lượng nhu cầu chưa được đáp ứng."
        ),
    }


def in_ket_qua_van_tai(ket_qua: dict[str, Any]) -> None:
    """In từng bước giải bài toán Vận tải ra terminal."""
    cb = ket_qua["thong_tin_can_bang"]
    print(f"\n=== {ket_qua['ten_bai_toan'].upper()} ===")
    print(f"  Loại bài toán : {cb['loai_van_tai']} (Cung={_dinh_dang_so(cb['tong_cung_goc'])}, Cầu={_dinh_dang_so(cb['tong_cau_goc'])})")
    if cb["loai_diem_gia"] != "khong_co":
        print(f"  Xử lý mở      : Thêm {cb['loai_diem_gia']} = {_dinh_dang_so(cb['gia_tri_gia'])} (chi phí = 0)")
    print("  Ma trận chi phí sau cân bằng:")
    print(_dinh_dang_ma_tran(np.array(cb["ma_tran_chi_phi_cb"])))
    if ket_qua["thanh_cong"] and ket_qua["ma_tran_phuong_an_day_du"] is not None:
        print(f"  Chi phí tối ưu: {_dinh_dang_so(ket_qua['gia_tri_toi_uu'])}")
        print(f"  Khả thi       : {ket_qua['kiem_tra_kha_thi']['kha_thi']} | Nguyên: {ket_qua['nghiem_nguyen']}")
        print("  Ma trận phương án đầy đủ (kể cả điểm giả nếu có):")
        print(_dinh_dang_ma_tran(np.array(ket_qua["ma_tran_phuong_an_day_du"])))
        print("  Ma trận phương án thực:")
        print(_dinh_dang_ma_tran(np.array(ket_qua["ma_tran_phuong_an_thuc"])))


def _nhap_van_tai_tu_terminal() -> dict[str, Any]:
    """Vòng lặp nhập số kho m, số điểm thu n, cung, cầu và ma trận chi phí."""
    m = int(input("Nhập số lượng kho phát (m >= 1): ").strip())
    n = int(input("Nhập số lượng điểm thu (n >= 1): ").strip())
    if m < 1 or n < 1:
        raise ValueError("m và n phải >= 1.")

    cung: list[float] = []
    for i in range(1, m + 1):
        cung.append(float(_phan_tich_chuoi_diem(input(f"  Nguồn cung Kho_{i}: ").strip(), 1)[0]))

    cau: list[float] = []
    for j in range(1, n + 1):
        cau.append(float(_phan_tich_chuoi_diem(input(f"  Nhu cầu Diem_{j}: ").strip(), 1)[0]))

    chi_phi: list[list[float]] = []
    print(f"Nhập ma trận chi phí {m}x{n}:")
    for i in range(1, m + 1):
        hang = _phan_tich_chuoi_diem(input(f"  Chi phí từ Kho_{i} tới {n} điểm thu: ").strip(), n)
        chi_phi.append([float(v) for v in hang])

    return tao_cau_hinh_van_tai(nguon_cung=cung, nhu_cau=cau, ma_tran_chi_phi=chi_phi)


def chay_tuong_tac() -> None:
    """Chạy bài toán Vận tải với 2 chế độ: test nhanh (mở vs cân bằng) hoặc tự nhập."""
    print("\n--- BÀI TOÁN VẬN TẢI (CÂN BẰNG & MỞ) ---")
    print("1. Test nhanh so sánh Vận tải mở (điểm thu giả) vs Vận tải cân bằng")
    print("2. Tự nhập bài toán Vận tải m x n (tự động cân bằng nếu mở)")
    chon = input("Chọn chế độ (1-2): ").strip()
    if chon == "1":
        kq_mo = giai_bai_toan_van_tai(tao_cau_hinh_mac_dinh_mo())
        kq_cb = giai_bai_toan_van_tai(tao_cau_hinh_mac_dinh_can_bang())
        log_experiment(
            "transport_quick_compare",
            {"mo_tong_cung": 1800, "mo_tong_cau": 1400},
            {
                "chi_phi_mo": kq_mo["gia_tri_toi_uu"],
                "chi_phi_can_bang": kq_cb["gia_tri_toi_uu"],
                "bang_nhau": np.isclose(kq_mo["gia_tri_toi_uu"], kq_cb["gia_tri_toi_uu"]),
            },
        )
        in_ket_qua_van_tai(kq_mo)
        in_ket_qua_van_tai(kq_cb)
    elif chon == "2":
        try:
            ch = _nhap_van_tai_tu_terminal()
            kq = giai_bai_toan_van_tai(ch)
            log_experiment(
                "transport_custom",
                {"m": ch["so_kho_goc"], "n": ch["so_diem_goc"], "loai": kq["thong_tin_can_bang"]["loai_van_tai"]},
                {"thanh_cong": kq["thanh_cong"], "chi_phi": kq["gia_tri_toi_uu"]},
            )
            in_ket_qua_van_tai(kq)
        except ValueError as loi:
            print(f"Lỗi đầu vào: {loi}")
    else:
        print("Lựa chọn không hợp lệ.")
