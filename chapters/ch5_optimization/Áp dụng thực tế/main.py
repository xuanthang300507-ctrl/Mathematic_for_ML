"""Điểm khởi chạy trung tâm cho thư mục 'Áp dụng thực tế'.

Sau này khi bổ sung thêm các bài toán thực tế mới (vận tải, cắt thanh,
con thuyền - đảo...), chỉ cần đăng ký vào `DANH_SACH_BAI_TOAN`.
"""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from typing import Callable

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from bai_toan_nha_xuat_ban import chay_tuong_tac as chay_nha_xuat_ban
from thuyendao import chay_tuong_tac as chay_thuyen_dao
from vantai1 import chay_tuong_tac as chay_van_tai

_SPEC_CAT = importlib.util.spec_from_file_location(
    "vantai2_maucat",
    Path(__file__).resolve().parent / "vantai2-maucat.py",
)
_MOD_CAT = importlib.util.module_from_spec(_SPEC_CAT)
_SPEC_CAT.loader.exec_module(_MOD_CAT)
chay_cat_thanh = _MOD_CAT.chay_tuong_tac


DANH_SACH_BAI_TOAN: dict[str, tuple[str, Callable[[], None]]] = {
    "1": ("Bài toán Nhà xuất bản (Quy hoạch tuyến tính tổng quát m x n)", chay_nha_xuat_ban),
    "2": ("Bài toán Vận tải (Cân bằng & Mở - điểm giả)", chay_van_tai),
    "3": ("Bài toán Cắt thanh (Liệt kê mẫu cắt & giải LP)", chay_cat_thanh),
    "4": ("Bài toán Con thuyền – Đảo (Khoảng cách ngắn nhất QP)", chay_thuyen_dao),
}


def chay_menu_chinh() -> None:
    """Hiển thị menu điều phối tới từng bài toán thực tế."""
    while True:
        print("\n=== ÁP DỤNG THỰC TẾ – CHỌN BÀI TOÁN ===")
        for khoa, (ten, _) in DANH_SACH_BAI_TOAN.items():
            print(f"{khoa}. {ten}")
        print("0. Thoát")

        lua_chon = input("Chọn bài toán: ").strip()
        if lua_chon == "0":
            print("Đã thoát chương trình Áp dụng thực tế.")
            break
        if lua_chon in DANH_SACH_BAI_TOAN:
            _, ham_chay = DANH_SACH_BAI_TOAN[lua_chon]
            ham_chay()
        else:
            print("Lựa chọn không hợp lệ, vui lòng chọn lại.")


if __name__ == "__main__":
    try:
        chay_menu_chinh()
    except (KeyboardInterrupt, EOFError):
        print("\nĐã thoát chương trình Áp dụng thực tế.")
