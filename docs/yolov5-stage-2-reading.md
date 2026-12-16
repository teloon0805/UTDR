# 第二阶段从哪里读源码

[← 首页](../README.md) · [六阶段总纲](yolov5-study-plan.md) · [已有主题笔记](../object_detection/README.md)

**2026-12-16 更新。** 用户反馈“直接带我开始代码以及相关内容的讲解学习吧，我自己看不太明白”。当前由助手直接逐段带读，从[配置里的三个设置](../object_detection/yolov5/14-config-classes-depth-width.md)开始，用户可以随时插问。下面的文件顺序继续作为导航。

2026-12-15 曾按用户“第二阶段的内容重新开始，告诉我我应该看那部分代码，我会遍读代码，边向你提问”的要求列出位置。第二阶段连接网络配置、模块实现和层间连接，第三阶段再深入预测框的数字与解码。

## 现在先打开这个文件

打开上游源码目录里的 models/yolov5s.yaml，先读第 4–15 行，到第一层 Conv 为止。下面分两段摘出本次优先阅读的部分。

```yaml
nc: 80
depth_multiple: 0.33
width_multiple: 0.50
```

这里设置类别数、网络深度系数和宽度系数。读到不理解的名称就可以提问。

```yaml
# [from, number, module, args]
[-1, 1, Conv, [64, 6, 2, 2]]
```

第二段摘出首层的一个配置项，原文件外层还有包住全部层的列表。当前先辨认这一项的四个部分，以及它选择了名为 Conv 的模块。anchors 的尺寸和作用会在第三阶段结合预测框讲，当前可以标记待问。

## 下一处代码

接着打开 models/common.py 第 46–57 行，先读 Conv 类的默认激活、__init__ 和 forward。这是前面配置所选模块的具体实现。

```python
def forward(self, x):
    return self.act(self.bn(self.conv(x)))
```

读到 autopad(k, p, d) 不明白时，向上查第 37–43 行的 autopad 函数。先将这一层的设置与创建出的处理部件对应起来，然后追踪输入怎样依次计算。

## 第二阶段后续阅读位置

下表按顺序提供后续定位。可以分多次读，问题从当前文件和当前行开始。

| 顺序 | 固定版本源码位置 | 要弄明白的事情 |
| --- | --- | --- |
| 1，当前 | [yolov5s.yaml 第 4–15 行](https://github.com/ultralytics/yolov5/blob/915bbf294bb74c859f0b41f1c23bc395014ea679/models/yolov5s.yaml#L4-L15) | 全局设置、配置项四个部分和第一层 Conv |
| 2 | [Conv 第 46–57 行](https://github.com/ultralytics/yolov5/blob/915bbf294bb74c859f0b41f1c23bc395014ea679/models/common.py#L46-L57)，按需查 [autopad 第 37–43 行](https://github.com/ultralytics/yolov5/blob/915bbf294bb74c859f0b41f1c23bc395014ea679/models/common.py#L37-L43) | 模块在哪里创建，forward 的计算顺序，通道数和高宽怎样变化 |
| 3 | [主干配置第 16–25 行](https://github.com/ultralytics/yolov5/blob/915bbf294bb74c859f0b41f1c23bc395014ea679/models/yolov5s.yaml#L16-L25)，配合 [Bottleneck 第 111–121 行](https://github.com/ultralytics/yolov5/blob/915bbf294bb74c859f0b41f1c23bc395014ea679/models/common.py#L111-L121)、[C3 第 157–168 行](https://github.com/ultralytics/yolov5/blob/915bbf294bb74c859f0b41f1c23bc395014ea679/models/common.py#L157-L168) 和 [SPPF 第 219–234 行](https://github.com/ultralytics/yolov5/blob/915bbf294bb74c859f0b41f1c23bc395014ea679/models/common.py#L219-L234) | 配置中出现一个新模块，就查它的实现。第一遍先看输入、输出和连接，内部细节按问题再展开 |
| 4 | [head 配置第 28–47 行](https://github.com/ultralytics/yolov5/blob/915bbf294bb74c859f0b41f1c23bc395014ea679/models/yolov5s.yaml#L28-L47)，配合 [Concat 第 306–313 行](https://github.com/ultralytics/yolov5/blob/915bbf294bb74c859f0b41f1c23bc395014ea679/models/common.py#L306-L313) | 上采样后哪些特征被拼接，最终哪三层交给 Detect。这里的 head 段包含特征融合与最终检测层 |
| 5 | [DetectionModel 初始化第 167–204 行](https://github.com/ultralytics/yolov5/blob/915bbf294bb74c859f0b41f1c23bc395014ea679/models/yolo.py#L167-L204)、[parse_model 第 299–356 行](https://github.com/ultralytics/yolov5/blob/915bbf294bb74c859f0b41f1c23bc395014ea679/models/yolo.py#L299-L356)、[_forward_once 第 114–125 行](https://github.com/ultralytics/yolov5/blob/915bbf294bb74c859f0b41f1c23bc395014ea679/models/yolo.py#L114-L125) | 先沿配置加载与 parse_model 调用读，再找模块如何创建，最后读网络如何按来源依次执行。其余初始化细节按需回查 |

整网组装中的 DetectionModel 初始化会使用 Detect 计算步长；遇到这处只需先定位调用。Detect 的候选框维度与解码将在第三阶段细读，按具体疑问也可以提前查一小段。

## 边读边问的方式

可以贴出不理解的 3～10 行，附上自己的问题。例如“这里的 c1 从哪里来”“为什么传入 64 却输出 32”“这一步在改数字还是改形状”。助手围绕这段解释，必要时再打开一个相关函数。一次读懂前后衔接的一个小段，接着回到同一文件。

本轮只核对固定版本的文件与行号，没有新增模型运行或用户答题记录。旧首层笔记和局部实验仍可查阅。[上游出处与许可](../object_detection/yolov5/source.md)沿用 Ultralytics YOLOv5 v7.0 提交 915bbf294bb74c859f0b41f1c23bc395014ea679。
