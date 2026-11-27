"""Bài toán Cắt thanh (Cutting Stock): liệt kê mẫu cắt hợp lệ và giải LP nới lỏng.

Cơ sở toán học:
    1. Điều kiện mẫu cắt j hợp lệ (cột a_j = [a_{1j}, ..., a_{mj}]^T thuộc Z_+^m):
        sum_{i=1..m} l_i * a_{ij} <= L
       Mẫu cắt tối đại: phần dư L - sum_{i=1..m} l_i * a_{ij} < min_i l_i.

    2. Bài toán LP nới lỏng (LP Relaxation):
        min_x  sum_{j=1..P} x_j        (tổng số thanh nguyên liệu cần cắt)
        s.t.   sum_{j=1..P} a_{ij} * x_j >= d_i   (với i = 1..m — đủ nhu cầu loại i)
               x_j >= 0  (x_j thuộc R)

Giới hạn:
    - Nghiệm LP nới lỏng (x thuộc R_+^P) CHƯA CHẮC là số nguyên; khi triển khai
      thực tế cần làm tròn hoặc giải bài toán quy hoạch nguyên (MILP).
    - Liệt kê toàn bộ mẫu cắt chỉ phù hợp khi số loại đoạn m và tỷ lệ L / min(l_i)
      vừa phải (tránh bùng nổ tổ hợp).
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from optim.logger import get_logger, log_experiment
from optim.lp import check_feasible, solve_lp
from optim.test_functions import (
    _dinh_dang_ma_tran,
    _dinh_dang_so,
    _dinh_dang_vector,
    _phan_tich_chuoi_diem,
)

_logger = get_logger("cat_thanh")


def tao_cau_hinh_cat_thanh(
    chieu_dai_thanh_goc: float,
    chieu_dai_con: list[float],
    nhu_cau: list[float],
    ten_bai_toan: str = "Bài toán Cắt thanh (LP nới lỏng)",
) -> dict[str, Any]:
    """Tạo cấu hình bài toán Cắt thanh (JSON-serializable)."""
    l_goc = float(chieu_dai_thanh_goc)
    if l_goc <= 0:
        raise ValueError("Chiều dài thanh gốc L phải > 0.")
    if len(chieu_dai_con) == 0 or len(chieu_dai_con) != len(nhu_cau):
        raise ValueError("Số lượng loại chiều dài con và nhu cầu phải bằng nhau và >= 1.")
    for li, di in zip(chieu_dai_con, nhu_cau):
        if float(li) <= 0 or float(li) > l_goc:
            raise ValueError(f"Chiều dài đoạn con ({li}) phải nằm trong khoảng (0, {l_goc}].")
        if float(di) < 0:
            raise ValueError("Nhu cầu phải không âm.")

    return {
        "ma_bai_toan": "cat_thanh",
        "ten_bai_toan": ten_bai_toan,
        "chieu_dai_thanh_goc": l_goc,
        "so_loai": len(chieu_dai_con),
        "chieu_dai_con": [float(v) for v in chieu_dai_con],
        "nhu_cau": [float(v) for v in nhu_cau],
    }


def tao_cau_hinh_mac_dinh() -> dict[str, Any]:
    """Cấu hình mẫu: thanh gốc L=10, cắt các đoạn [4, 3, 2] với nhu cầu [11, 13, 7]."""
    return tao_cau_hinh_cat_thanh(
        chieu_dai_thanh_goc=10.0,
        chieu_dai_con=[4.0, 3.0, 2.0],
        nhu_cau=[11.0, 13.0, 7.0],
        ten_bai_toan="Bài toán Cắt thanh mẫu (L=10, l=[4, 3, 2], d=[11, 13, 7])",
    )


def liet_ke_mau_cat(
    chieu_dai_thanh_goc: float,
    chieu_dai_con: list[float],
    chi_lay_toi_dai: bool = True,
    gioi_han_mau: int = 5000,
) -> dict[str, Any]:
    """Liệt kê các mẫu cắt hợp lệ (và lọc mẫu tối đại nếu `chi_lay_toi_dai=True`)."""
    l_goc = float(chieu_dai_thanh_goc)
    do_dai = [float(v) for v in chieu_dai_con]
    m = len(do_dai)
    min_l = min(do_dai)
    tol = 1e-9

    danh_sach_mau: list[list[int]] = []

    def _quay_lui(chi_so: int, con_lai: float, hien_tai: list[int]) -> None:
        if len(danh_sach_mau) >= gioi_han_mau:
            raise ValueError(f"Số mẫu cắt vượt quá giới hạn {gioi_han_mau}.")
        if chi_so == m:
            if any(v > 0 for v in hien_tai):
                if not chi_lay_toi_dai or con_lai < min_l - tol:
                    danh_sach_mau.append(list(hien_tai))
            return
        max_so_doan = int((con_lai + tol) // do_dai[chi_so])
        for k in range(max_so_doan, -1, -1):
            hien_tai.append(k)
            _quay_lui(chi_so + 1, con_lai - k * do_dai[chi_so], hien_tai)
            hien_tai.pop()

    _quay_lui(0, l_goc, [])

    cac_mau: list[dict[str, Any]] = []
    for idx, mau in enumerate(danh_sach_mau, start=1):
        tong_dai = float(sum(li * ai for li, ai in zip(do_dai, mau)))
        cac_mau.append(
            {
                "mau_so": idx,
                "so_luong_moi_loai": mau,
                "tong_do_dai": tong_dai,
                "phan_du": float(l_goc - tong_dai),
            }
        )

    # Ma trận A có shape (m, P): mỗi cột là 1 mẫu cắt
    ma_tran_a = np.array(danh_sach_mau, dtype=float).T if danh_sach_mau else np.zeros((m, 0), dtype=float)
    return {
        "chieu_dai_thanh_goc": l_goc,
        "chieu_dai_con": do_dai,
        "chi_lay_toi_dai": chi_lay_toi_dai,
        "so_mau": len(danh_sach_mau),
        "cac_mau": cac_mau,
        "ma_tran_a": [[float(v) for v in hang] for hang in ma_tran_a],
    }


def giai_cat_thanh_lp(
    cau_hinh: dict[str, Any] | None = None,
    chi_lay_toi_dai: bool = True,
    solver: str = "scipy",
) -> dict[str, Any]:
    """Giải bài toán Cắt thanh bằng LP nới lỏng theo từng bước, trả về dict JSON-serializable."""
    ch = tao_cau_hinh_mac_dinh() if cau_hinh is None else cau_hinh
    l_goc = float(ch["chieu_dai_thanh_goc"])
    do_dai = ch["chieu_dai_con"]
    nhu_cau = np.array(ch["nhu_cau"], dtype=float)
    m = len(do_dai)

    _logger.info(
        "=== BẮT ĐẦU GIẢI CẮT THANH (LP): %s | L=%s, l=%s, d=%s ===",
        ch["ten_bai_toan"],
        _dinh_dang_so(l_goc),
        _dinh_dang_vector(np.array(do_dai)),
        _dinh_dang_vector(nhu_cau),
    )

    kq_mau = liet_ke_mau_cat(l_goc, do_dai, chi_lay_toi_dai=chi_lay_toi_dai)
    p_mau = int(kq_mau["so_mau"])
    ma_tran_a = np.array(kq_mau["ma_tran_a"], dtype=float)

    _logger.info("Bước 1 - Liệt kê được %d mẫu cắt (%s).", p_mau, "tối đại" if chi_lay_toi_dai else "tất cả")
    _logger.info("Bước 1 - Ma trận mẫu cắt A (%dx%d):\n%s", m, p_mau, _dinh_dang_ma_tran(ma_tran_a))

    # Đổi A x >= d thành -A x <= -d để truyền vào solve_lp
    c = np.ones(p_mau, dtype=float)
    a_ub = -ma_tran_a
    b_ub = -nhu_cau

    kq_lp = solve_lp(
        c=c,
        A_ub=a_ub,
        b_ub=b_ub,
        bounds=(0.0, None),
        solver=solver,
        tol=1e-7,
    )

    cac_buoc: list[dict[str, Any]] = [
        {
            "buoc": 1,
            "tieu_de": "Liệt kê các mẫu cắt hợp lệ",
            "so_mau": p_mau,
            "chi_lay_toi_dai": chi_lay_toi_dai,
            "cac_mau": kq_mau["cac_mau"],
            "ma_tran_a": kq_mau["ma_tran_a"],
        },
        {
            "buoc": 2,
            "tieu_de": "Thiết lập bài toán LP nới lỏng (min sum x_j s.t. A x >= d, x >= 0)",
            "c": [float(v) for v in c],
            "A_ub": [[float(v) for v in hang] for hang in a_ub],
            "b_ub": [float(v) for v in b_ub],
        },
        {
            "buoc": 3,
            "tieu_de": "Giải LP nới lỏng",
            "solver_su_dung": kq_lp["solver_su_dung"],
            "thanh_cong": kq_lp["thanh_cong"],
            "x": kq_lp["x"],
            "gia_tri_toi_uu": kq_lp["gia_tri_toi_uu"],
        },
    ]

    nghiem_nguyen = False
    phuong_an_duoc_chon: list[dict[str, Any]] = []
    san_luong_thuc_te: list[float] | None = None

    if kq_lp["thanh_cong"] and kq_lp["x"] is not None:
        x_vec = np.array(kq_lp["x"], dtype=float)
        nghiem_nguyen = bool(np.allclose(x_vec, np.round(x_vec), atol=1e-6))
        san_luong = ma_tran_a @ x_vec
        san_luong_thuc_te = [float(v) for v in san_luong]

        for idx, so_thanh in enumerate(x_vec):
            if so_thanh > 1e-7:
                mau_info = kq_mau["cac_mau"][idx]
                phuong_an_duoc_chon.append(
                    {
                        "mau_so": mau_info["mau_so"],
                        "so_thanh_cat": float(so_thanh),
                        "so_luong_moi_loai": mau_info["so_luong_moi_loai"],
                        "phan_du_moi_thanh": mau_info["phan_du"],
                    }
                )

        cac_buoc.append(
            {
                "buoc": 4,
                "tieu_de": "Kiểm tra khả thi và đánh giá tính nguyên",
                "kiem_tra_kha_thi": kq_lp["kiem_tra_kha_thi"],
                "nghiem_nguyen": nghiem_nguyen,
                "san_luong_thuc_te": san_luong_thuc_te,
                "phuong_an_duoc_chon": phuong_an_duoc_chon,
            }
        )
        _logger.info(
            "Bước 4 - Tổng thanh LP = %s, khả thi = %s, nguyên = %s, sản lượng = %s.",
            _dinh_dang_so(kq_lp["gia_tri_toi_uu"]),
            kq_lp["kiem_tra_kha_thi"]["kha_thi"],
            nghiem_nguyen,
            _dinh_dang_vector(san_luong),
        )

    return {
        "ma_bai_toan": ch["ma_bai_toan"],
        "ten_bai_toan": ch["ten_bai_toan"],
        "cau_hinh": ch,
        "thanh_cong": kq_lp["thanh_cong"],
        "solver_su_dung": kq_lp["solver_su_dung"],
        "so_mau_cat": p_mau,
        "ma_tran_a": kq_mau["ma_tran_a"],
        "x": kq_lp["x"],
        "tong_so_thanh_lp": kq_lp["gia_tri_toi_uu"],
        "kiem_tra_kha_thi": kq_lp["kiem_tra_kha_thi"],
        "nghiem_nguyen": nghiem_nguyen,
        "san_luong_thuc_te": san_luong_thuc_te,
        "phuong_an_duoc_chon": phuong_an_duoc_chon,
        "cac_buoc": cac_buoc,
        "gioi_han": (
            "Nghiệm LP nới lỏng của bài cắt thanh chưa chắc nguyên; "
            "cần giải MILP hoặc làm tròn nếu yêu cầu số thanh nguyên."
        ),
    }


def _dinh_dang_bang_mau_cat(
    cac_mau: list[dict[str, Any]],
    chieu_dai_con: list[float],
) -> str:
    """Định dạng danh sách mẫu cắt thành bảng: Mẫu j | Số loại i (l_i) | Chiều dài dùng | Phế liệu."""
    cot_loai = [
        f"Loại {i + 1} ({_dinh_dang_so(li)})"
        for i, li in enumerate(chieu_dai_con)
    ]
    tieu_de = ["Mẫu j", *cot_loai, "Chiều dài dùng", "Phế liệu"]
    cac_dong_du_lieu: list[list[str]] = []
    for mau in cac_mau:
        cac_dong_du_lieu.append(
            [
                str(mau["mau_so"]),
                *[str(v) for v in mau["so_luong_moi_loai"]],
                _dinh_dang_so(mau["tong_do_dai"]),
                _dinh_dang_so(mau["phan_du"]),
            ]
        )

    do_rong = [
        max(len(tieu_de[c]), *(len(d[c]) for d in cac_dong_du_lieu))
        for c in range(len(tieu_de))
    ]
    dong_tieu_de = " | ".join(tieu_de[c].center(do_rong[c]) for c in range(len(tieu_de)))
    dong_ke = "-" * len(dong_tieu_de)
    cac_dong_in = [
        " | ".join(d[c].center(do_rong[c]) for c in range(len(tieu_de)))
        for d in cac_dong_du_lieu
    ]
    return "\n".join([f"  {dong_tieu_de}", f"  {dong_ke}", *(f"  {d}" for d in cac_dong_in)])


def in_ket_qua_cat_thanh(ket_qua: dict[str, Any]) -> None:
    """In từng bước giải bài toán Cắt thanh ra terminal (bảng mẫu cắt + phân số)."""
    ch = ket_qua["cau_hinh"]
    print(f"\n=== {ket_qua['ten_bai_toan'].upper()} ===")
    print(f"  Thanh gốc L = {_dinh_dang_so(ch['chieu_dai_thanh_goc'])} | Đoạn con = {_dinh_dang_vector(np.array(ch['chieu_dai_con']))}")
    print(f"  Nhu cầu d   = {_dinh_dang_vector(np.array(ch['nhu_cau']))}")
    print(f"  Số mẫu cắt tối đại P = {ket_qua['so_mau_cat']}")
    cac_mau = ket_qua["cac_buoc"][0]["cac_mau"]
    print("  Bảng các mẫu cắt khả thi:")
    print(_dinh_dang_bang_mau_cat(cac_mau, ch["chieu_dai_con"]))

    if ket_qua["thanh_cong"]:
        print(f"  Tổng số thanh (LP) : {_dinh_dang_so(ket_qua['tong_so_thanh_lp'])}")
        print(f"  Khả thi            : {ket_qua['kiem_tra_kha_thi']['kha_thi']}")
        print(f"  Nghiệm nguyên      : {ket_qua['nghiem_nguyen']}")
        print(f"  Sản lượng đạt được : {_dinh_dang_vector(np.array(ket_qua['san_luong_thuc_te']))}")
        print("  Các mẫu cắt được chọn:")
        for pa in ket_qua["phuong_an_duoc_chon"]:
            print(
                f"    - Mẫu #{pa['mau_so']} {pa['so_luong_moi_loai']} "
                f"(dư {_dinh_dang_so(pa['phan_du_moi_thanh'])}): cắt {_dinh_dang_so(pa['so_thanh_cat'])} thanh"
            )
    print(f"  Giới hạn           : {ket_qua['gioi_han']}")


def giai_cat_thanh_milp(
    cau_hinh: dict[str, Any] | None = None,
    chi_lay_toi_dai: bool = True,
) -> dict[str, Any]:
    """Giải bài toán Cắt thanh nguyên bằng `scipy.optimize.milp` (x thuộc Z_+^P)."""
    ch = tao_cau_hinh_mac_dinh() if cau_hinh is None else cau_hinh
    l_goc = float(ch["chieu_dai_thanh_goc"])
    do_dai = ch["chieu_dai_con"]
    nhu_cau = np.array(ch["nhu_cau"], dtype=float)
    m = len(do_dai)

    kq_mau = liet_ke_mau_cat(l_goc, do_dai, chi_lay_toi_dai=chi_lay_toi_dai)
    p_mau = int(kq_mau["so_mau"])
    ma_tran_a = np.array(kq_mau["ma_tran_a"], dtype=float)

    _logger.info(
        "=== BẮT ĐẦU GIẢI CẮT THANH (MILP): %s | P=%d mẫu ===",
        ch["ten_bai_toan"],
        p_mau,
    )

    c = np.ones(p_mau, dtype=float)
    integrality = np.ones(p_mau, dtype=int)
    bounds = Bounds(lb=0.0, ub=np.inf)
    constraints = LinearConstraint(ma_tran_a, lb=nhu_cau, ub=np.inf)

    res = milp(c=c, integrality=integrality, bounds=bounds, constraints=constraints)
    thanh_cong_solver = bool(res.success and res.x is not None)

    kiem_tra_kt: dict[str, Any] | None = None
    nghiem_nguyen = False
    phuong_an_duoc_chon: list[dict[str, Any]] = []
    san_luong_thuc_te: list[float] | None = None
    x_list: list[float] | None = None
    tong_so_thanh: float | None = None
    thanh_cong = False

    if thanh_cong_solver and res.x is not None:
        x_vec = np.round(np.asarray(res.x, dtype=float))
        kiem_tra_kt = check_feasible(
            x_vec,
            A_ub=-ma_tran_a,
            b_ub=-nhu_cau,
            bounds=(0.0, None),
            tol=1e-7,
        )
        nghiem_nguyen = bool(np.allclose(res.x, x_vec, atol=1e-6))
        thanh_cong = bool(kiem_tra_kt["kha_thi"] and nghiem_nguyen)
        x_list = [float(v) for v in x_vec]
        tong_so_thanh = float(np.sum(x_vec))
        san_luong = ma_tran_a @ x_vec
        san_luong_thuc_te = [float(v) for v in san_luong]

        for idx, so_thanh in enumerate(x_vec):
            if so_thanh > 0.5:
                mau_info = kq_mau["cac_mau"][idx]
                phuong_an_duoc_chon.append(
                    {
                        "mau_so": mau_info["mau_so"],
                        "so_thanh_cat": float(so_thanh),
                        "so_luong_moi_loai": mau_info["so_luong_moi_loai"],
                        "phan_du_moi_thanh": mau_info["phan_du"],
                    }
                )

        _logger.info(
            "MILP xong: Tổng thanh = %s, khả thi = %s, nguyên = %s, sản lượng = %s.",
            _dinh_dang_so(tong_so_thanh),
            kiem_tra_kt["kha_thi"],
            nghiem_nguyen,
            _dinh_dang_vector(san_luong),
        )
    else:
        _logger.warning("MILP không thành công: %s", res.message)

    return {
        "ma_bai_toan": "cat_thanh_milp",
        "ten_bai_toan": ch["ten_bai_toan"],
        "cau_hinh": ch,
        "thanh_cong": thanh_cong,
        "thong_bao": str(res.message),
        "so_mau_cat": p_mau,
        "x": x_list,
        "tong_so_thanh_milp": tong_so_thanh,
        "kiem_tra_kha_thi": kiem_tra_kt,
        "nghiem_nguyen": nghiem_nguyen,
        "san_luong_thuc_te": san_luong_thuc_te,
        "phuong_an_duoc_chon": phuong_an_duoc_chon,
    }


def so_sanh_lp_va_milp(
    cau_hinh: dict[str, Any] | None = None,
    chi_lay_toi_dai: bool = True,
) -> dict[str, Any]:
    """Đối chiếu LP nới lỏng và MILP nguyên cho bài toán Cắt thanh."""
    kq_lp = giai_cat_thanh_lp(cau_hinh=cau_hinh, chi_lay_toi_dai=chi_lay_toi_dai)
    kq_milp = giai_cat_thanh_milp(cau_hinh=cau_hinh, chi_lay_toi_dai=chi_lay_toi_dai)

    z_lp = kq_lp["tong_so_thanh_lp"]
    z_milp = kq_milp["tong_so_thanh_milp"]
    ceil_z_lp: float | None = None
    gap_phan_tram: float | None = None
    thoa_quan_he_can = False

    if z_lp is not None and z_milp is not None:
        ceil_z_lp = float(np.ceil(z_lp - 1e-9))
        thoa_quan_he_can = bool(z_lp <= ceil_z_lp + 1e-9 and ceil_z_lp <= z_milp + 1e-9)
        gap_phan_tram = float(((z_milp - z_lp) / z_lp) * 100.0) if z_lp > 0 else 0.0
        _logger.info(
            "So sánh LP vs MILP: Z_LP*=%s <= ceil(Z_LP*)=%s <= Z_MILP*=%s | Gap = %.4f%%",
            _dinh_dang_so(z_lp),
            _dinh_dang_so(ceil_z_lp),
            _dinh_dang_so(z_milp),
            gap_phan_tram,
        )

    return {
        "bai_toan": "so_sanh_cat_thanh_lp_milp",
        "ket_qua_lp": kq_lp,
        "ket_qua_milp": kq_milp,
        "z_lp": z_lp,
        "ceil_z_lp": ceil_z_lp,
        "z_milp": z_milp,
        "thoa_quan_he_can": thoa_quan_he_can,
        "gap_phan_tram": gap_phan_tram,
    }


def _in_so_sanh_lp_milp(so_sanh: dict[str, Any]) -> None:
    """In bảng đối chiếu LP vs MILP ra terminal."""
    kq_lp = so_sanh["ket_qua_lp"]
    kq_milp = so_sanh["ket_qua_milp"]
    in_ket_qua_cat_thanh(kq_lp)

    print("\n--- NGHIỆM NGUYÊN MILP & SO SÁNH VỚI LP ---")
    if kq_milp["thanh_cong"]:
        print(f"  Tổng số thanh (MILP): {_dinh_dang_so(kq_milp['tong_so_thanh_milp'])}")
        print(f"  Khả thi             : {kq_milp['kiem_tra_kha_thi']['kha_thi']} | Nguyên: {kq_milp['nghiem_nguyen']}")
        print(f"  Sản lượng đạt được  : {_dinh_dang_vector(np.array(kq_milp['san_luong_thuc_te']))}")
        print("  Các mẫu cắt MILP:")
        for pa in kq_milp["phuong_an_duoc_chon"]:
            print(
                f"    - Mẫu #{pa['mau_so']} {pa['so_luong_moi_loai']} "
                f"(dư {_dinh_dang_so(pa['phan_du_moi_thanh'])}): cắt {_dinh_dang_so(pa['so_thanh_cat'])} thanh"
            )
    if so_sanh["z_lp"] is not None and so_sanh["z_milp"] is not None:
        print(
            f"  Quan hệ cận : Z_LP* ({_dinh_dang_so(so_sanh['z_lp'])}) "
            f"<= ceil(Z_LP*) ({_dinh_dang_so(so_sanh['ceil_z_lp'])}) "
            f"<= Z_MILP* ({_dinh_dang_so(so_sanh['z_milp'])}) => {so_sanh['thoa_quan_he_can']}"
        )
        print(f"  Integrality Gap     : {so_sanh['gap_phan_tram']:.4f}%")


def _nhap_cat_thanh_tu_terminal() -> dict[str, Any]:
    """Nhập L, số loại đoạn con m, chiều dài l_i và nhu cầu d_i từ terminal."""
    l_goc = float(_phan_tich_chuoi_diem(input("Nhập chiều dài thanh gốc L: ").strip(), 1)[0])
    m = int(input("Nhập số loại đoạn cần cắt m (>= 1): ").strip())
    if m < 1:
        raise ValueError("m phải >= 1.")
    do_dai = _phan_tich_chuoi_diem(input(f"Nhập {m} chiều dài đoạn con l_i: ").strip(), m)
    nhu_cau = _phan_tich_chuoi_diem(input(f"Nhập {m} nhu cầu tương ứng d_i: ").strip(), m)
    return tao_cau_hinh_cat_thanh(l_goc, [float(v) for v in do_dai], [float(v) for v in nhu_cau])


def chay_tuong_tac() -> None:
    """Chạy bài toán Cắt thanh với 2 chế độ: test nhanh (LP vs MILP) hoặc tự nhập."""
    print("\n--- BÀI TOÁN CẮT THANH (LIỆT KÊ MẪU CẮT, LP vs MILP) ---")
    print("1. Test nhanh đề mẫu (L=10, l=[4, 3, 2], d=[11, 13, 7]) - so sánh LP vs MILP")
    print("2. Tự nhập L, số loại đoạn con, chiều dài và nhu cầu")
    chon = input("Chọn chế độ (1-2): ").strip()
    if chon == "1":
        ss = so_sanh_lp_va_milp()
        log_experiment(
            "cutting_stock_lp_vs_milp_quick",
            {"L": 10, "l": [4, 3, 2], "d": [11, 13, 7]},
            {
                "z_lp": ss["z_lp"],
                "z_milp": ss["z_milp"],
                "gap_phan_tram": ss["gap_phan_tram"],
                "thoa_quan_he_can": ss["thoa_quan_he_can"],
            },
        )
        _in_so_sanh_lp_milp(ss)
    elif chon == "2":
        try:
            ch = _nhap_cat_thanh_tu_terminal()
            ss = so_sanh_lp_va_milp(ch)
            log_experiment(
                "cutting_stock_lp_vs_milp_custom",
                {"L": ch["chieu_dai_thanh_goc"], "so_loai": ch["so_loai"]},
                {"z_lp": ss["z_lp"], "z_milp": ss["z_milp"], "gap_phan_tram": ss["gap_phan_tram"]},
            )
            _in_so_sanh_lp_milp(ss)
        except ValueError as loi:
            print(f"Lỗi đầu vào: {loi}")
    else:
        print("Lựa chọn không hợp lệ.")
