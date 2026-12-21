![UTDR 海洋观测手记封面，深蓝海水中的鱼群线稿](assets/images/utdr-cover.svg)

# 水下目标识别与检测 · 学习手记

一张鱼群照片里，近处的鱼轮廓清楚，远处的鱼几乎和海水融在一起。人能一条条认出来，程序怎样给每条鱼画框？我从一点 Python 起步，用这个仓库记录自己读懂代码、画出框、检查漏检的过程。

**[接着上次学](docs/yolov5-study-plan.md#next-session)　·　[看六阶段详细计划](docs/yolov5-study-plan.md)　·　[找一篇源码笔记](object_detection/README.md)　·　[翻学习日志](journal/README.md)**

<a id="yolov5"></a>

## 正在学什么

**实践进度 · 从 P-R 曲线读懂 AP**

用 5 个真实目标的教学例子，先数两档置信度下报了几个框、正确找回几个、漏了几个，再理解 AP 为何汇总多组结果。学习者反馈能听懂这种讲法，具体核对题待答。 [AP 入门问答](object_detection/yolov5/16-first-clean-detection.md#why-use-ap)

当前用原始教学图说明检测基线，并从研究问题开始读论文摘要。后续再结合结果表理解 mAP。 [论文阅读起点](object_detection/yolov5/16-first-clean-detection.md#start-reading-appa)

2026-12-20 补充[这一轮的结束点与剩余范围](docs/yolov5-study-plan.md#finish-line)。以读通核心流程、完成一次小型训练与验证、解释实际结果作为本轮收尾，时间预算按当前基础与可用学习时间粗估。

| 手头有什么 | 可以拿它做什么 |
| --- | --- |
| [形状的四个数](object_detection/yolov5/12-first-conv-step-by-step.md#shape-basics) | 回查图片数量、通道数、高和宽各写在哪个位置。 |
| [核大小、步长和填充](object_detection/yolov5/12-first-conv-step-by-step.md#kernel-stride-padding) | 回查首层参数中的 6、2、2，以及输出高和宽的计算。 |
| [类别数、深度和宽度](object_detection/yolov5/14-config-classes-depth-width.md) | 回查三个全局设置，以及通道为什么按 8 的倍数对齐。 |
| [第二阶段源码阅读位置](docs/yolov5-stage-2-reading.md) | 从 YAML 的设置和首层配置开始，找到每个模块的实现后，按自己的问题逐段阅读。 |
| [创建部件与 forward](object_detection/yolov5/13-conv-init-and-forward.md) | 回查 `self.conv`、`self.bn`、`self.act` 的来源及模块调用。 |
| [第一层 Conv 分步笔记](object_detection/yolov5/12-first-conv-step-by-step.md) | 对照同一个输入，读懂配置如何变成 `self.conv(x)`。助手已用零张量验证单层形状，我的复述留到下一课。 |
| [不用装 PyTorch 的尺寸练习](object_detection/yolov5/exercises/first_conv_shape.py) | 先猜输入边长换成 320 后，通道数与输出边长各是多少，再用 Python 核对。脚本只做算术。 |
| [三个检测尺度](object_detection/yolov5/11-model-layout-and-three-scales.md) | 等首层讲清楚，沿着同一张图追到三个不同大小的网格，看看候选框从哪里来。 |

模型和推理源码来自 [Ultralytics YOLOv5](https://github.com/ultralytics/yolov5)。本手记固定阅读 [v7.0 · `915bbf2`](https://github.com/ultralytics/yolov5/tree/915bbf294bb74c859f0b41f1c23bc395014ea679)。UTDR 保存个人问答、练习与复核记录。[源码出处与许可](object_detection/yolov5/source.md)

<a id="route"></a>

## 从一张图片，到一份检测报告

| 阶段 | 这一段要弄明白什么 | 阅读入口 |
| --- | --- | --- |
| 01　推理流程 | 一张图片怎样变成模型输入？框怎样回到原图？ | [张量与预处理](object_detection/yolov5/02-tensor-preprocessing.md) · [框坐标还原](object_detection/yolov5/10a-rescale-boxes-slowly.md) |
| **02　网络结构** | **图片经过第一层，哪些数字变了？** | **[从这里继续](docs/yolov5-study-plan.md#next-session)** |
| 03　预测框 | 为什么一张图会产生许多候选框？每个框里存了什么？ | [候选框与形状](object_detection/yolov5/06-prediction-shape.md) · [重复框筛选](object_detection/yolov5/05-inference-and-nms.md) |
| 04　数据与标签 | 图像缩小、补边时，怎样让真实框也跟着移动？ | [数据与标签课次](docs/yolov5-study-plan.md#stage-4) |
| 05　损失函数 | 有一条鱼时，哪些预测负责学它？框画偏了怎样计入误差？ | [损失函数课次](docs/yolov5-study-plan.md#stage-5) |
| 06　训练和评估 | 参数何时更新？怎样用真实标注检查漏检和误检？ | [训练与评估课次](docs/yolov5-study-plan.md#stage-6) |

[打开详细计划](docs/yolov5-study-plan.md)可以逐课查到源码、练习和自测。每天约 1～2 小时，一次追清一个问题。近期目标是能自己说明：在标准 YOLOv5s、输入一张 `640 × 640` 图、80 类的条件下，为什么预测会有 **25,200 行，每行 85 个数**。

<a id="focus"></a>

## 学这些代码，是为了看懂什么？

| ![伏在海底、斑纹与砂砾相近的虾虎鱼](assets/images/goby-camouflage.jpg) | ![大小不同、部分互相遮挡的梭鱼](assets/images/swains-fish.jpg) |
| --- | --- |
| **一条鱼藏在砂砾里。** 如果预测框只圈住深色条纹，怎样和标注比较，判断框画得准不准？ | **多条鱼挤在一起。** 两个紧挨着的框可能来自同一条鱼，也可能各自圈住一条。筛选后漏了谁？ |

左图由 Louise Giuseffi 拍摄，右图由 Jeff Milisen 拍摄，均来自 NOAA Fisheries。两张图供观察，尚未对它们运行模型。[摄影出处与原图](docs/design.md#摄影)

从图像分类开始，可以先回答“这是什么生物”。目标检测多走一步，要为画面中每个对象给出位置和类别。等有了合适的标注，我想记录哪些鱼容易漏掉、哪些物种容易认错。像素级轮廓与水下声音留作后续方向。

<a id="journal"></a>

## 学习日志

<!-- LEARNING:SUMMARY:START -->
*最近记录 2026-12-21 · 20 篇笔记*
<!-- LEARNING:SUMMARY:END -->

<!-- LEARNING:RECENT:START -->
- 2026-12-21 · [用置信度门槛理解 P-R 曲线](journal/2026/2026-12-21.md)
- 2026-12-20 · [明确这轮 YOLOv5 学习的结束点和剩余范围](journal/2026/2026-12-20.md)
- 2026-12-18 · [为什么输出通道数要按 8 的倍数对齐](journal/2026/2026-12-18.md)
<!-- LEARNING:RECENT:END -->

[全部日期](journal/README.md) · [为什么这样安排学习顺序](docs/learning-guide.md) · [如何新增记录](docs/maintenance.md)

<a id="resources"></a>

<details>
<summary><strong>按问题找资料</strong>　Python、图像数组、训练基础与海洋数据</summary>

| 我卡在哪里 | 从哪里读起 |
| --- | --- |
| 读不懂索引、循环或图像切片 | [Python 练习](python_basic/README.md) · [NumPy 图像数组](numpy_basic/README.md) |
| 不清楚权重、损失和参数更新的关系 | [机器学习主题笔记](machine_learning/README.md) · [PyTorch 基础教程](https://docs.pytorch.org/tutorials/beginner/basics/intro.html) |
| 想找到之前问过的某一行代码 | [目标检测笔记总目录](object_detection/README.md)，包含计时、帧号、保存标签和逐框处理 |
| 准备了解公开的海洋生物图像 | [MBARI 的 FathomNet 介绍](https://www.mbari.org/data/fathomnet/)；实际选用前再核对数据许可、类别与标注 |
| 准备记录一次真实实验 | [实验报告模板](templates/result.md) · [阶段档案](showcase/README.md) |

</details>

<a id="results"></a>

## 实验与阶段成果

[四点分类教学实验](machine_learning/experiments/01_four_points/README.md)已有可复查的代码、训练记录和参数快照。目标检测已完成一次助手运行的[单图推理和标注对照](object_detection/yolov5/16-first-clean-detection.md)。学习者独立复现和真实水下检测仍待开展。

下一份想写的报告会把**同一张图的真实标注与预测放在一起**，标出一处值得解释的命中、漏检或误检，再写清权重、阈值和图片来源。[结项步骤](docs/yolov5-study-plan.md#capstone) · [已有成果与证据](showcase/README.md)
