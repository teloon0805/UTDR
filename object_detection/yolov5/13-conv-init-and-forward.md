# 先创建部件，再执行 forward

[← 目标检测笔记](../README.md) · [上一节：第一层配置与形状](12-first-conv-step-by-step.md) · [当日记录](../../journal/2026/2026-12-11.md)

第二阶段“网络结构”，第 03 课的衔接小节。沿用首层输入 `[1,3,640,640]`，输出 `[1,32,320,320]`。这次的问题是，forward 用到的 self.conv、self.bn 和 self.act 是在哪里准备好的？

## 创建这一层

用一个变量保存按首层设置创建的模块，教学调用如下。

```python
layer = Conv(c1=3, c2=32, k=6, s=2, p=2)
```

Conv 是 YOLOv5 定义的一种网络模块，layer 是这次创建出的具体对象。可以再创建其他 Conv，每个对象都有自己的设置和参数。

创建时 Python 会执行这个类的 __init__ 方法。上游 models/common.py 第 50–51 行开头是下面两行。

```python
def __init__(self, c1, c2, k=1, s=1, p=None, g=1, d=1, act=True):
    super().__init__()
```

__init__ 用来准备这个新对象。上面传入的 3、32、6、2、2 对应 c1、c2、k、s、p。self 指正在创建的对象；super().__init__() 完成 PyTorch 网络模块的基础准备，后面才能给它保存子模块。

## 三个部件的来源

源码第 52–54 行创建卷积和 BatchNorm，并保存所选激活部件。为便于读懂，将当前首层参数代入，并保留默认激活分支，可以写成下面的教学形式。它对应默认 g=1、d=1、act=True，显式 p=2 时 autopad 返回 2。

```python
self.conv = nn.Conv2d(3, 32, 6, 2, 2, bias=False)
self.bn = nn.BatchNorm2d(32)
self.act = self.default_act
```

其中 nn 是 torch.nn 的简称，里面提供了 PyTorch 已实现的网络部件。

| 写法 | 这一行做了什么 |
| --- | --- |
| self.conv = nn.Conv2d(...) | 创建二维卷积部件，保存在当前对象的 conv 名下。3、32、6、2、2 依次表示输入通道、输出通道、核大小、步长、填充。bias=False 表示该卷积不额外添加偏置。 |
| self.bn = nn.BatchNorm2d(32) | 创建按 32 个通道配置的 BatchNorm 部件，名字是 bn。 |
| self.act = self.default_act | 把预先定义的默认激活部件保存到 act 名下。源码第 48 行用 default_act = nn.SiLU() 指定了默认使用 SiLU。 |

这里的 Conv 是包含这三个部件的 YOLOv5 模块，nn.Conv2d 是其中执行卷积的 PyTorch 部件。此时它们准备好了，图片还没有传入。BatchNorm 和 SiLU 的数值计算留到后续各自的小节。

## 传入图片

当输入张量 x 准备好之后，调用刚才创建的模块。

```python
y = layer(x)
```

PyTorch 会通过模块调用过程执行 forward。上游第 56–57 行仍然是上一节的代码。

```python
def forward(self, x):
    return self.act(self.bn(self.conv(x)))
```

本次调用时，self 对应 layer，x 对应送进来的图片张量。计算按 conv、bn、act 的顺序执行，得到本例的输出形状 `[1,32,320,320]`。

如果接着处理另一张预处理好的图片，仍可调用同一个 layer。

```python
y1 = layer(x1)
y2 = layer(x2)
```

这两次调用分别执行 forward，复用已准备好的部件和卷积权重。若要另外创建一个新模块，需要再次写 Conv(...)。训练中参数可以被优化器更新，“复用参数”指继续使用这组参数，并不表示训练时数值永远不变。

## 本轮验证和待回答问题

2026-12-11 助手从固定源码提取 autopad 和 Conv，用 CPU、eval 和 no_grad 执行局部核对，没有导入整个 YOLOv5 工程。结果如下。

```text
输入前已有部件：conv / Conv2d，bn / BatchNorm2d，act / SiLU
卷积权重形状：(32, 3, 6, 6)
连续两次输出：(1, 32, 320, 320)，(1, 32, 320, 320)
两次前后参数对象相同：True
```

输入为全零张量，未加载预训练权重。这里只验证局部模块的创建、调用与参数复用，没有运行完整网络、真实图片检测或训练。用户粘贴旧讲解并提出继续请求，尚无新核对答案。

本节核对：已经执行 layer = Conv(...) 后，连续执行两次 layer(x)，每次主要执行的是 __init__，还是 forward？

来源为 Ultralytics YOLOv5 v7.0 的 [Conv 初始化及前向计算](https://github.com/ultralytics/yolov5/blob/915bbf294bb74c859f0b41f1c23bc395014ea679/models/common.py#L46-L57)，上游 [torch.nn 导入](https://github.com/ultralytics/yolov5/blob/915bbf294bb74c859f0b41f1c23bc395014ea679/models/common.py#L18-L23)和 [autopad](https://github.com/ultralytics/yolov5/blob/915bbf294bb74c859f0b41f1c23bc395014ea679/models/common.py#L37-L43)。上游片段与本例教学展开在文中分别说明；[来源与许可](source.md)沿用固定提交。
