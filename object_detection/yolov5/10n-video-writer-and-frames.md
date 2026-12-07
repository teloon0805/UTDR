# 按源码继续：准备视频文件并逐帧写入

[← 目标检测笔记](../README.md) · [上一组：图片保存](10m-save-image-and-output-mode.md) · [当天记录](../../journal/2026/2026-12-07.md)

本组继续固定版 detect.py 第 190–202 行，位于 save_img 为 True、输入为视频或流的分支里。沿用宽 1280、高 720 的画面，教学示例设为每秒 30 帧。下一组为第 204 行起的时间与结果日志。

## 先理解两个列表

第 110 行提前准备了：

```python
vid_path, vid_writer = [None] * bs, [None] * bs
```

| 变量 | 记录什么 |
| --- | --- |
| vid_path[i] | 第 i 路输入上一次使用的保存路径，用于判断是否切换视频 |
| vid_writer[i] | 第 i 路输入的视频写入对象，负责接收后续帧 |

i 是当前输入在批次中的位置。单路视频的例子中通常一直为 0，每处理一帧仍使用第 0 个对象。最开始这个位置为 None，表示尚未创建视频写入对象。

## 保存路径变了，才重新准备

```python
if vid_path[i] != save_path:
    vid_path[i] = save_path
    if isinstance(vid_writer[i], cv2.VideoWriter):
        vid_writer[i].release()
```

`!=` 表示不相等。第一次旧值是 None，当前保存路径是 runs/detect/exp/traffic.avi，两者不同，就进入初始化。

第二行记住当前路径。同一视频的下一帧使用相同路径，因此跳过重新准备；切换到另一个视频时，再进入这里。

`isinstance(对象, 类型)` 检查对象是不是指定类型。若这个位置已有 VideoWriter 对象，就调用 release 关闭旧写入对象，再为新视频准备。[OpenCV VideoWriter 说明](https://docs.opencv.org/4.13.0/dd/d9e/classcv_1_1VideoWriter.html)。

这里使用的路径记录发生在后面的 .mp4 后缀转换之前；每帧 save_path 又会由第 145 行重新拼出。阅读时按这份代码实际赋值顺序理解。

## 取得帧率与画面大小

```python
if vid_cap:
    fps = vid_cap.get(cv2.CAP_PROP_FPS)
    w = int(vid_cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    h = int(vid_cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
else:
    fps, w, h = 30, im0.shape[1], im0.shape[0]
```

vid_cap 是视频读取对象。前一个分支向它查询原视频的帧率、宽、高。int 把读出的宽高数值转成整数，例如 1280.0 变成 1280。

| 示例变量 | 数值 | 含义 |
| --- | --- | --- |
| fps | 30 | 输出视频每秒播放 30 帧 |
| w | 1280 | 每帧宽 1280 像素 |
| h | 720 | 每帧高 720 像素 |

摄像头或网络流在这里没有 vid_cap 时，代码使用固定 fps=30，并从当前 im0 取宽高。shape 为高、宽、通道，因此位置 1 取宽、位置 0 取高。

fps 描述输出视频的播放设置；模型实际处理速度会在后面的计时日志中统计。例如按 30 fps 写入 90 帧，对应名义播放时长 90/30=3 秒。

## 将输出文件名改为 mp4

```python
save_path = str(Path(save_path).with_suffix('.mp4'))
```

with_suffix 修改路径后缀。例如：

```text
runs/detect/exp/traffic.avi
             ↓
runs/detect/exp/traffic.mp4
```

它生成新的输出路径，原输入视频文件仍由前面的读取器读取。

## 创建视频写入对象

```python
vid_writer[i] = cv2.VideoWriter(
    save_path,
    cv2.VideoWriter_fourcc(*'mp4v'),
    fps,
    (w, h)
)
```

可以把 VideoWriter 理解为“接收一张张画面，并把它们写入指定视频文件的工具”。调用它创建一个对象，放入 vid_writer[i]。

| 参数 | 在本例中的用途 |
| --- | --- |
| save_path | 输出 traffic.mp4 的保存路径 |
| VideoWriter_fourcc(...) | 将 mp4v 四字符标记转换为编码参数 |
| fps | 输出播放帧率 30 |
| (w, h) | 每帧宽、高，即 (1280, 720) |

这些是 VideoWriter 的创建参数。后面传入的帧应与创建时指定的尺寸匹配。[OpenCV VideoWriter 参数与 write 说明](https://docs.opencv.org/4.13.0/dd/d9e/classcv_1_1VideoWriter.html)。

这里的星号延续前面的展开用法：

```python
cv2.VideoWriter_fourcc(*'mp4v')
# 相当于：
cv2.VideoWriter_fourcc('m', 'p', '4', 'v')
```

把字符串的四个字符分别传给函数，得到表示编码方式的参数。本轮先理解它负责选择视频编码方式。

## 每处理一帧，就写一帧

```python
vid_writer[i].write(im0)
```

把当前已经画好框和文字的 im0 交给写入对象。再次处理下一帧时，再调用一次，将后续画面接着写入视频。

注意源码第 202 行的缩进：write 位于“路径是否变化”的判断之外，仍在视频保存分支内。因此：

| 处理到哪里 | 准备视频写入对象 | 写入当前帧 |
| --- | --- | --- |
| 视频 A 的第一帧 | 创建 A 的对象 | 写 A 的第一帧 |
| 视频 A 的第二帧 | 复用 A 的对象 | 写 A 的第二帧 |
| 换到视频 B 的第一帧 | 关闭旧对象，创建 B 的对象 | 写 B 的第一帧 |

准备工作按保存路径变化执行，写入工作按帧执行。

## 实际核对与学习状态

2026-12-07 助手提取固定源码第 190–202 行，用记录调用的对象替代 VideoWriter、视频读取器和 fourcc 转换：

- 对 traffic.avi 的两帧 A1、A2，只创建一个输出到 traffic.mp4 的对象，按顺序收到两帧。
- 切换 next.avi 的 B1 后，旧对象记录 release=True，新对象写入 next.mp4。
- 在没有 vid_cap 的两帧流模拟中，使用 fps=30、尺寸 (1280,720)，只创建一个对象并收到 S1、S2。
- fourcc 替身收到四个字符 m、p、4、v，核对的是 Python 参数展开，没有实际编码。

模拟中的视频元信息是人工提供的 30.0、1280.0、720.0，没有读取真实视频。没有导入真实 OpenCV、创建视频文件、调用编码器或运行模型。上一组记录的默认 Python/OpenCV 与 NumPy 兼容问题仍保留，实际写视频待验证。

用户原始回复为“继续”，没有新的独立答题。下一组回到主文件第 204–212 行的时间与结果日志。

来源：[固定版视频保存代码](https://github.com/ultralytics/yolov5/blob/915bbf294bb74c859f0b41f1c23bc395014ea679/detect.py#L189-L202)、[两个列表的初始化](https://github.com/ultralytics/yolov5/blob/915bbf294bb74c859f0b41f1c23bc395014ea679/detect.py#L110)、[每帧保存路径](https://github.com/ultralytics/yolov5/blob/915bbf294bb74c859f0b41f1c23bc395014ea679/detect.py#L145)。[来源与许可说明](source.md)。OpenCV 4.x 官方页面本次重定向至 4.13.0，用于核对接口，不代表本地已实际运行。

同日继续：第 204–212 行的[耗时统计与结果日志](10o-timing-and-result-logs.md)。
