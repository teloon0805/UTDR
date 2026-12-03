# 保存路径、图像尺寸与绘图准备

[← 目标检测笔记](../README.md) · [来源与版本](source.md) · [上一篇：取得当前原图](08-source-image-and-frame.md)

## 这段代码准备什么

上游 `detect.py`：

```python
p = Path(p)
save_path = str(save_dir / p.name)
txt_path = str(save_dir / 'labels' / p.stem) + ('' if dataset.mode == 'image' else f'_{frame}')
s += '%gx%g ' % im.shape[2:]
gn = torch.tensor(im0.shape)[[1, 0, 1, 0]]
imc = im0.copy() if save_crop else im0
annotator = Annotator(im0, line_width=line_thickness, example=str(names))
```

这些操作准备保存位置、日志、标签坐标归一化需要的尺寸、裁剪图来源与绘图工具。

## 路径对象与图片保存路径

`Path` 来自 Python 的 `pathlib`。`p = Path(p)` 将路径转换为路径对象，方便提取名称与拼接目录。

教学示例：

```python
from pathlib import Path

p = Path("data/images/cat.jpg")
save_dir = Path("runs/detect/exp")

print(p.name)  # cat.jpg，带扩展名
print(p.stem)  # cat，不带扩展名
```

`save_dir / p.name` 用 `/` 拼接目录和文件名，`str(...)` 将路径对象变成字符串。示例得到的图片保存位置是 `runs/detect/exp/cat.jpg`，不是仍保存到输入目录。

这里用 `/` 展示目录层级，实际字符串的分隔符取决于操作系统。源码注释中的 `im.jpg` 是示意名称，实际文件名来自 `p.name`。

## 标签文件的路径主体

```python
txt_path = str(save_dir / 'labels' / p.stem) + ('' if dataset.mode == 'image' else f'_{frame}')
```

这行先拼接 `输出目录/labels/不带扩展名的文件名`，然后按输入模式追加帧标记：

- 图片模式：追加空字符串 `''`。
- 其他模式：追加下划线和帧标记，例如 `frame=12` 得到 `_12`。

上游写法为 `f'_{frame}'`，表示下划线后放入帧标记。

例如：

| 输入情况 | txt_path 的示意值 | 后续写入文件 |
| --- | --- | --- |
| `cat.jpg` 图片 | `runs/detect/exp/labels/cat` | `cat.txt` |
| `fish.mp4` 第 12 次对应帧 | `runs/detect/exp/labels/fish_12` | `fish_12.txt` |

`txt_path` 此时还没有 `.txt` 扩展名，后面写文件时再通过 `f'{txt_path}.txt'` 补上。视频不同帧使用不同标签文件名。

## 日志中的模型输入尺寸

```python
s += '%gx%g ' % im.shape[2:]
```

假设模型输入 `im.shape` 为 `(1, 3, 640, 640)`：

```text
索引位置：     0   1    2    3
含义：       批次 通道  高度  宽度
```

`im.shape[2:]` 从索引 2 取到末尾，得到 `(640, 640)`。两个 `%g` 分别填入高度与宽度，`x` 是中间的分隔字符，生成字符串 `"640x640 "`，再追加到日志 `s`。

这里记录模型输入尺寸。原图 `im0` 的尺寸可能不同。

## gn：按原图尺寸归一化框坐标

```python
gn = torch.tensor(im0.shape)[[1, 0, 1, 0]]
```

原图采用 HWC 排列。假设 `im0.shape = (720, 1280, 3)`：

```text
torch.tensor(im0.shape) → tensor([720, 1280, 3])
索引 [1, 0, 1, 0]       → tensor([1280, 720, 1280, 720])
                                 W    H     W    H
```

`gn` 保存除数 `[原图宽, 原图高, 原图宽, 原图高]`。后面先把检测框还原到原图坐标，再转成中心坐标与宽高，保存标签时除以 `gn`：

```text
[中心x, 中心y, 框宽, 框高] / [原图宽, 原图高, 原图宽, 原图高]
```

数值示例：

```text
[640, 360, 256, 144] / [1280, 720, 1280, 720]
    → [0.5, 0.5, 0.2, 0.2]
```

这是框坐标归一化；前面的 `im /= 255` 是图像像素值归一化，两者处理的数据不同。生成 `gn` 这一行只准备尺寸，实际除法在后面写标签时执行。

## imc：为裁剪保留图像

```python
imc = im0.copy() if save_crop else im0
```

开启 `save_crop` 时复制一份原图，用于之后的 `save_one_box(..., imc, ...)`，使目标裁剪使用绘框前的图像内容。

关闭时执行 `imc = im0`，两个变量引用同一个数组，不再额外复制图像。赋值和 `.copy()` 的区别在这里体现出来。

## Annotator：准备画框与标签

```python
annotator = Annotator(im0, line_width=line_thickness, example=str(names))
```

| 参数 | 用途 |
| --- | --- |
| `im0` | 要在其上绘制结果的原图 |
| `line_width=line_thickness` | 设置检测框线条粗细 |
| `example=str(names)` | 将类别名称转成文本，辅助判断非 ASCII 字符、绘制方式与字体需求 |

例如类别名称包含中文时，该版本会使用支持相应字符的绘制路径与字体。这里创建绘图对象，后续调用 `annotator.box_label(...)` 才添加具体检测框与标签。

## 来源与验证

上游实现见固定版本的 [detect.py](https://github.com/ultralytics/yolov5/blob/915bbf294bb74c859f0b41f1c23bc395014ea679/detect.py#L144-L176)、[Annotator](https://github.com/ultralytics/yolov5/blob/915bbf294bb74c859f0b41f1c23bc395014ea679/utils/plots.py#L71-L114) 和[坐标格式转换](https://github.com/ultralytics/yolov5/blob/915bbf294bb74c859f0b41f1c23bc395014ea679/utils/general.py#L750-L757)。

2026-12-03 已运行不加载模型的路径和 PyTorch 数值示例，核对 `.name`、`.stem`、标签主体、尺寸字符串、`gn` 与坐标归一化结果。路径层级展示采用 `/`，浮点结果显示到三位小数。未执行真实检测、标签写入、目标裁剪或绘框，数字是教学示例，学习者独立复述仍待核对。
