"""绘制手工设置参数的小型分类器的一次前向计算。"""

import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties, findfont
from matplotlib.patches import FancyBboxPatch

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
    x1, x2 = 0, 1
    h1 = max(0, x1 - x2)
    h2 = max(0, x2 - x1)
    u = h1 + h2
    z = 2 * h1 + 2 * h2 - 1
    p_b = 1 / (1 + math.exp(-z))

    fig, ax = plt.subplots(figsize=(10.8, 4.7))
    fig.patch.set_facecolor(COLORS["background"])
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    columns = [
        (0.025, 0.13, "输入数据", rf"$x_1={x1}$" + "\n" + rf"$x_2={x2}$",
         "同一份输入\n送入两个单元", False),
        (0.20, 0.28, "隐藏特征",
         rf"$h_1=\mathrm{{ReLU}}(x_1-x_2)={h1}$" + "\n" + rf"$h_2=\mathrm{{ReLU}}(x_2-x_1)={h2}$",
         "隐藏层权重：(1, −1)、(−1, 1)\n偏置均为 0", True),
        (0.525, 0.20, "输出分数",
         rf"$u=h_1+h_2={u}$" + "\n" + rf"$z=2u-1={z}$",
         "输出层权重：(2, 2)\n偏置为 −1", True),
        (0.775, 0.20, "预测概率",
         rf"$p_B\approx {100*p_b:.1f}\%$" + "\n" + rf"$p_A\approx {100*(1-p_b):.1f}\%$",
         "按 50% 阈值\n预测为 B", False),
    ]
    for left, width, title, body, note, parameter_stage in columns:
        ax.text(left + width / 2, 0.87, title, ha="center", fontsize=13,
                fontweight="bold", color=COLORS["ink"])
        ax.add_patch(FancyBboxPatch(
            (left, 0.47), width, 0.30,
            boxstyle="round,pad=0.008,rounding_size=0.018",
            facecolor="#E2F1FA" if parameter_stage else "#FFFFFF",
            edgecolor=COLORS["small_step"] if parameter_stage else COLORS["guide"],
            linewidth=1.5,
        ))
        ax.text(left + width / 2, 0.62, body, ha="center", va="center",
                fontsize=11 if parameter_stage else 12, linespacing=2.1)
        ax.text(left + width / 2, 0.28, note, ha="center", va="center",
                fontsize=9, color=COLORS["muted"])
    for start, end in [(0.163, 0.192), (0.488, 0.517), (0.733, 0.767)]:
        ax.annotate("", xy=(end, 0.62), xytext=(start, 0.62),
                    arrowprops={"arrowstyle": "->", "color": COLORS["muted"], "linewidth": 1.8})
    fig.suptitle("把隐藏特征接到分类输出", x=0.05, y=0.96, ha="left",
                 fontsize=17, fontweight="bold")
    fig.text(0.05, 0.86, "一次前向计算：输入 (0, 1)，逐步得到类别概率。", fontsize=11,
             color=COLORS["muted"])
    fig.text(0.05, 0.04, "教学示意 · 参数由手工设置，未运行训练；u 是辅助记号，" + r"$z=2h_1+2h_2-1$" + "。",
             fontsize=10, color=COLORS["muted"])
    fig.subplots_adjust(left=0.02, right=0.98, top=0.83, bottom=0.10)
    target = ROOT / "assets/images/classifier-forward.png"
    target.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(target, dpi=160, facecolor=fig.get_facecolor())
    plt.close(fig)
    print(f"Saved: {target}")


if __name__ == "__main__":
    main()
