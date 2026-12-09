# 首页排版与素材

[返回首页](../README.md)

## 海洋蓝配色

2026-11-26 记录：后续学习图示以蓝色系、海洋色系为主。

| 用途 | 颜色 | 色值 |
| --- | --- | --- |
| 标题、正文与起点 | 深海蓝 | `#153B57` |
| 主强调色 | 海洋蓝 | `#1D6FA5` |
| 辅助强调色 | 青蓝 | `#1685A8` |
| 第二组对照 | 深蓝 | `#285FA3` |
| 次要曲线 | 浅海蓝 | `#7AAAC6` |
| 背景 | 浅蓝白 | `#F4F9FD` |

同一张图尽量使用两三种主要颜色。不同情况同时用实线、虚线、圆点、菱形或文字区分，保持缩小后可读。照片优先选择海洋观测实拍；灰度数组等具有数值含义的图保留原有数据映射。

## 排版

2026-12-10 更新。[首页](../README.md)顶端采用仓库自绘的[鱼群矢量封面](../assets/images/utdr-cover.svg)。项目名字样和礁鱼线稿为本次绘制，英文副题使用仓库附带的 [DM Mono 字体及许可](../assets/fonts/DMMono-OFL.txt)，转为轮廓以便跨设备显示。图中不含实测位置或预测结果。当前课、六阶段计划和真实学习记录在图外使用可点击文字，缩小封面后仍可直接导航。

两张 NOAA 实拍照片放在同一组，用来讨论伪装与遮挡。原封面使用的贝克岛照片仍在下方摄影索引中。教学曲线和逐题记录继续收在实验报告与日志，首页提供入口。

首页从个人起点与当前课展开，随后是六阶段路线、海洋观测问题、日志和成果。顶部提供当前课与计划入口，补充资料收进折叠区。维护命令见[更新说明](maintenance.md)。

首页成果区保持简洁，集中呈现独立实验、识别结果与阶段总结。基础习题、逐题回答、数组演示和教学训练曲线保留在学习记录、阶段档案或实验报告中，通过链接查看。2026-11-30 根据使用者反馈调整，不再把这些练习展开作为首页成果。

照片围绕具体的视觉观察问题选取。后续有独立实验结果后，再按主题选择有代表性的预测图与评价结果放入首页。

## 摄影

三张照片均来自 NOAA Fisheries 的 [Sea Tales of Deep Dives and Shallow Reefs](https://www.fisheries.noaa.gov/science-blog/sea-tales-deep-dives-and-shallow-reefs)，保留原始下载文件，仅通过页面布局缩放显示。照片用于学习主页的配图与观察说明，未添加预测框，不是实验输出。

| 仓库文件 | 内容与署名 | 原始图片 |
| --- | --- | --- |
| [baker-reef.jpg](../assets/images/baker-reef.jpg) | 贝克岛珊瑚礁上的鱼群；Jeffrey Milisen / NOAA Fisheries | [NOAA 图片](https://media.fisheries.noaa.gov/dam-migration-miss/1280_cF5Y6JgPfN56.jpg?1529357483=) |
| [goby-camouflage.jpg](../assets/images/goby-camouflage.jpg) | 与海底砂砾颜色相近的虾虎鱼；Louise Giuseffi / NOAA Fisheries | [NOAA 图片](https://media.fisheries.noaa.gov/dam-migration-miss/1280_cyH4DbhdKpg5.jpg?1531174851=) |
| [swains-fish.jpg](../assets/images/swains-fish.jpg) | 斯温斯岛附近的黑鳍梭鱼群；Jeff Milisen / NOAA Fisheries | [NOAA 图片](https://media.fisheries.noaa.gov/dam-migration-miss/1280_Y5ZBy3BPjW97.jpg?1529708905=) |

使用依据：[NOAA Fisheries 图片与版权政策](https://www.fisheries.noaa.gov/national/about-us/website-policies-and-disclaimers#copyright-policy)。图片按原文署名；引用不代表 NOAA 对本项目的认可。

## 动画与字体

裁剪动图取自第一课的灰度数组，播放一次后停在最后一帧。相同内容可查看[静态图](../assets/images/array-crop.png)，生成代码见 [build_visuals.py](../scripts/build_visuals.py)。

动图使用 DM Mono 字体。[字体许可](../assets/fonts/DMMono-OFL.txt)

## 损失曲线教学图

[参数与损失图](../assets/images/parameter-loss.png)由公式 `L = (2w - 6)²` 生成。两幅图使用相同坐标范围，对比从同一个起点进行不同幅度的参数调整，属于单样本教学示意，不是实际训练曲线。

[梯度方向图](../assets/images/gradient-direction.png)沿用同一公式，标出两个位置的切线以及减小损失的局部更新方向，用圆点与菱形辅助区分。

生成代码见 [plot_parameter_loss.py](../scripts/plot_parameter_loss.py)，依赖 matplotlib（已列在 [numpy_basic/requirements.txt](../numpy_basic/requirements.txt)），中文标签使用系统中文字体，如微软雅黑或 Noto Sans CJK SC。

```powershell
python scripts/plot_parameter_loss.py
```

## 特征、权重与偏置示意图

[双输入线性打分模型](../assets/images/feature-model.png)展示 `z = w1*x1 + w2*x2 + b` 的计算关系，沿用海洋蓝配色。输入特征由样本提供，权重和偏置是训练学习的参数，输出为分数。

生成代码见 [plot_feature_model.py](../scripts/plot_feature_model.py)，依赖与中文字体要求同上。

```powershell
python scripts/plot_feature_model.py
```

## 灰度像素示意图

[灰度与数值](../assets/images/grayscale-values.png)用五个被放大的像素展示常见 8 位灰度值与明暗的对应关系。背景与说明文字沿用海洋蓝配色，像素区域按对应数值显示真实灰度。

生成代码见 [plot_grayscale.py](../scripts/plot_grayscale.py)，依赖与中文字体要求同上。

```powershell
python scripts/plot_grayscale.py
```

## 决策边界教学图

[两组样本分布](../assets/images/linear-boundary.png)用深海蓝圆点与青蓝菱形表示两种真实类别。左图画出可分开样本的一条直线，右图保留为课堂观察题，属于人工构造的教学数据。

[左图读图示意](../assets/images/boundary-reading.png)进一步区分真实标签与模型预测区域，并加入真实类别未知的新样本，帮助理解如何按规则作出预测。

[同类连线图](../assets/images/boundary-crossing.png)连接两对同类样本，显示线段在中间相交，辅助理解为什么单一直线无法把交错分布的两类完全分开。图中两条连线是几何辅助线，分别用实线与虚线区分。

生成代码见 [plot_decision_boundary.py](../scripts/plot_decision_boundary.py)，依赖与中文字体要求同上。

```powershell
python scripts/plot_decision_boundary.py
```

## 特征变换教学图

[从两个输入到差异特征](../assets/images/feature-transform.png)沿用四个交错分布的教学样本，展示手工设计的 `u = |x1 - x2|` 怎样改变表示。右图中同类的两个样本在 u 轴上重合，标注了每处样本数量。真实标签保持不变。

生成代码见 [plot_feature_transform.py](../scripts/plot_feature_transform.py)，依赖与中文字体要求同上。

```powershell
python scripts/plot_feature_transform.py
```

## 小型分类器的前向计算

[隐藏特征到分类输出](../assets/images/classifier-forward.png)沿用输入 (0, 1)，标出两个 ReLU 单元、输出分数和类别概率。隐藏层和输出层均采用讲解时手工设置的参数，未运行模型训练。

生成代码见 [plot_classifier_forward.py](../scripts/plot_classifier_forward.py)，依赖与中文字体要求同上。

```powershell
python scripts/plot_classifier_forward.py
```

## 链式法则教学图

[两段计算的局部变化率](../assets/images/chain-rule.png)使用 `h = 2w`、`L = (h - 6)²`，在 w=2 处展示变化率如何相乘得到参数梯度。图中的损失值、局部变化率和最终梯度分别标注，未执行参数更新。

生成代码见 [plot_chain_rule.py](../scripts/plot_chain_rule.py)，依赖与中文字体要求同上。

```powershell
python scripts/plot_chain_rule.py
```

## 批次数组形状教学图

[输入、概率与标签的形状](../assets/images/batch-shapes.png)沿用四点例子，逐行对应输入、B 的预测概率和真实标签。此处为每个样本输出一个 B 概率，标签按 A=0、B=1 存成一列，因此两者均为 (4, 1)。这些形状是本例的数据安排。

生成代码见 [plot_batch_shapes.py](../scripts/plot_batch_shapes.py)，依赖与中文字体要求同上。概率仍来自手工设置参数的前向计算。

```powershell
python scripts/plot_batch_shapes.py
```

## 实际教学训练曲线

[四点教学训练曲线](../machine_learning/experiments/01_four_points/results/training-curves.png)读取实际保存的 CSV，分别展示平均损失与训练准确率。沿用海洋蓝配色，完整保留中间波动。

数据来自助手执行的教学训练，全部四点用于训练。图的生成代码为 [plot_results.py](../machine_learning/experiments/01_four_points/plot_results.py)，配置与原始结果见[实验报告](../machine_learning/experiments/01_four_points/README.md)。
