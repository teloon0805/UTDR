# 目标检测学习记录

[← 返回首页](../README.md) · [按日期回看](../journal/README.md)

从阅读 YOLOv5 的 `detect.py` 开始，把 Python 语法、张量、卷积和检测输出联系起来。这里按主题整理知识，日志保留提问顺序、理解变化和待验证的问题。

## 代码来源

当前学习基于 **Ultralytics 的 [YOLOv5](https://github.com/ultralytics/yolov5)**，本地阅读版本为 **v7.0 发布提交 `915bbf294bb74c859f0b41f1c23bc395014ea679`**，提交日期为 2022-11-22。

UTDR 保存个人学习记录、解释和后续实验；YOLOv5 的模型及推理实现来自上游项目。源码摘录及引用见[来源与版本说明](yolov5/source.md)，相关许可见该版本的原始 `LICENSE`。

## 当前读到哪里

**2026-12-07 最新节奏：稍微加快。** 先连贯讲过[gn 与形状整理](yolov5/10h-gn-view-and-tolist.md)、[标签文本写入](yolov5/10i-save-txt-save-conf-and-writing.md)和[画框文字](yolov5/10j-annotator-box-and-label.md)；当前回到 `detect.py` 第 172–173 行，讲[原图副本与目标裁剪](yolov5/10k-imc-and-save-one-box.md)。以主文件流程推进，标出相关语句和辅助函数位置；仍保留代码与数值，遇到卡点再拆小。

**2026-12-06 起调整为慢速重学。** 学习者反馈上一轮整段解释基本没看懂，尚不能把下面已写过的主题当作掌握进度。重新解释后，[坐标还原](yolov5/10a-rescale-boxes-slowly.md)已反馈理解；继续讲过[行列索引](yolov5/10b-rows-columns-and-colon.md)，并答对[字符串重复](yolov5/10c-comparison-and-string-repeat.md)、[星号接收](yolov5/10d-starred-coordinate-assignment.md)和[逆序读取](yolov5/10e-reversed-detections.md)的具体核对题。讲过[中心位置与宽高](yolov5/10f-xyxy-to-center-width-height.md)后，当前继续[按原图尺寸取比例](yolov5/10g-box-coordinates-as-proportions.md)，其余问题保留在[待讲清单](../journal/2026/2026-12-06.md)，每节展示对应代码。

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
| 9 | [保存路径、尺寸与绘图准备](yolov5/09-save-paths-and-annotation.md) | name、stem、gn、imc 与 Annotator 分别准备什么？ |
| 10 | [逐框处理检测结果](yolov5/10-process-detections.md) | 怎样还原坐标、统计类别、写标签并绘制裁剪？ |

2026-12-03 复习第 8 篇：学习者反馈仍不理解分支判断的意义。已补充“图片列表与单张图片数组”的对比，以及错误使用 `[0]` 时取到字符、像素行的具体例子。小型 NumPy 示例已核对；实际检测与学习者复述仍待完成。[本次复习过程](../journal/2026/2026-12-03.md)。

同日继续讲解第 9 篇的保存路径、日志尺寸、标签坐标归一化与绘图准备。路径和 PyTorch 小型计算示例已运行；真实检测、裁剪与绘框尚未执行。

2026-12-04 继续复习第 8、9 篇：明确 `frame` 是区分处理画面的整数编号，补充视频帧标签后缀、同名 stem 冲突，以及格式串外第三个 `%` 的作用。已运行路径与格式化字符串小示例，未运行模型或创建检测标签文件。[当天记录](../journal/2026/2026-12-04.md)。

2026-12-05 讲解第 10 篇：从 `if len(det)` 读到每个检测框的标签写入、绘制与裁剪。已用源码坐标函数和合成框核对纯计算与格式化，实际模型检测、写出标签、绘图与裁剪尚未运行。[当天记录](../journal/2026/2026-12-05.md)。

2026-12-07 延续上一轮的继续学习请求，完成[逆序读取小节](yolov5/10e-reversed-detections.md)的示例核对，并补做此前受审批服务额度影响的记录同步。行内数据保持原样，只改变读取顺序；没有新的学习者答题反馈。[当天记录](../journal/2026/2026-12-07.md)。

## 把数据流连起来

```mermaid
flowchart TD
    A[图片或视频帧] --> B[加载与缩放填充]
    B --> C[NumPy 数组：通道、高度、宽度]
    C --> D[张量：批次、通道、高度、宽度]
    D --> E[模型生成候选框与类别分数]
    E --> F[NMS 筛选检测结果]
    F --> G[坐标还原、预测标签、绘框与裁剪]
```

其中 `im0s` 保存原图，用于后续绘框；`im` 保存送入模型的数据。推理前后的 `pred` 格式不同，不能把它始终理解成同一种张量。

## 下一步

- 用自己的话解释一个候选框中每个数的意义，区分数据与 `shape`。
- 在实际环境打印 `type(pred)`、主要预测张量的形状，以及 NMS 后单张图片结果的形状。
- 已用合成数组核对 imc 副本和内存裁剪，真实图片裁剪保存、绘图和模型检测仍待开展。下一段为 detect.py 第 176–183 行的结果获取与窗口显示。
- 后续再补充标注、训练与评价指标；每次实验保留运行条件、实际输出和未解决的问题。

[初次阅读过程](../journal/2026/2026-11-30.md) · [最近学习过程](../journal/2026/2026-12-07.md) · [后续怎样持续记录](../docs/maintenance.md)
