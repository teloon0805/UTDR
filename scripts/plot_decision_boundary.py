"""对比两组教学样本分布，说明单一直线分类边界的能力限制。"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties, findfont
from matplotlib.lines import Line2D

from plot_parameter_loss import COLORS


ROOT = Path(__file__).resolve().parents[1]


def main():
    font = findfont(FontProperties(family=[
        "Microsoft YaHei", "Noto Sans CJK SC", "WenQuanYi Zen Hei", "Arial Unicode MS"
    ]))
    plt.rcParams.update({
        "font.family": FontProperties(fname=font).get_name(),
        "text.color": COLORS["ink"],
        "axes.labelcolor": COLORS["muted"],
        "xtick.color": COLORS["muted"],
        "ytick.color": COLORS["muted"],
        "axes.unicode_minus": False,
    })
    fig, axes = plt.subplots(1, 2, figsize=(9.6, 4.8), sharex=True, sharey=True)
    fig.patch.set_facecolor(COLORS["background"])
    examples = [
        (axes[0], [(0, 0), (0, 1)], [(1, 0), (1, 1)], "左图：按左右分布"),
        (axes[1], [(0, 0), (1, 1)], [(0, 1), (1, 0)], "右图：交错分布"),
    ]
    for ax, class_a, class_b, title in examples:
        ax.set_facecolor(COLORS["background"])
        for points, marker, color in [
            (class_a, "o", COLORS["ink"]),
            (class_b, "D", COLORS["small_step"]),
        ]:
            ax.scatter([point[0] for point in points], [point[1] for point in points],
                       marker=marker, s=110, color=color, zorder=4)
        ax.set_title(title, fontsize=13, fontweight="bold", pad=12)
        ax.set_xlabel(r"输入特征 $x_1$", labelpad=8)
        ax.set_ylabel(r"输入特征 $x_2$", labelpad=8)
        ax.set_xlim(-0.3, 1.3)
        ax.set_ylim(-0.3, 1.3)
        ax.set_xticks([0, 1])
        ax.set_yticks([0, 1])
        ax.set_aspect("equal", adjustable="box")
        ax.grid(color=COLORS["grid"], linestyle=":", linewidth=1)
        ax.set_axisbelow(True)
        ax.spines[["top", "right"]].set_visible(False)
        ax.spines[["bottom", "left"]].set_color(COLORS["guide"])
        ax.tick_params(length=0, pad=6)
    axes[0].axvline(0.5, color=COLORS["large_step"], linestyle="--", linewidth=1.8)
    axes[0].text(0.57, 0.5, "分界线", ha="left", va="center", fontsize=10,
                 color=COLORS["large_step"])
    handles = [
        Line2D([], [], color=COLORS["ink"], marker="o", linestyle="None", markersize=8, label="类别 A"),
        Line2D([], [], color=COLORS["small_step"], marker="D", linestyle="None", markersize=8, label="类别 B"),
    ]
    fig.suptitle("决策边界：模型在哪里改变类别判断？", x=0.065, y=0.97, ha="left",
                 fontsize=16, fontweight="bold")
    fig.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.5, 0.9),
               ncol=2, frameon=False, fontsize=11)
    fig.text(0.065, 0.045, "教学示意 · 每个点代表一个样本；坐标是两个输入特征；颜色与形状表示真实类别。",
             color=COLORS["muted"], fontsize=10)
    fig.subplots_adjust(left=0.08, right=0.965, top=0.75, bottom=0.19, wspace=0.22)
    target = ROOT / "assets/images/linear-boundary.png"
    target.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(target, dpi=160, facecolor=fig.get_facecolor())
    plt.close(fig)
    print(f"Saved: {target}")
    plot_boundary_reading()
    plot_crossed_classes()


def plot_boundary_reading():
    """区分真实类别标记与模型预测区域，供初次读图时使用。"""
    fig, ax = plt.subplots(figsize=(8.6, 5.0))
    fig.patch.set_facecolor(COLORS["background"])
    ax.set_facecolor(COLORS["background"])
    ax.axvspan(-0.2, 0.5, color="#ECF3FB", zorder=0)
    ax.axvspan(0.5, 1.2, color="#DDF0F8", zorder=0)
    ax.axvline(0.5, color=COLORS["large_step"], linestyle="--", linewidth=2)
    ax.text(0.15, 1.18, "模型判 A 的区域", ha="center", fontsize=13,
            fontweight="bold", color=COLORS["ink"])
    ax.text(0.85, 1.18, "模型判 B 的区域", ha="center", fontsize=13,
            fontweight="bold", color=COLORS["small_step"])
    for x, y, marker, color, label in [
        (0, 0, "o", COLORS["ink"], "样本1：真实 A"),
        (0, 1, "o", COLORS["ink"], "样本2：真实 A"),
        (1, 0, "D", COLORS["small_step"], "样本3：真实 B"),
        (1, 1, "D", COLORS["small_step"], "样本4：真实 B"),
    ]:
        ax.scatter([x], [y], s=90, marker=marker, color=color, zorder=4)
        ax.annotate(label, (x, y), xytext=(0, -20), textcoords="offset points",
                    ha="center", fontsize=9, color=color)
    ax.vlines(0.8, -0.25, 0.4, color=COLORS["muted"], linestyle=":", linewidth=1)
    ax.scatter([0.8], [0.4], s=180, marker="*", facecolor="#FFFFFF",
               edgecolor=COLORS["ink"], linewidth=1.5, zorder=5)
    ax.text(0.8, 0.63, "新样本\n真实类别未知", ha="center", va="center",
            fontsize=11, color=COLORS["ink"])
    ax.set_xlim(-0.2, 1.2)
    ax.set_ylim(-0.25, 1.4)
    ax.set_xticks([0, 0.5, 0.8, 1])
    ax.set_xticklabels(["0", "0.5", "0.8", "1"])
    ax.set_yticks([0, 1])
    ax.set_xlabel(r"第一个输入值 $x_1$", labelpad=9)
    ax.set_ylabel(r"第二个输入值 $x_2$", labelpad=9)
    ax.spines[["top", "right"]].set_visible(False)
    ax.spines[["bottom", "left"]].set_color(COLORS["guide"])
    ax.tick_params(length=0, pad=6)
    fig.suptitle("先读懂左图：样本与模型判断", x=0.065, y=0.97, ha="left",
                 fontsize=16, fontweight="bold")
    fig.text(0.065, 0.865, "示例规则：第一个输入值小于 0.5 判 A，大于 0.5 判 B。",
             fontsize=11, color=COLORS["muted"])
    fig.text(0.065, 0.025, "教学示意 · 圆点、菱形表示真实类别；背景区域表示模型的判断。",
             fontsize=10, color=COLORS["muted"])
    fig.subplots_adjust(left=0.12, right=0.96, top=0.81, bottom=0.18)
    target = ROOT / "assets/images/boundary-reading.png"
    fig.savefig(target, dpi=160, facecolor=fig.get_facecolor())
    plt.close(fig)
    print(f"Saved: {target}")


def plot_crossed_classes():
    """用同类点的连线解释交错分布为何不能被单一直线严格分开。"""
    fig, ax = plt.subplots(figsize=(6.6, 5.5))
    fig.patch.set_facecolor(COLORS["background"])
    ax.set_facecolor(COLORS["background"])
    for xs, ys, color, marker, linestyle, label in [
        ([0, 1], [0, 1], COLORS["ink"], "o", "-", "A"),
        ([0, 1], [1, 0], COLORS["small_step"], "D", "--", "B"),
    ]:
        ax.plot(xs, ys, color=color, linestyle=linestyle, linewidth=2.2)
        ax.scatter(xs, ys, color=color, marker=marker, s=110, zorder=4)
        for x, y in zip(xs, ys):
            ax.annotate(label, (x, y), xytext=(0, 13 if y else -23),
                        textcoords="offset points", ha="center", fontsize=12,
                        fontweight="bold", color=color)
    ax.annotate("交点", xy=(0.5, 0.5), xytext=(0.5, 0.27), ha="center",
                fontsize=11, color=COLORS["muted"],
                arrowprops={"arrowstyle": "->", "color": COLORS["muted"], "linewidth": 1})
    ax.set_xlim(-0.2, 1.2)
    ax.set_ylim(-0.2, 1.2)
    ax.set_aspect("equal", adjustable="box")
    ax.set_xticks([0, 1])
    ax.set_yticks([0, 1])
    ax.set_xlabel(r"第一个输入 $x_1$", labelpad=8)
    ax.set_ylabel(r"第二个输入 $x_2$", labelpad=8)
    ax.spines[["top", "right"]].set_visible(False)
    ax.spines[["bottom", "left"]].set_color(COLORS["guide"])
    ax.tick_params(length=0, pad=6)
    fig.suptitle("辅助线：把同一类别的两个样本连起来", x=0.065, y=0.96,
                 ha="left", fontsize=15, fontweight="bold")
    fig.text(0.065, 0.86, "A 的连线与 B 的连线在中间相交。", fontsize=11,
             color=COLORS["muted"])
    fig.text(0.065, 0.035, "教学示意 · 两条线是连接同类点的辅助线，模型的分类边界尚未画出。",
             fontsize=9, color=COLORS["muted"])
    fig.subplots_adjust(left=0.13, right=0.95, top=0.8, bottom=0.17)
    target = ROOT / "assets/images/boundary-crossing.png"
    fig.savefig(target, dpi=160, facecolor=fig.get_facecolor())
    plt.close(fig)
    print(f"Saved: {target}")


if __name__ == "__main__":
    main()
