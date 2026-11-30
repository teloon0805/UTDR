"""展示四点教学例子中输入、单个类别概率和标签的二维数组形状。"""

import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties, findfont
from matplotlib.patches import Rectangle

from plot_parameter_loss import COLORS


ROOT = Path(__file__).resolve().parents[1]


def main():
    font = findfont(FontProperties(family=[
        "Microsoft YaHei", "Noto Sans CJK SC", "WenQuanYi Zen Hei", "Arial Unicode MS"
    ]))
    plt.rcParams.update({
        "font.family": FontProperties(fname=font).get_name(),
        "text.color": COLORS["ink"],
        "axes.unicode_minus": False,
    })
    samples = [(0, 0), (1, 1), (0, 1), (1, 0)]
    probabilities = []
    for x1, x2 in samples:
        h1, h2 = max(0, x1-x2), max(0, x2-x1)
        z = 2*h1 + 2*h2 - 1
        probabilities.append([f"{1/(1+math.exp(-z)):.3f}"])
    labels = [[0], [0], [1], [1]]

    fig, ax = plt.subplots(figsize=(10.8, 5.0))
    fig.patch.set_facecolor(COLORS["background"])
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    def grid(left, width, rows, color):
        height, bottom = 0.48, 0.18
        cell_h, cell_w = height/len(rows), width/len(rows[0])
        for r, row in enumerate(rows):
            for c, value in enumerate(row):
                x, y = left+c*cell_w, bottom+height-(r+1)*cell_h
                ax.add_patch(Rectangle((x, y), cell_w, cell_h, facecolor=color,
                                       edgecolor=COLORS["guide"], linewidth=1.3))
                ax.text(x+cell_w/2, y+cell_h/2, str(value), ha="center", va="center", fontsize=14)

    grid(0.15, 0.22, samples, "#FFFFFF")
    grid(0.58, 0.12, probabilities, "#E2F1FA")
    grid(0.83, 0.12, labels, "#FFFFFF")
    for index in range(4):
        ax.text(0.125, 0.66-(index+0.5)*0.12, f"样本 {index+1}",
                ha="right", va="center", fontsize=10, color=COLORS["muted"])
    for center, title, shape, column_labels in [
        (0.26, "输入 X", "(4, 2)", [(0.205, r"$x_1$"), (0.315, r"$x_2$")]),
        (0.64, "B 的预测概率", "(4, 1)", [(0.64, r"$p_B$")]),
        (0.89, "真实标签 y", "(4, 1)", [(0.89, "A=0，B=1")]),
    ]:
        ax.text(center, 0.93, title, ha="center", fontsize=13, fontweight="bold")
        ax.text(center, 0.82, f"shape = {shape}", ha="center", fontsize=12,
                color=COLORS["large_step"])
        for x, label in column_labels:
            ax.text(x, 0.71, label, ha="center", fontsize=10, color=COLORS["muted"])
    ax.annotate("", xy=(0.56, 0.42), xytext=(0.39, 0.42),
                arrowprops={"arrowstyle": "->", "color": COLORS["small_step"], "linewidth": 2})
    ax.text(0.475, 0.51, "模型计算", ha="center", fontsize=11, color=COLORS["muted"])
    ax.text(0.765, 0.42, "逐行\n对照", ha="center", va="center", fontsize=10,
            color=COLORS["muted"])
    ax.text(0.26, 0.065, "4 行样本 × 2 列特征", ha="center", fontsize=11,
            color=COLORS["muted"])
    ax.text(0.765, 0.065, "每个样本一个概率、一个标签", ha="center", fontsize=11,
            color=COLORS["muted"])
    fig.suptitle("一批数据怎样排成数组", x=0.05, y=0.97, ha="left",
                 fontsize=17, fontweight="bold")
    fig.text(0.05, 0.87, "本例的二维数组：第一个维度数样本，第二个维度数每份样本有几个数值。",
             fontsize=11, color=COLORS["muted"])
    fig.text(0.05, 0.025, "教学示意 · 三个表的同一行对应同一份样本；概率来自手工参数的前向计算，未运行训练。",
             fontsize=10, color=COLORS["muted"])
    fig.subplots_adjust(left=0.02, right=0.98, top=0.81, bottom=0.09)
    target = ROOT / "assets/images/batch-shapes.png"
    target.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(target, dpi=160, facecolor=fig.get_facecolor())
    plt.close(fig)
    print(f"Saved: {target}")


if __name__ == "__main__":
    main()
