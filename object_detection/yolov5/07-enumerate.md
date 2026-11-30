# enumerate：同时取得序号和元素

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

## 核对与下一步

2026-11-30 已用 Python 运行上面的动物列表示例，核对默认从 0 编号与 `start=1` 的输出。YOLOv5 部分通过源码和 NMS 返回格式核对，没有运行模型检测。

学习者独立复述仍待核对。下一步继续阅读当前图片的 `im0` 如何取得，以及检测框怎样通过 `scale_boxes` 还原到原图坐标。
