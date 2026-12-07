# 按源码继续：耗时统计与结果日志

[← 目标检测笔记](../README.md) · [上一组：视频保存](10n-video-writer-and-frames.md) · [当天记录](../../journal/2026/2026-12-07.md)

本组为固定版 detect.py 第 204–212 行。下面的毫秒数、图像数量和标签文件路径都是人工教学输入，不是实际模型测速或检测结果。下一组从第 213–214 行的可选权重整理进入命令行参数解析。

## 本轮推理耗时

```python
LOGGER.info(f"{s}{'' if len(det) else '(no detections), '}{dt[1].dt * 1E3:.1f}ms")
```

LOGGER.info 输出一条运行日志，通常在终端显示。大括号中的几部分按顺序拼起来：

| 部分 | 含义 |
| --- | --- |
| s | 前面已经拼好的尺寸、类别数量等文字 |
| `'' if len(det) else '(no detections), '` | det 有框时不加文字，空时补上“没有检测结果” |
| dt[1].dt | 最近一次推理计时代码块的耗时，单位秒 |
| `* 1E3` | 1E3=1000，把秒转换为毫秒 |
| `:.1f` | 按小数点后一位显示 |
| ms | 毫秒单位文字 |

例如最近一次耗时 0.020 秒，换算为 20.0 毫秒。人工检测示例得到：

```text
640x640 1 person, 20.0ms
```

det 为空、尺寸文字相同时，可以显示：

```text
640x640 (no detections), 20.0ms
```

### 注意这一行的缩进范围

第 205 行位于每轮数据加载的外层循环内、逐图片处理的内层循环之后。普通单路输入通常一轮一张图或一帧；多路输入时一轮包含一个批次，dt[1].dt 是本轮整个推理计时代码块的时间。

原式中的 det 在此时保留内层循环最后一个元素的值，因此“no detections”这一条件检查的是最后一个 det，不应将它扩大解释为整批所有图片都没有框。这里按固定源码说明行为。

## .dt 与 .t：最近一次和累计值

辅助类 Profile 在退出 with 时执行：

```python
self.dt = self.time() - self.start
self.t += self.dt
```

.dt 保存最近一次耗时，.t 把每次耗时累加起来。例如连续三次推理分别为 10、15、20 毫秒，最后 .dt 为 20 毫秒、.t 为 45 毫秒。

| 计时对象 | 覆盖的代码块 |
| --- | --- |
| dt[0] | 张量转换、归一化等输入预处理 |
| dt[1] | 模型推理代码块 |
| dt[2] | NMS 后处理代码块 |

## 全部处理完，计算平均每张图耗时

```python
t = tuple(x.t / seen * 1E3 for x in dt)
```

这一行在外层循环结束后执行。seen 累计处理过的图像数，视频中处理过的一帧也计一次；它不按检测框数量计数。

逐个取 dt 中的对象，将累计秒数除以 seen，再乘 1000，最后把三个平均值放进一个元组。等价展开为：

```python
t = (
    dt[0].t / seen * 1000,
    dt[1].t / seen * 1000,
    dt[2].t / seen * 1000
)
```

人工例子设 seen=3：

| 阶段 | 累计时间 | 除以 3 后的平均每图时间 |
| --- | --- | --- |
| 预处理 | 6 毫秒，即 0.006 秒 | 2 毫秒 |
| 推理 | 45 毫秒，即 0.045 秒 | 15 毫秒 |
| NMS | 9 毫秒，即 0.009 秒 | 3 毫秒 |

得到 t 约为 (2.0,15.0,3.0)。最近一次推理是 20 毫秒，平均推理是 15 毫秒，两个值回答不同问题。

注意点号：dt[1].t 是计时对象里的累计秒数；等号左边单独的变量 t，是这里整理出来的三个平均毫秒值。

## 打印三个平均值

```python
LOGGER.info(f'Speed: %.1fms pre-process, %.1fms inference, %.1fms NMS per image at shape {(1, 3, *imgsz)}' % t)
```

三个 %.1f 位置按顺序填入 t 中的三个数字，均显示一位小数。本例设置 imgsz=(640,640)，输出为：

```text
Speed: 2.0ms pre-process, 15.0ms inference, 3.0ms NMS per image at shape (1, 3, 640, 640)
```

这里的 shape 是源码按 (1,3,*imgsz) 拼出的日志标注，第一个 1 是写定的值；不能据此推断多路输入实际批次始终为 1，真实张量形状应看 im.shape。

三个时间按各自 with 块统计，程序的总耗时还包含数据读取、画框、显示、保存等步骤。

## 提示保存位置与标签文件数量

第 210–212 行为：

```python
if save_txt or save_img:
    s = f"\n{len(list(save_dir.glob('labels/*.txt')))} labels saved to {save_dir / 'labels'}" if save_txt else ''
    LOGGER.info(f"Results saved to {colorstr('bold', save_dir)}{s}")
```

只要开启文本保存或整图、视频保存之一，就打印结果目录。开启 save_txt 时还增加一行标签计数；这里重新赋值的 s 用于最终汇总。

文件数量这一部分可以拆成：

```python
label_files = list(save_dir.glob('labels/*.txt'))
count = len(label_files)
```

glob 按模式查找路径，字符串里的 * 表示任意文件名；list 把匹配项收集起来，len 统计数量。这里统计目录中匹配的标签文件数量。一个文件可以有多个框，因此它不等于总检测框数。

colorstr('bold',save_dir) 给日志中的目录文字加上终端加粗样式。去掉样式后的人工示例为：

```text
Results saved to runs/detect/exp
3 labels saved to runs/detect/exp/labels
```

Windows 的路径分隔符也可能显示为反斜杠，含义相同。

## 核对证据与状态

2026-12-07 助手从固定源码提取 Profile 和 colorstr，使用人工时钟 10、15、20 毫秒核对末次 .dt=20 毫秒与累计 .t=45 毫秒。再提取第 205、208–212 行，以人工 s、det、seen 和目录路径迭代器执行，核对两种本轮日志、三段平均值以及保存开关组合。目录替身提供三个虚构标签路径，没有创建对应文件；展示时去除了终端样式码。

全部耗时都是人工输入，不是运行模型的真实计时，没有推理、OpenCV 调用或实际标签文件输出。没有新的学习者答题，不据“继续”推断掌握。默认环境兼容问题仍按前文保留待处理。

来源：[固定版日志代码](https://github.com/ultralytics/yolov5/blob/915bbf294bb74c859f0b41f1c23bc395014ea679/detect.py#L204-L212)、[Profile 的累计计算](https://github.com/ultralytics/yolov5/blob/915bbf294bb74c859f0b41f1c23bc395014ea679/utils/general.py#L163-L180)、[seen 与逐图片循环](https://github.com/ultralytics/yolov5/blob/915bbf294bb74c859f0b41f1c23bc395014ea679/detect.py#L114-L137)、[日志样式函数](https://github.com/ultralytics/yolov5/blob/915bbf294bb74c859f0b41f1c23bc395014ea679/utils/general.py#L686-L712)。[来源与许可说明](source.md)。

同日继续：[可选权重整理与命令行参数解析](10p-update-and-argument-parser.md)。
