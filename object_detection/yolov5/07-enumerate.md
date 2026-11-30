# enumerate 与 seen：图片序号和累计计数

[← 目标检测笔记](../README.md) · [来源与版本](source.md) · [上一篇：预测数据与形状](06-prediction-shape.md)

## 基本用法

`enumerate()` 是 Python 内置函数。遍历数据时，它每次提供一对值：`(序号, 当前元素)`，默认从 0 编号。

教学示例：

```python
animals = ["猫", "狗", "鱼"]

for i, animal in enumerate(animals):
    print(i, animal)
```

实际运行输出：

```text
0 猫
1 狗
2 鱼
```

`i, animal` 会把这一对值分别接收：`i` 得到序号，`animal` 得到元素。变量名可以自行选择。

`enumerate()` 返回一个迭代器，可以交给 `for` 逐次读取。若需要从 1 编号，使用 `enumerate(animals, start=1)`，对应输出为 `1 猫`、`2 狗`、`3 鱼`。

## 在 YOLOv5 中的含义

本版本上游 `detect.py` 的 NMS 后处理代码：

```python
for i, det in enumerate(pred):  # per image
    ...
```

这里的 `pred` 已经过 NMS，是按图片组织的列表。因此：

- `i`：当前图片在这一批输入中的序号，从 0 开始。
- `det`：当前图片的全部检测结果，形状通常为 `(n, 6)`，其中 n 是这张图片保留的框数。

例如这一批有两张图片：

```text
第一次：i = 0，det = 第一张图片的全部检测结果
第二次：i = 1，det = 第二张图片的全部检测结果
```

即使第一张图有 20 个框，这个外层循环也只为它执行一次。要逐个处理框，还需要在 `det` 内继续遍历。没有检测框的图片仍会得到一次外层迭代，此时 `det` 的形状为 `(0, 6)`。

对于这里的列表，可以将写法理解为：

```python
for i in range(len(pred)):
    det = pred[i]
    ...
```

`enumerate` 将编号和取元素放在一起，通常更直接。

## seen 用于累计处理数量

继续阅读同一个循环：

```python
seen = 0  # 从上游的多变量初始化语句中单独列出

for path, im, im0s, vid_cap, s in dataset:
    ...
    for i, det in enumerate(pred):
        seen += 1
        ...
```

`seen` 是累计计数器，每处理一张图片或一个视频帧就增加 1。它在数据集循环之前初始化，因此会跨批次累计；流输入时，一批有多路图片，就按实际处理的图片数量累加。

`seen += 1` 等价于 `seen = seen + 1`。即使当前图片没有检测框，仍会执行这一行。

| 变量 | 含义 |
| --- | --- |
| `i` | 当前图片在本批次中的序号；每次新的 `enumerate(pred)` 从 0 开始 |
| `seen` | 本次运行累计处理的图片或帧数量；初始化后持续累加 |
| `len(det)` | 当前图片保留下来的检测框数量 |

手算示例：三张图分别检测出 2、5、0 个框，处理完后 `seen=3`，框的总数为 7。这里的计数对象是图片或帧。

## 用 seen 计算平均耗时

上游 `detect.py` 在处理结束后计算：

```python
t = tuple(x.t / seen * 1E3 for x in dt)
```

`dt` 中的三个计时对象分别累计预处理、推理和 NMS 耗时，`x.t` 的单位是秒。每个累计耗时除以 `seen`，得到平均每张图的耗时；再乘 `1E3`，转换为毫秒。

例如处理 10 张图，累计模型推理耗时为 0.2 秒，则平均推理耗时为 `0.2 / 10 × 1000 = 20` 毫秒/图。数字为教学示例，没有运行模型测量。

[固定版本的初始化与计数](https://github.com/ultralytics/yolov5/blob/915bbf294bb74c859f0b41f1c23bc395014ea679/detect.py#L114-L137) · [平均耗时计算](https://github.com/ultralytics/yolov5/blob/915bbf294bb74c859f0b41f1c23bc395014ea679/detect.py#L207-L210)

## 核对与下一步

2026-11-30 已用 Python 运行上面的动物列表示例，核对默认从 0 编号与 `start=1` 的输出。YOLOv5 部分通过源码和 NMS 返回格式核对，没有运行模型检测。

学习者独立复述仍待核对。下一步继续阅读当前图片的 `im0` 如何取得，以及检测框怎样通过 `scale_boxes` 还原到原图坐标。

同日追加核对了 `seen` 的初始化、逐图累加和平均耗时用途；计数与耗时数字为手算示例。
