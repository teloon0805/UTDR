# YOLOv5 源码学习计划

[仓库首页](../README.md) · [目标检测笔记](../object_detection/README.md) · [学习背景与历史路线](learning-guide.md) · [上游版本与许可](../object_detection/yolov5/source.md)

学完这条路线，希望你能拿起一张图，指着源码解释三个问题。模型在哪里产生了框？哪些框被留下了？换一批有标注的图片，怎样知道它找得准不准？

**2026-12-20 从实际结果回读源码。** 已由助手完成 YOLOv5s v7.0 的单图全流程推理，当前学习入口为[单图检测与真实框对照](../object_detection/yolov5/16-first-clean-detection.md)。网络结构按理解结果时遇到的问题回查。

**2026-12-16 由助手直接带读第二阶段。** 当时从[配置的类别数、深度和宽度](../object_detection/yolov5/14-config-classes-depth-width.md)开始，少量源码配具体数值，按适中篇幅逐段讲解。第 03–05 课保留为本阶段范围参考，[源码阅读位置](yolov5-stage-2-reading.md)可随时查阅。

| 阶段 | 课次 | 要留下的东西 |
| --- | --- | --- |
| [① 推理流程](#stage-1) · 按需回访 | 01–02 | 一张图从输入到画框的四行说明 |
| [② 网络结构](#stage-2) · 当前起点 | 03–05 | 第一层的计算草稿，以及三个检测尺度的来源 |
| [③ 预测框](#stage-3) | 06–08 | 手算一行候选预测，解释哪些框留下 |
| [④ 数据与标签](#stage-4) | 09–10 | 同一张图在变换前后的框坐标 |
| [⑤ 损失函数](#stage-5) | 11–12 | 一个真实框在训练中用到了哪些位置和损失 |
| [⑥ 训练和评估](#stage-6) | 13–15 | 一次可复查的推理、短训练及验证集评估记录 |

<a id="finish-line"></a>
## 这一轮学到哪里可以结束

2026-12-20，用户问“我还要学多少才能结束yolo的学习？”。提问时在第二阶段开头，正在理解图片数量、通道数、高和宽，第一阶段已接触推理代码。同日稍后完成了一次助手运行的公开图像单图推理。独立运行、训练与评估仍是本轮学习目标。

沿用原六阶段总纲，本轮以读通核心流程、独立完成一次小型检测训练与验证、写出有实际证据的结果说明作为收尾。

| 剩余部分 | 这部分要达到的程度 |
| --- | --- |
| 网络结构的主体 | 读懂张量形状、卷积及基本模块，能追踪不同尺寸特征怎样连接 |
| 预测框 | 解释一行预测的坐标与分数，读通参考框、框解码和 NMS 的主要计算 |
| 数据与标签 | 准备图像和框标签，理解缩放、补边、翻转时标签如何跟随变化 |
| 损失函数 | 解释哪些位置学习真实目标，以及位置、目标性和类别三部分误差 |
| 训练和评估 | 完成一次小型训练与验证，解释主要指标，分析有代表性的命中、误检或漏检 |

原计划的 15 课是主题单元，每个单元可拆成多次讲解。根据最近对形状等基础概念的卡点，助手重新粗估剩余时间为 8～12 周，假设每周学习 5 天、每天 1～2 小时，包含基础复习、环境调试和小型实验。这是个人学习安排的估计，实际进度随理解与运行情况调整。

收尾时希望留下三个可检查的结果。第一，能对着代码解释一张图片从输入到最终框的过程。第二，用准备好的小数据集实际训练并验证，保留设置、命令与输出。第三，对照真实标注解释结果中的问题，并写出简短报告。报告不预设必须达到某个分数，结论以实际证据为准。

接下来的阅读将把相同模块的重复出现合并处理，围绕输入输出与关键计算讲清。完整模块的内部细节按具体问题补充。当前近期目标仍是读懂 [1,3,640,640] → [1,32,320,320]，然后接到 Conv 的 Python 实现。

## 原有课次估算与时间安排

可以按每天可用的 1～2 小时预留时间，每次先用 30～45 分钟做一课，余下时间拿来画框、手算或调试。按每周 3 课估算，15 课约 5 周，第一次配置环境、标注和结课实验另留时间。已经能讲清的回访课可以跳过。一课仍有疑问，就把同一个例子留到下次，不用赶周数。

以上是先前按主题估算的安排，保留作历史参考。当前包含基础补充与实际实验的剩余时间预算见[本轮结束点](#finish-line)。

贯穿练习用一张**假设的 640×640 图片**。先看一张图的形状，再假设图中有一个行人，左上角在 `(80,160)`、右下角在 `(240,320)`。横坐标从左向右增大，纵坐标从上向下增大。下文用这一个框串起标签、训练与评价。实际运行时保留真实图片的尺寸和真实结果。

<a id="next-session"></a>
## 当前小节，从单图检测结果读代码

学习者反馈上一次 AP 讲解未看懂，当前回到一个目标类别的 5 个标注，用两档置信度分别数正确检出与漏掉的目标。首先理解单档结果与多档汇总的用途，再回查 AP 曲线与代码。先前关于 BatchNorm 的阅读位置保留在下面。 [AP 入门问答](../object_detection/yolov5/16-first-clean-detection.md#why-use-ap)

学习者希望开始读论文。现在可以把摘要和引言与目标检测评估并行阅读。先用单图检测结果理解原始图像的基线，后续补 AP 与 mAP 以及表格中的对照条件。 [论文阅读起点](../object_detection/yolov5/16-first-clean-detection.md#start-reading-appa)

### 网络结构回查，BatchNorm 怎样调整特征值

2026-12-20 学习者答对 `c2=16` 时每个输出位置有 16 个特征值。现在跟着 `forward()` 的顺序读 `self.bn`，先用 `[1,3]` 理解一个通道怎样减平均值和调整数值尺度，再回到首层 `[1,32,320,320]`。之后按反馈读激活模块。需要复习时可回查[输出通道的来源](../object_detection/yolov5/12-first-conv-step-by-step.md#conv-output-channels)和[形状基础](../object_detection/yolov5/12-first-conv-step-by-step.md#shape-basics)。[BatchNorm 本节笔记](../object_detection/yolov5/15-batchnorm-per-channel.md)

### 12 月 11 日的安排与已有笔记

2026-12-11 按用户“从这部分对话重新开始”及每课适中的要求，当前接续[部件创建与 forward](../object_detection/yolov5/13-conv-init-and-forward.md)。仍在第 03 课范围内，先把 `layer = Conv(...)` 与 `y = layer(x)` 区分开，再按反馈进入 BatchNorm 和 SiLU 的数值计算。首层形状的旧核对还未收到用户独立回答，不能据此记为掌握。

### 上一小节的通道数练习

打开 [yolov5s.yaml 第 4–15 行](https://github.com/ultralytics/yolov5/blob/915bbf294bb74c859f0b41f1c23bc395014ea679/models/yolov5s.yaml#L4-L15)。从配置中分别摘出下面两个值。

```yaml
width_multiple: 0.50
```

第一层配置中的一项是

```yaml
[-1, 1, Conv, [64, 6, 2, 2]]
```

1. 圈出 `64`。这是配置给出的输出通道数。“一个通道”可以暂时想成一张存放计算结果的数字表。
2. 到 [parse_model 的通道计算](https://github.com/ultralytics/yolov5/blob/915bbf294bb74c859f0b41f1c23bc395014ea679/models/yolo.py#L309-L328) 找 `c2 = make_divisible(c2 * gw, 8)`。把本例的 `c2` 换成 64，把 `gw` 换成 0.50，先算乘法。算出的数已经是 8 的倍数，对齐后保持原值。
3. 合上笔记，在纸上补完“一张图经过第一层得到 ___ 张特征图，我从配置里的 ___ 和 ___ 算出来。”

**这一小节到这里就可以停。** 如果“通道”仍不清楚，先在纸上画三张 2×2 小表，分别写上红、绿、蓝，明白同一位置可以有三个数，再回到特征图。能解释通道数后，再看第 04 课的高和宽。可选的[尺寸练习](../object_detection/yolov5/exercises/first_conv_shape.py)只按配置计算形状。想核对换一张图后的答案时，从 UTDR 根目录执行 `python object_detection/yolov5/exercises/first_conv_shape.py --side 320`，无需加载模型。

<a id="stage-1"></a>
## ① 推理流程 · 第 01–02 课

**01　一张彩色图片怎么交给模型？** 读 [detect.py 的预处理](https://github.com/ultralytics/yolov5/blob/915bbf294bb74c859f0b41f1c23bc395014ea679/detect.py#L115-L124)。先读 `im /= 255`，手算像素值 0 和 255 分别会变成多少。再读 `im = im[None]`，给已整理成 `[3,640,640]` 的单图加一个维度，写出 `[1,3,640,640]`。自测时用手指依次指出“图的张数、通道、高、宽”。有困难可回看[张量与预处理](../object_detection/yolov5/02-tensor-preprocessing.md)。

**02　候选框怎样到达原图？** 在 [detect.py 的预测、筛选与坐标还原](https://github.com/ultralytics/yolov5/blob/915bbf294bb74c859f0b41f1c23bc395014ea679/detect.py#L125-L156) 中，依次找到 `model(im, ...)`、`non_max_suppression(...)`、`scale_boxes(...)`。在纸上用四行写出“预处理 → 提出候选框 → 去掉低分和重复框 → 还原到原图”。如果原图从 1280×1280 等比例缩成 640×640、没有补边，本例左上角 `(80,160)` 应该画在原图哪里？可以用乘 2 核对。遇到补边时回看[有补边的实际算式](../object_detection/yolov5/10a-rescale-boxes-slowly.md)。

<a id="stage-2"></a>
## ② 网络结构 · 第 03–05 课

2026-12-15 起，本阶段先按[源码阅读顺序](yolov5-stage-2-reading.md)逐段读，下面课次保留为内容参考。先读用户当前选中的代码，遇到具体问题再解释相应模块。

**03　第一层输出几张特征图？** 做完上面的[下一次学习任务](#next-session)。想看这一层怎样处理数据，就打开 [Conv.forward](https://github.com/ultralytics/yolov5/blob/915bbf294bb74c859f0b41f1c23bc395014ea679/models/common.py#L46-L57)，把嵌套的一行分开读。

```python
# 按执行顺序展开，便于对照源码
x = self.conv(x)
x = self.bn(x)
x = self.act(x)
```

`x` 是传进来的那份数据，`self` 指正在工作的这一层。先做卷积，再用统计量调整数值，最后逐个变换数值。对照[局部运行记录](../object_detection/yolov5/12-first-conv-step-by-step.md)，找出本例是哪一步改变了张量形状。

本课可分几次学习，先看[创建部件与执行计算](../object_detection/yolov5/13-conv-init-and-forward.md)，再分别理解 BatchNorm 和 SiLU。每次能接上前后一步即可，反馈有卡点时继续沿用同一例子。

**04　一条长 640 的边为什么变成 320？** 回到首层参数 `[64, 6, 2, 2]`。沿一条边画一个宽 6 的小窗，两端各补 2，每移动一次跨 2 格。先在纸上画补齐后的 10 格。窗口起点可以是 0、2、4，共 3 个。再算真实输入的边长 `(640 + 2 + 2 - 6) ÷ 2 + 1`。在草稿上将 `[1,3,640,640]` 和输出的四个数上下对齐，每处变化用一句话解释。

**05　检测头从哪三层拿数据？** 对照 [YAML 的网络连接](https://github.com/ultralytics/yolov5/blob/915bbf294bb74c859f0b41f1c23bc395014ea679/models/yolov5s.yaml#L15-L48) 和 [Python 按来源取数据的代码](https://github.com/ultralytics/yolov5/blob/915bbf294bb74c859f0b41f1c23bc395014ea679/models/yolo.py#L114-L127)。从末行 `[17, 20, 23]` 反向找到这三个层编号。给每层画一个方格图，标出边长 80、40、20 和相对输入的步长 8、16、32。它们都接收过不同层融合的信息。卡在“融合”时，只追一次拼接。一张 40×40 特征图放大到 80×80 后，可以与另一组 80×80 特征沿通道拼接。自测是说清“拼接改变了哪个维度”。[三尺度笔记](../object_detection/yolov5/11-model-layout-and-three-scales.md)可用来核对。C3、SPPF 的内部结构可以留到第二遍。

<a id="stage-3"></a>
## ③ 预测框 · 第 06–08 课

**06　为什么会有 25200 行预测？** 在 [Detect.forward 的形状整理](https://github.com/ultralytics/yolov5/blob/915bbf294bb74c859f0b41f1c23bc395014ea679/models/yolo.py#L40-L62) 找 `self.no = nc + 5` 和 `view(...).permute(...)`。把一行预测当成一张卡片。80 个类别时，每张卡片有 4 个位置和大小的数字、1 个目标性分数、80 个类别分数。标准 yolov5s 的每个网格位置有 3 种参考框尺寸（anchor）。固定输入为 `[1,3,640,640]` 时，自己填出 `3×80×80`、`3×40×40`、`3×20×20` 三个小计，再求和。验收时能指着 `[1,25200,85]` 说明哪个数表示候选框数量，哪个数表示每个框有多少项。

**07　一行预测的宽高从哪里来？** 读 [推理解码分支](https://github.com/ultralytics/yolov5/blob/915bbf294bb74c859f0b41f1c23bc395014ea679/models/yolo.py#L63-L91)，先只看 `wh = (wh * 2) ** 2 * self.anchor_grid[i]`。此处的 `wh` 已经经过 sigmoid，可以先把它理解成 0 到 1 之间的一对数。假设该位置的参考宽高是 10、13 像素，这对数正好都是 0.5，自己把数代进去，写出预测宽高。第一遍只要能解释“预测数值和参考尺寸一起决定框的大小”。下一次再拆中心坐标中的网格位置和步长。

**08　同一个人出现两个框，留哪个？** 打开 [non_max_suppression](https://github.com/ultralytics/yolov5/blob/915bbf294bb74c859f0b41f1c23bc395014ea679/utils/general.py#L928-L982)。假设有两个同类框，坐标都与本例行人框相同。第一个的目标性分数是 0.9，行人类别分数是 0.8，两者相乘得到 0.72。第二个合成分数为 0.60。两框完全重合，交集面积除以并集面积（IoU）为 1。设分数门槛 0.25、NMS 重叠门槛 0.45，列出先通过分数筛选的框，再圈出 NMS 留下的一个。最后从[输出笔记](../object_detection/yolov5/06-prediction-shape.md)找到一行最终结果的六项含义。

<a id="stage-4"></a>
## ④ 数据与标签 · 第 09–10 课

**09　怎样把画出的框写成一行训练标签？** 先在纸上画本例的两个角，得出中心 `(160,240)` 和宽高 `(160,160)`。横向数除以图宽，纵向数除以图高。假设类别表中行人编号为 0，把四个比例接在类别编号后面，就得到下面这行标签。

```text
0 0.25 0.375 0.25 0.25
```

把这行代回 [xywhn2xyxy](https://github.com/ultralytics/yolov5/blob/915bbf294bb74c859f0b41f1c23bc395014ea679/utils/general.py#L770-L779) 的换算，核对能否回到原来的两个角。卡在第一个 0 时，先写下它代表的类别，再对后四项做乘除。

**10　改了图片，怎样确保框还盖在同一人身上？** 读 [普通加载、补边和翻转](https://github.com/ultralytics/yolov5/blob/915bbf294bb74c859f0b41f1c23bc395014ea679/utils/dataloaders.py#L652-L715)。第一遍跳过 Mosaic，专看 `img, ratio, pad = letterbox(...)` 后标签如何用相同的比例和偏移量换算。第二遍找到 `labels[:, 1] = 1 - labels[:, 1]`，画出水平翻转后的行人框，中心横坐标由 0.25 变为 0.75。给笔记附上变换前后的图和框，再检查纵坐标和宽高是否仍与图相符。

<a id="stage-5"></a>
## ⑤ 损失函数 · 第 11–12 课

**11　一个人对应哪些训练位置？** 在 [build_targets](https://github.com/ultralytics/yolov5/blob/915bbf294bb74c859f0b41f1c23bc395014ea679/utils/loss.py#L177-L234) 找 `t = targets * gain`。先选 20×20 的尺度，把第 09 课的归一化中心乘以 20，得到网格坐标 `(5,7.5)`。宽高也乘以 20，得到 `(5,5)`。用方格纸标出中心所在格。再对照后面的宽高比例筛选与相邻格偏移，写一句话解释为什么一个真实框可能被分配给多个预测位置。先把 `b, a, gj, gi` 标成“第几张图、第几种参考框、第几行、第几列”，不必一次读懂整段索引。

**12　误差有哪几部分？** 在 [ComputeLoss 的计算](https://github.com/ultralytics/yolov5/blob/915bbf294bb74c859f0b41f1c23bc395014ea679/utils/loss.py#L121-L175) 找 `lbox`、`lobj`、`lcls`。假设一行预测把行人框画大了，先指给自己看哪一项直接衡量框的位置和形状。接着找哪些位置参与目标性计算，哪些匹配位置参与分类。画张三行表，各写“比较什么、涉及哪些位置”。多类别模型会计算匹配位置的分类损失，源码里 `if self.nc > 1` 是一个值得亲手找到的条件。

<a id="stage-6"></a>
## ⑥ 训练和评估 · 第 13–15 课

**13　先得到一张自己跑出来的预测图。** 之前的默认 Python 遇到 OpenCV 与 NumPy 的兼容问题。先在准备运行 v7.0 的环境中试 `python -c "import cv2, numpy, torch, torchvision; print(cv2.__version__, numpy.__version__, torch.__version__, torchvision.__version__)"`，保存实际版本或首个报错。在该环境依赖可用、备好 v7.0 的 `yolov5s.pt` 后，从**上游源码目录**对自带的示例图运行下面的命令。

```shell
python detect.py --weights yolov5s.pt --source data/images/bus.jpg --imgsz 640 --conf-thres 0.25 --save-txt --save-conf
```

记录终端实际给出的运行目录，打开带框图片，对照标签文本解释一行里的类别、位置和分数。运行使用的矩形输入可能与纸上固定的 640×640 不同，实际形状以该次运行记录为准。若环境仍未跑通，保留报错。第 09–12 课的手算和源码阅读可以照常进行。

**14　亲手走完一次参数更新。** 先用已有的[四点训练实验](../machine_learning/experiments/01_four_points/README.md)回忆“求梯度”和“更新权重”各发生在哪里。再到 [train.py 的训练循环](https://github.com/ultralytics/yolov5/blob/915bbf294bb74c859f0b41f1c23bc395014ea679/train.py#L306-L326) 找 `pred = model(imgs)`、`compute_loss(...)`、`backward()` 和 `scaler.step(optimizer)`。准备一个授权使用、类别明确的小数据集，将训练图和验证图分开，来自同一视频的近邻帧放在同一组。例如自己准备了一个只标注行人的数据集，可以在源码目录的 `data/study.yaml` 写下以下设置。

```yaml
path: ../datasets/study
train: images/train
val: images/val
names:
  0: person
```

这里的 `path` 从上游源码根目录解析，[路径处理代码](https://github.com/ultralytics/yolov5/blob/915bbf294bb74c859f0b41f1c23bc395014ea679/utils/general.py#L509-L538)可以帮助排查找不到文件的报错。训练图 `images/train/a.jpg` 配 `labels/train/a.txt`，验证图 `images/val/b.jpg` 配 `labels/val/b.txt`，这些位置都相对于数据集根目录。每张有目标的图都要有自己的标签，类别编号与上面的表一致。抽查几张图后尝试短训练。

```shell
# data/study.yaml 需要自己准备，下面用于先跑通流程
python train.py --data data/study.yaml --weights yolov5s.pt --imgsz 640 --batch-size 2 --epochs 1
```

写下实际数据量、更新用到的代码、运行目录和保存的权重。1 轮只用来检查流程能否运行，效果如何要单独评价。显存不足时可以先减小批量。缺标签时先核对图像和标签文件的对应关系。

**15　这个模型漏掉了什么？** 用自己的训练产物在留出的验证集上运行 `val.py`。例如首次运行且权重确实位于下列位置时，可以使用下面的命令，已有其他运行目录时换成自己的路径。

```shell
python val.py --data data/study.yaml --weights runs/train/exp/weights/best.pt --imgsz 640
```

读 [val.py 的预测与真值匹配](https://github.com/ultralytics/yolov5/blob/915bbf294bb74c859f0b41f1c23bc395014ea679/val.py#L72-L95)。先手算一个例子。假设两个人有标注，模型报出四个框，只有一个框类别正确且位置匹配。那么在这组选定门槛下，查准率 Precision 是 1/4，召回率 Recall 是 1/2。再看 [ap_per_class](https://github.com/ultralytics/yolov5/blob/915bbf294bb74c859f0b41f1c23bc395014ea679/utils/metrics.py#L31-L119)，理解不同分数门槛怎样得到一条 Precision–Recall 曲线，以及怎样由曲线得到 AP。把真实报告中的 mAP@0.5 和 mAP@0.5:0.95 分开解释，后者综合了多个匹配 IoU 门槛。最后找一处漏检、误检或定位偏差，附原图和标注说明。某类错误没有出现也可以如实记录。

<a id="capstone"></a>
## 结课小项目 · 写一份别人能复查的检测报告

选一个小问题，例如“同一批图片上，提高分数门槛，会漏掉哪些原本能找到的目标？”先通过第 13 课的基线。如果采用海洋生物图片，先核对使用许可、标注与模型的类别表。通用预训练模型没有相应类别时，单独记录这个限制，或使用第 14 课训练的相应类别权重。

1. **固定条件。** 列出数据来源、训练与验证的划分、类别表、权重、代码版本及图像大小。保留一张人工核过的标签图。
2. **只改一个设置。** 在同一组带标注的验证图上，用同一权重，分别以分数门槛 0.25、0.50 推理，NMS 的 IoU 门槛保持一致。先写预期，再对照实际保留的框。
3. **解释差别。** 两组都按第 15 课的同一条规则匹配。例如，类别相同、预测框与真实框的 IoU 至少为 0.5 才算对，每个真实框最多匹配一次。数一数两组各有几个正确框、几个误检、几个漏检，挑一张图解释差别。若两组相同也保留。小样本结论要限定在这批数据上。
4. **写成报告。** 按[仓库成果模板](../templates/result.md)保存运行命令、真实输出和一组有代表性的图。首页展示一张有说明的图并链接报告。环境未跑通就写进日志，已有的手算、源码推导与后来的真实实验分别保存。

每次收尾只需在[学习日志](../journal/README.md)写下“今天读了哪几行”“我自己算出或跑出了什么”“还有哪个数解释不了”。下一次从最后那一行继续。
