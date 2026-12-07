# 按源码继续：取出结果并在窗口显示

[← 目标检测笔记](../README.md) · [上一组：目标裁剪](10k-imc-and-save-one-box.md) · [当天记录](../../journal/2026/2026-12-07.md)

## 当前源码位置

本节为固定版本 `detect.py` 第 176–183 行。上一组讲第 172–173 行裁剪，本组继续结果获取与窗口显示，下一组进入第 185 行起的结果文件保存。

```python
im0 = annotator.result()
if view_img:
    if platform.system() == 'Linux' and p not in windows:
        windows.append(p)
        cv2.namedWindow(str(p), cv2.WINDOW_NORMAL | cv2.WINDOW_KEEPRATIO)
        cv2.resizeWindow(str(p), im0.shape[1], im0.shape[0])
    cv2.imshow(str(p), im0)
    cv2.waitKey(1)
```

这是源码片段，原有行内注释省略。没有修改上游程序。

## 取出画好框的图片

```python
im0 = annotator.result()
```

前面使用 Annotator 画框和文字，这里取出当前处理好的图像，交给变量 im0，供后面显示和保存。辅助实现位于 `utils/plots.py:179–181`，返回图像数组。

没有检测框时，程序仍会执行这一行，取出的图像就没有新增检测框。

## view_img 控制是否显示

后面的窗口代码整体位于：

```python
if view_img:
    cv2.imshow(str(p), im0)
    cv2.waitKey(1)
```

这是暂时省略 Linux 初始化分支的主干写法，用于看清缩进范围。view_img 为 True 才进入；False 时跳过这一组窗口操作。

普通图片、视频文件输入可通过 `--view-img` 开启显示；命令行该选项默认 False。摄像头或网络流路径在 `detect.py:102–103` 会根据 `check_imshow(warn=True)` 的检查结果重新设置 view_img，因此读取这里时以变量最终值为准。

## Linux 分支：同一来源只初始化一次

源码中的中间部分为：

```python
if platform.system() == 'Linux' and p not in windows:
    windows.append(p)
    cv2.namedWindow(str(p), cv2.WINDOW_NORMAL | cv2.WINDOW_KEEPRATIO)
    cv2.resizeWindow(str(p), im0.shape[1], im0.shape[0])
```

`and` 表示两个条件需要同时成立：当前操作系统名称是 Linux，并且当前输入路径 p 还没有记录在 windows 列表里。

windows 在第 114 行初始化为空列表。`windows.append(p)` 把当前路径加入列表，相当于记下“这个来源已经初始化过窗口”。同一段视频的后续帧使用同一个 p，因此不反复进入这个初始化块。

在用户的 Windows 系统上，Linux 条件不成立，会跳过这几行，继续执行其后的 imshow 和 waitKey。

### 创建与调整窗口

```python
cv2.namedWindow(str(p), cv2.WINDOW_NORMAL | cv2.WINDOW_KEEPRATIO)
cv2.resizeWindow(str(p), im0.shape[1], im0.shape[0])
```

第一行创建具名窗口；`|` 在这里组合窗口选项，NORMAL 允许调整大小，KEEPRATIO 是保持图像宽高比例的选项，具体支持与图形界面后端有关。第二行按“宽、高”的参数顺序设置窗口图像区域大小。[OpenCV 窗口接口说明](https://docs.opencv.org/4.13.0/d7/dfc/group__highgui.html)。

沿用 `im0.shape=(720,1280,3)`，shape 顺序是高、宽、通道，因此传入宽 1280、高 720：

```python
cv2.resizeWindow(str(p), 1280, 720)
```

这是调整显示窗口的尺寸；图像数组仍为高 720、宽 1280。

## 显示图像并处理窗口事件

```python
cv2.imshow(str(p), im0)
cv2.waitKey(1)
```

imshow 的第一个参数是窗口名称，第二个参数是要显示的图像数组。这里使用输入路径字符串作为窗口名；图像数据由 im0 提供。在可用图形环境中，如果这个名字的窗口尚不存在，imshow 会按默认设置创建它。[OpenCV imshow 说明](https://docs.opencv.org/4.13.0/d7/dfc/group__highgui.html)。

假设输入来源为 `traffic.mp4`，每一帧都更新名为 traffic.mp4 的同一个窗口。

waitKey 的参数单位是毫秒，1 毫秒等于 0.001 秒。它短暂等待键盘事件，同时处理窗口显示和交互；实际等待不是精确固定的 1 毫秒。这一行没有接收它返回的键码。[OpenCV waitKey 说明](https://docs.opencv.org/4.13.0/d7/dfc/group__highgui.html)。

初读时把这两句连起来理解：把当前结果送到窗口，再让窗口完成必要的事件处理。

## 本轮核对与限制

2026-12-07 助手从固定 detect.py 提取第 176–183 行，用记录调用的替身代替 OpenCV，模拟同一来源连续处理两帧：

| 模拟条件 | namedWindow | resizeWindow | imshow | waitKey |
| --- | --- | --- | --- | --- |
| Linux、view_img=True | 1 次 | 1 次 | 2 次 | 2 次 |
| Windows、view_img=True | 0 次 | 0 次 | 2 次 | 2 次 |
| Windows、view_img=False | 0 次 | 0 次 | 0 次 | 0 次 |

Linux 模拟记录的窗口参数为宽 1280、高 720。这只验证 Python 分支、列表记录和调用次数，没有执行真实图形接口，不作为实际窗口测试结果。

尝试读取本次默认 Python 环境中的 cv2 接口说明时，导入失败：错误提示扩展按 NumPy 1.x 编译，而环境为 NumPy 2.4.6，最终报 `ImportError: numpy.core.multiarray failed to import`。因此转用官方文档核对接口，没有成功执行真实 OpenCV 调用，也没有修改依赖。后续实际运行前需要确认使用的 Python 环境与兼容依赖。

没有打开窗口、写入图像或运行模型。用户原始回复为“继续”，没有新的独立答题；理解状态待反馈。下一组进入第 185 行起的图片与视频保存。

来源：[固定版显示代码](https://github.com/ultralytics/yolov5/blob/915bbf294bb74c859f0b41f1c23bc395014ea679/detect.py#L175-L183)、[窗口列表初始化](https://github.com/ultralytics/yolov5/blob/915bbf294bb74c859f0b41f1c23bc395014ea679/detect.py#L114)、[取出结果的实现](https://github.com/ultralytics/yolov5/blob/915bbf294bb74c859f0b41f1c23bc395014ea679/utils/plots.py#L179-L181)、[命令行显示选项](https://github.com/ultralytics/yolov5/blob/915bbf294bb74c859f0b41f1c23bc395014ea679/detect.py#L227)。[来源与许可说明](source.md)。OpenCV 4.x 官方说明本次重定向到 4.13.0 页面，用于核对通用窗口接口，不代表本地安装版本。

同日继续：进入第 185–189 行，讲[图片保存与输入类型判断](10m-save-image-and-output-mode.md)。
