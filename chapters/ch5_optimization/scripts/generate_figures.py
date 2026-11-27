"""Tạo các biểu đồ tĩnh (PNG) vào report/figures/ cho Chương 5."""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from optim.descent import (
    gradient_descent_fixed,
    gradient_descent_heavy_ball,
    gradient_descent_nesterov,
    newton_method,
)
from optim.ml_logistic import giai_bai_toan_logistic_l2, giai_bai_toan_lp_2_bien


def plot_contour_trajectories(out_dir: Path) -> Path:
    """Vẽ đường đồng mức & quỹ đạo hội tụ trên hàm toàn phương kappa = 25."""
    f = lambda x: 0.5 * float(x[0] ** 2 + 25.0 * x[1] ** 2)
    grad = lambda x: np.array([x[0], 25.0 * x[1]], dtype=float)
    hess = lambda x: np.array([[1.0, 0.0], [0.0, 25.0]], dtype=float)
    x0 = np.array([4.0, 2.0])

    res_gd = gradient_descent_fixed(f, x0, grad=grad, step_size=0.05, tol=1e-6, max_iter=500)
    res_hb = gradient_descent_heavy_ball(f, x0, grad=grad, step_size=0.05, beta=0.7, tol=1e-6, max_iter=500)
    res_nag = gradient_descent_nesterov(f, x0, grad=grad, step_size=0.05, beta=0.7, tol=1e-6, max_iter=500)
    res_nt = newton_method(f, x0, grad=grad, hess=hess, damped=True, tol=1e-6, max_iter=50)

    xs = np.linspace(-1.0, 4.5, 250)
    ys = np.linspace(-2.5, 2.5, 250)
    XX, YY = np.meshgrid(xs, ys)
    ZZ = 0.5 * (XX**2 + 25.0 * YY**2)

    fig, ax = plt.subplots(figsize=(8, 5))
    ax.contour(XX, YY, ZZ, levels=np.geomspace(0.1, 60.0, 14), colors="gray", linewidths=0.7, alpha=0.6)
    ax.plot(res_gd.xs[:, 0], res_gd.xs[:, 1], "o-", markersize=2.5, label=f"GD fixed ({res_gd.iters} buoc)")
    ax.plot(res_hb.xs[:, 0], res_hb.xs[:, 1], "s-", markersize=2.5, label=f"Heavy-ball ({res_hb.iters} buoc)")
    ax.plot(res_nag.xs[:, 0], res_nag.xs[:, 1], "^-", markersize=2.5, label=f"Nesterov ({res_nag.iters} buoc)")
    ax.plot(res_nt.xs[:, 0], res_nt.xs[:, 1], "D-", markersize=5, linewidth=2.0, label=f"Newton ({res_nt.iters} buoc)")
    ax.scatter([0.0], [0.0], color="black", marker="*", s=120, zorder=5, label="Cuc tieu (0, 0)")

    ax.set_title("Duong dong muc & quy dao hoi tu (kappa = 25)")
    ax.set_xlabel("x1")
    ax.set_ylabel("x2")
    ax.legend()
    ax.grid(alpha=0.25)

    out_path = out_dir / "contour_trajectories.png"
    fig.savefig(out_path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return out_path


def plot_lp_2d_feasible(out_dir: Path) -> Path:
    """Vẽ vùng chấp nhận và điểm tối ưu của bài toán LP 2 biến."""
    kq = giai_bai_toan_lp_2_bien()
    x_opt = kq["x_opt"]

    x1 = np.linspace(0.0, 4.5, 300)
    y1 = 4.0 - x1
    y2 = 6.0 - 2.0 * x1
    y_feas = np.maximum(0.0, np.minimum(y1, y2))

    fig, ax = plt.subplots(figsize=(6.5, 5))
    ax.plot(x1, y1, label="x1 + x2 = 4")
    ax.plot(x1, y2, label="2x1 + x2 = 6")
    mask = (x1 <= 3.0)
    ax.fill_between(x1[mask], 0.0, y_feas[mask], color="skyblue", alpha=0.45, label="Mien chap nhan")
    ax.scatter([x_opt[0]], [x_opt[1]], color="red", s=90, zorder=5, label=f"Toi uu ({x_opt[0]:g}, {x_opt[1]:g}), max={kq['gia_tri_max']:g}")

    ax.set_xlim(0.0, 4.5)
    ax.set_ylim(0.0, 6.5)
    ax.set_title("Bai toan LP 2 bien: max 3x1 + 2x2")
    ax.set_xlabel("x1")
    ax.set_ylabel("x2")
    ax.legend()
    ax.grid(alpha=0.3)

    out_path = out_dir / "lp_2d_feasible.png"
    fig.savefig(out_path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return out_path


def plot_logistic_l2_loss(out_dir: Path) -> Path:
    """Vẽ đường cong hàm mất mát Logistic L2 giữa GD Backtracking và Newton."""
    kq = giai_bai_toan_logistic_l2(lam=0.1, tol=1e-8)

    fig, ax = plt.subplots(figsize=(7, 4.5))
    ax.plot(range(len(kq["gd_fs"])), kq["gd_fs"], label=f"GD Backtracking ({kq['gd_iters']} buoc)")
    ax.plot(range(len(kq["newton_fs"])), kq["newton_fs"], "o-", markersize=4, label=f"Newton ({kq['newton_iters']} buoc)")
    ax.set_title("Hoi quy Logistic chinh quy hoa L2: Ham mat mat theo vong lap")
    ax.set_xlabel("Vong lap k")
    ax.set_ylabel("Loss L(w)")
    ax.legend()
    ax.grid(alpha=0.3)

    out_path = out_dir / "logistic_l2_loss.png"
    fig.savefig(out_path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return out_path


def main() -> None:
    out_dir = ROOT / "report" / "figures"
    out_dir.mkdir(parents=True, exist_ok=True)
    p1 = plot_contour_trajectories(out_dir)
    p2 = plot_lp_2d_feasible(out_dir)
    p3 = plot_logistic_l2_loss(out_dir)
    print("Da tao cac hinh:", p1.name, p2.name, p3.name)


if __name__ == "__main__":
    main()
