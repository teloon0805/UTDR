"""根据已保存的训练 CSV 生成海洋蓝曲线，不修改训练记录。"""

import csv
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties, findfont

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
from plot_parameter_loss import COLORS


def plot_results(result_dir):
    with (result_dir / "history.csv").open(encoding="utf-8") as file:
        rows = list(csv.DictReader(file))
    steps = [int(row["step"]) for row in rows]
    losses = [float(row["loss"]) for row in rows]
    accuracies = [100*float(row["accuracy"]) for row in rows]
    font = findfont(FontProperties(family=[
        "Microsoft YaHei", "Noto Sans CJK SC", "WenQuanYi Zen Hei", "Arial Unicode MS"
    ]))
    plt.rcParams.update({"font.family": FontProperties(fname=font).get_name(),
                         "text.color": COLORS["ink"], "axes.labelcolor": COLORS["muted"],
                         "xtick.color": COLORS["muted"], "ytick.color": COLORS["muted"],
                         "axes.unicode_minus": False})
    fig, axes = plt.subplots(1, 2, figsize=(10.8, 4.8))
    fig.patch.set_facecolor(COLORS["background"])
    axes[0].plot(steps, losses, color=COLORS["small_step"], linewidth=2.2)
    axes[0].scatter([steps[0], steps[-1]], [losses[0], losses[-1]], color=COLORS["ink"], s=28, zorder=4)
    axes[0].set_title("四个训练点的平均损失", loc="left", fontsize=14, fontweight="bold", pad=14)
    axes[0].set_ylabel("二分类交叉熵损失", labelpad=8)
    axes[0].set_ylim(bottom=0)
    axes[0].text(0.03, 0.08, f"{losses[0]:.4f} → {losses[-1]:.4f}",
                 transform=axes[0].transAxes, color=COLORS["small_step"], fontsize=11)
    axes[1].plot(steps, accuracies, color=COLORS["large_step"], linewidth=2.2)
    axes[1].set_title("四个训练点的分类准确率", loc="left", fontsize=14, fontweight="bold", pad=14)
    axes[1].set_ylabel("准确率（%）", labelpad=8)
    axes[1].set_ylim(0, 105)
    axes[1].set_yticks([0, 25, 50, 75, 100])
    for ax in axes:
        ax.set_facecolor(COLORS["background"])
        ax.set_xlabel("参数更新次数", labelpad=8)
        ax.set_xlim(steps[0], steps[-1])
        ax.grid(axis="y", color=COLORS["grid"], linewidth=0.7)
        ax.set_axisbelow(True)
        ax.spines[["top", "right"]].set_visible(False)
        ax.spines[["bottom", "left"]].set_color(COLORS["guide"])
        ax.tick_params(length=0, pad=6)
    fig.suptitle("第一次教学训练：查看损失与分类结果", x=0.06, y=0.96, ha="left",
                 fontsize=16, fontweight="bold")
    fig.text(0.06, 0.86, "手工参数初始化 · CPU · 同一批 4 个样本，每次执行一次参数更新。",
             fontsize=11, color=COLORS["muted"])
    fig.text(0.06, 0.035, "实际运行记录 · 初始化已能分对这四个点；图中没有验证集、测试集或新样本评价。",
             fontsize=10, color=COLORS["muted"])
    fig.subplots_adjust(left=0.08, right=0.97, top=0.74, bottom=0.20, wspace=0.26)
    fig.savefig(result_dir / "training-curves.png", dpi=160, facecolor=fig.get_facecolor())
    plt.close(fig)


if __name__ == "__main__":
    plot_results(Path(__file__).resolve().parent / "results")
