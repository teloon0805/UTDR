"""绘制两段教学计算的局部变化率，展示链式法则。"""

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
    w, target = 2, 6
    h = 2 * w
    loss = (h - target) ** 2
    dh_dw = 2
    dloss_dh = 2 * (h - target)
    gradient = dloss_dh * dh_dw

    fig, ax = plt.subplots(figsize=(10.8, 4.7))
    fig.patch.set_facecolor(COLORS["background"])
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    nodes = [
        (0.04, "参数", rf"$w={w}$"),
        (0.40, "预测", rf"$h=2w={h}$"),
        (0.76, "平方误差损失", rf"$L=(h-6)^2={loss}$"),
    ]
    for left, title, body in nodes:
        ax.text(left + 0.1, 0.84, title, ha="center", fontsize=13, fontweight="bold")
        ax.add_patch(FancyBboxPatch(
            (left, 0.56), 0.20, 0.20,
            boxstyle="round,pad=0.008,rounding_size=0.018",
            facecolor="#E2F1FA" if title == "预测" else "#FFFFFF",
            edgecolor=COLORS["small_step"], linewidth=1.5,
        ))
        ax.text(left + 0.1, 0.66, body, ha="center", va="center",
                fontsize=13 if title != "平方误差损失" else 12)
    for start, end, label, value in [
        (0.25, 0.39, "h 对 w 的局部变化率", dh_dw),
        (0.61, 0.75, "L 对 h 的局部变化率", dloss_dh),
    ]:
        ax.annotate("", xy=(end, 0.66), xytext=(start, 0.66),
                    arrowprops={"arrowstyle": "->", "color": COLORS["muted"], "linewidth": 1.8})
        ax.text((start + end) / 2, 0.45, label + "\n" + str(value),
                ha="center", va="center", fontsize=10, linespacing=1.8,
                color=COLORS["muted"])
    ax.add_patch(FancyBboxPatch(
        (0.22, 0.14), 0.56, 0.12,
        boxstyle="round,pad=0.008,rounding_size=0.018", facecolor="#E2F1FA",
        edgecolor=COLORS["guide"], linewidth=1,
    ))
    ax.text(0.5, 0.20, f"损失对 w 的梯度 = ({dloss_dh}) × {dh_dw} = {gradient}",
            ha="center", va="center", fontsize=13, color=COLORS["ink"])
    fig.suptitle("链式法则：把相邻步骤的变化率连接起来", x=0.05, y=0.96,
                 ha="left", fontsize=16, fontweight="bold")
    fig.text(0.05, 0.86, "教学例子 · 输入为 2，真实标签为 6，当前参数 w = 2。",
             fontsize=11, color=COLORS["muted"])
    fig.text(0.05, 0.035, "变化率描述当前点附近的微小变化；梯度与损失值是不同的量。图中未执行参数更新。",
             fontsize=10, color=COLORS["muted"])
    fig.subplots_adjust(left=0.02, right=0.98, top=0.81, bottom=0.10)
    target_path = ROOT / "assets/images/chain-rule.png"
    target_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(target_path, dpi=160, facecolor=fig.get_facecolor())
    plt.close(fig)
    print(f"Saved: {target_path}")


if __name__ == "__main__":
    main()
