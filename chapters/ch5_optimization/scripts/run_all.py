"""Chạy toàn bộ các thí nghiệm Chương 5 và tổng hợp thành `report/results.md` (+ `report/results.json`).

Chạy bằng:
    .venv/bin/python scripts/run_all.py
"""
from __future__ import annotations

import importlib.util
import json
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from optim.convexity import check_by_sylvester, so_sanh_hai_phuong_phap
from optim.descent import (
    gradient_descent_fixed,
    gradient_descent_heavy_ball,
    gradient_descent_nesterov,
    newton_method,
    so_sanh_ba_kieu_buoc,
)
from optim.gp import giai_bai_toan_hinh_hop
from optim.lagrange import so_sanh_giai_tich_va_so
from optim.logger import get_logger, log_experiment
from optim.lp import check_feasible, recover_from_standard, solve_lp, to_standard_form
from optim.qp import (
    frank_wolfe,
    polygon_to_halfspaces,
    projected_gradient_descent,
    solve_qp,
)
from optim.result import OptResult
from optim.test_functions import _dinh_dang_so, _dinh_dang_vector

_logger = get_logger("run_all")


def _load_module(ten_mod: str, duong_dan: Path):
    spec = importlib.util.spec_from_file_location(ten_mod, duong_dan)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _kiem_chung_lp_dang_chuan(
    ten: str, gia_tri_tham_chieu: float, c: list[float], **rang_buoc: Any
) -> dict[str, Any]:
    """Giải LP dạng chuẩn và kiểm tra nghiệm khôi phục với mô hình gốc."""
    std = to_standard_form(c, **rang_buoc)
    ket_qua = solve_lp(std["c_std"], A_eq=std["A_std"], b_eq=std["b_std"])
    if not ket_qua["thanh_cong"]:
        raise RuntimeError(f"{ten}: không tìm được nghiệm khả thi ở dạng chuẩn.")

    z = ket_qua["x"]
    x = recover_from_standard(z, std)
    kha_thi_goc = check_feasible(x, **rang_buoc)
    gia_tri_chuan = ket_qua["gia_tri_toi_uu"] + std["hang_so_muc_tieu"]
    gia_tri_khoi_phuc = float(np.dot(c, x))
    tol = 1e-6
    if not kha_thi_goc["kha_thi"] or not np.allclose(
        [gia_tri_chuan, gia_tri_khoi_phuc], gia_tri_tham_chieu, rtol=0, atol=tol
    ):
        raise RuntimeError(f"{ten}: nghiệm khôi phục vi phạm ràng buộc hoặc lệch mục tiêu.")
    return {
        "A_std": std["A_std"],
        "b_std": std["b_std"],
        "c_std": std["c_std"],
        "hang_so_muc_tieu": std["hang_so_muc_tieu"],
        "z": z,
        "x_khoi_phuc": x,
        "gia_tri_toi_uu": gia_tri_chuan,
        "gia_tri_tham_chieu": gia_tri_tham_chieu,
        "kiem_tra_dang_chuan": ket_qua["kiem_tra_kha_thi"],
        "kiem_tra_dang_goc": kha_thi_goc,
        "solver_su_dung": ket_qua["solver_su_dung"],
    }


def _dong_bao_cao_lp_chuan(ten: str, ket_qua: dict[str, Any]) -> str:
    """Tóm tắt nghiệm và phần dư từ lần chạy LP dạng chuẩn."""
    m, n = np.shape(ket_qua["A_std"])
    eq = ket_qua["kiem_tra_dang_chuan"]["vi_pham_eq_max"]
    lower = ket_qua["kiem_tra_dang_chuan"]["vi_pham_can_duoi"]
    kha_thi = ket_qua["kiem_tra_dang_goc"]["kha_thi"]
    gia_tri = _dinh_dang_so(ket_qua["gia_tri_toi_uu"])
    return (
        f"- **{ten} ở dạng chuẩn** $Az=b, z\\ge 0$ với ma trận $A$ cỡ `{m}×{n}` "
        f"và mục tiêu tối ưu **{gia_tri}**. Phần dư $\\|Az-b\\|_\\infty$ là `{eq:.2e}`, "
        f"vi phạm cận dưới lớn nhất là `{lower:.2e}`, khả thi sau khôi phục là `{kha_thi}`."
    )


def _ve_quy_dao(
    duong_dan: Path, ket_qua: tuple[OptResult, ...], kappa: float
) -> bool:
    """Lưu đường đồng mức và quỹ đạo hội tụ của bài toàn phương hai chiều."""
    try:
        from matplotlib.figure import Figure
    except ModuleNotFoundError as exc:
        if exc.name != "matplotlib":
            raise
        _logger.warning("Chưa cài Matplotlib để xuất hình quỹ đạo.")
        return False

    points = np.concatenate([result.xs for result in ket_qua])
    x_max, y_max = 1.1 * np.max(np.abs(points), axis=0)
    x, y = np.meshgrid(np.linspace(-x_max, x_max, 250), np.linspace(-y_max, y_max, 250))
    levels = 0.5 * (x**2 + kappa * y**2)

    fig = Figure(figsize=(8, 5), layout="constrained")
    ax = fig.subplots()
    ax.contour(x, y, levels, levels=np.geomspace(0.5, levels.max(), 12), colors="0.8")
    for result in ket_qua:
        ax.plot(*result.xs.T, label=f"{result.method} ({result.iters} bước)")
    ax.scatter(*points[0], marker="o", color="black", label="Điểm khởi tạo")
    ax.scatter(0, 0, marker="*", color="black", s=90, label="Điểm tối ưu")
    ax.set(
        xlabel="$x_1$", ylabel="$x_2$",
        title=f"Quỹ đạo tối ưu trên bài toàn phương ($\\kappa={kappa:g}$)",
    )
    ax.legend()
    duong_dan.parent.mkdir(exist_ok=True)
    fig.savefig(duong_dan, dpi=160)
    return True


def main() -> None:
    _logger.info("=== BẮT ĐẦU CHẠY TOÀN BỘ HỆ THỐNG (scripts/run_all.py) ===")
    thoi_gian_chay = time.strftime("%Y-%m-%d %H:%M:%S")

    # 1. Kiểm tra tính lồi
    kq_loi_bang = so_sanh_hai_phuong_phap(so_mau_dinh_nghia=200, so_mau_hessian=100, seed=42)
    kq_sylvester = check_by_sylvester(np.array([[0.0, 0.0], [0.0, -1.0]]))
    log_experiment("run_all_convexity", {"seed": 42}, {"tat_ca_khop": kq_loi_bang["tat_ca_khop_ly_thuyet"], "sylvester_phan_vi_du": kq_sylvester["phan_loai"]})

    # 2. Bài toán thực tế (LP / MILP / QP)
    mod_nxb = _load_module("bai_toan_nha_xuat_ban", ROOT / "Áp dụng thực tế" / "bai_toan_nha_xuat_ban.py")
    kq_nxb = mod_nxb.giai_bai_toan_nha_xuat_ban()
    muc_tieu_nxb, rang_buoc_nxb = kq_nxb["cac_buoc"][:2]
    kq_nxb_std = _kiem_chung_lp_dang_chuan(
        "Nhà xuất bản",
        kq_nxb["gia_tri_toi_uu"],
        muc_tieu_nxb["vector_c"],
        **{key: rang_buoc_nxb[key] for key in ("A_ub", "b_ub", "A_eq", "b_eq")},
    )
    if not kq_nxb["khop_nghiem_tay"]:
        raise RuntimeError("Nhà xuất bản: nghiệm LP không khớp nghiệm tay.")
    log_experiment("run_all_publisher", {}, {"chi_phi": kq_nxb["gia_tri_toi_uu"], "chi_phi_std": kq_nxb_std["gia_tri_toi_uu"], "khop_tay": kq_nxb["khop_nghiem_tay"]})

    mod_vt = _load_module("vantai1", ROOT / "Áp dụng thực tế" / "vantai1.py")
    kq_vt_mo = mod_vt.giai_bai_toan_van_tai(mod_vt.tao_cau_hinh_mac_dinh_mo())
    kq_vt_cb = mod_vt.giai_bai_toan_van_tai(mod_vt.tao_cau_hinh_mac_dinh_can_bang())
    log_experiment("run_all_transport", {}, {"chi_phi_mo": kq_vt_mo["gia_tri_toi_uu"], "chi_phi_cb": kq_vt_cb["gia_tri_toi_uu"]})

    mod_cat = _load_module("vantai2_maucat", ROOT / "Áp dụng thực tế" / "vantai2-maucat.py")
    kq_cat = mod_cat.so_sanh_lp_va_milp()
    cat_lp = kq_cat["ket_qua_lp"]
    mo_hinh_cat = cat_lp["cac_buoc"][1]
    kq_cat_std = _kiem_chung_lp_dang_chuan(
        "Cắt thanh", kq_cat["z_lp"], mo_hinh_cat["c"],
        A_ub=mo_hinh_cat["A_ub"], b_ub=mo_hinh_cat["b_ub"],
    )
    log_experiment("run_all_standard_lp", {}, {
        "publisher": kq_nxb_std, "cutting_stock": kq_cat_std,
    })
    log_experiment("run_all_cutting_stock", {}, {"z_lp": kq_cat["z_lp"], "z_milp": kq_cat["z_milp"], "gap": kq_cat["gap_phan_tram"]})

    # 3. Thuật toán lặp (GD, Momentum, Newton)
    kq_gd3 = so_sanh_ba_kieu_buoc()
    kappa = 25.0
    f_xau = lambda x: float(0.5 * (x[0] ** 2 + kappa * x[1] ** 2))
    g_xau = lambda x: np.array([x[0], kappa * x[1]], dtype=float)
    h_xau = lambda _x: np.array([[1.0, 0.0], [0.0, kappa]], dtype=float)
    kq_xau_gd = gradient_descent_fixed(f_xau, [10.0, 2.0], grad=g_xau, step_size=0.05, tol=1e-6, max_iter=1000)
    kq_xau_hb = gradient_descent_heavy_ball(f_xau, [10.0, 2.0], grad=g_xau, step_size=0.05, beta=0.7, tol=1e-6, max_iter=1000)
    kq_xau_nag = gradient_descent_nesterov(f_xau, [10.0, 2.0], grad=g_xau, step_size=0.05, beta=0.7, tol=1e-6, max_iter=1000)
    kq_xau_nt = newton_method(f_xau, [10.0, 2.0], grad=g_xau, hess=h_xau, tol=1e-6)
    quy_dao = (kq_xau_gd, kq_xau_hb, kq_xau_nag, kq_xau_nt)
    bang_xau = [r.summary() for r in quy_dao]
    log_experiment("run_all_descent_kappa25", {"kappa": kappa}, {"bang": bang_xau})

    # 4. Lagrange
    kq_lag = so_sanh_giai_tich_va_so()
    log_experiment("run_all_lagrange", {}, {"sai_khac_x": kq_lag["sai_khac_x"], "sai_khac_lam": kq_lag["sai_khac_lambda"]})

    # 5. QP, Con thuyền - Đảo, PGD & Frank-Wolfe
    mod_td = _load_module("thuyendao", ROOT / "Áp dụng thực tế" / "thuyendao.py")
    ch_td = mod_td.tao_cau_hinh_mac_dinh()
    kq_td = mod_td.giai_thuyen_den_dao_tu_dinh(
        ch_td["vi_tri_thuyen"], ch_td["dinh_dao"], solver="cvxopt"
    )
    # a - (4, 3) = 1.5 (1, 0) + 0.5 (1, 2), thuộc nón pháp tuyến tại (4, 3).
    if not kq_td["thanh_cong"] or not np.allclose(
        kq_td["x_cap_bo"], [4.0, 3.0], rtol=0, atol=1e-6
    ) or not np.isclose(kq_td["khoang_cach"], np.sqrt(5), rtol=0, atol=1e-6):
        raise RuntimeError("Con thuyền – Đảo: nghiệm QP lệch nghiệm tay hoặc không khả thi.")
    log_experiment("run_all_boat_island", ch_td, kq_td)

    hs_tg = polygon_to_halfspaces([[0, 0], [2, 0], [0, 2]])
    g_tg, h_tg = np.array(hs_tg["G"]), np.array(hs_tg["h"])
    kq_qp_tg = solve_qp(P=np.eye(2), q=np.array([-3.0, -2.0]), G=g_tg, h=h_tg)
    kq_pgd_tg = projected_gradient_descent(
        f=lambda x: 0.5 * float(np.dot(x, x)) - float(np.dot([3.0, 2.0], x)),
        grad=lambda x: x - np.array([3.0, 2.0]),
        G=g_tg,
        h=h_tg,
        x0=[0.0, 0.0],
        step_size=0.5,
        tol=1e-6,
    )
    kq_fw_tg = frank_wolfe(
        f=lambda x: 0.5 * float(np.dot(x, x)) - float(np.dot([3.0, 2.0], x)),
        grad=lambda x: x - np.array([3.0, 2.0]),
        G=g_tg,
        h=h_tg,
        x0=[0.0, 0.0],
        buoc_nhay="line_search",
        tol=1e-6,
        max_iter=300,
    )
    log_experiment("run_all_qp_pgd_fw", {}, {"qp_x": kq_qp_tg["x"], "pgd_x": kq_pgd_tg.x.tolist(), "fw_x": kq_fw_tg.x.tolist()})

    # 6. Quy hoạch hình học (GP)
    kq_gp = giai_bai_toan_hinh_hop(8.0)
    log_experiment("run_all_gp_box", {"V": 8.0}, {"x": kq_gp["x"], "S": kq_gp["gia_tri_toi_uu"]})

    # Tạo report/results.md
    report_dir = ROOT / "report"
    report_dir.mkdir(exist_ok=True)
    hinh_quy_dao = "figures/descent_contours.png"
    co_hinh_quy_dao = _ve_quy_dao(report_dir / hinh_quy_dao, quy_dao, kappa)

    lines: list[str] = [
        "# Báo cáo kết quả thực nghiệm – Chương 5: Các bài toán tối ưu",
        f"\n*Tạo tự động bởi `scripts/run_all.py` lúc `{thoi_gian_chay}`.*",
        "\n## 1. Kiểm tra tính lồi (7 hàm & Tiêu chuẩn Sylvester)",
        "| Hàm | Công thức | Lý thuyết | Định nghĩa (200 mẫu) | Hessian (100 mẫu) | Khớp |",
        "|---|---|---|---|---|---|",
    ]
    for d in kq_loi_bang["bang_so_sanh"]:
        lt = "Lồi" if d["loi_ly_thuyet"] else "Không lồi"
        khop = "Đạt" if d["khop_ly_thuyet"] else "Lệch"
        lines.append(
            f"| `{d['ten_ham']}` | `{d['cong_thuc']}` | {lt} | `{d['dinh_nghia_ket_luan']}` | `{d['hessian_ket_luan']}` | {khop} |"
        )
    lines.append(
        f"\n- Phản ví dụ Sylvester `[[0, 0], [0, -1]]`: `la_pd={kq_sylvester['la_pd']}`, "
        f"`la_psd={kq_sylvester['la_psd']}`, phản ví dụ `I={kq_sylvester['phan_vi_du_psd']['tap_chi_so']}` "
        f"(`det={_dinh_dang_so(kq_sylvester['phan_vi_du_psd']['det'])}`)."
    )

    lines.extend(
        [
            "\n## 2. Quy hoạch tuyến tính & Bài toán thực tế",
            "",
            f"- **Nhà xuất bản (dạng tổng quát):** `x* = {_dinh_dang_vector(np.array(kq_nxb['x']))}`, chi phí = **{_dinh_dang_so(kq_nxb['gia_tri_toi_uu'])}**, khả thi = `{kq_nxb['kiem_tra_kha_thi']['kha_thi']}`, khớp nghiệm tay = `{kq_nxb['khop_nghiem_tay']}`.",
            _dong_bao_cao_lp_chuan("Nhà xuất bản", kq_nxb_std),
            f"- **Vận tải mở vs Cân bằng:** Mở = **{_dinh_dang_so(kq_vt_mo['gia_tri_toi_uu'])}** (thêm `{kq_vt_mo['thong_tin_can_bang']['loai_diem_gia']}` = {_dinh_dang_so(kq_vt_mo['thong_tin_can_bang']['gia_tri_gia'])}), Cân bằng = **{_dinh_dang_so(kq_vt_cb['gia_tri_toi_uu'])}**.",
            f"- **Cắt thanh (`L=10, l=[4,3,2], d=[11,13,7]`):** $Z_{{LP}}^* = {_dinh_dang_so(kq_cat['z_lp'])}$, $Z_{{MILP}}^* = {_dinh_dang_so(kq_cat['z_milp'])}$, Integrality Gap = `{kq_cat['gap_phan_tram']:.4f}%`, quan hệ cận = `{kq_cat['thoa_quan_he_can']}`.",
            _dong_bao_cao_lp_chuan("Cắt thanh (LP nới lỏng)", kq_cat_std),
            "- Hai mô hình, nghiệm chuẩn và nghiệm khôi phục được lưu trong [results.json](results.json) ở mục `standard_lp`.",
            "\n## 3. Thuật toán lặp không ràng buộc (GD, Momentum, Newton trên $\\kappa = 25$)",
            "| Phương pháp | Số vòng lặp | Hội tụ | $f^*$ cuối | $\\|\\nabla f\\|_2$ cuối |",
            "|---|---|---|---|---|",
        ]
    )
    for row in bang_xau:
        lines.append(
            f"| `{row['method']}` | {row['iters']} | {row['converged']} | `{row['f_final']:.3e}` | `{row['gnorm_final']:.3e}` |"
        )
    if co_hinh_quy_dao:
        lines.append(f"\n![Đường đồng mức và quỹ đạo GD, Momentum, Newton]({hinh_quy_dao})")
    else:
        lines.append("\nCần Matplotlib để xuất hình đường đồng mức và quỹ đạo.")

    lines.extend(
        [
            "\n## 4. Nhân tử Lagrange (SymPy vs Newton-KKT)",
            f"- Bài mẫu $\\min x^2 + y^2$ s.t. $x+y=1$: Giải tích `{kq_lag['nghiem_giai_tich_doi_chieu']['x_bieu_tuong']}` (`lam={kq_lag['nghiem_giai_tich_doi_chieu']['lambda_bieu_tuong']}`), "
            f"Newton-KKT ({kq_lag['ket_qua_so']['iters']} bước): `x={_dinh_dang_vector(np.array(kq_lag['ket_qua_so']['x']))}`, "
            f"sai khác $\\|x_{{num}} - x_{{sym}}\\|_2 = {kq_lag['sai_khac_x']:.2e}$, $\\|\\lambda_{{num}} - \\lambda_{{sym}}\\|_2 = {kq_lag['sai_khac_lambda']:.2e}$.",
            "\n## 5. Quy hoạch toàn phương, Con thuyền – Đảo, PGD & Frank–Wolfe",
            "",
            f"- **Con thuyền – Đảo** ($a=[6,4]$, đảo tứ giác giả định): cập bờ `x* = {_dinh_dang_vector(np.array(kq_td['x_cap_bo']))}`, khoảng cách = `{_dinh_dang_so(kq_td['khoang_cach'])}`, `in_polytope = {kq_td['nam_trong_da_dien']}`.",
            f"- Bộ giải QP thực tế là `{kq_td['solver_su_dung']}`. Nghiệm khớp điểm chiếu giải tích $(4,3)$ và khoảng cách $\\sqrt{{5}}$ trong dung sai `1e-6`.",
            f"- **Tam giác $(0,0)-(2,0)-(0,2)$ ($\\min \\frac{{1}}{{2}}\\|x\\|^2 - [3,2]^T x$):**",
            f"  - `solve_qp`: `x* = {_dinh_dang_vector(np.array(kq_qp_tg['x']))}`, khả thi = `{kq_qp_tg['kiem_tra_kha_thi']['kha_thi']}`.",
            f"  - `projected_gradient_descent` ({kq_pgd_tg.iters} bước): `x* = {_dinh_dang_vector(kq_pgd_tg.x)}`, `in_polytope = {kq_pgd_tg.extra['nam_trong_da_dien']}`.",
            f"  - `frank_wolfe` ({kq_fw_tg.iters} bước): `x* = {_dinh_dang_vector(kq_fw_tg.x)}`, `in_polytope = {kq_fw_tg.extra['nam_trong_da_dien']}`.",
            "\n## 6. Quy hoạch hình học (đổi biến log)",
            f"- Hình hộp thể tích $V = 8$: kích thước `x* = {_dinh_dang_vector(np.array(kq_gp['x']))}`, diện tích $S^* = {_dinh_dang_so(kq_gp['gia_tri_toi_uu'])}$, khả thi = `{kq_gp['kha_thi']}`.",
            "\n## 7. Giới hạn & Phần chưa kiểm chứng",
            "- Toạ độ mẫu của bài Con thuyền – Đảo là giả định minh hoạ do đề gốc chưa cố định số liệu.",
        ]
    )

    (report_dir / "results.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    summary_json: dict[str, Any] = {
        "time": thoi_gian_chay,
        "convexity": kq_loi_bang,
        "sylvester_counterexample": kq_sylvester,
        "publisher_chi_phi": kq_nxb["gia_tri_toi_uu"],
        "standard_lp": {"publisher": kq_nxb_std, "cutting_stock": kq_cat_std},
        "transport_mo_chi_phi": kq_vt_mo["gia_tri_toi_uu"],
        "transport_cb_chi_phi": kq_vt_cb["gia_tri_toi_uu"],
        "cutting_stock": {"z_lp": kq_cat["z_lp"], "z_milp": kq_cat["z_milp"], "gap_phan_tram": kq_cat["gap_phan_tram"]},
        "descent_kappa25": bang_xau,
        "lagrange": {"sai_khac_x": kq_lag["sai_khac_x"], "sai_khac_lambda": kq_lag["sai_khac_lambda"]},
        "boat_island": {
            "x_cap_bo": kq_td["x_cap_bo"],
            "khoang_cach": kq_td["khoang_cach"],
            "solver_su_dung": kq_td["solver_su_dung"],
            "kiem_tra_kha_thi": kq_td["kiem_tra_kha_thi"],
        },
        "gp_box_v8": {"x": kq_gp["x"], "S_star": kq_gp["gia_tri_toi_uu"]},
    }
    (report_dir / "results.json").write_text(
        json.dumps(summary_json, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    _logger.info("Đã tạo report/results.md và report/results.json thành công.")


if __name__ == "__main__":
    main()
