"""绘制常见 8 位灰度像素的明暗与数值对应关系。"""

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
    })
    fig, ax = plt.subplots(figsize=(10.8, 3.4))
    fig.patch.set_facecolor(COLORS["background"])
    ax.set_xlim(0, 5)
    ax.set_ylim(0, 1.8)
    ax.axis("off")
    levels = [0, 64, 128, 192, 255]
    for index, level in enumerate(levels):
        shade = level / 255
        ax.add_patch(Rectangle(
            (index + 0.08, 0.65), 0.84, 0.8,
            facecolor=(shade, shade, shade),
            edgecolor=COLORS["guide"], linewidth=1.4,
        ))
        ax.text(index + 0.5, 0.42, str(level), ha="center", va="center",
                fontsize=15, color=COLORS["ink"])
    ax.annotate("", xy=(4.65, 0.1), xytext=(0.35, 0.1),
                arrowprops={"arrowstyle": "->", "color": COLORS["small_step"], "linewidth": 1.8})
    ax.text(0.0, 0.12, "暗", ha="center", va="center", fontsize=12, color=COLORS["muted"])
    ax.text(5.0, 0.12, "亮", ha="center", va="center", fontsize=12, color=COLORS["muted"])
    fig.suptitle("灰度图：每个像素记录一个明暗值", x=0.065, y=0.95, ha="left",
                 fontsize=17, fontweight="bold")
    fig.text(0.065, 0.79, "常见 8 位表示 · 0 为黑，255 为白，中间数值对应不同程度的灰",
             color=COLORS["muted"], fontsize=11)
    fig.text(0.065, 0.04, "教学示意 · 每个大格子代表一个被放大的像素；这一行可写成数组 [0, 64, 128, 192, 255]。",
             color=COLORS["muted"], fontsize=10)
    fig.subplots_adjust(left=0.075, right=0.945, top=0.73, bottom=0.16)
    target = ROOT / "assets/images/grayscale-values.png"
    target.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(target, dpi=160, facecolor=fig.get_facecolor())
    plt.close(fig)
    print(f"Saved: {target}")


if __name__ == "__main__":
    main()
