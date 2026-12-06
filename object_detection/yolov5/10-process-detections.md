# 还原检测框、统计类别与逐框保存结果

[← 目标检测笔记](../README.md) · [来源与版本](source.md) · [上一篇：保存与绘图准备](09-save-paths-and-annotation.md)

**2026-12-06 学习状态修正：** 学习者明确反馈本篇的大段讲解基本没看懂。本篇保留作源码参考，不能作为已掌握的证据。现在从[慢速重学第一小节](10a-rescale-boxes-slowly.md)重新开始，每轮只解释一个小知识点；其他疑问保留在[当天问题清单](../../journal/2026/2026-12-06.md)。

## 先确认 det 的格式

这里的 `det` 已经过 NMS，表示当前一张图片的检测结果，形状为 `(n, 6)`。每一行是一个检测框：

```text
[x1, y1, x2, y2, conf, cls]
 左上角   右下角  置信度 类别编号
```

进入本段时，前四个数对应模型输入图像的像素坐标。以下操作依次处理有无目标、坐标、类别统计、标签文本与可视化结果。

## 有框时再处理，并还原到原图坐标

上游代码：

```python
if len(det):
    det[:, :4] = scale_boxes(im.shape[2:], det[:, :4], im0.shape).round()
```

`len(det)` 是框数。大于 0 时条件成立，没有框则跳过这个代码块。

`det[:, :4]` 中，第一个 `:` 取全部行，`:4` 取索引 0～3 的四列，也就是所有框的两角坐标；置信度和类别列保持不变。

`scale_boxes` 接收模型输入的高宽、框坐标和原图形状。它去除 `letterbox` 填充带来的偏移、除以缩放比例，并裁限到原图范围。`.round()` 将坐标舍入到整数像素值。

教学例子：模型输入高宽 `(640, 640)`，原图形状 `(720, 1280, 3)`。原图缩放比例为 0.5，垂直方向上下各填充 140 像素。

```text
模型输入上的框：[256, 284, 384, 356]
去填充并还原后：[512, 288, 768, 432]
```

这里还原的是像素坐标；写标签时的比例归一化在后面进行。

## 按类别统计目标数量

```python
for c in det[:, 5].unique():
    n = (det[:, 5] == c).sum()
    s += f"{n} {names[int(c)]}{'s' * (n > 1)}, "
```

- `det[:, 5]` 取所有框的第六列，即类别编号。
- `.unique()` 去掉重复类别，循环遍历本图中出现过的类别。
- 与 `c` 比较会得到布尔值；`.sum()` 将匹配项计数。
- `names[int(c)]` 按类别整数编号查找名称。
- `'s' * (n > 1)` 在数量大于 1 时追加 `s`，否则追加空字符串。这只是简单的文本复数规则。

例如类别列为 `[0, 0, 2]`，名称映射为 `{0: 'person', 2: 'car'}`：

```text
c=0：匹配结果 [True, True, False]，n=2
c=2：匹配结果 [False, False, True]，n=1
日志追加：2 persons, 1 car,
```

这段只统计并拼接日志，不改变模型类别。

## 逐个检测框读取字段

```python
for *xyxy, conf, cls in reversed(det):
    ...
```

`reversed(det)` 从最后一行向第一行遍历，不改变单行字段的顺序。星号在赋值目标中收集剩余元素：

```text
一行：[512, 288, 768, 432, 0.92, 0]
xyxy 得到 [512, 288, 768, 432]
conf 得到 0.92
cls  得到 0
```

此前的 `for i, det in enumerate(pred)` 按图片遍历，这里按当前图片内的框遍历。

## 保存预测标签文本

```python
if save_txt:
    xywh = (xyxy2xywh(torch.tensor(xyxy).view(1, 4)) / gn).view(-1).tolist()
    line = (cls, *xywh, conf) if save_conf else (cls, *xywh)
    with open(f'{txt_path}.txt', 'a') as f:
        f.write(('%g ' * len(line)).rstrip() % line + '\n')
```

开启 `save_txt` 才执行写标签操作。`xywh` 这一行可拆为：

1. `torch.tensor(xyxy)`：将四个坐标组织为张量。
2. `.view(1, 4)`：变成一行四列，供坐标转换函数使用。
3. `xyxy2xywh(...)`：两角坐标转换为中心 x、中心 y、框宽、框高。
4. `/ gn`：分别除以原图宽、高、宽、高，得到比例坐标。
5. `.view(-1)`：展开成一维，长度由元素数量推导。
6. `.tolist()`：转换为 Python 列表。

沿用上例，原图宽 1280、高 720：

```text
两角坐标：[512, 288, 768, 432]
中心宽高：[640, 360, 256, 144]
除以 gn：[1280, 720, 1280, 720]
得到比例：[0.5, 0.5, 0.2, 0.2]
```

`line` 是将写入的一行数据，表达式中的 `*xywh` 把列表展开成四个独立字段：

```text
save_conf=False：(类别, 中心x比例, 中心y比例, 宽比例, 高比例)
save_conf=True ：在上述字段末尾再追加置信度
```

例如：

```text
不保存置信度：0 0.5 0.5 0.2 0.2
保存置信度：  0 0.5 0.5 0.2 0.2 0.92
```

这些是本次检测的预测结果记录，不是手工提供的真实标注。

## 一行数字怎样变成文本

```python
('%g ' * len(line)).rstrip() % line + '\n'
```

例如 `line` 有 5 个数：

```text
'%g ' * 5     → '%g %g %g %g %g '
.rstrip()    → '%g %g %g %g %g'，去掉末尾空白
% line       → 将五个数填入模板
+ '\n'      → 添加换行符
```

`open(..., 'a')` 以追加方式打开文件，`with` 管理关闭。每处理一个框写一行，同一张图中的多个目标保存在同一文件的多行里。

## 绘制检测框与文字

```python
if save_img or save_crop or view_img:
    c = int(cls)
    label = None if hide_labels else (names[c] if hide_conf else f'{names[c]} {conf:.2f}')
    annotator.box_label(xyxy, label, color=colors(c, True))
```

三个显示或保存开关只要有一个为真，就准备绘制。`c` 是当前框的整数类别编号。

| 开关 | label 的内容，示例类别 person、置信度 0.92 |
| --- | --- |
| `hide_labels=True` | `None`，只绘框，不加文字 |
| `hide_labels=False, hide_conf=True` | `person` |
| 两个隐藏开关均为 False | `person 0.92` |

`{conf:.2f}` 表示以小数点后两位显示置信度。`colors(c, True)` 按类别选择调色板颜色，`True` 要求返回 BGR 通道顺序。`box_label` 绘制矩形和可选文字；完整图片或视频的保存代码在后面。

## 裁剪目标图像

```python
if save_crop:
    save_one_box(xyxy, imc, file=save_dir / 'crops' / names[c] / f'{p.stem}.jpg', BGR=True)
```

开启裁剪时，从 `imc` 中按框区域提取目标并保存。此前开启 `save_crop` 时，`imc` 已复制绘框前的原图，避免把新画的检测框带入裁剪结果。

假设来源为 `street.jpg`、当前类别为 `person`，保存位置形如：

```text
runs/detect/exp/crops/person/street.jpg
```

`BGR=True` 让函数按这里的 BGR 图像处理裁剪通道。函数还会适度扩边、裁限图像范围，并在文件已存在时递增名称，例如 `street2.jpg`，用于区分同类的多个目标。

## 来源与验证状态

固定版本源码：[detect.py](https://github.com/ultralytics/yolov5/blob/915bbf294bb74c859f0b41f1c23bc395014ea679/detect.py#L151-L175)、[scale_boxes](https://github.com/ultralytics/yolov5/blob/915bbf294bb74c859f0b41f1c23bc395014ea679/utils/general.py#L827-L840)、[xyxy2xywh](https://github.com/ultralytics/yolov5/blob/915bbf294bb74c859f0b41f1c23bc395014ea679/utils/general.py#L750-L757)、[裁剪函数](https://github.com/ultralytics/yolov5/blob/915bbf294bb74c859f0b41f1c23bc395014ea679/utils/plots.py#L560-L575)。

2026-12-05 从源码提取纯坐标函数，使用人为构造的三个框核对了还原坐标、类别统计、逆序遍历、归一化、标签文本和文字隐藏开关。未加载模型、运行真实检测、创建检测标签文件或实际绘图裁剪。教学例子通过助手计算核对，学习者独立解释仍待确认。
