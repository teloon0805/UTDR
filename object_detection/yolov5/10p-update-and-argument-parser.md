# 按源码继续：可选权重整理与命令行参数解析

[← 目标检测笔记](../README.md) · [上一组：耗时与结果日志](10o-timing-and-result-logs.md) · [当天记录](../../journal/2026/2026-12-07.md)

本组先读 detect.py 第 213–214 行，完成 run 函数末尾的可选分支，再进入第 217–249 行的 parse_opt。参数选项很多，本轮先用 source、conf-thres 和 save-txt 三个已见过的选项理解解析过程，其他选项后续按组复习。

## update 为 True 时，整理已有权重文件

```python
if update:
    strip_optimizer(weights[0])
```

update 默认 False，普通检测跳过这一分支。显式给出 --weights demo.pt 时，权重参数收集为列表 ['demo.pt']，weights[0] 取其中第一个路径。

strip_optimizer 的实现位于 utils/general.py 第 1002–1015 行。优化器负责训练时怎样调整模型参数，它也保存自己的训练状态；推理通常用不到这些训练状态。

这个函数读取已有权重，移除优化器等训练状态；存在 ema 项时会选用其中的模型，还会把模型转为半精度、关闭参数梯度等。这里的 update 是整理已有文件的操作。

关键保存语句为：

```python
torch.save(x, s or f)
```

函数第二个参数 s 默认空字符串，调用时没有另给输出路径，因此使用原路径 f 保存，会改写指定权重文件。本轮只阅读实现，没有调用 strip_optimizer、加载或修改任何权重。

### 固定版本的参数类型细节

源码 --weights 的默认值是 Path，显式提供该选项时 nargs='+' 收集为列表。本轮实际解析核对了这个差异：没有 --weights 时是 Path；给出一个或多个路径时是列表。

因此 weights[0] 的“取第一个路径”说明以列表为前提。该固定版本直接索引的 update 分支存在这个类型前提；没有运行“仅 --update、未显式提供 --weights”的权重处理分支。帮助文字写 update all models，但这里实际调用使用的是 weights[0]，不将帮助文字扩大解释为遍历所有路径。

## parse_opt 创建命令行参数解析器

```python
def parse_opt():
    parser = argparse.ArgumentParser()
```

这是函数定义的开头。argparse 是 Python 自带的命令行参数解析工具；parser 可以先理解为“按照指定规则读取选项的工具”。

parse_opt 虽写在 run 定义之后，脚本底部的入口会先调用它，再把参数交给 main 和 run。文件中的定义顺序与实际调用顺序分别理解，入口下一组再展开。

## add_argument 声明一个选项怎样读取

先摘出第 220 行：

```python
parser.add_argument('--source', type=str, default=ROOT / 'data/images', help='file/dir/URL/glob/screen/0(webcam)')
```

| 写法 | 作用 |
| --- | --- |
| '--source' | 命令行中的选项名称 |
| type=str | 用户提供的值按字符串解析 |
| default=... | 没有提供该选项时使用的值 |
| help=... | 请求帮助时显示的说明 |

显式提供 --source cat.jpg，解析后就可以通过 opt.source 取得字符串 cat.jpg。ROOT 是程序前面确定的项目根目录，斜杠用于拼出默认图片目录。

再看第 223 行：

```python
parser.add_argument('--conf-thres', type=float, default=0.25, help='confidence threshold')
```

type=float 把命令行文字转换成小数，例如 0.4。没有提供时采用默认值 0.25。

argparse 会把选项名内部的连字符改成下划线，因此读取时是 opt.conf_thres。[Python argparse 官方说明](https://docs.python.org/3/library/argparse.html#dest)。

## store_true 声明一个出现即开启的开关

```python
parser.add_argument('--save-txt', action='store_true', help='save results to *.txt')
```

本选项默认 False，命令行中出现 --save-txt 就设为 True，后面不再跟 True 这个值。前面见过的 view-img、save-conf、save-crop 等开关使用相同模式。[Python action 说明](https://docs.python.org/3/library/argparse.html#action)。

## parse_args 读取命令行，返回参数记录

```python
opt = parser.parse_args()
```

得到一个保存各选项值的对象 opt，可以先把它理解为参数记录表，通过 opt.source 等字段读取。示例命令仅用于说明：

```powershell
python detect.py --weights demo.pt --source cat.jpg --conf-thres 0.4 --save-txt
```

对应字段为：

```python
opt.weights     # ['demo.pt']
opt.source      # 'cat.jpg'
opt.conf_thres  # 0.4
opt.save_txt    # True
opt.update      # False
```

参数解析在这里先记录选项，图片读取与模型加载由后面的运行流程处理。文件名是教学占位，本轮没有执行这条完整检测命令。

函数最后通过 `return opt` 把参数记录交给调用者。源码还在返回前整理 imgsz 并打印参数，下一组讲这几行，再看参数怎样传给 run。

### 默认值的类型按实际代码理解

type 说明的是输入转换规则。argparse 对字符串形式的默认值应用转换，非字符串默认值直接使用；因此本版本 ROOT / 'data/images' 这样的默认 Path 不会自动变成 str。上面的 cat.jpg 字符串结果来自显式提供 --source。[Python default 说明](https://docs.python.org/3/library/argparse.html#default)。

## 实际核对与状态

2026-12-07 助手提取固定源码 parse_opt 函数，只提供 argparse、教学根目录 Path('yolov5') 和参数打印替身，实际解析人工命令行：

- 无附加选项：conf_thres=0.25、save_txt=False、update=False，默认 weights 为 Path。
- 显式给 demo.pt、cat.jpg、0.4 和 --save-txt：得到上面列出的对应字段，weights 为列表。
- 显式给 --weights demo.pt --update：仅核对 update=True 和首个路径 demo.pt，没有执行整理函数。
- 给出 first.pt、second.pt：得到两个路径组成的列表。

完整源码的 imgsz 整理也随解析函数执行，默认结果为 [640,640]，其含义留下一组讲解。没有导入整个检测模块，没有加载、下载、整理权重或运行模型；没有改动默认环境依赖。

用户原始回复为“继续”，没有新的独立答题，不据此推断已掌握。下一组继续 imgsz 的别名、多个值与展开，以及 vars(opt)、run(**vars(opt)) 和脚本入口。

来源：[run 末尾的可选整理](https://github.com/ultralytics/yolov5/blob/915bbf294bb74c859f0b41f1c23bc395014ea679/detect.py#L213-L214)、[参数解析函数](https://github.com/ultralytics/yolov5/blob/915bbf294bb74c859f0b41f1c23bc395014ea679/detect.py#L217-L249)、[strip_optimizer 实现](https://github.com/ultralytics/yolov5/blob/915bbf294bb74c859f0b41f1c23bc395014ea679/utils/general.py#L1002-L1015)、[调用入口](https://github.com/ultralytics/yolov5/blob/915bbf294bb74c859f0b41f1c23bc395014ea679/detect.py#L252-L259)。[来源与许可说明](source.md)。

## 同日后续：学习重点调整

用户随后询问这些后半段内容对目标检测学习的帮助。助手承认配套脚本细节讲得过细，当前转回检测框、置信度、IoU/NMS 与实际预测；上面原定的 imgsz、vars 和入口细读改为按需查阅，保留为历史安排。[最新学习路线](../../docs/learning-guide.md)与[当日原始反馈](../../journal/2026/2026-12-07.md)说明这次调整。本篇保留作工程参考，不代表用户已独立掌握。
