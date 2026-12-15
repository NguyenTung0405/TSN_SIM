"""Vẽ hình cho hướng 3 từ các tệp RAW_* đã lưu (không tính lại).

    python -B -m mo_rong.ve_hinh_do_nhay

Hình chính dùng biến thể A (giờ yêu cầu ngẫu nhiên đều trong kỳ). Hộp: 25–75%,
vạch giữa: trung vị, râu: 5–95% của 200 mẫu. Hình thoi đen: bộ dữ liệu gốc của
báo cáo. Ở E1, Rate-based và Need-based* cho cùng kế hoạch nên chỉ vẽ một hộp.
"""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

OUT = Path(__file__).resolve().parent / "outputs"
CAPS = (10, 12, 14)
BLUE, ORANGE = "#2a78d6", "#eb6834"
INK, MUTED, GRID = "#1a1a19", "#6b6a63", "#e4e3dd"


def _load(scn, var):
    with (OUT / f"RAW_{scn}_{var}.csv").open(encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def _box(ax, data, pos, color):
    b = ax.boxplot(data, positions=[pos], widths=0.28, whis=(5, 95), showfliers=False,
                   patch_artist=True, medianprops={"color": color, "linewidth": 2},
                   whiskerprops={"color": color, "linewidth": 1.2},
                   capprops={"color": color, "linewidth": 1.2},
                   boxprops={"edgecolor": color, "linewidth": 1.2})
    for p in b["boxes"]:
        p.set_facecolor(color + "33")


def figure(var="A_DEU_TRONG_KY", name="Hinh_do_nhay_gio_yeu_cau.png"):
    plt.rcParams.update({"font.size": 10, "axes.edgecolor": MUTED, "axes.labelcolor": INK,
                         "xtick.color": MUTED, "ytick.color": MUTED})
    fig, axes = plt.subplots(1, 2, figsize=(9.2, 3.9))
    titles = {"E1": "E1 – nhu cầu cân bằng", "E2": "E2 – nhu cầu lệch"}
    for ax, scn in zip(axes, ("E1", "E2")):
        rows = _load(scn, var)
        series = [("gain_vs_rate", BLUE)] if scn == "E1" else [("gain_vs_rate", BLUE), ("gain_vs_need_star", ORANGE)]
        offs = [0.0] if scn == "E1" else [-0.17, 0.17]
        for k, c in enumerate(CAPS):
            rc = [r for r in rows if int(r["capacity"]) == c]
            for (key, color), dx in zip(series, offs):
                vals = [100 * float(r[key]) for r in rc if r["sample"] != "0"]
                base = [100 * float(r[key]) for r in rc if r["sample"] == "0"][0]
                _box(ax, vals, k + dx, color)
                ax.plot(k + dx, base, marker="D", ms=6, color=INK, mec="white", mew=1, zorder=5)
        ax.set_xticks(range(len(CAPS)), [str(c) for c in CAPS])
        ax.set_xlabel("Năng lực kỳ suy giảm C (lượt/kỳ)")
        ax.set_title(titles[scn], color=INK, fontsize=11, loc="left")
        ax.set_ylim(bottom=0)
        ax.yaxis.grid(True, color=GRID, linewidth=0.8)
        ax.set_axisbelow(True)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
    axes[0].set_ylabel("Mức giảm Cost_ctl của E-MIT (%)")
    handles = [Patch(facecolor=BLUE + "33", edgecolor=BLUE, label="so với Rate-based (E1: = Need-based*)"),
               Patch(facecolor=ORANGE + "33", edgecolor=ORANGE, label="so với Need-based*"),
               Line2D([], [], marker="D", ls="", color=INK, mec="white", label="bộ dữ liệu gốc của báo cáo")]
    fig.legend(handles=handles, loc="lower center", ncol=3, frameon=False, fontsize=9, bbox_to_anchor=(0.5, -0.01))
    fig.tight_layout(rect=(0, 0.08, 1, 1))
    fig.savefig(OUT / name, dpi=220, facecolor="white")
    plt.close(fig)
    return OUT / name


if __name__ == "__main__":
    print(figure())
    print(figure("B_DICH_PHA_NHOM", "Hinh_do_nhay_gio_yeu_cau_bien_the_B.png"))
