<h1 align="center">UTDR</h1>

<p align="center">
  <b>水下目标识别与检测 · 学习手记</b><br>
  <sub>从一张图像开始，记录概念、实验和自己的判断。</sub>
</p>

<p align="center">
  <a href="#focus">研究兴趣</a> ·
  <a href="#route">学习路线</a> ·
  <a href="#yolov5">YOLOv5 阅读</a> ·
  <a href="#journal">学习日志</a> ·
  <a href="#resources">资料与目录</a> ·
  <a href="#results">成果与总结</a>
</p>

<p align="center">
  <img src="assets/images/baker-reef.jpg" width="900" alt="贝克岛珊瑚礁上方的鱼群，远处的鱼逐渐融入蓝色海水">
  <br><sub>贝克岛珊瑚礁调查 · <a href="https://www.fisheries.noaa.gov/science-blog/sea-tales-deep-dives-and-shallow-reefs#schooling-jacks">Jeffrey Milisen / NOAA Fisheries</a></sub>
</p>

我是一名准研零学生，开始时只懂一点 Python，每天能学一两个小时。想借这个仓库，慢慢弄清楚计算机怎样从水下图像中认出海洋生物，又怎样在一幅复杂画面里找到它们。

这里会留下每天的笔记、做错的题和跑过的实验。现在的内容还很基础；等独立实验做起来，我也希望这里能展示自己的结果，让别人看得懂我是怎么得出结论的。

## 现在走到哪里了

<!-- LEARNING:SUMMARY:START -->
*最近记录 2026-12-07 · 13 篇笔记*
<!-- LEARNING:SUMMARY:END -->

目前一边复查**训练基础**，一边学习 **YOLOv5 目标检测**。按最新[源码学习路线](docs/learning-guide.md)，当前进入[网络结构第一节：三个检测尺度](object_detection/yolov5/11-model-layout-and-three-scales.md)，从配置看 640×640 输入怎样对应 80×80、40×40、20×20 三路特征，为解释 [1,25200,85] 做准备；整网形状实验尚未运行。

四点[教学实验](machine_learning/experiments/01_four_points/README.md)已由助手准备并运行，接下来读懂核心代码、解释实际结果，再尝试自己的运行与设置对照。独立训练与实际 YOLOv5 检测运行仍待开展。[查看学习路线与当前状态](docs/learning-guide.md)

<a id="yolov5"></a>

## 正在阅读：YOLOv5 怎样完成一次检测

**来源说明：当前目标检测学习基于 Ultralytics 的 [YOLOv5 原项目](https://github.com/ultralytics/yolov5)。** 本地阅读的是 v7.0 发布提交 [`915bbf2`](https://github.com/ultralytics/yolov5/commit/915bbf294bb74c859f0b41f1c23bc395014ea679)，源码发布日期为 2022-11-22。UTDR 用于记录学习过程；模型与推理实现来自上游，源码摘录的来源、固定版本链接与许可见[说明](object_detection/yolov5/source.md)。

| 这次追问的问题 | 阅读入口 |
| --- | --- |
| `path、im、im0s、vid_cap、s` 分别是什么？ | [数据加载器返回值](object_detection/yolov5/01-data-loader.md) |
| 什么是张量，为什么归一化，`im[None]` 是什么？ | [张量与预处理](object_detection/yolov5/02-tensor-preprocessing.md) |
| `with` 怎样调用计时对象？ | [上下文管理与 Profile](object_detection/yolov5/03-with-and-profile.md) |
| 为什么做卷积，卷积核由谁确定？ | [卷积、特征与训练](object_detection/yolov5/04-convolution-and-training.md) |
| 模型输出后为什么还要 NMS？ | [推理与候选框筛选](object_detection/yolov5/05-inference-and-nms.md) |
| `5 + 类别数量` 是什么，返回的是数据还是形状？ | [pred 的内容与形状](object_detection/yolov5/06-prediction-shape.md) |
| `enumerate(pred)` 和 `seen` 怎样记录图片序号与累计数量？ | [按图片遍历与计数](object_detection/yolov5/07-enumerate.md) |
| `if webcam` 中为什么用 `[i]`，copy 与 getattr 是什么？ | [取得当前原图与帧标记](object_detection/yolov5/08-source-image-and-frame.md) |
| 保存路径怎样拼接，gn 和 Annotator 有什么用途？ | [路径、尺寸与绘图准备](object_detection/yolov5/09-save-paths-and-annotation.md) |
| 每个检测框怎样还原、写标签、绘制与裁剪？ | [逐框处理检测结果](object_detection/yolov5/10-process-detections.md) |

当前记录来自问答、源码核对和小型计算，没有把讲解示例当作 YOLOv5 实验结果。先解决当前理解卡点，再根据反馈继续，不将已有讲解篇数当作掌握程度。

[按主题查阅](object_detection/README.md) · [回看最近的学习过程](journal/2026/2026-12-07.md) · [后续记录方式](docs/maintenance.md)

<a id="focus"></a>

## 我想研究的：从看见到认出

先用公开的海洋生物图像学习。这个方向里，我尤其关心**目标识别**：模型凭什么说这是一条鱼，又凭什么把它分到某个类别？认出一个大类和区分外形接近的物种，难度也不一样。

“识别”是一个较宽泛的说法。在这里，先把它落到具体的分类问题上，再学习分类与位置判断怎样一起出现在检测结果里。

| 想回答的问题 | 对应任务 | 结果应该长什么样 |
| --- | --- | --- |
| 给定一张主体明确的图片，它属于哪一类？ | 图像分类 | 一个类别，以及各类别的预测分数 |
| 一张图里有哪些生物，它们在哪里？ | 目标检测 | 每个对象的位置框、类别和预测分数 |
| 某个对象具体占了哪些像素？ | 图像分割 | 对象或类别对应的像素区域，后续按需要再学 |

所以，“识别与检测一体化”首先要理解的是：一次检测结果里，可以同时有**位置与类别**。框画得合适、类别判断正确，是两个都需要检查的问题。这里的任务区分可结合[《动手学深度学习》的检测章节](https://zh.d2l.ai/chapter_computer-vision/object-detection-dataset.html)阅读。

### 水下照片会把问题变得具体

<table>
  <tr>
    <td width="50%" align="center" valign="middle">
      <img src="assets/images/goby-camouflage.jpg" width="440" alt="一条虾虎鱼伏在海底，身上的斑纹与砂砾十分接近">
    </td>
    <td width="50%" align="center" valign="middle">
      <img src="assets/images/swains-fish.jpg" width="440" alt="斯温斯岛附近的梭鱼群，画面中鱼的大小、朝向和遮挡程度各不相同">
    </td>
  </tr>
  <tr>
    <td valign="top">
      <b>轮廓藏在背景里</b><br>
      <sub>这条虾虎鱼的斑纹与砂砾接近。找到它之后，还需要判断哪些特征能帮助分类。</sub>
    </td>
    <td valign="top">
      <b>一幅画面里有很多对象</b><br>
      <sub>鱼群中有远有近，也有遮挡。“图里有鱼”还没有回答每条鱼在哪里。</sub>
    </td>
  </tr>
</table>

<sub>左：Louise Giuseffi / NOAA Fisheries；右：Jeff Milisen / NOAA Fisheries。照片用于观察与说明，未经模型预测。[原文与素材说明](docs/design.md)</sub>

后面看实验时，我想把注意力放在这些具体问题上：哪些类别总被认混，背景变化后还能不能认对，模糊或被遮住的对象该怎样描述。模型给出的高分，也需要和真实标签对照，才能知道它是否可靠。

<a id="route"></a>

## 接下来怎么学

学习顺序会按实际理解情况调整。每天能推进一个小问题就够了，下面几步也可以反复来回走。

### 先弄懂模型怎样学习

从样本、特征、标签和训练过程开始，接着学数据划分、过拟合与评价。遇到损失函数和梯度下降，再补相关的向量、概率和求导。我希望自己能解释一个公式在计算什么，知道某个结果是在什么条件下得到的。

这一段会留下概念笔记和小例题。当前的[机器学习笔记](machine_learning/README.md)会继续往这里补。

### 用分类理解“识别”

先在规模适中的教学数据上完成一次分类实验，读懂输入、标签、模型输出和训练曲线，再学习神经网络与卷积。之后根据数据条件，选择公开海洋生物资料做分类练习。

除了一个总准确率，我还想看每个类别的表现，以及哪些类别容易互相认错。这个阶段希望留下第一份完整实验报告，里面有数据说明、实际结果和错误样本。

### 把对象放回完整画面

现在已经从 YOLOv5 推理代码开始接触目标框和检测结果，遇到张量、卷积等基础问题就停下来补充。后续会在公开民用海洋观测图像中，分别观察漏掉的对象、认错的类别和不合适的位置框。需要像素轮廓时，再进一步了解分割。

这一阶段的成果会同时展示原图、标注和预测结果，并写清评价条件。现在还没有开始这部分实验。

### 再决定要不要增加输入

我最初就好奇，多模态数据融合会不会更好。这个问题先留着：照片、水下声音和声学图像记录的信息不同，两份资料也未必对应同一个时间、地点或对象。

等单一图像的学习和数据说明做扎实后，再了解公开海洋观测中的其他传感器资料。是否继续做视频观察或多模态，取决于能拿到什么数据，以及它是否真的能回答一个具体问题。

更细的主题顺序、每天的安排和阶段检查放在[学习路线](docs/learning-guide.md)。

## 我准备怎样学习和记录

我更想把时间花在理论理解上。一般先读一个概念，画图或手算一个小例子，再用少量代码核对。能解释输入输出、看懂关键计算、改一个设置并检查结果，是现阶段对代码的要求。

AI 可以帮我写辅助代码、解释报错和整理表达。我需要自己判断数据怎么分、指标说明什么、结论有没有证据；笔记里也会保留自己的原始回答，方便以后回头看。

每天大致留出 40～60 分钟学概念，20～30 分钟读代码或做小实验，最后用 10 分钟记下一个新理解和一个没弄懂的问题。时间不够就拆成两天，遇到公式也可以多停几天。

<a id="journal"></a>

## 学习日志

<!-- LEARNING:RECENT:START -->
- 2026-12-07 · [慢速重学：从逆序读取到坐标格式](journal/2026/2026-12-07.md)
- 2026-12-06 · [慢速重学：逐个理解检测结果处理](journal/2026/2026-12-06.md)
- 2026-12-05 · [检测框还原、逐框处理与结果保存](journal/2026/2026-12-05.md)
<!-- LEARNING:RECENT:END -->

按日期记录学到的问题、自己的理解和实验复盘，保留提问与纠错的过程，方便以后回看。

[查看全部记录](journal/README.md)

<details>
<summary>每天怎样添加一篇笔记</summary>

在仓库根目录生成当天的草稿。

```powershell
python scripts/new_entry.py --topic "今天学习的问题"
```

写完后，把文件顶部的 `status: draft` 改成 `status: recorded`，然后刷新日志和首页。

```powershell
python scripts/new_entry.py --refresh
```

首页显示最近三篇记录，完整历史保留在日志索引里。[完整更新说明](docs/maintenance.md) · [每日笔记模板](templates/daily.md)

</details>

<a id="resources"></a>

## 资料与仓库目录

先围绕一份主教材学习，遇到实现细节再查官方文档。后续读过的论文，也会记录它回答了什么问题、用了什么数据，以及哪些结论我还没有验证。

| 资料 | 准备怎样使用 |
| --- | --- |
| [《动手学深度学习》中文版](https://zh.d2l.ai/) | 主教材，按当前主题选择基础、数学与图像章节 |
| [PyTorch 基础教程](https://docs.pytorch.org/tutorials/beginner/basics/intro.html) | 开始神经网络实验时，对照理解数据和训练过程 |
| [Ultralytics YOLOv5](https://github.com/ultralytics/yolov5) | 当前 `detect.py` 推理源码阅读的来源；[版本与许可说明](object_detection/yolov5/source.md) |
| [TorchVision 检测教程](https://docs.pytorch.org/tutorials/intermediate/torchvision_tutorial.html) | 分类基础之后再读，先认识标注和输出的结构 |
| [MBARI · FathomNet](https://www.mbari.org/data/fathomnet/) | 后续调查海洋生物图像与标注的入口，尚未选定实验数据 |

选数据时，会先记下来源和使用许可，再看类别、标注方式与采集背景。首页的照片是阅读配图；后续的训练与评价数据，会另写数据说明。

<details>
<summary>仓库里的内容放在哪里</summary>

| 入口 | 内容 |
| --- | --- |
| [journal](journal/README.md) | 按日期保存的理解、练习与纠错 |
| [python_basic](python_basic/README.md) | 早期 Python 练习，遇到语法问题时回查 |
| [numpy_basic](numpy_basic/README.md) | 图像数组、索引与裁剪示例 |
| [machine_learning](machine_learning/README.md) | 理论学习与已有读书笔记 |
| [object_detection](object_detection/README.md) | YOLOv5 源码阅读、张量、卷积与检测输出笔记 |
| [showcase](showcase/README.md) | 有证据的阶段成果与总结 |
| [templates](templates/daily.md) | 每日笔记和[实验报告模板](templates/result.md) |

新实验会单独保存数据说明、运行方法与结果，完成后再从首页和成果档案链接过去。[历史路线归档](docs/archive/README-before-2026-11-24.md)保留了早期的想法。

</details>

<a id="results"></a>

## 成果与阶段总结

这里会逐步整理独立实验、海洋生物识别结果和阶段复盘。每份报告保留数据说明、运行方法与错误分析，让结果有据可查。

**当前阶段 · 训练基础与检测源码阅读**

正在对照教学实验理解训练流程，并阅读 YOLOv5 推理源码。学习过程与练习收录在[学习日志](journal/README.md)，详细进展见[阶段档案](showcase/README.md)。

| 计划成果 | 完成后展示的内容 | 目前状态 |
| --- | --- | --- |
| 第一份独立分类实验报告 | 数据划分、结果、混淆情况与错误样本 | 待开始 |
| 海洋生物图像识别记录 | 类别说明、真实预测图与容易认错的情况 | 待选数据 |
| 完整画面的检测观察 | 标注与预测的对照，漏检和错分的分析 | 待开展实验 |
| 阶段回顾 | 独立完成了什么，哪些判断改变了，仍有哪些局限 | 随实验积累 |

---

<sub>UTDR · 持续更新的个人学习记录。照片署名、来源与动画说明见[素材说明](docs/design.md)。</sub>
