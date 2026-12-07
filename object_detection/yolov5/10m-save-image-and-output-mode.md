# 按源码继续：保存结果图片与判断输入类型

[← 目标检测笔记](../README.md) · [上一组：窗口显示](10l-result-and-window-display.md) · [当天记录](../../journal/2026/2026-12-07.md)

## 当前源码位置

本组阅读固定版 detect.py 第 185–189 行，讲清保存开关、图片与视频分支，以及 imwrite 的两个参数。下一组继续第 190–202 行的视频写入。

```python
if save_img:
    if dataset.mode == 'image':
        cv2.imwrite(save_path, im0)
```

这三行保留原来的判断和调用。源码紧接着的 else 对应视频或流，其内部稍后展开。

## save_img 控制是否保存整图或视频结果

对应开头的 `if save_img:`。

save_img 为 True 时，进入保存结果的这一组代码。虽然变量名里有 img，它也控制后面的结果视频保存。

这个值在第 82 行已经计算好：

```python
save_img = not nosave and not source.endswith('.txt')
```

- nosave 表示是否关闭结果图片、视频保存；它默认 False，因此普通输入默认允许保存。
- `source.endswith('.txt')` 检查输入来源文字是否以 .txt 结尾，这一版对此类来源不进入整图、视频保存。
- not 表示取反，and 要求两边都为 True。

| 人工输入 | save_img 的计算结果 |
| --- | --- |
| nosave=False，source='cat.jpg' | True |
| nosave=True，source='cat.jpg' | False |
| nosave=False，source='sources.txt' | False |

命令行 `--nosave` 会将 nosave 设为 True，关闭本段的整图、视频保存。

## dataset.mode 记录当前输入类型

对应第二层的 `if dataset.mode == 'image':`。

dataset 是前面创建的数据加载器对象，它的 mode 记录当前输入类型。两个等号用于比较是否相等：这里检查它是否等于字符串 'image'。

| mode | 在当前程序中代表什么 | 保存方向 |
| --- | --- | --- |
| 'image' | 普通图片 | 当前分支写出一张图片 |
| 'video' | 视频文件 | 后面的 else 连续写视频帧 |
| 'stream' | 摄像头、网络流等连续画面 | 后面的 else 连续写视频帧 |

这些值来自加载器代码；不是根据图中有没有人、车等目标决定的。这里的判断与前面 `if len(det)` 的“是否检测到框”用途不同。

## imwrite 把处理后的图像写到文件

```python
cv2.imwrite(save_path, im0)
```

两个参数分别提供保存路径与图像数据。im0 是第 176 行取出的处理后图像，包含前面画上的框和文字。

例如：

```python
save_path = 'runs/detect/exp/cat.jpg'
cv2.imwrite(save_path, im0)
```

它把当前结果图像保存到这个文件。imwrite 根据文件名后缀选择图像格式，例如 .jpg 对应 JPEG、.png 对应 PNG。[OpenCV imwrite 官方说明](https://docs.opencv.org/4.13.0/d4/da8/group__imgcodecs.html)。

保存路径在第 145 行拼好：

```python
save_path = str(save_dir / p.name)
```

假设 save_dir 是 runs/detect/exp，原图 p 是 cat.jpg，就得到 runs/detect/exp/cat.jpg。

原图宽 1280、高 720 时，这里传入处理后的 im0 仍是这个尺寸的图像数组；前面送入模型的 im 用于推理，这一步选用的变量明确是 im0。

## 和上一节的窗口显示连起来

| 操作 | 对应调用 | 对应控制变量 |
| --- | --- | --- |
| 在窗口显示图像 | cv2.imshow | view_img |
| 保存整张结果图片到文件 | cv2.imwrite | save_img，同时 mode='image' |

因此普通图片输入时，可以只保存文件，也可以同时显示和保存。两个判断分别执行。后面的视频分支则需要把一帧帧结果连续写入同一个视频，下一组继续读它的初始化与写入逻辑。

## 核对证据与状态

2026-12-07 助手用普通 Python 人工输入实际核对 save_img 的三种计算结果和 Path 拼接。另提取第 186–188 行，用记录调用的替身代替 imwrite：save_img=True 且 mode='image' 时调用一次，路径正确，传入对象就是 im0；关闭开关时不调用；video、stream 不进入这三行中的图片写出分支。

模拟仅覆盖图片分支，不表示视频或流没有后续保存。没有调用真实 OpenCV，没有创建图像文件或运行模型。上一组发现的默认 Python/OpenCV 与 NumPy 兼容问题仍保留待处理，本轮没有再次导入或改动环境。

用户原始回复为“继续”，没有新的独立答题，不据此推断已掌握。下一组为 detect.py 第 190–202 行：视频写入对象、帧率、尺寸与逐帧写入。

来源：[固定版保存分支](https://github.com/ultralytics/yolov5/blob/915bbf294bb74c859f0b41f1c23bc395014ea679/detect.py#L185-L202)、[save_img 的计算](https://github.com/ultralytics/yolov5/blob/915bbf294bb74c859f0b41f1c23bc395014ea679/detect.py#L82)、[保存路径](https://github.com/ultralytics/yolov5/blob/915bbf294bb74c859f0b41f1c23bc395014ea679/detect.py#L145)、[加载器模式](https://github.com/ultralytics/yolov5/blob/915bbf294bb74c859f0b41f1c23bc395014ea679/utils/dataloaders.py#L248-L343)、[nosave 命令行选项](https://github.com/ultralytics/yolov5/blob/915bbf294bb74c859f0b41f1c23bc395014ea679/detect.py#L231)。[来源与许可说明](source.md)。OpenCV 4.x 官方页面本次重定向至 4.13.0，用于核对接口含义，不代表本地已成功调用。

同日继续：第 190–202 行的[视频准备与逐帧写入](10n-video-writer-and-frames.md)。
