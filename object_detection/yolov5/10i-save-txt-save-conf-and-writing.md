# 把一个框写成一行文字：保存开关、星号展开与写文件

[← 目标检测笔记](../README.md) · [上一组：gn、view 与 tolist](10h-gn-view-and-tolist.md) · [当天记录](../../journal/2026/2026-12-07.md)

延续稍微加快的节奏，这一组从四个比例坐标走到标签文件，仍逐段展示代码。

## 先准备同一个例子

```python
cls = 0
xywh = [0.5, 0.5, 0.2, 0.2]
conf = 0.92
```

类别编号为 0；框的中心在原图横向、纵向的一半位置；框宽、高各占原图对应尺寸的 20%；置信度为 0.92。这是人工示例数据。

## 两个保存开关

```python
if save_txt:
    line = (cls, *xywh, conf) if save_conf else (cls, *xywh)
```

`save_txt` 为 True 时，才进入保存标签的这段代码。`save_conf` 决定每行末尾是否加上置信度，不决定模型是否计算置信度。

上面第二行可以拆成：

```python
if save_conf:
    line = (cls, *xywh, conf)
else:
    line = (cls, *xywh)
```

这两个开关默认都是 False。在 YOLOv5 目录运行时，以下命令会同时开启两者，命令仅作说明，本轮没有执行模型：

```powershell
python detect.py --source data/images --save-txt --save-conf
```

只加 `--save-txt` 时保存五列；两个参数都加时保存六列。仅加 `--save-conf` 不会触发这段文本写入。

## 星号把列表里的四个数展开

```python
line = (cls, *xywh)
```

这里的 `*xywh` 把列表里的四个值逐个放进括号：

```text
(cls, xywh)  → (0, [0.5, 0.5, 0.2, 0.2])  两个元素，第二个是列表
(cls, *xywh) → (0, 0.5, 0.5, 0.2, 0.2)    五个数
```

用圆括号组成的这组数据叫元组。原来 `for *xyxy, conf, cls in ...` 中的星号用于把剩下的值收集起来；这里是在组成数据时把已有列表展开。

```text
save_conf=False：line = (0, 0.5, 0.5, 0.2, 0.2)
save_conf=True ：line = (0, 0.5, 0.5, 0.2, 0.2, 0.92)
字段顺序：类别、中心x比例、中心y比例、宽比例、高比例、可选置信度
```

## 先看最简单的文件写入

```python
with open(f'{txt_path}.txt', 'a') as f:
    f.write('0 0.5 0.5 0.2 0.2\n')
```

假设 `txt_path` 是 `runs/detect/exp/labels/cat`，那么打开的文件路径为 `runs/detect/exp/labels/cat.txt`。

- `open(...)`：打开这个文件；文件不存在时，`'a'` 模式会创建它，父文件夹需要已经存在。
- `'a'`：追加模式，把新内容接在文件末尾。
- `as f`：用变量 `f` 代表打开的文件。
- `f.write(...)`：写入括号中的字符串。
- `\n`：换行，让下一个框从下一行开始。
- 离开 `with` 缩进范围时，文件自动关闭。

同一张图的多个框写到同一个标签文件，每个框占一行。`'a'` 本身不会自动换行，换行来自写入内容中的 `\n`。

## 再还原源码中的格式化语句

```python
with open(f'{txt_path}.txt', 'a') as f:
    f.write(('%g ' * len(line)).rstrip() % line + '\n')
```

假设 `line = (0, 0.5, 0.5, 0.2, 0.2)`，先拆成几步：

```python
pattern = '%g ' * len(line)
pattern = pattern.rstrip()
text = pattern % line
# text 是 '0 0.5 0.5 0.2 0.2'
```

| 步骤 | 结果与作用 |
| --- | --- |
| `len(line)` | 5，即有五个数 |
| `'%g ' * 5` | `'%g %g %g %g %g '`，准备五个数字位置 |
| `.rstrip()` | 去掉末尾空格，得到 `'%g %g %g %g %g'` |
| `pattern % line` | 按顺序填入五个数，得到 `'0 0.5 0.5 0.2 0.2'` |
| `text + '\n'` | 在文字末尾加上换行符，交给 `f.write` |

`%g` 是数字占位格式；模板与 `line` 中间的 `%` 表示“用这组数填入模板”。开启 `save_conf` 后，`len(line)` 变为 6，自动多出一个数字位置。

写出的内容可以是：

```text
0 0.5 0.5 0.2 0.2
```

或者开启置信度：

```text
0 0.5 0.5 0.2 0.2 0.92
```

这是模型预测结果的文本表示，不是人工标注的真实答案。

## 运行证据与下一步

2026-12-07 助手用普通 Python 人工数据实际核对两个分支，得到上面的五列和六列文本；在工作区独有的临时文件中以 `'a'` 连续写入两个合成框，读回确认为两行，原有第一行保留。示例文件随后清理。没有运行目标检测模型，也没有生成真实预测结果。

用户本轮原始回复为“继续”，不把它记为本节的独立作答或掌握证明。下一组继续 Annotator、标签文字与画框操作；遇到卡点再拆小。

来源：[Ultralytics YOLOv5 v7.0 标签写入](https://github.com/ultralytics/yolov5/blob/915bbf294bb74c859f0b41f1c23bc395014ea679/detect.py#L160-L166)、[命令行保存参数](https://github.com/ultralytics/yolov5/blob/915bbf294bb74c859f0b41f1c23bc395014ea679/detect.py#L228-L229)。[来源与许可说明](source.md)。

同日用户继续后，已接着讲[Annotator、标签文字与画框操作](10j-annotator-box-and-label.md)。
