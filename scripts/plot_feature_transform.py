"""展示人工构造的差异特征如何改变四个教学样本的表示。"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties, findfont
from matplotlib.patches import FancyArrowPatch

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
    fig = plt.figure(figsize=(10.2, 4.7), facecolor=COLORS["background"])
    original = fig.add_axes([0.065, 0.24, 0.33, 0.53])
    transformed = fig.add_axes([0.61, 0.29, 0.34, 0.42])
    original.set_facecolor(COLORS["background"])
    transformed.set_facecolor(COLORS["background"])

    for xs, ys, marker, color, label in [
        ([0, 1], [0, 1], "o", COLORS["ink"], "A"),
        ([0, 1], [1, 0], "D", COLORS["small_step"], "B"),
    ]:
        original.scatter(xs, ys, s=90, marker=marker, color=color, zorder=3)
        for x, y in zip(xs, ys):
            original.annotate(label, (x, y), xytext=(0, 10 if y else -21),
                              textcoords="offset points", ha="center", fontsize=11,
                              fontweight="bold", color=color)
    original.set_xlim(-0.3, 1.3)
    original.set_ylim(-0.3, 1.3)
    original.set_xticks([0, 1])
    original.set_yticks([0, 1])
    original.set_aspect("equal", adjustable="box")
    original.set_title("原来的两个输入", fontsize=14, fontweight="bold", pad=15)
    original.set_xlabel(r"$x_1$", labelpad=8)
    original.set_ylabel(r"$x_2$", labelpad=8)
    original.grid(color=COLORS["grid"], linestyle=":")

    transformed.set_xlim(-0.25, 1.25)
    transformed.set_ylim(-0.42, 0.55)
    transformed.set_xticks([0, 0.5, 1])
    transformed.set_xticklabels(["0", "0.5", "1"])
    transformed.set_yticks([])
    transformed.spines["bottom"].set_position(("data", 0))
    transformed.spines["left"].set_visible(False)
    transformed.vlines(0.5, 0, 0.23, color=COLORS["large_step"],
                       linestyle="--", linewidth=1.8)
    transformed.scatter([0], [0], s=110, marker="o", color=COLORS["ink"], zorder=4)
    transformed.scatter([1], [0], s=110, marker="D", color=COLORS["small_step"], zorder=4)
    transformed.text(0, 0.25, "两个 A\n都变成 u = 0", ha="center", fontsize=11,
                     color=COLORS["ink"])
    transformed.text(1, 0.25, "两个 B\n都变成 u = 1", ha="center", fontsize=11,
                     color=COLORS["small_step"])
    transformed.text(0.5, -0.3, "在 0.5 处分开", ha="center", fontsize=11,
                     color=COLORS["large_step"])
    transformed.set_title("新特征：两个输入相差多少", fontsize=14, fontweight="bold", pad=18)

    for ax in [original, transformed]:
        ax.spines[["top", "right"]].set_visible(False)
        ax.spines[["bottom", "left"]].set_color(COLORS["guide"])
        ax.tick_params(length=0, pad=6)
    fig.add_artist(FancyArrowPatch((0.45, 0.49), (0.55, 0.49), transform=fig.transFigure,
                                  arrowstyle="->", mutation_scale=18, linewidth=2,
                                  color=COLORS["small_step"]))
    fig.text(0.5, 0.59, "计算新特征", ha="center", fontsize=11, color=COLORS["muted"])
    fig.suptitle("同样的样本，换一种特征表示", x=0.065, y=0.96, ha="left",
                 fontsize=17, fontweight="bold")
    fig.text(0.065, 0.08, r"$u = |x_1-x_2|$", fontsize=14, color=COLORS["ink"])
    fig.text(0.29, 0.085, "教学示意 · u 由输入计算，真实类别保持不变；右图每个标记代表两个重合的样本。",
             fontsize=9, color=COLORS["muted"])
    target = ROOT / "assets/images/feature-transform.png"
    target.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(target, dpi=160, facecolor=fig.get_facecolor())
    plt.close(fig)
    print(f"Saved: {target}")


if __name__ == "__main__":
    main()
