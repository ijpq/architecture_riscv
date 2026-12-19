"""Plot saved Sodor tracer summaries. Run with /usr/bin/python3 plot.py."""
import csv
from pathlib import Path
import re

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter


HERE = Path(__file__).resolve().parent
NAMES = ["dhrystone", "median", "multiply", "qsort", "rsort", "towers", "vvadd"]
LABELS = ["算术 Arithmetic", "访存 Load/Store", "分支/跳转 Branch/Jump", "其他 Misc."]
FIELDS = ["arithmetic", "load_store", "branch_jump", "misc"]
PATTERNS = [
    r"Total Arithmetic Instructions:\s*(\d+)",
    r"Total LD/ST Instructions\s*:\s*(\d+)",
    r"Total Branch/Jump Instructions:\s*(\d+)",
    r"Total Misc Instructions\s*:\s*(\d+)",
]
COLORS = ["#4477AA", "#228833", "#EEAA33", "#AA3377"]


def main():
    rows = []
    for name in NAMES:
        text = (HERE / f"{name}-stats.txt").read_text()
        total = int(re.search(r"Total Instructions\s*:\s*(\d+)", text)[1])
        counts = [int(re.search(pattern, text)[1]) for pattern in PATTERNS]
        assert total > 0 and sum(counts) == total, name
        rows.append((total, counts, [100 * count / total for count in counts]))

    with (HERE / "instruction-mix.csv").open("w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(
            ["benchmark", "instructions"]
            + [field + "_count" for field in FIELDS]
            + [field + "_pct" for field in FIELDS]
        )
        for name, (total, counts, percentages) in zip(NAMES, rows):
            writer.writerow([name, total] + counts + [f"{v:.6f}" for v in percentages])

    plt.rcParams.update({
        "font.family": "Noto Sans CJK JP",
        "font.size": 11,
        "axes.unicode_minus": False,
        "svg.fonttype": "none",
        "pdf.fonttype": 42,
    })
    fig, ax = plt.subplots(figsize=(12, 8))
    fig.subplots_adjust(left=0.09, right=0.98, top=0.80, bottom=0.34)
    fig.suptitle("Lab1 · 单阶段处理器的动态指令组成", x=0.09, y=0.96,
                 ha="left", fontsize=20, fontweight="bold")
    fig.text(0.09, 0.905, "Sodor1StageConfig  |  7 个 benchmark  |  每根柱合计 100%",
             fontsize=11, color="#555555")
    bottoms = [0.0] * len(NAMES)
    for category, (label, color) in enumerate(zip(LABELS, COLORS)):
        heights = [row[2][category] for row in rows]
        ax.bar(NAMES, heights, bottom=bottoms, width=0.62, label=label,
               color=color, edgecolor="white", linewidth=0.8)
        for index, (bottom, height) in enumerate(zip(bottoms, heights)):
            if height >= 5:
                ax.text(index, bottom + height / 2, f"{height:.1f}%",
                        ha="center", va="center", fontsize=10,
                        color="#222222" if category == 2 else "white")
        bottoms = [bottom + height for bottom, height in zip(bottoms, heights)]
    ax.set_ylim(0, 100)
    ax.yaxis.set_major_formatter(PercentFormatter())
    ax.set_ylabel("占已退休指令的比例")
    ax.set_axisbelow(True)
    ax.grid(axis="y", color="#dddddd", linewidth=0.6)
    for side in ("top", "right", "bottom"):
        ax.spines[side].set_visible(False)
    ax.tick_params(axis="x", length=0, pad=8)
    ax.legend(loc="lower left", bbox_to_anchor=(-0.01, 1.04),
              ncol=4, frameon=False, fontsize=10)

    table = ax.table(
        cellText=[[f"{row[2][i]:.2f}%" for row in rows] for i in range(4)],
        rowLabels=["算术", "访存", "分支/跳转", "其他"],
        colLabels=NAMES, cellLoc="center", rowLoc="center",
        bbox=[0, -0.49, 1, 0.35],
    )
    table.auto_set_font_size(False)
    table.set_fontsize(10)
    for (r, c), cell in table.get_celld().items():
        cell.set_edgecolor("#e0e0e0")
        if r == 0:
            cell.set_facecolor("#f0f2f5")
        if c == -1 and r > 0:
            cell.set_facecolor(COLORS[r - 1])
            cell.get_text().set_color("#222222" if r == 3 else "white")
    fig.text(0.09, 0.085,
             "数据：本次七份 .out，经当前 tracer.py 统计；百分比由整数计数计算，显示值经四舍五入。",
             fontsize=9, color="#555555")
    fig.text(0.09, 0.055,
             "统计从退休 PC=0x80000000 开始；不等同于程序打印 mcycle/minstret 的局部测量区间。\n"
             "Branch/Jump 包含条件分支与跳转；本图表示指令数量占比，不表示耗时占比。",
             fontsize=9, color="#555555", va="top")
    for ext in ("png", "svg", "pdf"):
        fig.savefig(HERE / f"instruction-mix.{ext}", dpi=180, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    main()
