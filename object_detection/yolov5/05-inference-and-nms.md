# 模型推理与 NMS

[← 目标检测笔记](../README.md) · [来源与版本](source.md) · [下一篇：预测形状](06-prediction-shape.md)

## 推理代码块

上游代码：

```python
with dt[1]:
    visualize = increment_path(save_dir / Path(path).stem, mkdir=True) if visualize else False
    pred = model(im, augment=augment, visualize=visualize)
```

`dt[1]` 统计这整个代码块。`visualize` 开启时，代码创建保存特征图的目录；关闭时取 `False`。以单张图片 `data/images/bus.jpg` 为例：

```text
Path(path).stem              → bus
save_dir / Path(path).stem   → runs/detect/exp/bus（假设 save_dir 为 runs/detect/exp）
```

这里的 `/` 是路径拼接。`increment_path` 遇到已有路径时，会尝试 `bus2`、`bus3` 等名称；`mkdir=True` 创建目录。此处 `visualize` 从开关变成路径，用于保存中间层特征图。最终绘制检测框的代码在后面。

`model(im, ...)` 执行前向计算，生成候选框及分数。PyTorch 模型中，`augment=True` 会进行包含缩放、翻转的增强推理，多次计算后汇总预测，耗时也会增加。当前版本的可视化与增强推理存在不同执行路径，不能假设两者同时开启时都会按普通路径工作。

## NMS 为什么需要

上游代码：

```python
with dt[2]:
    pred = non_max_suppression(
        pred, conf_thres, iou_thres, classes, agnostic_nms, max_det=max_det
    )
```

模型可能为同一个目标给出多个相近的候选框。非极大值抑制（NMS）优先保留高分框，删除与它重叠过大的较低分框，再继续处理剩余候选框。

| 参数 | 含义 |
| --- | --- |
| `pred` | 模型预测结果 |
| `conf_thres` | 置信度阈值，过滤低分候选框 |
| `iou_thres` | NMS 的重叠阈值 |
| `classes` | 保留指定类别；`None` 表示不限类别 |
| `agnostic_nms` | 为 `False` 时各类别分别进行 NMS；为 `True` 时忽略类别 |
| `max_det` | 每张图片最多保留的检测框数，不能据此判断原始候选框数量 |

本项目对候选框计算最终类别置信度：

```text
最终置信度 = 目标存在分数 × 相应类别分数
```

默认每个候选框选择得分最高的类别，再按阈值和类别等条件筛选。

两个框的 IoU 计算为：

```text
IoU = 交集面积 / 并集面积
```

完全重合时为 1，没有面积交集时为 0。假设同类别框 A 得分 0.92、框 B 得分 0.85，两者 IoU 为 0.8，而阈值为 0.45，NMS 会优先保留 A 并抑制 B。这个规则也可能误抑制重叠的不同对象，需要在实际评价中检查。

NMS 后的 `pred` 是按图片组织的列表，每张图对应一个 `(n, 6)` 的张量：

```text
[左上角x, 左上角y, 右下角x, 右下角y, 最终置信度, 类别编号]
```

这里针对普通检测模型。坐标仍对应模型输入图像，后续再还原到原图。更完整的格式对照见[预测数据与形状](06-prediction-shape.md)。

## 可选的第二阶段分类器

上游当前注释掉的代码：

```python
# pred = utils.general.apply_classifier(pred, classifier_model, im, im0s)
```

因为有 `#`，当前不会执行。若准备好分类模型并启用，它会根据检测框从原图裁剪、调整目标区域，再交给另一个分类器，保留分类器与 YOLO 类别判断一致的检测。

该实现是核对并过滤结果，不是简单地用新类别覆盖原类别。本轮没有启用或运行第二阶段分类器。
