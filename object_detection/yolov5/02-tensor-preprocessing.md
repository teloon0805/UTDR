# 张量与输入预处理

[← 目标检测笔记](../README.md) · [来源与版本](source.md) · [下一篇：with 与计时](03-with-and-profile.md)

## 什么是张量

在当前 PyTorch 学习中，可以把张量理解为按一定形状排列的数字，以及对这些数字进行计算的数据类型。

| 维数 | 示例或含义 | 形状示例 |
| --- | --- | --- |
| 0 | 一个数 | `()` |
| 1 | 一排数字 | `(3,)` |
| 2 | 行与列 | `(2, 3)` |
| 3 | 一张彩色图片，采用 CHW 排列 | `(3, H, W)` |
| 4 | 一批彩色图片，采用 BCHW 排列 | `(B, 3, H, W)` |

张量的维数与通道数不同：`len(im.shape) == 3` 判断有三个维度，不是判断有三个通道。

## 逐行阅读

上游代码：

```python
with dt[0]:
    im = torch.from_numpy(im).to(model.device)
    im = im.half() if model.fp16 else im.float()
    im /= 255
    if len(im.shape) == 3:
        im = im[None]
```

1. `torch.from_numpy(im)` 把 NumPy 数组转换为 PyTorch 张量，供 PyTorch 模型计算使用。转换本身不会改变形状或把像素归一化。
2. `.to(model.device)` 让数据位于模型所在的 CPU 或 GPU。张量也可以保存在 CPU，并非张量就一定在 GPU 上。
3. `.half()` 转成 `float16`，`.float()` 转成 `float32`；具体采用哪个由 `model.fp16` 决定。
4. `/= 255` 把像素从 `0～255` 缩放到 `0～1`。例如 `128 / 255 ≈ 0.502`。
5. 单张图若只有 CHW 三个维度，就在最前面增加大小为 1 的批次维度。

PyTorch 张量还支持自动求导，用于训练时计算梯度；当前检测推理通常不需要计算梯度。

## `unsqueeze(0)` 与 `im[None]`

对于这里的张量，以下两种写法等价：

```python
im = im.unsqueeze(0)
im = im[None]  # 另一种写法；实际使用时二选一
```

不要把上面两行连续执行来模拟同一次扩维，否则会增加两次维度。

`unsqueeze(0)` 的 `0` 是插入位置，新维度的大小固定为 1。`None` 出现在张量索引中时，表示在相应位置增加维度。

教学示例：

```python
import torch

x = torch.tensor([10, 20, 30])
y = x.unsqueeze(0)
z = x[None]

print(x.shape)  # torch.Size([3])
print(y.shape)  # torch.Size([1, 3])
print(z.shape)  # torch.Size([1, 3])
```

数值仍是 `10、20、30`，结果相当于外面多了一层括号：`[[10, 20, 30]]`。

图片对应的变化为：

```text
(3, H, W) → (1, 3, H, W)
             ↑
             这一批只有 1 张图片
```

`unsqueeze()` 返回新的张量视图，不会直接修改原变量的形状，所以需要接收返回值。输入已经是 `(B, 3, H, W)` 时，不再额外添加批次维度。

以上代码和尺寸用于讲解；本轮未在 YOLOv5 运行环境执行这个示例。
