"""用整数算术复核 YOLOv5s v7.0 第一层 Conv 的形状。"""

import argparse


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--side", type=int, default=640, help="正方形输入的边长（默认 640）")
    side = parser.parse_args().side

    kernel = 6       # 卷积核覆盖 6 x 6 个位置
    stride = 2       # 每次移动 2 个位置
    padding = 2      # 图像每侧各补 2 个位置
    padded_side = side + 2 * padding
    if padded_side < kernel:
        parser.error("边长至少为 2，才能在补边后容纳一个 6 x 6 卷积核")

    # 只算这个固定配置。64 的一半正好是 32，已经是 8 的倍数。
    nominal_channels = 64
    width_multiple = 0.50
    out_channels = int(nominal_channels * width_multiple)
    # 第一个完整窗口算 1 次，剩余空间里每走完一个步长再算 1 次。
    out_side = (padded_side - kernel) // stride + 1

    print("YOLOv5s v7.0 第一层 Conv | 形状手算练习")
    print(f"输出通道数 = {nominal_channels} x {width_multiple:.2f} = {out_channels}")
    print(f"输出边长 = ({side} + 2 x {padding} - {kernel}) // {stride} + 1 = {out_side}")
    print("// 表示整数除法，只计算能放下完整卷积核的位置。")
    print(f"输入形状 = [1, 3, {side}, {side}]")
    print(f"输出形状 = [1, {out_channels}, {out_side}, {out_side}]")
    print("形状依次表示图像数、通道数、高、宽。这里只算尺寸，没有执行模型前向计算。")


if __name__ == "__main__":
    main()
