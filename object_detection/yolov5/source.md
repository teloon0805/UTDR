# YOLOv5 来源与阅读版本

[← 目标检测笔记](../README.md)

## 上游项目

- 项目：**Ultralytics YOLOv5**。
- 原仓库：[https://github.com/ultralytics/yolov5](https://github.com/ultralytics/yolov5)。
- 本次本地阅读提交：[`915bbf294bb74c859f0b41f1c23bc395014ea679`](https://github.com/ultralytics/yolov5/commit/915bbf294bb74c859f0b41f1c23bc395014ea679)。
- 提交日期：2022-11-22；提交标题：`YOLOv5 v7.0 release updates (#10245)`。
- 笔记整理日期：2026-11-30，使用北京时间。学习日期与源码发布日期不同。

本目录的解释针对以上版本，不将其等同于上游当前最新版。以后阅读不同版本时，应在对应笔记中记录新的提交与差异。

## 源码入口

以下链接固定到上述提交，便于对照本次阅读内容。

| 文件 | 本次关注内容 |
| --- | --- |
| [detect.py](https://github.com/ultralytics/yolov5/blob/915bbf294bb74c859f0b41f1c23bc395014ea679/detect.py#L100-L137) | 加载器选择、预处理、模型推理与 NMS |
| [utils/dataloaders.py](https://github.com/ultralytics/yolov5/blob/915bbf294bb74c859f0b41f1c23bc395014ea679/utils/dataloaders.py#L238-L419) | `LoadImages`、`LoadStreams` 的返回值 |
| [utils/general.py：Profile](https://github.com/ultralytics/yolov5/blob/915bbf294bb74c859f0b41f1c23bc395014ea679/utils/general.py#L163-L180) | 上下文管理与计时 |
| [models/common.py：Conv](https://github.com/ultralytics/yolov5/blob/915bbf294bb74c859f0b41f1c23bc395014ea679/models/common.py#L46-L60) | 卷积、批归一化与激活 |
| [models/common.py：多后端推理](https://github.com/ultralytics/yolov5/blob/915bbf294bb74c859f0b41f1c23bc395014ea679/models/common.py#L506-L589) | 推理返回对象与辅助输出 |
| [models/yolo.py：Detect](https://github.com/ultralytics/yolov5/blob/915bbf294bb74c859f0b41f1c23bc395014ea679/models/yolo.py#L38-L79) | 检测头、`nc + 5` 与预测张量 |
| [utils/general.py：NMS](https://github.com/ultralytics/yolov5/blob/915bbf294bb74c859f0b41f1c23bc395014ea679/utils/general.py#L884-L999) | 置信度、坐标转换和重叠框筛选 |
| [utils/general.py：可选分类器](https://github.com/ultralytics/yolov5/blob/915bbf294bb74c859f0b41f1c23bc395014ea679/utils/general.py#L1057-L1089) | 裁剪目标区域并核对分类结果 |

## 原创内容与引用范围

UTDR 中的主题解释、提问整理、阅读路线与后续实验记录属于个人学习过程，由学习者与 AI 助手协作整理。学习者的原始提问和实际验证情况写入日志，不将助手给出的解释记录为学习者已经独立掌握。

本目录中标明“上游代码”的片段来自 Ultralytics YOLOv5；标明“教学示例”的数字和代码用于解释概念。教学数字不代表实际检测或训练结果。本次通过源码核对了实现，没有执行 YOLOv5 推理或训练。

当前以笔记和固定版本链接记录上游实现，未在 UTDR 内完整复制 YOLOv5 源码。以后增加修改过的上游代码时，需保留原有署名、许可及来源，并说明修改内容。

## 许可来源

本次阅读提交的 [LICENSE](https://github.com/ultralytics/yolov5/blob/915bbf294bb74c859f0b41f1c23bc395014ea679/LICENSE) 为 **GNU General Public License v3.0**。上游代码与摘录的许可来源以该版本原文件及相应文件头为准；这条说明不改变 UTDR 既有内容或其他第三方素材的许可。
