"""Bài toán Con thuyền – Đảo (Áp dụng thực tế – Quy hoạch toàn phương QP).

Cơ sở toán học:
    1. Trường hợp 1 (Thuyền tại điểm a -> Đảo đa diện lồi D = {x | Gx <= h}):
        x* = argmin_x (1/2) x^T I x - a^T x   s.t.   G x <= h
        Khoảng cách ngắn nhất: d* = ||x* - a||_2, hướng đi: u = x* - a.

    2. Trường hợp 2 (Vùng thuyền C_1 -> Đảo C_2, biến ghép z = [x, y]^T):
        min_{x in C_1, y in C_2} (1/2) ||x - y||_2^2 = (1/2) z^T [[I, -I], [-I, I]] z

Giả định đề bài (AI_RULES.md – Quy tắc 9):
    Đề gốc trong slide nêu mô hình tổng quát (điểm a và đa diện lồi Gx <= h)
    mà chưa cố định toạ độ cụ thể. Do đó cấu hình mẫu mặc định giả định:
    - Vị trí thuyền: a = (6, 4).
    - Thiết diện tiếp nước của đảo: tứ giác lồi có các đỉnh (1, 1), (4, 1), (4, 3), (2, 4).
    Người dùng có thể nhập trực tiếp toạ độ thuyền và đỉnh đảo (hoặc ma trận G, h)
    khác ở chế độ nhập tay.
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Any, Sequence

import numpy as np
from numpy.typing import ArrayLike

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from optim.logger import get_logger, log_experiment
from optim.qp import in_polytope, polygon_to_halfspaces, project_onto_polytope, solve_qp
from optim.test_functions import (
    _dinh_dang_ma_tran,
    _dinh_dang_so,
    _dinh_dang_vector,
    _phan_tich_chuoi_diem,
)

_logger = get_logger("thuyendao")


def tao_cau_hinh_mac_dinh() -> dict[str, Any]:
    """Cấu hình mẫu giả định cho bài toán Con thuyền – Đảo."""
    return {
        "ma_bai_toan": "thuyen_dao",
        "ten_bai_toan": "Bài toán Con thuyền – Đảo (điểm đến đa giác lồi)",
        "vi_tri_thuyen": [6.0, 4.0],
        "dinh_dao": [[1.0, 1.0], [4.0, 1.0], [4.0, 3.0], [2.0, 4.0]],
        "gia_dinh": (
            "Đề gốc chưa cố định toạ độ nên giả định thuyền tại a=(6, 4) "
            "và đảo là tứ giác lồi [(1,1), (4,1), (4,3), (2,4)]."
        ),
    }


def giai_thuyen_den_dao_tu_dinh(
    vi_tri_thuyen: ArrayLike,
    dinh_dao: Sequence[ArrayLike] | ArrayLike,
    solver: str = "scipy",
) -> dict[str, Any]:
    """Tìm điểm cập bờ gần nhất trên đảo đa giác lồi và hướng đi ngắn nhất."""
    a = np.asarray(vi_tri_thuyen, dtype=float).reshape(-1)
    if a.shape != (2,):
        raise ValueError(f"Vị trí thuyền phải là điểm 2D, nhận được shape {a.shape}.")

    hs = polygon_to_halfspaces(dinh_dao)
    g_mat = np.array(hs["G"], dtype=float)
    h_vec = np.array(hs["h"], dtype=float)

    return giai_thuyen_den_dao_tu_gh(a, g_mat, h_vec, dinh_dao=hs["dinh_ccw"], solver=solver)


def giai_thuyen_den_dao_tu_gh(
    vi_tri_thuyen: ArrayLike,
    G: ArrayLike,
    h: ArrayLike,
    dinh_dao: list[list[float]] | None = None,
    solver: str = "scipy",
) -> dict[str, Any]:
    """Tìm điểm cập bờ gần nhất trên đa diện lồi {x : Gx <= h} bằng QP."""
    a = np.asarray(vi_tri_thuyen, dtype=float).reshape(-1)
    g_mat = np.asarray(G, dtype=float)
    h_vec = np.asarray(h, dtype=float).reshape(-1)

    _logger.info("=== BẮT ĐẦU GIẢI CON THUYỀN – ĐẢO: a=%s ===", _dinh_dang_vector(a))
    _logger.info("Bước 1 - Ma trận ràng buộc G (%dx%d):\n%s", g_mat.shape[0], g_mat.shape[1], _dinh_dang_ma_tran(g_mat))
    _logger.info("Bước 1 - Vector h = %s", _dinh_dang_vector(h_vec))

    kq_chieu = project_onto_polytope(a, g_mat, h_vec, solver=solver, tol=1e-6)
    huong_di: list[float] | None = None
    if kq_chieu["thanh_cong"] and kq_chieu["x_chieu"] is not None:
        x_star = np.array(kq_chieu["x_chieu"], dtype=float)
        huong_di = [float(v) for v in (x_star - a)]
        _logger.info(
            "Bước 2 & 3 - Điểm cập bờ x*=%s, hướng đi=%s, khoảng cách=%s, trong đảo=%s",
            _dinh_dang_vector(x_star),
            _dinh_dang_vector(np.array(huong_di)),
            _dinh_dang_so(kq_chieu["khoang_cach"]),
            kq_chieu["nam_trong_da_dien"],
        )

    cac_buoc = [
        {
            "buoc": 1,
            "tieu_de": "Biểu diễn đa diện tiếp nước D = {x | Gx <= h}",
            "vi_tri_thuyen": [float(v) for v in a],
            "dinh_dao": dinh_dao,
            "G": [[float(v) for v in hang] for hang in g_mat],
            "h": [float(v) for v in h_vec],
        },
        {
            "buoc": 2,
            "tieu_de": "Giải QP: min (1/2) x^T I x - a^T x  s.t.  Gx <= h",
            "x_cap_bo": kq_chieu["x_chieu"],
            "huong_di": huong_di,
            "khoang_cach": kq_chieu["khoang_cach"],
        },
        {
            "buoc": 3,
            "tieu_de": "Kiểm tra khả thi trên bờ đảo (in_polytope, sai số <= 1e-6)",
            "nam_trong_da_dien": kq_chieu["nam_trong_da_dien"],
            "kiem_tra_kha_thi": kq_chieu["kiem_tra_kha_thi"],
        },
    ]

    return {
        "ma_bai_toan": "thuyen_dao",
        "ten_bai_toan": "Bài toán Con thuyền – Đảo",
        "thanh_cong": kq_chieu["thanh_cong"],
        "solver_su_dung": kq_chieu["ket_qua_qp"]["solver_su_dung"],
        "vi_tri_thuyen": [float(v) for v in a],
        "dinh_dao": dinh_dao,
        "x_cap_bo": kq_chieu["x_chieu"],
        "huong_di": huong_di,
        "khoang_cach": kq_chieu["khoang_cach"],
        "nam_trong_da_dien": kq_chieu["nam_trong_da_dien"],
        "kiem_tra_kha_thi": kq_chieu["kiem_tra_kha_thi"],
        "cac_buoc": cac_buoc,
        "gioi_han": "Mô hình 2D giả định vùng biển thông thoáng (không vật cản giữa thuyền và đảo).",
    }


def giai_hai_mien_loi(
    dinh_vung_thuyen: Sequence[ArrayLike] | ArrayLike,
    dinh_dao: Sequence[ArrayLike] | ArrayLike,
    solver: str = "scipy",
) -> dict[str, Any]:
    """Trường hợp 2: Khoảng cách ngắn nhất giữa vùng thuyền C_1 và đảo C_2 (4 biến z=[x, y])."""
    hs1 = polygon_to_halfspaces(dinh_vung_thuyen)
    hs2 = polygon_to_halfspaces(dinh_dao)
    g1, h1 = np.array(hs1["G"], dtype=float), np.array(hs1["h"], dtype=float)
    g2, h2 = np.array(hs2["G"], dtype=float), np.array(hs2["h"], dtype=float)

    eye2 = np.eye(2, dtype=float)
    p_mat = np.block([[eye2, -eye2], [-eye2, eye2]])
    q_vec = np.zeros(4, dtype=float)
    g_block = np.block([
        [g1, np.zeros((g1.shape[0], 2), dtype=float)],
        [np.zeros((g2.shape[0], 2), dtype=float), g2],
    ])
    h_block = np.concatenate([h1, h2])

    kq_qp = solve_qp(P=p_mat, q=q_vec, G=g_block, h=h_block, solver=solver, tol=1e-6)
    x_thuyen = y_dao = None
    khoang_cach = None
    if kq_qp["thanh_cong"] and kq_qp["x"] is not None:
        z = np.array(kq_qp["x"], dtype=float)
        x_thuyen = [float(v) for v in z[:2]]
        y_dao = [float(v) for v in z[2:]]
        khoang_cach = float(np.linalg.norm(z[:2] - z[2:]))

    return {
        "ma_bai_toan": "thuyen_dao_hai_mien",
        "thanh_cong": bool(
            kq_qp["thanh_cong"]
            and x_thuyen is not None
            and in_polytope(x_thuyen, g1, h1)
            and in_polytope(y_dao, g2, h2)
        ),
        "x_thuyen": x_thuyen,
        "y_dao": y_dao,
        "khoang_cach": khoang_cach,
        "kiem_tra_kha_thi": kq_qp["kiem_tra_kha_thi"],
    }


def _in_ket_qua_thuyen_dao(ket_qua: dict[str, Any]) -> None:
    """In từng bước giải bài toán Con thuyền – Đảo ra terminal."""
    print(f"\n=== {ket_qua['ten_bai_toan'].upper()} ===")
    for buoc in ket_qua["cac_buoc"]:
        print(f"\n[Bước {buoc['buoc']}] {buoc['tieu_de']}")
        if buoc["buoc"] == 1:
            print(f"  Thuyền a = {_dinh_dang_vector(np.array(buoc['vi_tri_thuyen']))}")
            print("  Ma trận G:")
            print(_dinh_dang_ma_tran(np.array(buoc["G"])))
            print(f"  Vector h = {_dinh_dang_vector(np.array(buoc['h']))}")
        elif buoc["buoc"] == 2 and buoc["x_cap_bo"] is not None:
            print(f"  Điểm cập bờ x* : {_dinh_dang_vector(np.array(buoc['x_cap_bo']))}")
            print(f"  Hướng đi x* - a: {_dinh_dang_vector(np.array(buoc['huong_di']))}")
            print(f"  Khoảng cách d* : {_dinh_dang_so(buoc['khoang_cach'])}")
        elif buoc["buoc"] == 3:
            print(f"  Trong đảo (in_polytope): {buoc['nam_trong_da_dien']}")


def chay_tuong_tac() -> None:
    """Chạy bài toán Con thuyền – Đảo với 2 chế độ: test nhanh mẫu giả định hoặc tự nhập."""
    print("\n--- BÀI TOÁN CON THUYỀN – ĐẢO (QP) ---")
    print("1. Test nhanh cấu hình mẫu (a=(6, 4), đảo tứ giác [(1,1),(4,1),(4,3),(2,4)])")
    print("2. Tự nhập toạ độ thuyền a và các đỉnh đa giác đảo (hỗ trợ phân số)")
    chon = input("Chọn chế độ (1-2): ").strip()
    if chon == "1":
        ch = tao_cau_hinh_mac_dinh()
        kq = giai_thuyen_den_dao_tu_dinh(ch["vi_tri_thuyen"], ch["dinh_dao"])
        log_experiment(
            "boat_island_quick",
            {"a": ch["vi_tri_thuyen"], "so_dinh": len(ch["dinh_dao"])},
            {"x_cap_bo": kq["x_cap_bo"], "khoang_cach": kq["khoang_cach"], "kha_thi": kq["nam_trong_da_dien"]},
        )
        _in_ket_qua_thuyen_dao(kq)
    elif chon == "2":
        try:
            a = _phan_tich_chuoi_diem(input("Nhập toạ độ thuyền a (x y): ").strip(), 2)
            k = int(input("Nhập số đỉnh đa giác đảo (>= 3): ").strip())
            dinh = [
                _phan_tich_chuoi_diem(input(f"  Đỉnh {i} (x y): ").strip(), 2)
                for i in range(1, k + 1)
            ]
            kq = giai_thuyen_den_dao_tu_dinh(a, dinh)
            log_experiment(
                "boat_island_custom",
                {"a": [float(v) for v in a], "so_dinh": k},
                {"x_cap_bo": kq["x_cap_bo"], "khoang_cach": kq["khoang_cach"]},
            )
            _in_ket_qua_thuyen_dao(kq)
        except ValueError as loi:
            print(f"Lỗi đầu vào: {loi}")
    else:
        print("Lựa chọn không hợp lệ.")
