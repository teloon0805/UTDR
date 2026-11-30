# 目标检测学习记录

[← 返回首页](../README.md) · [按日期回看](../journal/README.md)

从阅读 YOLOv5 的 `detect.py` 开始，把 Python 语法、张量、卷积和检测输出联系起来。这里按主题整理知识，日志保留提问顺序、理解变化和待验证的问题。

## 代码来源

当前学习基于 **Ultralytics 的 [YOLOv5](https://github.com/ultralytics/yolov5)**，本地阅读版本为 **v7.0 发布提交 `915bbf294bb74c859f0b41f1c23bc395014ea679`**，提交日期为 2022-11-22。

UTDR 保存个人学习记录、解释和后续实验；YOLOv5 的模型及推理实现来自上游项目。源码摘录及引用见[来源与版本说明](yolov5/source.md)，相关许可见该版本的原始 `LICENSE`。

## 当前读到哪里

2026-11-30 已逐段讲解到 NMS 之后的按图片遍历、累计计数，以及 `if webcam` 分支取得路径、原图副本与帧标记。此前重点追问了 `pred` 的内容、形状以及 `5 + 类别数量` 的含义。状态为“已讲解、待学习者复述与实际检测核对”，没有运行 YOLOv5 检测或训练；`enumerate` 的普通列表示例已运行。

| 顺序 | 笔记 | 核心问题 |
| --- | --- | --- |
| 1 | [数据加载器的五个返回值](yolov5/01-data-loader.md) | `path, im, im0s, vid_cap, s` 分别是什么？ |
| 2 | [张量与输入预处理](yolov5/02-tensor-preprocessing.md) | 为什么转张量、除以 255、添加批次维度？ |
| 3 | [`with` 与计时对象](yolov5/03-with-and-profile.md) | 什么对象能配合 `with`，`Profile` 怎样计时？ |
| 4 | [卷积、特征与训练](yolov5/04-convolution-and-training.md) | 为什么用卷积，卷积核怎样确定？ |
| 5 | [推理与 NMS](yolov5/05-inference-and-nms.md) | 推理参数、重叠框筛选和可选分类器怎样工作？ |
| 6 | [预测数据与形状](yolov5/06-prediction-shape.md) | 返回的是数量、形状，还是具体数据？ |
| 7 | [enumerate、seen 与按图片遍历](yolov5/07-enumerate.md) | 怎样取得图片序号、累计处理数量，并计算平均耗时？ |
| 8 | [路径、原图与帧标记](yolov5/08-source-image-and-frame.md) | 为什么分流输入与文件输入，copy 和 getattr 有什么作用？ |

## 把数据流连起来

```mermaid
flowchart TD
    A[图片或视频帧] --> B[加载与缩放填充]
    B --> C[NumPy 数组：通道、高度、宽度]
    C --> D[张量：批次、通道、高度、宽度]
    D --> E[模型生成候选框与类别分数]
    E --> F[NMS 筛选检测结果]
    F --> G[坐标还原、绘框和保存：待继续阅读]
```

其中 `im0s` 保存原图，用于后续绘框；`im` 保存送入模型的数据。推理前后的 `pred` 格式不同，不能把它始终理解成同一种张量。

## 下一步

- 用自己的话解释一个候选框中每个数的意义，区分数据与 `shape`。
- 在实际环境打印 `type(pred)`、主要预测张量的形状，以及 NMS 后单张图片结果的形状。
- 已讲解按图片遍历与原图取得，接着阅读 `scale_boxes`、绘框与保存。
- 后续再补充标注、训练与评价指标；每次实验保留运行条件、实际输出和未解决的问题。

[本次提问过程](../journal/2026/2026-11-30.md) · [后续怎样持续记录](../docs/maintenance.md)
