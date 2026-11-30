# 按输入类型取得路径、原图与帧标记

[← 目标检测笔记](../README.md) · [来源与版本](source.md) · [上一篇：按图遍历与计数](07-enumerate.md)

## 这一段的作用

上游 `detect.py` 在逐图处理预测结果时，统一取得当前图片的来源 `p`、用于绘制的原图副本 `im0` 和帧标记 `frame`：

```python
if webcam:  # batch_size >= 1
    p, im0, frame = path[i], im0s[i].copy(), dataset.count
    s += f'{i}: '
else:
    p, im0, frame = path, im0s.copy(), getattr(dataset, 'frame', 0)
```

这里使用多变量赋值，右侧三个值分别赋给左侧三个变量。

## webcam 分支：摄像头与视频流

本版本的 `webcam` 包括摄像头编号、流来源列表文本文件，以及符合判断条件的视频流 URL。它决定是否使用 `LoadStreams`，不只是“是否连接了网络摄像头”。普通视频文件通常走另一分支。

`LoadStreams` 一次可以提供多路图像，即使只有一路，也按列表或批次结构组织：

```text
path  = [来源0, 来源1, ...]
im0s  = [原图0, 原图1, ...]
```

因此当前图片的处理是：

```python
p = path[i]
im0 = im0s[i].copy()
frame = dataset.count
```

- `path[i]`：当前第 i 路输入的来源名称。
- `im0s[i]`：当前第 i 路输入的原图。
- `.copy()`：复制图像数据，后续在副本上绘框，保留加载器返回的原图数据。
- `dataset.count`：流加载器的当前迭代计数，用作帧标记；多路流同次迭代共用这个计数。它不保证等于摄像头原始视频的真实帧编号。

`# batch_size >= 1` 是注释，说明一批至少有一路图像，既可能一路，也可能多路。

## s 中的格式化字符串

```python
s += f'{i}: '
```

`f'...'` 可以把花括号里的变量值放入字符串；`+=` 在这里表示追加字符串。

例如 `i=1` 时，`f'{i}: '` 得到 `"1: "`。这一行把输入路序号和冒号追加到日志字符串 `s`，方便区分不同来源的检测日志。

## else 分支：普通图片、视频文件等

普通图片或视频文件通过 `LoadImages` 加载，一次提供一张图片或一个视频帧。截图输入也会进入这个分支，但使用另外的加载器。

```python
p = path
im0 = im0s.copy()
frame = getattr(dataset, 'frame', 0)
```

这里 `path` 是当前文件路径或截图标识，`im0s` 是当前单张原图数组，所以直接使用。

`getattr(对象, 属性名, 默认值)` 用于读取属性。对于这一句：

```python
getattr(dataset, 'frame', 0)
```

如果 `dataset` 有 `frame` 属性，就返回 `dataset.frame`；没有这个属性，就返回默认值 `0`。

例如属性值为 12 时取到 12，属性不存在时取到 0。视频文件加载器会更新 `frame`，只含图片时可使用默认值；截图加载器也维护自己的 `frame`。

## 得到这三个变量后做什么

| 变量 | 后续用途 |
| --- | --- |
| `p` | 提取文件名，生成图片或标签保存路径 |
| `im0` | 作为绘制检测框、显示和保存的图像 |
| `frame` | 视频或流的标签文件命名中附加帧标记，区分不同次处理 |

这段代码本身不进行坐标还原或绘框；它准备好当前图片的信息，供后续步骤使用。

## 来源与验证状态

本次通过[固定版本的 detect.py](https://github.com/ultralytics/yolov5/blob/915bbf294bb74c859f0b41f1c23bc395014ea679/detect.py#L138-L145) 和[数据加载器](https://github.com/ultralytics/yolov5/blob/915bbf294bb74c859f0b41f1c23bc395014ea679/utils/dataloaders.py#L189-L419)核对。未运行实际图片、视频或摄像头检测；格式化字符串和默认值数字是教学示例，学习者复述仍待核对。
