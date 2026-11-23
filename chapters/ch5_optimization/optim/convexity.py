"""Kiểm tra tính lồi của hàm số (Bước 2: định nghĩa Jensen; Bước 3: Hessian & trị riêng).

Cơ sở toán học:
    1. Định nghĩa Jensen (Bước 2):
       f(theta * x + (1 - theta) * y) <= theta * f(x) + (1 - theta) * f(y)
       Vi phạm nếu hiệu (vế trái - vế phải) > epsilon (mặc định 1e-9).

    2. Điều kiện bậc 2 với f thuộc C^2(D) (Bước 3):
       - f lồi trên D <=> H(x) = nabla^2 f(x) >= 0 (PSD) với mọi x thuộc D.
       - H(x) > 0 (PD) với mọi x thuộc D => f lồi chặt trên D (điều kiện đủ).
       - Tiêu chuẩn trị riêng cho ma trận đối xứng H:
         + PD  (H > 0):  lambda_i(H) > 0 với mọi i (thực tế: lambda_min > epsilon)
         + PSD (H >= 0): lambda_i(H) >= 0 với mọi i (thực tế: lambda_min >= -epsilon)
         + Bất định: tồn tại lambda_i > epsilon và lambda_j < -epsilon.

    3. Tiêu chuẩn Sylvester cho ma trận đối xứng H thuộc R^(n x n) (Bước 4):
       - Xác định dương (PD, H > 0) <=> Delta_k = det(H[1:k, 1:k]) > 0 với mọi k = 1..n.
       - Nửa xác định dương (PSD, H >= 0) <=> det(H_I) >= 0 với mọi tập chỉ số
         khác rỗng I <= {1..n} (tổng cộng 2^n - 1 định thức con chính).

Giới hạn:
    - Lấy mẫu ngẫu nhiên KHÔNG chứng minh được tính lồi trên toàn miền D;
      chỉ bác bỏ được khi tìm thấy phản ví dụ.
    - Điều kiện Hessian đòi hỏi f khả vi bậc 2 liên tục (C^2).
    - Kiểm tra đủ 2^n - 1 định thức con chính có độ phức tạp hàm mũ, chỉ dùng cho n nhỏ.
"""
from __future__ import annotations

import itertools
import sys
from pathlib import Path
from typing import Any, Callable

import numpy as np
from numpy.typing import ArrayLike

if __name__ == "__main__" and __package__ is None:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from optim.logger import get_logger, log_experiment
from optim.test_functions import (
    DANH_SACH_HAM,
    HamThuNghiem,
    _dinh_dang_ma_tran,
    _dinh_dang_so,
    _dinh_dang_vector,
    _phan_tich_chuoi_diem,
)

_logger = get_logger("convexity")


def check_by_definition(
    ham: HamThuNghiem | Callable[[np.ndarray], float],
    so_chieu: int | None = None,
    mien_lay_mau: tuple[float, float] | None = None,
    so_mau: int = 200,
    seed: int = 42,
    epsilon: float = 1e-9,
    kiem_tra_loi_chat: bool = False,
    so_buoc_luu_vet: int = 10,
) -> dict[str, Any]:
    """Kiểm tra tính lồi bằng cách lấy mẫu ngẫu nhiên cặp điểm theo định nghĩa Jensen.

    Đầu vào:
        ham: Đối tượng `HamThuNghiem` hoặc hàm callable f(x) -> float.
        so_chieu: Số chiều n của x (tự suy ra nếu `ham` là `HamThuNghiem`).
        mien_lay_mau: Khoảng (a, b) cho mỗi toạ độ; mặc định lấy từ `HamThuNghiem`
            hoặc (-5.0, 5.0).
        so_mau: Số bộ (x, y, theta) lấy mẫu ngẫu nhiên (mặc định 200).
        seed: Hạt giống ngẫu nhiên cố định để tái lập kết quả.
        epsilon: Dung sai số học khi kiểm tra vi phạm (mặc định 1e-9).
        kiem_tra_loi_chat: Nếu True, kiểm tra thêm điều kiện lồi chặt
            (ve_trai < ve_phai với x != y và theta thuộc (0, 1)).
        so_buoc_luu_vet: Số bước mẫu tối đa ghi vào `cac_buoc` để hiển thị HTML.

    Đầu ra:
        Từ điển (dict) thuần JSON-serializable gồm kết luận, vi phạm lớn nhất,
        phản ví dụ (nếu có), danh sách `cac_buoc` và giới hạn phương pháp.
    """
    if isinstance(ham, HamThuNghiem):
        ham_f = ham.f
        n_chieu = ham.so_chieu if so_chieu is None else so_chieu
        khoang = ham.mien_lay_mau if mien_lay_mau is None else mien_lay_mau
        ten_ham = ham.ten
    else:
        if so_chieu is None or so_chieu <= 0:
            raise ValueError("Khi truyền hàm callable thuần, cần cung cấp `so_chieu > 0`.")
        ham_f = ham
        n_chieu = so_chieu
        khoang = (-5.0, 5.0) if mien_lay_mau is None else mien_lay_mau
        ten_ham = getattr(ham, "__name__", "ham_tuy_chinh")

    if so_mau <= 0:
        raise ValueError("`so_mau` phải là số nguyên dương.")
    if khoang[0] >= khoang[1]:
        raise ValueError("`mien_lay_mau` phải thỏa mãn cận dưới < cận trên.")

    bo_sinh = np.random.default_rng(seed)
    can_duoi, can_tren = float(khoang[0]), float(khoang[1])

    _logger.info(
        "Bắt đầu kiểm tra theo định nghĩa Jensen: hàm=%s, n=%d, miền=[%s, %s], so_mau=%d, seed=%d",
        ten_ham,
        n_chieu,
        _dinh_dang_so(can_duoi),
        _dinh_dang_so(can_tren),
        so_mau,
        seed,
    )

    vi_pham_lon_nhat = float("-inf")
    phan_vi_du: dict[str, Any] | None = None
    so_luong_vi_pham = 0
    cac_buoc: list[dict[str, Any]] = []

    for buoc in range(1, so_mau + 1):
        diem_x = bo_sinh.uniform(can_duoi, can_tren, size=n_chieu)
        diem_y = bo_sinh.uniform(can_duoi, can_tren, size=n_chieu)
        theta = float(bo_sinh.uniform(0.05, 0.95))

        diem_giua = theta * diem_x + (1.0 - theta) * diem_y
        ve_trai = float(ham_f(diem_giua))
        ve_phai = float(theta * ham_f(diem_x) + (1.0 - theta) * ham_f(diem_y))
        do_lech = ve_trai - ve_phai

        if kiem_tra_loi_chat and not np.allclose(diem_x, diem_y):
            bi_vi_pham = do_lech >= -epsilon
        else:
            bi_vi_pham = do_lech > epsilon

        if do_lech > vi_pham_lon_nhat:
            vi_pham_lon_nhat = do_lech

        if bi_vi_pham:
            so_luong_vi_pham += 1
            if phan_vi_du is None or do_lech >= phan_vi_du["do_lech"]:
                phan_vi_du = {
                    "buoc": buoc,
                    "x": [float(v) for v in diem_x],
                    "y": [float(v) for v in diem_y],
                    "theta": theta,
                    "ve_trai": ve_trai,
                    "ve_phai": ve_phai,
                    "do_lech": do_lech,
                }

        if len(cac_buoc) < so_buoc_luu_vet or (bi_vi_pham and len(cac_buoc) < so_buoc_luu_vet + 3):
            cac_buoc.append(
                {
                    "buoc": buoc,
                    "x": [float(v) for v in diem_x],
                    "y": [float(v) for v in diem_y],
                    "theta": theta,
                    "ve_trai": ve_trai,
                    "ve_phai": ve_phai,
                    "do_lech": do_lech,
                    "vi_pham": bi_vi_pham,
                }
            )

    co_vi_pham = so_luong_vi_pham > 0
    ket_luan = "khong_loi" if co_vi_pham else "khong_phat_hien_vi_pham"

    if co_vi_pham and phan_vi_du is not None:
        _logger.info(
            "BÁC BỎ tính lồi (%s): %d/%d mẫu vi phạm. Phản ví dụ tại bước %d: độ lệch = %.6g",
            ten_ham,
            so_luong_vi_pham,
            so_mau,
            phan_vi_du["buoc"],
            phan_vi_du["do_lech"],
        )
    else:
        _logger.info(
            "Không phát hiện vi phạm (%s) trên %d mẫu (độ lệch lớn nhất = %.6g <= %.1e).",
            ten_ham,
            so_mau,
            vi_pham_lon_nhat,
            epsilon,
        )

    return {
        "phuong_phap": "dinh_nghia_jensen",
        "ten_ham": ten_ham,
        "so_chieu": n_chieu,
        "mien_lay_mau": [can_duoi, can_tren],
        "so_mau": so_mau,
        "seed": seed,
        "epsilon": epsilon,
        "kiem_tra_loi_chat": kiem_tra_loi_chat,
        "co_vi_pham": co_vi_pham,
        "so_luong_vi_pham": so_luong_vi_pham,
        "ket_luan": ket_luan,
        "vi_pham_lon_nhat": float(vi_pham_lon_nhat),
        "phan_vi_du": phan_vi_du,
        "cac_buoc": cac_buoc,
        "gioi_han": (
            "Lấy mẫu ngẫu nhiên không chứng minh được tính lồi; "
            "chỉ bác bỏ được khi tìm thấy cặp điểm vi phạm bất đẳng thức Jensen."
        ),
    }


def _phan_loai_tri_rieng(tri_rieng: np.ndarray, epsilon: float) -> str:
    """Phân loại ma trận đối xứng theo phổ trị riêng."""
    lambda_min = float(tri_rieng[0])
    lambda_max = float(tri_rieng[-1])
    if lambda_min > epsilon:
        return "xac_dinh_duong"
    if lambda_min >= -epsilon:
        return "nua_xac_dinh_duong"
    if lambda_max > epsilon:
        return "bat_dinh"
    return "xac_dinh_am_hoac_nua_am"


def check_by_hessian(
    ham: HamThuNghiem | Callable[[np.ndarray], np.ndarray],
    so_chieu: int | None = None,
    mien_lay_mau: tuple[float, float] | None = None,
    so_mau: int = 100,
    seed: int = 42,
    epsilon: float = 1e-9,
    cac_diem: list[np.ndarray] | None = None,
    so_buoc_luu_vet: int = 10,
) -> dict[str, Any]:
    """Kiểm tra tính lồi theo điều kiện bậc 2 bằng trị riêng của ma trận Hessian.

    Đầu vào:
        ham: Đối tượng `HamThuNghiem` hoặc hàm hess(x) -> np.ndarray shape (n, n).
        so_chieu: Số chiều n (tự suy ra nếu `ham` là `HamThuNghiem`).
        mien_lay_mau: Khoảng (a, b) lấy mẫu nếu `cac_diem` là None.
        so_mau: Số điểm lấy mẫu ngẫu nhiên (mặc định 100).
        seed: Hạt giống ngẫu nhiên cố định để tái lập kết quả.
        epsilon: Ngưỡng dung sai cho trị riêng nhỏ nhất (mặc định 1e-9).
        cac_diem: Danh sách điểm chỉ định sẵn (nếu truyền thì dùng thay cho lấy mẫu).
        so_buoc_luu_vet: Số bước tối đa lưu vào `cac_buoc` cho HTML.

    Đầu ra:
        Từ điển (dict) JSON-serializable gồm `ket_luan`, `co_vi_pham`,
        `lambda_min_toan_cuc`, `lambda_max_toan_cuc`, `phan_vi_du` (có ma trận
        Hessian dạng mảng 2D chữ nhật), `cac_buoc` và `gioi_han`.
    """
    if isinstance(ham, HamThuNghiem):
        if not ham.kha_vi_bac_2 or ham.hess is None:
            _logger.info(
                "Bỏ qua kiểm tra Hessian cho '%s': hàm không thuộc C^2 (không khả vi bậc 2).",
                ham.ten,
            )
            return {
                "phuong_phap": "hessian_tri_rieng",
                "ten_ham": ham.ten,
                "so_chieu": ham.so_chieu,
                "ap_dung_duoc": False,
                "co_vi_pham": None,
                "ket_luan": "khong_ap_dung_khong_c2",
                "lambda_min_toan_cuc": None,
                "lambda_max_toan_cuc": None,
                "phan_vi_du": None,
                "cac_buoc": [],
                "gioi_han": "Hàm không khả vi bậc 2 (không thuộc C^2) nên không áp dụng được tiêu chuẩn Hessian.",
            }
        ham_hess = ham.hess
        n_chieu = ham.so_chieu if so_chieu is None else so_chieu
        khoang = ham.mien_lay_mau if mien_lay_mau is None else mien_lay_mau
        ten_ham = ham.ten
    else:
        if so_chieu is None or so_chieu <= 0:
            raise ValueError("Khi truyền hàm hess callable, cần cung cấp `so_chieu > 0`.")
        ham_hess = ham
        n_chieu = so_chieu
        khoang = (-5.0, 5.0) if mien_lay_mau is None else mien_lay_mau
        ten_ham = getattr(ham, "__name__", "hess_tuy_chinh")

    if cac_diem is not None:
        danh_sach_diem = [np.atleast_1d(np.asarray(d, dtype=float)) for d in cac_diem]
        if not danh_sach_diem:
            raise ValueError("`cac_diem` không được rỗng.")
    else:
        if so_mau <= 0:
            raise ValueError("`so_mau` phải là số nguyên dương.")
        if khoang[0] >= khoang[1]:
            raise ValueError("`mien_lay_mau` phải thỏa mãn cận dưới < cận trên.")
        bo_sinh = np.random.default_rng(seed)
        danh_sach_diem = [
            bo_sinh.uniform(float(khoang[0]), float(khoang[1]), size=n_chieu)
            for _ in range(so_mau)
        ]

    _logger.info(
        "Bắt đầu kiểm tra Hessian bằng trị riêng: hàm=%s, n=%d, số điểm=%d, seed=%d",
        ten_ham,
        n_chieu,
        len(danh_sach_diem),
        seed,
    )

    lambda_min_toan_cuc = float("inf")
    lambda_max_toan_cuc = float("-inf")
    tat_ca_pd = True
    so_luong_vi_pham = 0
    phan_vi_du: dict[str, Any] | None = None
    cac_buoc: list[dict[str, Any]] = []

    for buoc, diem in enumerate(danh_sach_diem, start=1):
        ma_tran_h = np.asarray(ham_hess(diem), dtype=float)
        if ma_tran_h.shape != (n_chieu, n_chieu):
            raise ValueError(
                f"Hessian phải có shape ({n_chieu}, {n_chieu}), nhận được {ma_tran_h.shape}."
            )
        ma_tran_doi_xung = 0.5 * (ma_tran_h + ma_tran_h.T)
        tri_rieng = np.linalg.eigvalsh(ma_tran_doi_xung)

        l_min = float(tri_rieng[0])
        l_max = float(tri_rieng[-1])
        phan_loai = _phan_loai_tri_rieng(tri_rieng, epsilon)
        bi_vi_pham = l_min < -epsilon

        if l_min < lambda_min_toan_cuc:
            lambda_min_toan_cuc = l_min
        if l_max > lambda_max_toan_cuc:
            lambda_max_toan_cuc = l_max
        if phan_loai != "xac_dinh_duong":
            tat_ca_pd = False

        hess_2d = [[float(v) for v in hang] for hang in ma_tran_doi_xung]
        ban_ghi_buoc = {
            "buoc": buoc,
            "x": [float(v) for v in diem],
            "hessian": hess_2d,
            "tri_rieng": [float(v) for v in tri_rieng],
            "lambda_min": l_min,
            "lambda_max": l_max,
            "phan_loai": phan_loai,
            "vi_pham": bi_vi_pham,
        }

        if bi_vi_pham:
            so_luong_vi_pham += 1
            if phan_vi_du is None or l_min < phan_vi_du["lambda_min"]:
                phan_vi_du = ban_ghi_buoc

        if len(cac_buoc) < so_buoc_luu_vet or (bi_vi_pham and len(cac_buoc) < so_buoc_luu_vet + 3):
            cac_buoc.append(ban_ghi_buoc)

    co_vi_pham = so_luong_vi_pham > 0
    if co_vi_pham:
        ket_luan = "khong_loi"
        _logger.info(
            "BÁC BỎ tính lồi theo Hessian (%s): %d/%d điểm có lambda_min < -%.1e "
            "(lambda_min nhỏ nhất = %.6g, phân loại=%s).",
            ten_ham,
            so_luong_vi_pham,
            len(danh_sach_diem),
            epsilon,
            lambda_min_toan_cuc,
            phan_vi_du["phan_loai"] if phan_vi_du else "khong_psd",
        )
    elif tat_ca_pd:
        ket_luan = "loi_chat_tren_tap_mau"
        _logger.info(
            "H(x) xác định dương (PD) tại cả %d điểm (%s): lambda_min = %.6g > %.1e.",
            len(danh_sach_diem),
            ten_ham,
            lambda_min_toan_cuc,
            epsilon,
        )
    else:
        ket_luan = "loi_tren_tap_mau"
        _logger.info(
            "H(x) nửa xác định dương (PSD) tại cả %d điểm (%s): lambda_min = %.6g >= -%.1e.",
            len(danh_sach_diem),
            ten_ham,
            lambda_min_toan_cuc,
            epsilon,
        )

    return {
        "phuong_phap": "hessian_tri_rieng",
        "ten_ham": ten_ham,
        "so_chieu": n_chieu,
        "mien_lay_mau": [float(khoang[0]), float(khoang[1])],
        "so_mau": len(danh_sach_diem),
        "seed": seed,
        "epsilon": epsilon,
        "co_vi_pham": co_vi_pham,
        "so_luong_vi_pham": so_luong_vi_pham,
        "ket_luan": ket_luan,
        "lambda_min_toan_cuc": float(lambda_min_toan_cuc),
        "lambda_max_toan_cuc": float(lambda_max_toan_cuc),
        "phan_vi_du": phan_vi_du,
        "cac_buoc": cac_buoc,
        "gioi_han": (
            "Điều kiện bậc 2 áp dụng cho f thuộc C^2(D). Kiểm tra trên tập mẫu "
            "hữu hạn không thay thế chứng minh trên toàn miền (trừ khi Hessian là hằng số)."
        ),
    }


def _in_ket_qua_hessian(ket_qua: dict[str, Any]) -> None:
    """In tóm tắt kết quả kiểm tra Hessian (có ma trận chữ nhật và phân số)."""
    print(f"\n--- KẾT QUẢ HESSIAN (TRỊ RIÊNG): {ket_qua['ten_ham']} ---")
    print(f"  Số điểm     : {ket_qua['so_mau']} (seed={ket_qua['seed']})")
    print(f"  Kết luận    : {ket_qua['ket_luan']}")
    print(f"  lambda_min  : {_dinh_dang_so(ket_qua['lambda_min_toan_cuc'])}")
    print(f"  lambda_max  : {_dinh_dang_so(ket_qua['lambda_max_toan_cuc'])}")
    mau_hien_thi = ket_qua["phan_vi_du"] or (ket_qua["cac_buoc"][0] if ket_qua["cac_buoc"] else None)
    if mau_hien_thi is not None:
        nhan = "Phản ví dụ" if ket_qua["phan_vi_du"] else "Điểm mẫu đầu"
        print(f"  {nhan} (bước {mau_hien_thi['buoc']}): x = {_dinh_dang_vector(np.array(mau_hien_thi['x']))}")
        print(f"  Phân loại H : {mau_hien_thi['phan_loai']}")
        print(f"  Trị riêng   : {_dinh_dang_vector(np.array(mau_hien_thi['tri_rieng']))}")
        print(f"  Hessian H   :\n{_dinh_dang_ma_tran(np.array(mau_hien_thi['hessian']))}")
    print(f"  Giới hạn    : {ket_qua['gioi_han']}")


def check_by_sylvester(
    ma_tran_h: ArrayLike,
    epsilon: float = 1e-9,
    n_toi_da: int = 12,
) -> dict[str, Any]:
    """Kiểm tra tính xác định dương (PD) và nửa xác định dương (PSD) bằng tiêu chuẩn Sylvester.

    Đầu vào:
        ma_tran_h: Ma trận vuông n x n (sẽ được đối xứng hoá nếu có sai số số học).
        epsilon: Dung sai số học khi so sánh định thức với 0 (mặc định 1e-9).
        n_toi_da: Giới hạn kích thước n để tránh bùng nổ 2^n - 1 định thức con chính.

    Đầu ra:
        Từ điển (dict) JSON-serializable gồm `la_pd`, `la_psd`, `phan_loai`,
        `dinh_thuc_dan_dau` (Delta_1..Delta_n), `tat_ca_con_chinh` (2^n - 1 định thức),
        `phan_vi_du_psd` (nếu không PSD) và `gioi_han`.
    """
    h = np.asarray(ma_tran_h, dtype=float)
    if h.ndim != 2 or h.shape[0] != h.shape[1] or h.shape[0] == 0:
        raise ValueError(f"Ma trận phải là ma trận vuông khác rỗng, nhận được shape {h.shape}.")
    n = h.shape[0]
    if n > n_toi_da:
        raise ValueError(
            f"Kích thước ma trận n={n} vượt quá giới hạn n_toi_da={n_toi_da} cho phép liệt kê 2^n - 1 con chính."
        )

    if not np.allclose(h, h.T, atol=1e-7):
        _logger.warning("Ma trận đầu vào chưa đối xứng hoàn toàn; tiến hành đối xứng hoá (H + H^T)/2.")
    h_sym = 0.5 * (h + h.T)

    _logger.info("Bắt đầu kiểm tra Sylvester cho ma trận %dx%d.", n, n)

    # 1. Định thức con chính dẫn đầu: Delta_k = det(H[1:k, 1:k])
    dinh_thuc_dan_dau: list[dict[str, Any]] = []
    for k in range(1, n + 1):
        det_k = float(np.linalg.det(h_sym[:k, :k]))
        dinh_thuc_dan_dau.append(
            {
                "cap": k,
                "chi_so": list(range(1, k + 1)),
                "det": det_k,
                "duong_chat": det_k > epsilon,
            }
        )
    la_pd = all(m["duong_chat"] for m in dinh_thuc_dan_dau)

    # 2. Toàn bộ 2^n - 1 định thức con chính: det(H_I) với I != rỗng
    tat_ca_con_chinh: list[dict[str, Any]] = []
    phan_vi_du_psd: dict[str, Any] | None = None
    for k in range(1, n + 1):
        for tap_chi_so in itertools.combinations(range(n), k):
            idx = list(tap_chi_so)
            ma_tran_con = h_sym[np.ix_(idx, idx)]
            det_i = float(np.linalg.det(ma_tran_con))
            hop_le = det_i >= -epsilon
            ban_ghi = {
                "tap_chi_so": [i + 1 for i in idx],
                "cap": k,
                "det": det_i,
                "khong_am": hop_le,
            }
            tat_ca_con_chinh.append(ban_ghi)
            if not hop_le and (phan_vi_du_psd is None or det_i < phan_vi_du_psd["det"]):
                phan_vi_du_psd = ban_ghi

    la_psd = phan_vi_du_psd is None
    if la_pd:
        phan_loai = "xac_dinh_duong"
    elif la_psd:
        phan_loai = "nua_xac_dinh_duong"
    else:
        phan_loai = "khong_psd"

    _logger.info(
        "Kết quả Sylvester (%dx%d): phân loại=%s, la_pd=%s, la_psd=%s, Delta=%s",
        n,
        n,
        phan_loai,
        la_pd,
        la_psd,
        [_dinh_dang_so(m["det"]) for m in dinh_thuc_dan_dau],
    )
    if phan_vi_du_psd is not None:
        _logger.info(
            "Phản ví dụ PSD: tập chỉ số I=%s có det(H_I) = %s < 0.",
            phan_vi_du_psd["tap_chi_so"],
            _dinh_dang_so(phan_vi_du_psd["det"]),
        )

    return {
        "phuong_phap": "sylvester",
        "kich_thuoc": n,
        "ma_tran": [[float(v) for v in hang] for hang in h_sym],
        "epsilon": epsilon,
        "la_pd": la_pd,
        "la_psd": la_psd,
        "phan_loai": phan_loai,
        "dinh_thuc_dan_dau": dinh_thuc_dan_dau,
        "tat_ca_con_chinh": tat_ca_con_chinh,
        "so_con_chinh": len(tat_ca_con_chinh),
        "phan_vi_du_psd": phan_vi_du_psd,
        "gioi_han": (
            "Tiêu chuẩn Sylvester áp dụng cho ma trận đối xứng; kiểm tra đủ "
            "2^n - 1 định thức con chính có độ phức tạp O(2^n), chỉ phù hợp với n nhỏ."
        ),
    }


def _in_ket_qua_sylvester(ket_qua: dict[str, Any]) -> None:
    """In tóm tắt kết quả Sylvester (ma trận chữ nhật, phân số và các định thức con)."""
    n = ket_qua["kich_thuoc"]
    print(f"\n--- KẾT QUẢ SYLVESTER ({n}x{n}) ---")
    print("  Ma trận H:")
    print(_dinh_dang_ma_tran(np.array(ket_qua["ma_tran"])))
    delta_str = ", ".join(
        f"Delta_{m['cap']}={_dinh_dang_so(m['det'])}"
        for m in ket_qua["dinh_thuc_dan_dau"]
    )
    print(f"  Con chính dẫn đầu : {delta_str}")
    print(f"  Xác định dương (PD)     : {ket_qua['la_pd']}")
    print(f"  Nửa xác định dương (PSD): {ket_qua['la_psd']} (kiểm tra {ket_qua['so_con_chinh']} con chính)")
    print(f"  Phân loại               : {ket_qua['phan_loai']}")
    if ket_qua["phan_vi_du_psd"] is not None:
        pv = ket_qua["phan_vi_du_psd"]
        print(f"  Phản ví dụ PSD          : I={pv['tap_chi_so']} => det(H_I)={_dinh_dang_so(pv['det'])}")
    print(f"  Giới hạn                : {ket_qua['gioi_han']}")


def so_sanh_hai_phuong_phap(
    danh_sach_ham: dict[str, HamThuNghiem] | None = None,
    so_mau_dinh_nghia: int = 200,
    so_mau_hessian: int = 100,
    seed: int = 42,
) -> dict[str, Any]:
    """Tạo bảng đối chiếu giữa Định nghĩa Jensen và Hessian trị riêng trên bộ hàm thử nghiệm.

    Đầu vào:
        danh_sach_ham: Từ điển các `HamThuNghiem` (mặc định dùng `DANH_SACH_HAM`).
        so_mau_dinh_nghia: Số mẫu cặp điểm cho `check_by_definition`.
        so_mau_hessian: Số điểm lấy mẫu cho `check_by_hessian`.
        seed: Hạt giống ngẫu nhiên cố định để tái lập.

    Đầu ra:
        Từ điển JSON-serializable chứa `bang_so_sanh` (từng dòng cho mỗi hàm)
        và cờ `tat_ca_khop_ly_thuyet`.
    """
    bo_ham = DANH_SACH_HAM if danh_sach_ham is None else danh_sach_ham
    cac_dong: list[dict[str, Any]] = []
    tat_ca_khop = True

    for ham in bo_ham.values():
        kq_dn = check_by_definition(ham, so_mau=so_mau_dinh_nghia, seed=seed)
        kq_hs = check_by_hessian(ham, so_mau=so_mau_hessian, seed=seed)

        dn_noi_loi = not kq_dn["co_vi_pham"]
        dn_khop = dn_noi_loi == ham.loi_ly_thuyet

        if not ham.kha_vi_bac_2:
            hs_khop = kq_hs["ket_luan"] == "khong_ap_dung_khong_c2"
        else:
            hs_noi_loi = not bool(kq_hs["co_vi_pham"])
            hs_khop = hs_noi_loi == ham.loi_ly_thuyet

        khop_ca_hai = dn_khop and hs_khop
        if not khop_ca_hai:
            tat_ca_khop = False

        cac_dong.append(
            {
                "ten_ham": ham.ten,
                "cong_thuc": ham.cong_thuc,
                "so_chieu": ham.so_chieu,
                "loi_ly_thuyet": ham.loi_ly_thuyet,
                "kha_vi_bac_2": ham.kha_vi_bac_2,
                "dinh_nghia_ket_luan": kq_dn["ket_luan"],
                "dinh_nghia_vi_pham": kq_dn["so_luong_vi_pham"],
                "hessian_ket_luan": kq_hs["ket_luan"],
                "hessian_lambda_min": kq_hs["lambda_min_toan_cuc"],
                "khop_ly_thuyet": khop_ca_hai,
            }
        )

    _logger.info(
        "Hoàn thành bảng so sánh 2 phương pháp trên %d hàm (khớp lý thuyết: %s).",
        len(cac_dong),
        tat_ca_khop,
    )
    return {
        "phuong_phap": "so_sanh_hai_phuong_phap",
        "so_luong_ham": len(cac_dong),
        "so_mau_dinh_nghia": so_mau_dinh_nghia,
        "so_mau_hessian": so_mau_hessian,
        "seed": seed,
        "tat_ca_khop_ly_thuyet": tat_ca_khop,
        "bang_so_sanh": cac_dong,
    }


def _in_bang_so_sanh(ket_qua: dict[str, Any]) -> None:
    """In bảng so sánh 2 phương pháp ra terminal rõ ràng, dễ đọc."""
    print(f"\n=== BẢNG SO SÁNH 2 PHƯƠNG PHÁP ({ket_qua['so_luong_ham']} HÀM, seed={ket_qua['seed']}) ===")
    tieu_de = (
        f"{'Hàm':<26} | {'Công thức':<12} | {'Lý thuyết':<10} | "
        f"{'Định nghĩa':<22} | {'Hessian (trị riêng)':<23} | {'Khớp':<5}"
    )
    print(tieu_de)
    print("-" * len(tieu_de))
    for dong in ket_qua["bang_so_sanh"]:
        ly_thuyet = "Lồi" if dong["loi_ly_thuyet"] else "Không lồi"
        khop = "Đạt" if dong["khop_ly_thuyet"] else "Lệch"
        print(
            f"{dong['ten_ham']:<26} | {dong['cong_thuc']:<12} | {ly_thuyet:<10} | "
            f"{dong['dinh_nghia_ket_luan']:<22} | {dong['hessian_ket_luan']:<23} | {khop:<5}"
        )
    print(f"Tổng kết khớp lý thuyết: {ket_qua['tat_ca_khop_ly_thuyet']}")


def _in_ket_qua_chi_tiet(ket_qua: dict[str, Any]) -> None:
    """In tóm tắt kết quả kiểm tra ra terminal (hỗ trợ phân số)."""
    print(f"\n--- KẾT QUẢ KIỂM TRA: {ket_qua['ten_ham']} ---")
    print(f"  Số mẫu      : {ket_qua['so_mau']} (seed={ket_qua['seed']})")
    print(f"  Miền mẫu    : [{_dinh_dang_so(ket_qua['mien_lay_mau'][0])}, {_dinh_dang_so(ket_qua['mien_lay_mau'][1])}]")
    print(f"  Kết luận    : {'KHÔNG LỒI (bị bác bỏ)' if ket_qua['co_vi_pham'] else 'Không phát hiện vi phạm (có thể lồi)'}")
    print(f"  Số vi phạm  : {ket_qua['so_luong_vi_pham']}/{ket_qua['so_mau']}")
    print(f"  Độ lệch max : {_dinh_dang_so(ket_qua['vi_pham_lon_nhat'])}")
    if ket_qua["phan_vi_du"] is not None:
        pv = ket_qua["phan_vi_du"]
        print(f"  Phản ví dụ (bước {pv['buoc']}):")
        print(f"    x        = {_dinh_dang_vector(np.array(pv['x']))}")
        print(f"    y        = {_dinh_dang_vector(np.array(pv['y']))}")
        print(f"    theta    = {_dinh_dang_so(pv['theta'])}")
        print(f"    f(giữa)  = {_dinh_dang_so(pv['ve_trai'])}")
        print(f"    tổ hợp   = {_dinh_dang_so(pv['ve_phai'])}")
    print(f"  Giới hạn    : {ket_qua['gioi_han']}")


def check_by_sylvester(
    ma_tran_h: ArrayLike,
    epsilon: float = 1e-9,
    n_toi_da: int = 12,
) -> dict[str, Any]:
    """Kiểm tra tính xác định dương (PD) và nửa xác định dương (PSD) bằng tiêu chuẩn Sylvester.

    Đầu vào:
        ma_tran_h: Ma trận vuông n x n (sẽ được đối xứng hoá nếu có sai số số học).
        epsilon: Dung sai số học khi so sánh định thức với 0 (mặc định 1e-9).
        n_toi_da: Giới hạn kích thước n để tránh bùng nổ 2^n - 1 định thức con chính.

    Đầu ra:
        Từ điển (dict) JSON-serializable gồm `la_pd`, `la_psd`, `phan_loai`,
        `dinh_thuc_dan_dau` (Delta_1..Delta_n), `tat_ca_con_chinh` (2^n - 1 định thức),
        `phan_vi_du_psd` (nếu không PSD) và `gioi_han`.
    """
    h = np.asarray(ma_tran_h, dtype=float)
    if h.ndim != 2 or h.shape[0] != h.shape[1] or h.shape[0] == 0:
        raise ValueError(f"Ma trận phải là ma trận vuông khác rỗng, nhận được shape {h.shape}.")
    n = h.shape[0]
    if n > n_toi_da:
        raise ValueError(
            f"Kích thước ma trận n={n} vượt quá giới hạn n_toi_da={n_toi_da} cho phép liệt kê 2^n - 1 con chính."
        )

    if not np.allclose(h, h.T, atol=1e-7):
        _logger.warning("Ma trận đầu vào chưa đối xứng hoàn toàn; tiến hành đối xứng hoá (H + H^T)/2.")
    h_sym = 0.5 * (h + h.T)

    _logger.info("Bắt đầu kiểm tra Sylvester cho ma trận %dx%d.", n, n)

    # 1. Định thức con chính dẫn đầu: Delta_k = det(H[1:k, 1:k])
    dinh_thuc_dan_dau: list[dict[str, Any]] = []
    for k in range(1, n + 1):
        det_k = float(np.linalg.det(h_sym[:k, :k]))
        dinh_thuc_dan_dau.append(
            {
                "cap": k,
                "chi_so": list(range(1, k + 1)),
                "det": det_k,
                "duong_chat": det_k > epsilon,
            }
        )
    la_pd = all(m["duong_chat"] for m in dinh_thuc_dan_dau)

    # 2. Toàn bộ 2^n - 1 định thức con chính: det(H_I) với I != rỗng
    tat_ca_con_chinh: list[dict[str, Any]] = []
    phan_vi_du_psd: dict[str, Any] | None = None
    for k in range(1, n + 1):
        for tap_chi_so in itertools.combinations(range(n), k):
            idx = list(tap_chi_so)
            ma_tran_con = h_sym[np.ix_(idx, idx)]
            det_i = float(np.linalg.det(ma_tran_con))
            hop_le = det_i >= -epsilon
            ban_ghi = {
                "tap_chi_so": [i + 1 for i in idx],
                "cap": k,
                "det": det_i,
                "khong_am": hop_le,
            }
            tat_ca_con_chinh.append(ban_ghi)
            if not hop_le and (phan_vi_du_psd is None or det_i < phan_vi_du_psd["det"]):
                phan_vi_du_psd = ban_ghi

    la_psd = phan_vi_du_psd is None
    if la_pd:
        phan_loai = "xac_dinh_duong"
    elif la_psd:
        phan_loai = "nua_xac_dinh_duong"
    else:
        phan_loai = "khong_psd"

    _logger.info(
        "Kết quả Sylvester (%dx%d): phân loại=%s, la_pd=%s, la_psd=%s, Delta=%s",
        n,
        n,
        phan_loai,
        la_pd,
        la_psd,
        [_dinh_dang_so(m["det"]) for m in dinh_thuc_dan_dau],
    )
    if phan_vi_du_psd is not None:
        _logger.info(
            "Phản ví dụ PSD: tập chỉ số I=%s có det(H_I) = %s < 0.",
            phan_vi_du_psd["tap_chi_so"],
            _dinh_dang_so(phan_vi_du_psd["det"]),
        )

    return {
        "phuong_phap": "sylvester",
        "kich_thuoc": n,
        "ma_tran": [[float(v) for v in hang] for hang in h_sym],
        "epsilon": epsilon,
        "la_pd": la_pd,
        "la_psd": la_psd,
        "phan_loai": phan_loai,
        "dinh_thuc_dan_dau": dinh_thuc_dan_dau,
        "tat_ca_con_chinh": tat_ca_con_chinh,
        "so_con_chinh": len(tat_ca_con_chinh),
        "phan_vi_du_psd": phan_vi_du_psd,
        "gioi_han": (
            "Tiêu chuẩn Sylvester áp dụng cho ma trận đối xứng; kiểm tra đủ "
            "2^n - 1 định thức con chính có độ phức tạp O(2^n), chỉ phù hợp với n nhỏ."
        ),
    }


def _in_ket_qua_sylvester(ket_qua: dict[str, Any]) -> None:
    """In tóm tắt kết quả Sylvester (ma trận chữ nhật, phân số và các định thức con)."""
    n = ket_qua["kich_thuoc"]
    print(f"\n--- KẾT QUẢ SYLVESTER ({n}x{n}) ---")
    print("  Ma trận H:")
    print(_dinh_dang_ma_tran(np.array(ket_qua["ma_tran"])))
    delta_str = ", ".join(
        f"Delta_{m['cap']}={_dinh_dang_so(m['det'])}"
        for m in ket_qua["dinh_thuc_dan_dau"]
    )
    print(f"  Con chính dẫn đầu : {delta_str}")
    print(f"  Xác định dương (PD)     : {ket_qua['la_pd']}")
    print(f"  Nửa xác định dương (PSD): {ket_qua['la_psd']} (kiểm tra {ket_qua['so_con_chinh']} con chính)")
    print(f"  Phân loại               : {ket_qua['phan_loai']}")
    if ket_qua["phan_vi_du_psd"] is not None:
        pv = ket_qua["phan_vi_du_psd"]
        print(f"  Phản ví dụ PSD          : I={pv['tap_chi_so']} => det(H_I)={_dinh_dang_so(pv['det'])}")
    print(f"  Giới hạn                : {ket_qua['gioi_han']}")


def so_sanh_hai_phuong_phap(
    danh_sach_ham: dict[str, HamThuNghiem] | None = None,
    so_mau_dinh_nghia: int = 200,
    so_mau_hessian: int = 100,
    seed: int = 42,
) -> dict[str, Any]:
    """Tạo bảng đối chiếu giữa Định nghĩa Jensen và Hessian trị riêng trên bộ hàm thử nghiệm.

    Đầu vào:
        danh_sach_ham: Từ điển các `HamThuNghiem` (mặc định dùng `DANH_SACH_HAM`).
        so_mau_dinh_nghia: Số mẫu cặp điểm cho `check_by_definition`.
        so_mau_hessian: Số điểm lấy mẫu cho `check_by_hessian`.
        seed: Hạt giống ngẫu nhiên cố định để tái lập.

    Đầu ra:
        Từ điển JSON-serializable chứa `bang_so_sanh` (từng dòng cho mỗi hàm)
        và cờ `tat_ca_khop_ly_thuyet`.
    """
    bo_ham = DANH_SACH_HAM if danh_sach_ham is None else danh_sach_ham
    cac_dong: list[dict[str, Any]] = []
    tat_ca_khop = True

    for ham in bo_ham.values():
        kq_dn = check_by_definition(ham, so_mau=so_mau_dinh_nghia, seed=seed)
        kq_hs = check_by_hessian(ham, so_mau=so_mau_hessian, seed=seed)

        dn_noi_loi = not kq_dn["co_vi_pham"]
        dn_khop = dn_noi_loi == ham.loi_ly_thuyet

        if not ham.kha_vi_bac_2:
            hs_khop = kq_hs["ket_luan"] == "khong_ap_dung_khong_c2"
        else:
            hs_noi_loi = not bool(kq_hs["co_vi_pham"])
            hs_khop = hs_noi_loi == ham.loi_ly_thuyet

        khop_ca_hai = dn_khop and hs_khop
        if not khop_ca_hai:
            tat_ca_khop = False

        cac_dong.append(
            {
                "ten_ham": ham.ten,
                "cong_thuc": ham.cong_thuc,
                "so_chieu": ham.so_chieu,
                "loi_ly_thuyet": ham.loi_ly_thuyet,
                "kha_vi_bac_2": ham.kha_vi_bac_2,
                "dinh_nghia_ket_luan": kq_dn["ket_luan"],
                "dinh_nghia_vi_pham": kq_dn["so_luong_vi_pham"],
                "hessian_ket_luan": kq_hs["ket_luan"],
                "hessian_lambda_min": kq_hs["lambda_min_toan_cuc"],
                "khop_ly_thuyet": khop_ca_hai,
            }
        )

    _logger.info(
        "Hoàn thành bảng so sánh 2 phương pháp trên %d hàm (khớp lý thuyết: %s).",
        len(cac_dong),
        tat_ca_khop,
    )
    return {
        "phuong_phap": "so_sanh_hai_phuong_phap",
        "so_luong_ham": len(cac_dong),
        "so_mau_dinh_nghia": so_mau_dinh_nghia,
        "so_mau_hessian": so_mau_hessian,
        "seed": seed,
        "tat_ca_khop_ly_thuyet": tat_ca_khop,
        "bang_so_sanh": cac_dong,
    }


def _in_bang_so_sanh(ket_qua: dict[str, Any]) -> None:
    """In bảng so sánh 2 phương pháp ra terminal rõ ràng, dễ đọc."""
    print(f"\n=== BẢNG SO SÁNH 2 PHƯƠNG PHÁP ({ket_qua['so_luong_ham']} HÀM, seed={ket_qua['seed']}) ===")
    tieu_de = (
        f"{'Hàm':<26} | {'Công thức':<12} | {'Lý thuyết':<10} | "
        f"{'Định nghĩa':<22} | {'Hessian (trị riêng)':<23} | {'Khớp':<5}"
    )
    print(tieu_de)
    print("-" * len(tieu_de))
    for dong in ket_qua["bang_so_sanh"]:
        ly_thuyet = "Lồi" if dong["loi_ly_thuyet"] else "Không lồi"
        khop = "Đạt" if dong["khop_ly_thuyet"] else "Lệch"
        print(
            f"{dong['ten_ham']:<26} | {dong['cong_thuc']:<12} | {ly_thuyet:<10} | "
            f"{dong['dinh_nghia_ket_luan']:<22} | {dong['hessian_ket_luan']:<23} | {khop:<5}"
        )
    print(f"Tổng kết khớp lý thuyết: {ket_qua['tat_ca_khop_ly_thuyet']}")


def chay_menu_terminal() -> None:
    """Menu 2 chế độ: (1) Test nhanh cả 2 phương pháp, (2) Người dùng tự nhập."""
    danh_sach = list(DANH_SACH_HAM.values())
    while True:
        print("\n=== MENU KIỂM TRA TÍNH LỒI (BƯỚC 2, 3, 4 & 5) ===")
        print("1. Test nhanh trên toàn bộ hàm (định nghĩa Jensen + Hessian trị riêng)")
        print("2. Tự chọn hàm và nhập tham số / điểm kiểm tra")
        print("3. Kiểm tra ma trận bằng tiêu chuẩn Sylvester (test nhanh phản ví dụ / tự nhập)")
        print("4. In bảng so sánh 2 phương pháp trên tất cả hàm")
        print("0. Thoát")
        chon = input("Chọn chế độ (0-4): ").strip()
        if chon == "0":
            print("Đã thoát menu kiểm tra tính lồi.")
            break
        if chon == "1":
            for ham in danh_sach:
                kq_dn = check_by_definition(ham)
                kq_hs = check_by_hessian(ham)
                log_experiment(
                    "convexity_quick_compare",
                    {"ten_ham": ham.ten, "seed": 42},
                    {
                        "dinh_nghia_vi_pham": kq_dn["co_vi_pham"],
                        "hessian_vi_pham": kq_hs["co_vi_pham"],
                        "hessian_ket_luan": kq_hs["ket_luan"],
                    },
                )
                _in_ket_qua_chi_tiet(kq_dn)
                _in_ket_qua_hessian(kq_hs)
        elif chon == "2":
            for chi_so, ham in enumerate(danh_sach, start=1):
                print(f"  {chi_so}. {ham.ten} ({ham.cong_thuc})")
            chon_ham = input(f"Chọn hàm (1-{len(danh_sach)}): ").strip()
            if not chon_ham.isdigit() or not (1 <= int(chon_ham) <= len(danh_sach)):
                print("Lựa chọn hàm không hợp lệ.")
                continue
            ham = danh_sach[int(chon_ham) - 1]
            phuong_phap = input("Chọn phương pháp (1: Định nghĩa, 2: Hessian trị riêng): ").strip()
            try:
                if phuong_phap == "1":
                    chuoi_mien = input("Nhập miền [a, b] (vd: -5 5 hoặc -1/2 3/2): ").strip()
                    mien_vec = _phan_tich_chuoi_diem(chuoi_mien, 2)
                    so_mau = int(input("Nhập số mẫu (vd: 200): ").strip())
                    seed = int(input("Nhập seed (vd: 42): ").strip())
                    kq = check_by_definition(
                        ham,
                        mien_lay_mau=(float(mien_vec[0]), float(mien_vec[1])),
                        so_mau=so_mau,
                        seed=seed,
                    )
                    _in_ket_qua_chi_tiet(kq)
                elif phuong_phap == "2":
                    chuoi_diem = input(
                        f"Nhập 1 điểm {ham.so_chieu} chiều (vd: 1/2 -3/4) hoặc Enter để lấy mẫu ngẫu nhiên: "
                    ).strip()
                    if chuoi_diem:
                        diem = _phan_tich_chuoi_diem(chuoi_diem, ham.so_chieu)
                        kq = check_by_hessian(ham, cac_diem=[diem])
                    else:
                        so_mau = int(input("Nhập số mẫu (vd: 100): ").strip())
                        seed = int(input("Nhập seed (vd: 42): ").strip())
                        kq = check_by_hessian(ham, so_mau=so_mau, seed=seed)
                    _in_ket_qua_hessian(kq)
                else:
                    print("Phương pháp không hợp lệ.")
                    continue
            except ValueError as loi:
                print(f"Lỗi đầu vào: {loi}")
                continue
        elif chon == "3":
            kieu = input("Chọn (1: Test nhanh ma trận phản ví dụ [[0,0],[0,-1]], 2: Tự nhập ma trận nxn): ").strip()
            if kieu == "1":
                h_mau = np.array([[0.0, 0.0], [0.0, -1.0]])
                kq_syl = check_by_sylvester(h_mau)
                _in_ket_qua_sylvester(kq_syl)
            elif kieu == "2":
                try:
                    n = int(input("Nhập kích thước n (vd: 2): ").strip())
                    cac_hang = []
                    for i in range(1, n + 1):
                        chuoi_hang = input(f"Nhập dòng {i} ({n} số, hỗ trợ phân số): ").strip()
                        cac_hang.append(_phan_tich_chuoi_diem(chuoi_hang, n))
                    kq_syl = check_by_sylvester(np.vstack(cac_hang))
                    _in_ket_qua_sylvester(kq_syl)
                except ValueError as loi:
                    print(f"Lỗi đầu vào: {loi}")
            else:
                print("Lựa chọn không hợp lệ.")
        elif chon == "4":
            kq_bang = so_sanh_hai_phuong_phap()
            log_experiment(
                "convexity_comparison_table",
                {"so_luong_ham": kq_bang["so_luong_ham"], "seed": kq_bang["seed"]},
                {"tat_ca_khop_ly_thuyet": kq_bang["tat_ca_khop_ly_thuyet"]},
            )
            _in_bang_so_sanh(kq_bang)
        else:
            print("Lựa chọn không hợp lệ, vui lòng chọn lại.")


if __name__ == "__main__":
    try:
        chay_menu_terminal()
    except (KeyboardInterrupt, EOFError):
        print("\nĐã thoát menu kiểm tra tính lồi.")
