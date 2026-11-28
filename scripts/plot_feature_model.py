"""用海洋蓝配色绘制双输入线性打分模型，属于教学示意。"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties, findfont
from matplotlib.patches import Circle, FancyBboxPatch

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
    fig, ax = plt.subplots(figsize=(10.8, 4.6))
    fig.patch.set_facecolor(COLORS["background"])
    ax.set_facecolor(COLORS["background"])
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    def box(left, bottom, width, height, label, parameter=False):
        ax.add_patch(FancyBboxPatch(
            (left, bottom), width, height,
            boxstyle="round,pad=0.008,rounding_size=0.018",
            facecolor="#E2F1FA" if parameter else "#FFFFFF",
            edgecolor=COLORS["small_step"] if parameter else COLORS["guide"],
            linewidth=1.5,
        ))
        ax.text(left + width / 2, bottom + height / 2, label,
                ha="center", va="center", fontsize=13, linespacing=1.65)

    def arrow(start, end):
        ax.annotate("", xy=end, xytext=start, arrowprops={
            "arrowstyle": "->", "color": COLORS["muted"], "linewidth": 1.8,
            "shrinkA": 2, "shrinkB": 2,
        })

    box(0.045, 0.60, 0.16, 0.18, "输入特征\n" + r"$x_1$")
    box(0.045, 0.27, 0.16, 0.18, "输入特征\n" + r"$x_2$")
    box(0.30, 0.60, 0.18, 0.18, "乘以权重\n" + r"$w_1$", parameter=True)
    box(0.30, 0.27, 0.18, 0.18, "乘以权重\n" + r"$w_2$", parameter=True)
    box(0.555, 0.08, 0.15, 0.14, "偏置 " + r"$b$", parameter=True)
    box(0.78, 0.435, 0.17, 0.18, "输出分数\n" + r"$z$")
    ax.add_patch(Circle((0.63, 0.525), radius=0.05,
                        facecolor="#FFFFFF", edgecolor=COLORS["small_step"], linewidth=1.8))
    ax.text(0.63, 0.525, "+", ha="center", va="center", fontsize=23)
    ax.text(0.63, 0.64, "求和", ha="center", color=COLORS["muted"], fontsize=11)
    arrow((0.213, 0.69), (0.292, 0.69))
    arrow((0.213, 0.36), (0.292, 0.36))
    arrow((0.488, 0.69), (0.59, 0.55))
    arrow((0.488, 0.36), (0.59, 0.50))
    arrow((0.63, 0.228), (0.63, 0.475))
    arrow((0.68, 0.525), (0.772, 0.525))

    fig.suptitle("从输入特征到模型分数", x=0.065, y=0.96, ha="left",
                 fontsize=17, fontweight="bold", color=COLORS["ink"])
    fig.text(0.065, 0.865, "教学示意 · 输入由样本提供，权重与偏置由训练学习",
             color=COLORS["muted"], fontsize=11)
    fig.text(0.065, 0.035, r"$z = w_1 x_1 + w_2 x_2 + b$",
             color=COLORS["ink"], fontsize=15)
    fig.text(0.49, 0.04, "此处输出是分数，转成概率需要后续步骤。",
             color=COLORS["muted"], fontsize=10)
    fig.subplots_adjust(left=0.025, right=0.98, top=0.82, bottom=0.13)
    target = ROOT / "assets/images/feature-model.png"
    target.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(target, dpi=160, facecolor=fig.get_facecolor())
    plt.close(fig)
    print(f"Saved: {target}")


if __name__ == "__main__":
    main()
