# 给原图画框和文字：Annotator 与标签显示开关

[← 目标检测笔记](../README.md) · [上一组：标签写文件](10i-save-txt-save-conf-and-writing.md) · [当天记录](../../journal/2026/2026-12-07.md)

本轮沿用同一个框，把创建画图工具、准备文字与画框连起来。保持代码与具体数值，不要求每个表达式后停下来答题。

## 创建这张图片的画图工具

```python
annotator = Annotator(im0, line_width=line_thickness, example=str(names))
```

`Annotator` 是源码中定义的类，可以先把它理解为一类画图工具。调用它会创建一个对象，用变量 `annotator` 保存；这个对象负责给当前这张图片画框和文字。

- `im0`：当前原图。
- `line_width=line_thickness`：设置框线粗细；这一版命令行默认值为 3 像素。
- `example=str(names)`：把类别名称转成文字样例，供工具判断文字是否需要另一种绘制方式。本节先知道它与文字绘制有关。

这里创建工具，实际画框在后面的 `box_label` 调用中发生。

## 什么时候进入画框代码

```python
if save_img or save_crop or view_img:
    c = int(cls)
```

`or` 表示“或者”，三个条件中任意一个为 True，就进入这个缩进块：

| 变量 | 为 True 时的用途 |
| --- | --- |
| `save_img` | 保存带检测结果的图片或视频 |
| `save_crop` | 裁剪目标并另存 |
| `view_img` | 在窗口中显示结果 |

三个条件都为 False 时跳过这里。源码把 `save_crop` 也列入条件，本节按实际代码说明执行范围，裁剪的具体操作放到下一组。

## 类别编号变成类别名称

```python
c = int(cls)
```

`cls` 是当前框的类别编号，在检测结果里通常是张量中的一个数值。`int` 把它转成 Python 整数，例如类别值 0 转为整数 `0`。

假设类别表为：

```python
names = {0: 'person', 2: 'car'}
c = 0
name = names[c]
# name 为 'person'
```

`names[c]` 就是按编号查出类别名称。类别编号来自检测结果，名称表负责把它写成可读文字。

## 准备框旁边的文字

原代码：

```python
label = None if hide_labels else (names[c] if hide_conf else f'{names[c]} {conf:.2f}')
```

分成三种情况更容易读：

```python
if hide_labels:
    label = None
elif hide_conf:
    label = names[c]
else:
    label = f'{names[c]} {conf:.2f}'
```

`elif` 表示“前面的条件不满足时，再判断这个条件”。先判断是否隐藏全部文字，再判断是否只隐藏置信度。

沿用 `names[0]='person'`、`conf=0.92`：

| hide_labels | hide_conf | label 的值 | 图片上看到的内容 |
| --- | --- | --- | --- |
| False | False | `'person 0.92'` | 框和类别、置信度 |
| False | True | `'person'` | 框和类别 |
| True | False | `None` | 只有框 |
| True | True | `None` | 只有框 |

`None` 表示这里没有标签文字，不是字符串 `'None'`。源码仍然先画矩形，再根据是否有 label 决定是否绘制文字。

两个隐藏开关默认都是 False。命令行加 `--hide-conf` 时只隐藏图片上的置信度；加 `--hide-labels` 时隐藏全部标签文字。

### 两位小数的写法

```python
label = f'{names[c]} {conf:.2f}'
```

前缀 `f` 允许把花括号中的值放进字符串；中间的空格把类别名称和置信度隔开。`:.2f` 表示按保留小数点后两位的格式显示，例如 0.926 显示为 `0.93`，0.9 显示为 `0.90`。这是显示格式，没有改写 `conf` 变量。

`hide_conf` 控制图片上的置信度文字；上一节 `save_conf` 控制 `.txt` 文件是否增加置信度字段。两者可以独立设置。

## 真正画到图片上

```python
annotator.box_label(xyxy, label, color=colors(c, True))
```

`annotator.box_label(...)` 就是调用这个画图对象的“画一个框并配文字”功能。

- `xyxy`：原图像素坐标 `[512, 288, 768, 432]`，前两个数是左上角，后两个数是右下角。
- `label`：刚才准备的文字，比如 `'person 0.92'`，也可能是 `None`。
- `colors(c, True)`：按类别编号选择颜色；同一类别选取相同颜色。第二个参数 True 指按 B、G、R 的顺序返回颜色，用于 OpenCV 图像。

这一版本类别 0 的 BGR 颜色值为 `(56, 56, 255)`，是偏红色。初学时先记住该调用负责给框选颜色。

上一节文本保存使用比例形式的中心坐标与宽高；这里沿用还原到原图的两角像素坐标。这个框从原图 x=512、y=288 的位置画到 x=768、y=432，宽 256、高 144。

所有框处理完后：

```python
im0 = annotator.result()
```

取出画好框和文字的图片，供后面的窗口显示与图片、视频保存使用。

## 核对证据与下一步

2026-12-07 助手用合成类别值 0.0、置信度 0.92 和普通 Python 类别表实际核对四种显示开关组合、整数转换、0.926 与 0.9 的两位小数显示，以及三个输出条件的“或”关系。还从固定版源码提取 Colors 类，实际核对类别 0 的 RGB `(255, 56, 56)` 和 BGR `(56, 56, 255)`。

Annotator 的创建、先画矩形再按标签绘文字、result 返回图像数组等结论来自源码阅读。本轮没有实际绘图、保存图片、裁剪或运行模型。用户原始回复为“继续”，没有新的独立答题，理解状态待反馈。下一组继续 `imc`、`save_one_box` 与裁剪保存路径。

来源：[画图工具创建](https://github.com/ultralytics/yolov5/blob/915bbf294bb74c859f0b41f1c23bc395014ea679/detect.py#L149-L150)、[标签与画框调用](https://github.com/ultralytics/yolov5/blob/915bbf294bb74c859f0b41f1c23bc395014ea679/detect.py#L168-L176)、[Annotator 的实现](https://github.com/ultralytics/yolov5/blob/915bbf294bb74c859f0b41f1c23bc395014ea679/utils/plots.py#L71-L115)、[配色表](https://github.com/ultralytics/yolov5/blob/915bbf294bb74c859f0b41f1c23bc395014ea679/utils/plots.py#L34-L52)。[来源与许可说明](source.md)。

同日继续：回到主文件第 172–173 行，讲[imc 与目标裁剪](10k-imc-and-save-one-box.md)，并说明本轮及下一步的源码位置。
