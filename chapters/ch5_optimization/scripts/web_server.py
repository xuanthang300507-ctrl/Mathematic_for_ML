"""Web server cục bộ (chỉ dùng thư viện chuẩn Python) phục vụ `main.html`.

Chạy bằng:
    .venv/bin/python scripts/web_server.py
Sau đó mở trình duyệt tại:
    http://127.0.0.1:8000/main.html
"""
from __future__ import annotations

import importlib.util
import json
import sys
from fractions import Fraction
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
FORMULA_ASSETS = {"math-view.js", "lesson-formulas.js", "lesson-formulas.css"}
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from optim.convexity import check_by_sylvester, so_sanh_hai_phuong_phap
from optim.descent import (
    gradient_descent_fixed,
    gradient_descent_heavy_ball,
    gradient_descent_nesterov,
    newton_method,
)
from optim.gp import giai_bai_toan_hinh_hop
from optim.lagrange import so_sanh_giai_tich_va_so
from optim.logger import get_logger
from optim.qp import (
    frank_wolfe,
    polygon_to_halfspaces,
    projected_gradient_descent,
    solve_qp,
)
from optim.test_functions import HAM_TONG_BINH_PHUONG, _dinh_dang_so

_logger = get_logger("web_server")


def _load_mod(ten: str, path: Path):
    spec = importlib.util.spec_from_file_location(ten, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


_MOD_NXB = _load_mod("bai_toan_nha_xuat_ban", ROOT / "Áp dụng thực tế" / "bai_toan_nha_xuat_ban.py")
_MOD_VT = _load_mod("vantai1", ROOT / "Áp dụng thực tế" / "vantai1.py")
_MOD_CAT = _load_mod("vantai2_maucat", ROOT / "Áp dụng thực tế" / "vantai2-maucat.py")
_MOD_TD = _load_mod("thuyendao", ROOT / "Áp dụng thực tế" / "thuyendao.py")


def _parse_num(val: Any) -> float:
    if isinstance(val, (int, float)):
        return float(val)
    return float(Fraction(str(val).strip()))


def handle_calculation(path: str, data: dict[str, Any]) -> dict[str, Any]:
    """Run the calculation used by both Chapter 5 web entry points."""
    if path == "/api/convexity/compare":
        seed = int(data.get("seed", 42))
        return so_sanh_hai_phuong_phap(so_mau_dinh_nghia=200, so_mau_hessian=100, seed=seed)

    if path == "/api/convexity/sylvester":
        mat = [[_parse_num(v) for v in row] for row in data.get("ma_tran", [[0, 0], [0, -1]])]
        return check_by_sylvester(np.array(mat, dtype=float))

    if path == "/api/descent/compare":
        kieu = data.get("ham", "kappa25")
        x0 = [_parse_num(v) for v in data.get("x0", [10, 2] if kieu == "kappa25" else [3, -4])]
        alpha = _parse_num(data.get("alpha", 0.05 if kieu == "kappa25" else 0.1))
        beta = _parse_num(data.get("beta", 0.7))
        tol = float(data.get("tol", 1e-6))

        if kieu == "kappa25":
            f = lambda x: float(0.5 * (x[0] ** 2 + 25.0 * x[1] ** 2))
            g = lambda x: np.array([x[0], 25.0 * x[1]], dtype=float)
            h = lambda _x: np.array([[1.0, 0.0], [0.0, 25.0]], dtype=float)
            ten = "0.5*(x1^2 + 25*x2^2) (kappa=25)"
            r_gd = gradient_descent_fixed(f, x0, grad=g, step_size=alpha, tol=tol, max_iter=500)
            r_hb = gradient_descent_heavy_ball(f, x0, grad=g, step_size=alpha, beta=beta, tol=tol, max_iter=500)
            r_nag = gradient_descent_nesterov(f, x0, grad=g, step_size=alpha, beta=beta, tol=tol, max_iter=500)
            r_nt = newton_method(f, x0, grad=g, hess=h, tol=tol, max_iter=100)
        else:
            ten = "x1^2 + x2^2"
            r_gd = gradient_descent_fixed(HAM_TONG_BINH_PHUONG, x0, step_size=alpha, tol=tol, max_iter=500)
            r_hb = gradient_descent_heavy_ball(HAM_TONG_BINH_PHUONG, x0, step_size=alpha, beta=beta, tol=tol, max_iter=500)
            r_nag = gradient_descent_nesterov(HAM_TONG_BINH_PHUONG, x0, step_size=alpha, beta=beta, tol=tol, max_iter=500)
            r_nt = newton_method(HAM_TONG_BINH_PHUONG, x0, tol=tol, max_iter=100)

        def _pack(r):
            return {
                "method": r.method,
                "iters": r.iters,
                "converged": r.converged,
                "f_final": float(r.f),
                "f_str": _dinh_dang_so(r.f),
                "gnorm_final": float(r.gnorms[-1]),
                "xs": r.xs.tolist(),
                "fs": r.fs.tolist(),
                "gnorms": r.gnorms.tolist(),
            }

        return {"ten_ham": ten, "kieu": kieu, "ket_qua": [_pack(r) for r in (r_gd, r_hb, r_nag, r_nt)]}

    if path == "/api/publisher":
        if data.get("mac_dinh", True):
            return _MOD_NXB.giai_bai_toan_nha_xuat_ban()
        ch = _MOD_NXB.tao_cau_hinh_tong_quat(
            ton_kho=[_parse_num(v) for v in data["ton_kho"]],
            nhu_cau=[_parse_num(v) for v in data["nhu_cau"]],
            ma_tran_don_gia=[[_parse_num(v) for v in row] for row in data["ma_tran_don_gia"]],
        )
        return _MOD_NXB.giai_bai_toan_nha_xuat_ban(ch)

    if path == "/api/transport":
        if data.get("mac_dinh", True):
            return {
                "mo": _MOD_VT.giai_bai_toan_van_tai(_MOD_VT.tao_cau_hinh_mac_dinh_mo()),
                "can_bang": _MOD_VT.giai_bai_toan_van_tai(_MOD_VT.tao_cau_hinh_mac_dinh_can_bang()),
            }
        ch = _MOD_VT.tao_cau_hinh_van_tai(
            nguon_cung=[_parse_num(v) for v in data["nguon_cung"]],
            nhu_cau=[_parse_num(v) for v in data["nhu_cau"]],
            ma_tran_chi_phi=[[_parse_num(v) for v in row] for row in data["ma_tran_chi_phi"]],
        )
        return {"mo": _MOD_VT.giai_bai_toan_van_tai(ch), "can_bang": None}

    if path == "/api/cutting_stock":
        if data.get("mac_dinh", True):
            return _MOD_CAT.so_sanh_lp_va_milp()
        ch = _MOD_CAT.tao_cau_hinh_cat_thanh(
            chieu_dai_thanh_goc=_parse_num(data["L"]),
            chieu_dai_con=[_parse_num(v) for v in data["l"]],
            nhu_cau=[_parse_num(v) for v in data["d"]],
        )
        return _MOD_CAT.so_sanh_lp_va_milp(ch)

    if path == "/api/lagrange":
        f_expr = data.get("f_expr", "x**2 + y**2")
        constraints = data.get("constraints", ["x + y = 1"])
        vars_list = data.get("vars_list", ["x", "y"])
        x0 = [_parse_num(v) for v in data.get("x0", [2, -1])]
        return so_sanh_giai_tich_va_so(f_expr=f_expr, constraints=constraints, vars_list=vars_list, x0=x0)

    if path == "/api/boat_island":
        if data.get("mac_dinh", True):
            ch = _MOD_TD.tao_cau_hinh_mac_dinh()
            a = ch["vi_tri_thuyen"]
            dinh = ch["dinh_dao"]
        else:
            a = [_parse_num(v) for v in data["vi_tri_thuyen"]]
            dinh = [[_parse_num(v) for v in row] for row in data["dinh_dao"]]

        a_vec = np.asarray(a, dtype=float)
        vertices = np.asarray(dinh, dtype=float)
        if a_vec.shape != (2,) or not np.all(np.isfinite(a_vec)):
            raise ValueError("Vị trí thuyền cần đúng hai tọa độ hữu hạn.")
        if not np.all(np.isfinite(vertices)):
            raise ValueError("Mỗi tọa độ của đa giác cần là số hữu hạn.")

        hs = polygon_to_halfspaces(dinh)
        g_mat, h_vec = np.array(hs["G"]), np.array(hs["h"])
        if len(np.unique(vertices, axis=0)) != len(vertices) or np.any(
            g_mat @ vertices.T > h_vec[:, None] + 1e-8
        ):
            raise ValueError("Nhập các đỉnh phân biệt của một đa giác lồi theo thứ tự dọc đường biên.")
        kq_td = _MOD_TD.giai_thuyen_den_dao_tu_gh(
            a_vec, g_mat, h_vec, dinh_dao=hs["dinh_ccw"], solver="cvxopt",
        )
        if not kq_td["thanh_cong"]:
            raise ValueError("Bộ giải chưa tìm được một điểm khả thi trên miền đảo.")
        x_tam = np.mean(np.array(hs["dinh_ccw"]), axis=0)

        kq_pgd = projected_gradient_descent(
            f=lambda x: 0.5 * float(np.dot(x - a_vec, x - a_vec)),
            grad=lambda x: x - a_vec,
            G=g_mat,
            h=h_vec,
            x0=x_tam,
            step_size=0.5,
            tol=1e-6,
            max_iter=100,
        )
        kq_fw = frank_wolfe(
            f=lambda x: 0.5 * float(np.dot(x - a_vec, x - a_vec)),
            grad=lambda x: x - a_vec,
            G=g_mat,
            h=h_vec,
            x0=x_tam,
            buoc_nhay="line_search",
            tol=1e-6,
            max_iter=100,
        )
        kq_td["pgd_xs"] = kq_pgd.xs.tolist()
        kq_td["pgd_iters"] = kq_pgd.iters
        kq_td["fw_xs"] = kq_fw.xs.tolist()
        kq_td["fw_iters"] = kq_fw.iters
        kq_td["doi_chieu_loi"] = {
            "hessian": [[1, 0], [0, 1]],
            "so_dinh": hs["so_dinh"],
            "da_dao_chieu": hs["da_dao_chieu"],
        }
        return kq_td

    if path == "/api/gp":
        v_val = _parse_num(data.get("V", 8))
        return giai_bai_toan_hinh_hop(v_val)

    raise NotImplementedError(f"API không tồn tại: {path}")


class OptimHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def do_GET(self):
        if self.path == "/":
            self.path = "/main.html"
        return super().do_GET()

    def translate_path(self, path: str) -> str:
        """Serve the shared formula assets from the standalone chapter server."""
        relative = urlsplit(path).path.removeprefix("/assets/")
        if path.startswith("/assets/") and relative in FORMULA_ASSETS:
            return str(ROOT.parents[1] / "assets" / relative)
        return super().translate_path(path)

    def do_POST(self):
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length).decode("utf-8") if length > 0 else "{}"
        try:
            payload = json.loads(raw) if raw.strip() else {}
            result = handle_calculation(self.path, payload)
            body = json.dumps(result, ensure_ascii=False).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        except Exception as exc:
            body = json.dumps({"error": str(exc)}, ensure_ascii=False).encode("utf-8")
            self.send_response(400)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)


def main() -> None:
    host, port = "127.0.0.1", 8000
    server = ThreadingHTTPServer((host, port), OptimHandler)
    _logger.info("Đang chạy web server tại http://%s:%d/main.html (Ctrl+C để dừng)", host, port)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nĐã dừng web server.")
        server.server_close()


if __name__ == "__main__":
    main()
