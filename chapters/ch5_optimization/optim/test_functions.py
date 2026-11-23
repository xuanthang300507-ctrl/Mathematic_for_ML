"""Bộ hàm thử nghiệm (test functions) cho Chương 5 – Các bài toán tối ưu.

Gồm 7 hàm cơ bản (Bước 1 & Bước 5):
1. Tổng bình phương:          f1(x1, x2) = x1^2 + x2^2    (lồi chặt)
2. Tích hai biến:            f2(x1, x2) = x1 * x2        (không lồi – mặt yên ngựa)
3. Hàm mũ 1 biến:            f3(x)      = exp(x)         (lồi chặt)
4. Luỹ thừa bậc 4:           f4(x)      = x^4            (lồi chặt dù f''(0) = 0)
5. Bình phương tổng 2 biến:  f5(x1, x2) = (x1 + x2)^2    (lồi, không lồi chặt – PSD)
6. Trị tuyệt đối:            f6(x)      = |x|            (lồi, không khả vi tại x = 0)
7. Hàm lượng giác sin:       f7(x)      = sin(x)         (không lồi, f''(x) đổi dấu)

Mỗi hàm được đóng gói trong `HamThuNghiem` gồm giá trị `f`, gradient/subgradient
`grad`, và ma trận Hessian `hess` (hoặc `None` nếu không khả vi bậc 2).

Giới hạn:
- Với `exp(x)`, giá trị đầu vào quá lớn (khoảng x > 709 trong float64) sẽ gây
  tràn số (overflow).
- Với `|x|`, hàm không khả vi tại x = 0 (`kha_vi_bac_2 = False`), `grad(0)` trả
  subgradient đại diện là 0 trong [-1, 1] và `hess` là `None`.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from typing import Callable

import numpy as np
from numpy.typing import ArrayLike


@dataclass(frozen=True)
class HamThuNghiem:
    """Cấu trúc đóng gói một hàm thử nghiệm tối ưu hoá.

    Thuộc tính:
        ten: Tên định danh ngắn gọn (tiếng Việt không dấu, snake_case).
        cong_thuc: Biểu thức toán học phục vụ hiển thị và diễn giải.
        so_chieu: Số chiều n của biến đầu vào x trong R^n.
        loi_ly_thuyet: Hàm có lồi trên miền xác định hay không (True/False).
        mien_lay_mau: Khoảng [a, b] gợi ý cho mỗi toạ độ khi lấy mẫu kiểm tra.
        f: Hàm tính giá trị vô hướng f(x) -> float.
        grad: Hàm tính vector gradient tại x -> np.ndarray shape (n,).
        hess: Hàm tính ma trận Hessian tại x -> np.ndarray shape (n, n).
        mo_ta: Giải thích ngắn gọn tính chất lồi / hình học của hàm.
    """

    ten: str
    cong_thuc: str
    so_chieu: int
    loi_ly_thuyet: bool
    mien_lay_mau: tuple[float, float]
    f: Callable[[ArrayLike], float]
    grad: Callable[[ArrayLike], np.ndarray]
    hess: Callable[[ArrayLike], np.ndarray] | None
    mo_ta: str = ""
    kha_vi_bac_2: bool = True


def _chuan_hoa_diem(diem: ArrayLike, so_chieu_ky_vong: int) -> np.ndarray:
    """Chuyển đầu vào thành vector 1 chiều kiểu float và kiểm tra số chiều.

    Đầu vào:
        diem: Số thực (nếu 1 chiều), list, tuple hoặc np.ndarray.
        so_chieu_ky_vong: Số chiều n hợp lệ của hàm.
    Đầu ra:
        Vector np.ndarray 1 chiều có shape (so_chieu_ky_vong,).
    Ngoại lệ:
        ValueError nếu số chiều không khớp.
    """
    vector = np.atleast_1d(np.asarray(diem, dtype=float))
    if vector.ndim != 1 or vector.shape[0] != so_chieu_ky_vong:
        raise ValueError(
            f"Điểm đầu vào phải là vector {so_chieu_ky_vong} chiều, "
            f"nhưng nhận được shape {vector.shape}."
        )
    return vector


# ---------------------------------------------------------------------------
# 1. Hàm f(x1, x2) = x1^2 + x2^2
# ---------------------------------------------------------------------------

def _f_tong_binh_phuong(diem: ArrayLike) -> float:
    """Tính giá trị f(x1, x2) = x1^2 + x2^2."""
    x = _chuan_hoa_diem(diem, 2)
    x1, x2 = float(x[0]), float(x[1])
    return x1 ** 2 + x2 ** 2


def _grad_tong_binh_phuong(diem: ArrayLike) -> np.ndarray:
    """Tính gradient nabla f(x1, x2) = [2*x1, 2*x2]."""
    x = _chuan_hoa_diem(diem, 2)
    return np.array([2.0 * x[0], 2.0 * x[1]], dtype=float)


def _hess_tong_binh_phuong(diem: ArrayLike) -> np.ndarray:
    """Tính ma trận Hessian [[2, 0], [0, 2]] (xác định dương mọi nơi)."""
    _chuan_hoa_diem(diem, 2)
    return np.array([[2.0, 0.0], [0.0, 2.0]], dtype=float)


# ---------------------------------------------------------------------------
# 2. Hàm f(x1, x2) = x1 * x2
# ---------------------------------------------------------------------------

def _f_tich_hai_bien(diem: ArrayLike) -> float:
    """Tính giá trị f(x1, x2) = x1 * x2."""
    x = _chuan_hoa_diem(diem, 2)
    return float(x[0] * x[1])


def _grad_tich_hai_bien(diem: ArrayLike) -> np.ndarray:
    """Tính gradient nabla f(x1, x2) = [x2, x1]."""
    x = _chuan_hoa_diem(diem, 2)
    return np.array([x[1], x[0]], dtype=float)


def _hess_tich_hai_bien(diem: ArrayLike) -> np.ndarray:
    """Tính ma trận Hessian [[0, 1], [1, 0]] (không xác định dấu, trị riêng ±1)."""
    _chuan_hoa_diem(diem, 2)
    return np.array([[0.0, 1.0], [1.0, 0.0]], dtype=float)


# ---------------------------------------------------------------------------
# 3. Hàm f(x) = exp(x)
# ---------------------------------------------------------------------------

def _f_ham_mu_exp(diem: ArrayLike) -> float:
    """Tính giá trị f(x) = exp(x) với x thuộc R^1."""
    x = _chuan_hoa_diem(diem, 1)
    return float(np.exp(x[0]))


def _grad_ham_mu_exp(diem: ArrayLike) -> np.ndarray:
    """Tính đạo hàm bậc 1 (gradient) f'(x) = [exp(x)]."""
    x = _chuan_hoa_diem(diem, 1)
    return np.array([np.exp(x[0])], dtype=float)


def _hess_ham_mu_exp(diem: ArrayLike) -> np.ndarray:
    """Tính Hessian 1x1 f''(x) = [[exp(x)]] (luôn > 0 trên R)."""
    x = _chuan_hoa_diem(diem, 1)
    return np.array([[np.exp(x[0])]], dtype=float)


# ---------------------------------------------------------------------------
# 4. Hàm f(x) = x^4
# ---------------------------------------------------------------------------

def _f_luy_thua_bac_bon(diem: ArrayLike) -> float:
    """Tính giá trị f(x) = x^4."""
    x = _chuan_hoa_diem(diem, 1)
    return float(x[0] ** 4)


def _grad_luy_thua_bac_bon(diem: ArrayLike) -> np.ndarray:
    """Tính đạo hàm f'(x) = 4*x^3."""
    x = _chuan_hoa_diem(diem, 1)
    return np.array([4.0 * (x[0] ** 3)], dtype=float)


def _hess_luy_thua_bac_bon(diem: ArrayLike) -> np.ndarray:
    """Tính Hessian 1x1 f''(x) = 12*x^2 >= 0."""
    x = _chuan_hoa_diem(diem, 1)
    return np.array([[12.0 * (x[0] ** 2)]], dtype=float)


# ---------------------------------------------------------------------------
# 5. Hàm f(x1, x2) = (x1 + x2)^2
# ---------------------------------------------------------------------------

def _f_binh_phuong_tong_hai_bien(diem: ArrayLike) -> float:
    """Tính giá trị f(x1, x2) = (x1 + x2)^2."""
    x = _chuan_hoa_diem(diem, 2)
    return float((x[0] + x[1]) ** 2)


def _grad_binh_phuong_tong_hai_bien(diem: ArrayLike) -> np.ndarray:
    """Tính gradient [2*(x1+x2), 2*(x1+x2)]."""
    x = _chuan_hoa_diem(diem, 2)
    tong = 2.0 * (x[0] + x[1])
    return np.array([tong, tong], dtype=float)


def _hess_binh_phuong_tong_hai_bien(diem: ArrayLike) -> np.ndarray:
    """Tính ma trận Hessian [[2, 2], [2, 2]] (PSD, trị riêng 4 và 0)."""
    _chuan_hoa_diem(diem, 2)
    return np.array([[2.0, 2.0], [2.0, 2.0]], dtype=float)


# ---------------------------------------------------------------------------
# 6. Hàm f(x) = |x|
# ---------------------------------------------------------------------------

def _f_tri_tuyet_doi(diem: ArrayLike) -> float:
    """Tính giá trị f(x) = |x|."""
    x = _chuan_hoa_diem(diem, 1)
    return float(abs(x[0]))


def _grad_tri_tuyet_doi(diem: ArrayLike) -> np.ndarray:
    """Tính subgradient đại diện của |x| (tại x=0 trả 0 thuộc [-1, 1])."""
    x = _chuan_hoa_diem(diem, 1)
    return np.array([float(np.sign(x[0]))], dtype=float)


# ---------------------------------------------------------------------------
# 7. Hàm f(x) = sin(x)
# ---------------------------------------------------------------------------

def _f_ham_sin(diem: ArrayLike) -> float:
    """Tính giá trị f(x) = sin(x)."""
    x = _chuan_hoa_diem(diem, 1)
    return float(np.sin(x[0]))


def _grad_ham_sin(diem: ArrayLike) -> np.ndarray:
    """Tính đạo hàm f'(x) = cos(x)."""
    x = _chuan_hoa_diem(diem, 1)
    return np.array([np.cos(x[0])], dtype=float)


def _hess_ham_sin(diem: ArrayLike) -> np.ndarray:
    """Tính Hessian 1x1 f''(x) = -sin(x)."""
    x = _chuan_hoa_diem(diem, 1)
    return np.array([[-np.sin(x[0])]], dtype=float)


# ---------------------------------------------------------------------------
# Danh mục các hàm thử nghiệm để các module sau tra cứu trực tiếp
# ---------------------------------------------------------------------------

HAM_TONG_BINH_PHUONG = HamThuNghiem(
    ten="tong_binh_phuong",
    cong_thuc="x1^2 + x2^2",
    so_chieu=2,
    loi_ly_thuyet=True,
    mien_lay_mau=(-5.0, 5.0),
    f=_f_tong_binh_phuong,
    grad=_grad_tong_binh_phuong,
    hess=_hess_tong_binh_phuong,
    mo_ta="Hàm bậc hai lồi chặt, cực tiểu toàn cục tại (0, 0), Hessian = 2I.",
)

HAM_TICH_HAI_BIEN = HamThuNghiem(
    ten="tich_hai_bien",
    cong_thuc="x1 * x2",
    so_chieu=2,
    loi_ly_thuyet=False,
    mien_lay_mau=(-5.0, 5.0),
    f=_f_tich_hai_bien,
    grad=_grad_tich_hai_bien,
    hess=_hess_tich_hai_bien,
    mo_ta="Hàm song tuyến tính không lồi (mặt yên ngựa), trị riêng Hessian là +1 và -1.",
)

HAM_MU_EXP = HamThuNghiem(
    ten="ham_mu_exp",
    cong_thuc="exp(x)",
    so_chieu=1,
    loi_ly_thuyet=True,
    mien_lay_mau=(-3.0, 3.0),
    f=_f_ham_mu_exp,
    grad=_grad_ham_mu_exp,
    hess=_hess_ham_mu_exp,
    mo_ta="Hàm mũ 1 biến lồi chặt trên R, f''(x) = exp(x) > 0 với mọi x.",
)

HAM_LUY_THUA_BAC_BON = HamThuNghiem(
    ten="luy_thua_bac_bon",
    cong_thuc="x^4",
    so_chieu=1,
    loi_ly_thuyet=True,
    mien_lay_mau=(-3.0, 3.0),
    f=_f_luy_thua_bac_bon,
    grad=_grad_luy_thua_bac_bon,
    hess=_hess_luy_thua_bac_bon,
    mo_ta="Lồi chặt trên R dù f''(0) = 0.",
)

HAM_BINH_PHUONG_TONG_HAI_BIEN = HamThuNghiem(
    ten="binh_phuong_tong_hai_bien",
    cong_thuc="(x1 + x2)^2",
    so_chieu=2,
    loi_ly_thuyet=True,
    mien_lay_mau=(-5.0, 5.0),
    f=_f_binh_phuong_tong_hai_bien,
    grad=_grad_binh_phuong_tong_hai_bien,
    hess=_hess_binh_phuong_tong_hai_bien,
    mo_ta="Lồi (PSD, trị riêng 4 và 0) nhưng KHÔNG lồi chặt dọc theo x1 + x2 = c.",
)

HAM_TRI_TUYET_DOI = HamThuNghiem(
    ten="tri_tuyet_doi",
    cong_thuc="|x|",
    so_chieu=1,
    loi_ly_thuyet=True,
    mien_lay_mau=(-5.0, 5.0),
    f=_f_tri_tuyet_doi,
    grad=_grad_tri_tuyet_doi,
    hess=None,
    mo_ta="Lồi trên R theo bất đẳng thức tam giác, không khả vi tại x = 0.",
    kha_vi_bac_2=False,
)

HAM_SIN = HamThuNghiem(
    ten="ham_sin",
    cong_thuc="sin(x)",
    so_chieu=1,
    loi_ly_thuyet=False,
    mien_lay_mau=(-5.0, 5.0),
    f=_f_ham_sin,
    grad=_grad_ham_sin,
    hess=_hess_ham_sin,
    mo_ta="Không lồi trên R vì f''(x) = -sin(x) đổi dấu.",
)

DANH_SACH_HAM: dict[str, HamThuNghiem] = {
    HAM_TONG_BINH_PHUONG.ten: HAM_TONG_BINH_PHUONG,
    HAM_TICH_HAI_BIEN.ten: HAM_TICH_HAI_BIEN,
    HAM_MU_EXP.ten: HAM_MU_EXP,
    HAM_LUY_THUA_BAC_BON.ten: HAM_LUY_THUA_BAC_BON,
    HAM_BINH_PHUONG_TONG_HAI_BIEN.ten: HAM_BINH_PHUONG_TONG_HAI_BIEN,
    HAM_TRI_TUYET_DOI.ten: HAM_TRI_TUYET_DOI,
    HAM_SIN.ten: HAM_SIN,
}


def lay_ham_thu_nghiem(ten: str) -> HamThuNghiem:
    """Lấy đối tượng `HamThuNghiem` theo tên trong `DANH_SACH_HAM`.

    Đầu vào:
        ten: Tên hàm (vd: 'tong_binh_phuong', 'tich_hai_bien', 'ham_mu_exp').
    Đầu ra:
        Đối tượng `HamThuNghiem` tương ứng.
    Ngoại lệ:
        KeyError nếu tên không tồn tại trong danh mục.
    """
    if ten not in DANH_SACH_HAM:
        cac_ten = ", ".join(DANH_SACH_HAM.keys())
        raise KeyError(f"Không tìm thấy hàm '{ten}'. Các hàm hiện có: {cac_ten}.")
    return DANH_SACH_HAM[ten]


def _phan_tich_chuoi_diem(chuoi_nhap: str, so_chieu: int) -> np.ndarray:
    """Chuyển chuỗi nhập từ terminal thành vector số thực có đúng `so_chieu`.

    Hỗ trợ số nguyên, số thập phân và phân số (vd: '3 -4', '1/2, -3/4').
    """
    cac_phan = chuoi_nhap.replace(",", " ").split()
    if len(cac_phan) != so_chieu:
        raise ValueError(
            f"Cần nhập đúng {so_chieu} số, nhưng nhận được {len(cac_phan)} giá trị."
        )
    try:
        gia_tri = [float(Fraction(phan)) for phan in cac_phan]
    except (ValueError, ZeroDivisionError) as loi:
        raise ValueError(
            "Giá trị nhập vào phải là số thực hoặc phân số hợp lệ (vd: 1.5, -3/4)."
        ) from loi
    return np.array(gia_tri, dtype=float)


def _dinh_dang_so(gia_tri: float, mau_toi_da: int = 10000, sai_so: float = 1e-10) -> str:
    """Định dạng số thực: ưu tiên dạng phân số `a/b` nếu là số hữu tỉ gọn."""
    so = float(gia_tri)
    if not np.isfinite(so):
        return str(so)
    if abs(so) < sai_so:
        return "0"
    phan_so = Fraction(so).limit_denominator(mau_toi_da)
    if abs(float(phan_so) - so) <= sai_so:
        if phan_so.denominator == 1:
            return str(phan_so.numerator)
        return f"{phan_so.numerator}/{phan_so.denominator}"
    return f"{so:.6g}"


def _dinh_dang_vector(vector: np.ndarray) -> str:
    """Định dạng vector 1D thành chuỗi có hỗ trợ phân số."""
    return "[" + ", ".join(_dinh_dang_so(v) for v in vector) + "]"


def _dinh_dang_ma_tran(ma_tran: np.ndarray) -> str:
    """Định dạng ma trận m x n thành khối chữ nhật (mỗi dòng 1 vector)."""
    hang_chuoi = [[_dinh_dang_so(v) for v in hang] for hang in ma_tran]
    do_rong = max(len(o) for hang in hang_chuoi for o in hang)
    cac_dong = [
        "  [" + ", ".join(o.rjust(do_rong) for o in hang) + "]"
        for hang in hang_chuoi
    ]
    return "\n".join(cac_dong)


def chay_menu_terminal() -> None:
    """Chạy menu tương tác trên terminal để chọn hàm, nhập x và xem f, grad, hess."""
    danh_sach = list(DANH_SACH_HAM.values())
    while True:
        print("\n=== MENU KIỂM TRA HÀM THỬ NGHIỆM ===")
        for chi_so, ham in enumerate(danh_sach, start=1):
            print(f"{chi_so}. {ham.ten:<18} : {ham.cong_thuc} ({ham.so_chieu} biến)")
        print("0. Thoát")

        lua_chon = input(f"Chọn hàm (0-{len(danh_sach)}): ").strip()
        if lua_chon == "0":
            print("Đã thoát menu kiểm tra.")
            break
        if not lua_chon.isdigit() or not (1 <= int(lua_chon) <= len(danh_sach)):
            print("Lựa chọn không hợp lệ, vui lòng chọn lại.")
            continue

        ham_da_chon = danh_sach[int(lua_chon) - 1]
        print(f"\nĐã chọn: {ham_da_chon.cong_thuc} — {ham_da_chon.mo_ta}")
        goi_y = "vd: 1/2 hoặc 1.5" if ham_da_chon.so_chieu == 1 else "vd: 1/2 -3/4 hoặc 3 -4"

        while True:
            chuoi_diem = input(
                f"Nhập {ham_da_chon.so_chieu} giá trị ({goi_y}, hoặc 'q' để quay lại): "
            ).strip()
            if chuoi_diem.lower() == "q":
                break
            try:
                diem = _phan_tich_chuoi_diem(chuoi_diem, ham_da_chon.so_chieu)
            except ValueError as loi:
                print(f"Lỗi: {loi}")
                continue

            gia_tri_f = ham_da_chon.f(diem)
            vector_grad = ham_da_chon.grad(diem)

            print(f"\nKết quả tại x = {_dinh_dang_vector(diem)}:")
            print(f"  f(x)    = {_dinh_dang_so(gia_tri_f)}")
            print(f"  grad(x) = {_dinh_dang_vector(vector_grad)}")
            if ham_da_chon.hess is not None:
                ma_tran_hess = ham_da_chon.hess(diem)
                print(f"  hess(x) =\n{_dinh_dang_ma_tran(ma_tran_hess)}")
            else:
                print("  hess(x) = Không áp dụng (hàm không khả vi bậc 2 trên toàn miền)")
            break


if __name__ == "__main__":
    try:
        chay_menu_terminal()
    except (KeyboardInterrupt, EOFError):
        print("\nĐã thoát menu kiểm tra.")
