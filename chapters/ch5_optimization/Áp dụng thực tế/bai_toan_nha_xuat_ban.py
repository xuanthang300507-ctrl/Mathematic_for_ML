"""Bài toán Nhà xuất bản tổng quát m nguồn (NXB/kho) x n đích đến (LP).

Đề bài mặc định (2 kho x 2 đích):
    Một NXB nhận được 2 đơn hàng: 800 cuốn tới tỉnh A, 600 cuốn tới tỉnh B.
    NXB hiện có 1000 cuốn ở địa điểm C và 800 cuốn ở địa điểm D.
    Đơn giá vận chuyển (ngàn đồng/cuốn):
        C -> A: 50,  C -> B: 80,  D -> A: 100,  D -> B: 40.

Mô hình toán học tổng quát (m nguồn x n đích):
    Biến x_{i,j} >= 0 là lượng sách chuyển từ nguồn i tới đích j (tổng m*n biến).
    Hàm mục tiêu:
        min  sum_{i=1..m} sum_{j=1..n} c_{i,j} * x_{i,j}
    Ràng buộc:
        sum_{i=1..m} x_{i,j} = nhu_cau[j],   với mỗi đích j = 1..n  (A_eq x = b_eq)
        sum_{j=1..n} x_{i,j} <= ton_kho[i],  với mỗi nguồn i = 1..m (A_ub x <= b_ub)
        x_{i,j} >= 0

Đối chiếu nghiệm tay bộ mặc định (AI_RULES.md):
    x* = (800, 0, 0, 600), tổng chi phí = 64 000 (ngàn đồng).

Giới hạn:
    `solve_lp` giải mô hình LP liên tục (x >= 0). Với bài toán vận tải có
    vế phải nguyên, ma trận ràng buộc hoàn toàn đơn mô-đun nên nghiệm LP liên tục
    tự động nguyên; nếu tổng tồn kho < tổng nhu cầu thì bài toán vô nghiệm.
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

_logger = get_logger("nha_xuat_ban")


def tao_cau_hinh_tong_quat(
    ton_kho: list[float],
    nhu_cau: list[float],
    ma_tran_don_gia: list[list[float]],
    ten_nguon: list[str] | None = None,
    ten_dich: list[str] | None = None,
    ten_bai_toan: str = "Bài toán Nhà xuất bản (mở rộng)",
    la_du_lieu_mac_dinh: bool = False,
    nghiem_tay_tham_chieu: list[float] | None = None,
    chi_phi_tay_tham_chieu: float | None = None,
) -> dict[str, Any]:
    """Tạo cấu hình bài toán Nhà xuất bản tổng quát m nguồn x n đích (JSON-serializable)."""
    m = len(ton_kho)
    n = len(nhu_cau)
    if m == 0 or n == 0:
        raise ValueError("Số lượng NXB (m) và số lượng đích đến (n) phải >= 1.")
    if any(float(v) < 0 for v in ton_kho) or any(float(v) < 0 for v in nhu_cau):
        raise ValueError("Tồn kho và nhu cầu phải không âm.")

    gia = np.asarray(ma_tran_don_gia, dtype=float)
    if gia.shape != (m, n):
        raise ValueError(f"Ma trận đơn giá phải có kích thước ({m}, {n}), nhận được {gia.shape}.")

    ds_nguon = [f"NXB_{i + 1}" for i in range(m)] if ten_nguon is None else list(ten_nguon)
    ds_dich = [f"Dich_{j + 1}" for j in range(n)] if ten_dich is None else list(ten_dich)
    if len(ds_nguon) != m or len(ds_dich) != n:
        raise ValueError("Độ dài `ten_nguon` hoặc `ten_dich` không khớp kích thước m, n.")

    ten_bien = [
        f"x_{i + 1}_{j + 1} ({ds_nguon[i]} -> {ds_dich[j]})"
        for i in range(m)
        for j in range(n)
    ]

    return {
        "ma_bai_toan": "nha_xuat_ban",
        "ten_bai_toan": ten_bai_toan,
        "la_du_lieu_mac_dinh": la_du_lieu_mac_dinh,
        "so_nguon": m,
        "so_dich": n,
        "ten_nguon": ds_nguon,
        "ten_dich": ds_dich,
        "ton_kho": [float(v) for v in ton_kho],
        "nhu_cau": [float(v) for v in nhu_cau],
        "ma_tran_don_gia": [[float(v) for v in hang] for hang in gia],
        "don_gia": [float(v) for v in gia.reshape(-1)],
        "don_vi_chi_phi": "ngàn đồng",
        "ten_bien": ten_bien,
        "nghiem_tay_tham_chieu": nghiem_tay_tham_chieu,
        "chi_phi_tay_tham_chieu": chi_phi_tay_tham_chieu,
    }


def tao_cau_hinh_mac_dinh() -> dict[str, Any]:
    """Trả về cấu hình chuẩn 2x2 của Bài toán Nhà xuất bản (JSON-serializable)."""
    return tao_cau_hinh_tong_quat(
        ton_kho=[1000.0, 800.0],
        nhu_cau=[800.0, 600.0],
        ma_tran_don_gia=[[50.0, 80.0], [100.0, 40.0]],
        ten_nguon=["C", "D"],
        ten_dich=["A", "B"],
        ten_bai_toan="Bài toán Nhà xuất bản",
        la_du_lieu_mac_dinh=True,
        nghiem_tay_tham_chieu=[800.0, 0.0, 0.0, 600.0],
        chi_phi_tay_tham_chieu=64000.0,
    )


def tao_cau_hinh_tu_tham_so(
    nhu_cau_a: float,
    nhu_cau_b: float,
    ton_kho_c: float,
    ton_kho_d: float,
    don_gia: list[float],
) -> dict[str, Any]:
    """Tạo cấu hình 2x2 từ tham số (giữ tương thích với giao diện 4 biến cũ)."""
    if len(don_gia) != 4:
        raise ValueError("Cần đúng 4 đơn giá cho (C->A, C->B, D->A, D->B).")
    return tao_cau_hinh_tong_quat(
        ton_kho=[ton_kho_c, ton_kho_d],
        nhu_cau=[nhu_cau_a, nhu_cau_b],
        ma_tran_don_gia=[[don_gia[0], don_gia[1]], [don_gia[2], don_gia[3]]],
        ten_nguon=["C", "D"],
        ten_dich=["A", "B"],
        ten_bai_toan="Bài toán Nhà xuất bản (tuỳ chỉnh 2x2)",
    )


def giai_bai_toan_nha_xuat_ban(
    cau_hinh: dict[str, Any] | None = None,
    solver: str = "scipy",
) -> dict[str, Any]:
    """Giải Bài toán Nhà xuất bản m x n theo từng bước, trả về dict JSON-serializable."""
    ch = tao_cau_hinh_mac_dinh() if cau_hinh is None else cau_hinh
    m = int(ch["so_nguon"])
    n = int(ch["so_dich"])
    so_bien = m * n

    c = np.array(ch["don_gia"], dtype=float)

    # Ràng buộc đẳng thức: mỗi đích j nhận đủ nhu_cau[j] từ m nguồn
    a_eq = np.zeros((n, so_bien), dtype=float)
    for j in range(n):
        for i in range(m):
            a_eq[j, i * n + j] = 1.0
    b_eq = np.array(ch["nhu_cau"], dtype=float)

    # Ràng buộc bất đẳng thức: mỗi nguồn i xuất không quá ton_kho[i]
    a_ub = np.zeros((m, so_bien), dtype=float)
    for i in range(m):
        a_ub[i, i * n : (i + 1) * n] = 1.0
    b_ub = np.array(ch["ton_kho"], dtype=float)

    _logger.info("=== BẮT ĐẦU GIẢI: %s (%dx%d, %d biến) ===", ch["ten_bai_toan"], m, n, so_bien)
    _logger.info("Bước 1 - Hàm mục tiêu c = %s", _dinh_dang_vector(c))
    _logger.info("Bước 2 - Ma trận A_eq (%dx%d):\n%s", n, so_bien, _dinh_dang_ma_tran(a_eq))
    _logger.info("Bước 2 - Vector b_eq = %s", _dinh_dang_vector(b_eq))
    _logger.info("Bước 2 - Ma trận A_ub (%dx%d):\n%s", m, so_bien, _dinh_dang_ma_tran(a_ub))
    _logger.info("Bước 2 - Vector b_ub = %s", _dinh_dang_vector(b_ub))

    kq_lp = solve_lp(
        c=c,
        A_ub=a_ub,
        b_ub=b_ub,
        A_eq=a_eq,
        b_eq=b_eq,
        bounds=(0.0, None),
        solver=solver,
        tol=1e-7,
    )

    cac_buoc: list[dict[str, Any]] = [
        {
            "buoc": 1,
            "tieu_de": "Xác định biến quyết định và hàm mục tiêu",
            "giai_thich": f"Tối thiểu hoá tổng chi phí vận chuyển c^T x với {so_bien} biến ({m} nguồn x {n} đích).",
            "ten_bien": ch["ten_bien"],
            "vector_c": [float(v) for v in c],
        },
        {
            "buoc": 2,
            "tieu_de": "Thiết lập ma trận ràng buộc đẳng thức và bất đẳng thức",
            "giai_thich": f"Đủ nhu cầu tại {n} đích (A_eq: {n}x{so_bien}) và không vượt tồn kho tại {m} nguồn (A_ub: {m}x{so_bien}).",
            "A_eq": [[float(v) for v in hang] for hang in a_eq],
            "b_eq": [float(v) for v in b_eq],
            "A_ub": [[float(v) for v in hang] for hang in a_ub],
            "b_ub": [float(v) for v in b_ub],
        },
        {
            "buoc": 3,
            "tieu_de": "Giải quy hoạch tuyến tính (LP)",
            "giai_thich": f"Sử dụng solver '{kq_lp['solver_su_dung']}' tìm nghiệm tối ưu.",
            "solver_su_dung": kq_lp["solver_su_dung"],
            "thanh_cong_solver": kq_lp["thanh_cong"],
            "thong_bao": kq_lp["thong_bao"],
            "x": kq_lp["x"],
            "gia_tri_toi_uu": kq_lp["gia_tri_toi_uu"],
        },
    ]

    nghiem_nguyen = False
    khop_nghiem_tay: bool | None = None
    dien_giai_tuyen: list[dict[str, Any]] = []
    ma_tran_phuong_an: list[list[float]] | None = None

    if kq_lp["thanh_cong"] and kq_lp["x"] is not None:
        x_vec = np.array(kq_lp["x"], dtype=float)
        nghiem_nguyen = bool(np.allclose(x_vec, np.round(x_vec), atol=1e-6))
        ma_tran_x = x_vec.reshape(m, n)
        ma_tran_phuong_an = [[float(v) for v in hang] for hang in ma_tran_x]

        cac_buoc.append(
            {
                "buoc": 4,
                "tieu_de": "Kiểm tra khả thi số học và tính nguyên",
                "giai_thich": "Kiểm tra bằng check_feasible (sai số <= 1e-7) và kiểm tra tính nguyên.",
                "kiem_tra_kha_thi": kq_lp["kiem_tra_kha_thi"],
                "nghiem_nguyen": nghiem_nguyen,
                "ma_tran_phuong_an": ma_tran_phuong_an,
            }
        )

        if ch.get("nghiem_tay_tham_chieu") is not None:
            x_tay = np.array(ch["nghiem_tay_tham_chieu"], dtype=float)
            chi_phi_tay = float(ch["chi_phi_tay_tham_chieu"])
            khop_nghiem_tay = bool(
                np.allclose(x_vec, x_tay, atol=1e-6)
                and np.isclose(kq_lp["gia_tri_toi_uu"], chi_phi_tay, atol=1e-6)
            )
            cac_buoc.append(
                {
                    "buoc": 5,
                    "tieu_de": "Đối chiếu nghiệm giải tay",
                    "giai_thich": "So sánh với nghiệm tay x = (800, 0, 0, 600), chi phí 64 000.",
                    "nghiem_tay": ch["nghiem_tay_tham_chieu"],
                    "chi_phi_tay": chi_phi_tay,
                    "khop_nghiem_tay": khop_nghiem_tay,
                }
            )

        for ten_b, so_luong, gia in zip(ch["ten_bien"], x_vec, c):
            dien_giai_tuyen.append(
                {
                    "tuyen": ten_b,
                    "so_luong": float(so_luong),
                    "don_gia": float(gia),
                    "thanh_tien": float(so_luong * gia),
                }
            )

        _logger.info(
            "Bước 4 & 5 - Nghiệm x* = %s, chi phí = %s %s, nguyên = %s, khớp nghiệm tay = %s",
            _dinh_dang_vector(x_vec),
            _dinh_dang_so(kq_lp["gia_tri_toi_uu"]),
            ch["don_vi_chi_phi"],
            nghiem_nguyen,
            khop_nghiem_tay,
        )

    return {
        "ma_bai_toan": ch["ma_bai_toan"],
        "ten_bai_toan": ch["ten_bai_toan"],
        "cau_hinh": ch,
        "thanh_cong": kq_lp["thanh_cong"],
        "thong_bao": kq_lp["thong_bao"],
        "solver_su_dung": kq_lp["solver_su_dung"],
        "x": kq_lp["x"],
        "ma_tran_phuong_an": ma_tran_phuong_an,
        "gia_tri_toi_uu": kq_lp["gia_tri_toi_uu"],
        "kiem_tra_kha_thi": kq_lp["kiem_tra_kha_thi"],
        "nghiem_nguyen": nghiem_nguyen,
        "khop_nghiem_tay": khop_nghiem_tay,
        "dien_giai_tuyen": dien_giai_tuyen,
        "cac_buoc": cac_buoc,
        "gioi_han": (
            "Giải bằng LP liên tục; bài vận tải vế phải nguyên cho nghiệm nguyên tự động."
        ),
    }


def in_ket_qua_chi_tiet(ket_qua: dict[str, Any]) -> None:
    """In từng bước tính toán và kết quả Bài toán Nhà xuất bản ra terminal."""
    ch = ket_qua["cau_hinh"]
    m, n = ch["so_nguon"], ch["so_dich"]
    print(f"\n=== {ket_qua['ten_bai_toan'].upper()} ({m} nguồn x {n} đích) ===")
    for buoc in ket_qua["cac_buoc"]:
        print(f"\n[Bước {buoc['buoc']}] {buoc['tieu_de']}")
        print(f"  {buoc['giai_thich']}")
        if buoc["buoc"] == 1:
            print(f"  c = {_dinh_dang_vector(np.array(buoc['vector_c']))}")
        elif buoc["buoc"] == 2:
            print(f"  A_eq ({n}x{m*n}):")
            print(_dinh_dang_ma_tran(np.array(buoc["A_eq"])))
            print(f"  b_eq = {_dinh_dang_vector(np.array(buoc['b_eq']))}")
            print(f"  A_ub ({m}x{m*n}):")
            print(_dinh_dang_ma_tran(np.array(buoc["A_ub"])))
            print(f"  b_ub = {_dinh_dang_vector(np.array(buoc['b_ub']))}")
        elif buoc["buoc"] == 3:
            print(f"  Solver   : {buoc['solver_su_dung']} ({buoc['thong_bao']})")
            if buoc["x"] is not None:
                print(f"  Nghiệm x*: {_dinh_dang_vector(np.array(buoc['x']))}")
                print(f"  Chi phí  : {_dinh_dang_so(buoc['gia_tri_toi_uu'])} {ch['don_vi_chi_phi']}")
        elif buoc["buoc"] == 4:
            kt = buoc["kiem_tra_kha_thi"]
            print(f"  Khả thi  : {kt['kha_thi']} (vi phạm max = {kt['vi_pham_lon_nhat']:.2e})")
            print(f"  Nguyên   : {buoc['nghiem_nguyen']}")
            print(f"  Ma trận phương án ({m}x{n}):")
            print(_dinh_dang_ma_tran(np.array(buoc["ma_tran_phuong_an"])))
        elif buoc["buoc"] == 5:
            print(f"  Nghiệm tay : {_dinh_dang_vector(np.array(buoc['nghiem_tay']))}, chi phí = {_dinh_dang_so(buoc['chi_phi_tay'])}")
            print(f"  Khớp       : {buoc['khop_nghiem_tay']}")

    if ket_qua["dien_giai_tuyen"]:
        print("\nPhương án vận chuyển:")
        for dong in ket_qua["dien_giai_tuyen"]:
            print(
                f"  - {dong['tuyen']}: {_dinh_dang_so(dong['so_luong'])} cuốn "
                f"x {_dinh_dang_so(dong['don_gia'])} = {_dinh_dang_so(dong['thanh_tien'])}"
            )


def _nhap_cau_hinh_tu_terminal() -> dict[str, Any]:
    """Vòng lặp nhập số lượng NXB (m), số lượng đích đến (n), tồn kho, nhu cầu và ma trận đơn giá."""
    m = int(input("Nhập số lượng NXB / kho cung cấp (m >= 1): ").strip())
    n = int(input("Nhập số lượng đích đến / tỉnh cần nhận (n >= 1): ").strip())
    if m < 1 or n < 1:
        raise ValueError("Số lượng NXB (m) và số đích đến (n) phải >= 1.")

    ton_kho: list[float] = []
    print(f"\nNhập tồn kho cho {m} NXB (hỗ trợ phân số):")
    for i in range(1, m + 1):
        val = float(_phan_tich_chuoi_diem(input(f"  Tồn kho NXB_{i}: ").strip(), 1)[0])
        ton_kho.append(val)

    nhu_cau: list[float] = []
    print(f"\nNhập nhu cầu cho {n} đích đến (hỗ trợ phân số):")
    for j in range(1, n + 1):
        val = float(_phan_tich_chuoi_diem(input(f"  Nhu cầu Dich_{j}: ").strip(), 1)[0])
        nhu_cau.append(val)

    ma_tran_gia: list[list[float]] = []
    print(f"\nNhập ma trận đơn giá {m}x{n} (mỗi dòng {n} giá trị cách nhau bởi dấu cách):")
    for i in range(1, m + 1):
        hang = _phan_tich_chuoi_diem(
            input(f"  Đơn giá từ NXB_{i} tới {n} đích: ").strip(),
            n,
        )
        ma_tran_gia.append([float(v) for v in hang])

    return tao_cau_hinh_tong_quat(ton_kho=ton_kho, nhu_cau=nhu_cau, ma_tran_don_gia=ma_tran_gia)


def chay_tuong_tac() -> None:
    """Chạy bài toán Nhà xuất bản với 2 chế độ: test nhanh mặc định hoặc nhập m x n."""
    print("\n--- BÀI TOÁN NHÀ XUẤT BẢN (TỔNG QUÁT m x n) ---")
    print("1. Test nhanh đề bài chuẩn (2 NXB x 2 đích, đáp án 64 000)")
    print("2. Tự nhập số lượng NXB (m), số lượng đích đến (n) và dữ liệu")
    chon = input("Chọn chế độ (1-2): ").strip()
    if chon == "1":
        kq = giai_bai_toan_nha_xuat_ban()
        log_experiment(
            "publisher_quick_test",
            {"so_nguon": 2, "so_dich": 2},
            {
                "thanh_cong": kq["thanh_cong"],
                "x": kq["x"],
                "chi_phi": kq["gia_tri_toi_uu"],
                "khop_nghiem_tay": kq["khop_nghiem_tay"],
            },
        )
        in_ket_qua_chi_tiet(kq)
    elif chon == "2":
        try:
            ch = _nhap_cau_hinh_tu_terminal()
            kq = giai_bai_toan_nha_xuat_ban(ch)
            log_experiment(
                "publisher_custom_mxn",
                {"so_nguon": ch["so_nguon"], "so_dich": ch["so_dich"]},
                {"thanh_cong": kq["thanh_cong"], "chi_phi": kq["gia_tri_toi_uu"]},
            )
            in_ket_qua_chi_tiet(kq)
        except ValueError as loi:
            print(f"Lỗi đầu vào: {loi}")
    else:
        print("Lựa chọn không hợp lệ.")
