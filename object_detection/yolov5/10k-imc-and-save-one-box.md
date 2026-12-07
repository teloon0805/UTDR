# 按源码继续：保留原图副本并裁剪目标

[← 目标检测笔记](../README.md) · [上一组：Annotator 与画框](10j-annotator-box-and-label.md) · [当天记录](../../journal/2026/2026-12-07.md)

## 当前阅读位置

用户本轮询问：“继续，是按照代码文件讲的吗？”

主线来自本地 Ultralytics YOLOv5 v7.0 的 `detect.py`，按图片处理流程继续。为便于理解，关联语句会合并讲：上一组把第 150 行创建 Annotator 与第 168–171 行使用放在一起，并提前说明了第 176 行取出结果。

本轮回到第 172–173 行裁剪，联系第 149 行的原图副本。需要解释函数行为时，进入辅助文件核对，再回到主文件。后续讲解同时标出当前代码位置和下一步位置。

| 文件与行号 | 这一段做什么 |
| --- | --- |
| `detect.py:149` | 提前准备裁剪用的原图副本 |
| `detect.py:172–173` | 按当前框裁剪并保存 |
| `utils/plots.py:560–575` | save_one_box 的实际实现 |
| 下一段 `detect.py:176–183` | 取出画好的图，按需要在窗口显示 |

## 先保留一份原图

```python
imc = im0.copy() if save_crop else im0
```

拆开读：

```python
if save_crop:
    imc = im0.copy()
else:
    imc = im0
```

`im0` 是原图，`imc` 是后面交给裁剪函数的图像变量。`save_crop=True` 时，`.copy()` 创建一份独立的图像数据。

接下来 Annotator 会在结果图上绘制框和文字。提前保留副本，可以让裁剪操作从没有这些绘制内容的图片中取出目标。

`imc = im0` 只是让两个变量指向同一份图像数据，不会复制。源码在不需要裁剪时采用这种写法，省去一份副本；需要裁剪时才调用 `.copy()`。

## 按每个框裁剪

第 172–173 行，换行排版便于阅读：

```python
if save_crop:
    save_one_box(
        xyxy,
        imc,
        file=save_dir / 'crops' / names[c] / f'{p.stem}.jpg',
        BGR=True
    )
```

`save_crop` 为 True 时，针对当前循环中的这个检测框调用一次函数。

| 参数 | 作用 |
| --- | --- |
| `xyxy` | 指定要裁剪区域的两角坐标 |
| `imc` | 从这张图里取出目标区域 |
| `file=...` | 指定小图片的保存路径 |
| `BGR=True` | 说明当前图像颜色通道按 B、G、R 排列 |

函数会把框附近的区域取出来并保存为小图片。它还会返回裁剪数组，这里主代码没有接收返回值，主要使用保存文件的效果。

## 用同一个框理解裁剪范围

```python
xyxy = [512, 288, 768, 432]
```

在原图宽 1280、高 720 的例子中，从左上角 `(512, 288)` 到右下角 `(768, 432)`，框宽 `768-512=256`、高 `432-288=144`。

单纯按这个框取数组区域，可以写成：

```python
crop = imc[288:432, 512:768]
```

图片数组先按行、再按列取值，也就是先 y 范围、再 x 范围。冒号范围包含起点、不包含终点，因此结果为高 144、宽 256。通道这一维没有指定，三个通道都会保留。

### 固定版本的函数会稍微扩框

```python
def save_one_box(xyxy, im, file=Path('im.jpg'),
                 gain=1.02, pad=10, square=False, BGR=False, save=True):
    # 其余实现见上游来源链接
    pass
```

上面只展示函数参数和默认值，`pass` 是省略函数体的教学占位，不代表上游函数没有实现。

函数内部默认把宽高分别乘 1.02，再各增加 10 像素，并将超出原图的坐标限制到图像范围。对浮点形式的这个例子，转成整数后实际范围为 `[504, 281, 775, 438]`，返回裁剪数组高 157、宽 271。

所以“框宽 256、高 144”描述的是检测框本身。这个版本默认保存的小图会带一点周围区域。初次阅读先理解裁剪用途，扩边算法不作为本轮必记公式。

## 保存到哪个位置

```python
file = save_dir / 'crops' / names[c] / f'{p.stem}.jpg'
```

假设 `save_dir` 是 `runs/detect/exp`，原图文件名为 `cat.jpg`，当前类别 `names[c]` 为 `person`，拼出的路径是：

```text
runs/detect/exp/crops/person/cat.jpg
```

含义是：本次结果目录 → crops 裁剪目录 → person 类别目录 → 小图片文件名。原图叫什么和检测出什么类别可以不同，这里 cat 是文件名、person 是当前框的类别。

同一张图中有多个同类目标时，会请求相同基础路径。函数内部调用 `increment_path` 避免覆盖已有文件，例如已有 `cat.jpg` 时再使用 `cat2.jpg`，后续按可用名称继续编号。

## 实际核对与学习状态

2026-12-07 助手从固定源码提取 save_one_box、xyxy2xywh、xywh2xyxy 和 clip_boxes，在高 720、宽 1280 的合成 NumPy 数组上实际运行：

- `.copy()` 创建独立数组；修改 im0 的一个像素后，imc 对应像素仍保持原值。
- 传入 `gain=1.0, pad=0, BGR=True, save=False`，返回形状 `(144, 256, 3)`。
- 使用默认扩边参数并传入 `save=False`，返回形状 `(157, 271, 3)`，整数边界为 `[504, 281, 775, 438]`。
- 用 Path 实际核对示例路径拼接。重名编号来自源码阅读，没有创建重名图像文件作实验。

这次实际执行了合成数组的内存裁剪，没有加载真实图片、写出图片文件、运行模型或完成独立检测实验。没有新的学习者作答，不据“继续”推断已经掌握。下一段回到主文件第 176–183 行：取出结果并显示。

来源：[原图副本](https://github.com/ultralytics/yolov5/blob/915bbf294bb74c859f0b41f1c23bc395014ea679/detect.py#L149)、[裁剪调用](https://github.com/ultralytics/yolov5/blob/915bbf294bb74c859f0b41f1c23bc395014ea679/detect.py#L172-L173)、[save_one_box 实现](https://github.com/ultralytics/yolov5/blob/915bbf294bb74c859f0b41f1c23bc395014ea679/utils/plots.py#L560-L575)、[重名路径编号](https://github.com/ultralytics/yolov5/blob/915bbf294bb74c859f0b41f1c23bc395014ea679/utils/general.py#L1092-L1116)。[来源与许可说明](source.md)。

同日继续：进入主文件第 176–183 行，讲[取出结果与窗口显示](10l-result-and-window-display.md)。
