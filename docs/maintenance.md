# 怎样持续更新

[← 返回首页](../README.md)

## 新增一天的记录

在项目根目录打开终端：

```powershell
python scripts/new_entry.py --topic "今天的问题"
```

脚本只使用 Python 标准库，默认按北京时间创建 `journal/年份/YYYY-MM-DD.md`。已经有当天记录时，会提示编辑现有文件，保护原内容。

想明确指定日期，可以使用下面的形式；将示例日期改为实际学习日期：

```powershell
python scripts/new_entry.py --date 2026-11-25 --topic "训练集、验证集与测试集"
```

可以先查看将创建的路径：

```powershell
python scripts/new_entry.py --date 2026-11-25 --topic "训练集、验证集与测试集" --preview
```

## 整理完成后刷新

填写记录里的五个部分。整理好后，将文件顶部的 `status: draft` 改为 `status: recorded`，再执行：

```powershell
python scripts/new_entry.py --refresh
```

脚本自动更新日志目录、首页最近三篇记录，以及首页的记录数量与日期。`recorded` 表示笔记已成文，不表示完成了整个主题的学习。草稿会单独标注。

首页两组 `LEARNING` 注释之间的内容和日志索引由脚本维护；其他正文可以直接编辑。

## 增加图片与成果

1. 学习图示放在 `assets/images/`，在记录里补充文字说明和来源。
2. 实验结果按[成果模板](../templates/result.md)写在 `showcase/`，注明数据、设置、指标和运行方式。
3. 在[成果档案](../showcase/README.md)添加详细记录。首页最后的成果区保留简洁概览与报告入口；独立实验完成后，再选择有代表性的结果展示。基础习题与教学示例放在对应记录中。

示例数据和真实实验结果要分别说明。原始数据通常通过来源链接获取，是否可重新分发以数据许可为准。

## 后续学习内容怎样持续同步

按学习者 2026-11-30 的要求，UTDR 持续记录当前及后续目标识别与检测学习。在本项目的关联工作区继续学习时，按以下方式维护：

1. **当天过程**：追加到北京时间对应的 `journal/年份/YYYY-MM-DD.md`。同一天已有记录时补充原文件，保留此前内容与原始回答。
2. **可复习知识**：YOLOv5 内容补入 `object_detection/yolov5/` 的对应主题；新主题再新增笔记，并更新 `object_detection/README.md`。
3. **证据与状态**：区分用户提问、助手讲解、用户复述、源码核对和实际运行；没有执行的实验保留为待验证，不生成虚构结果。
4. **首页展示**：更新当前学习进度、必要的主题入口和学习路线，再运行 `python scripts/new_entry.py --refresh` 更新日期索引。同一天补充主题不会增加按日期统计的笔记篇数。
5. **提交同步**：检查本次修改、相对链接和代码来源，只提交本次学习相关文件，再同步到 `teloon0805/UTDR`。现有用户授权适用于本项目的后续学习记录，无须每次重复确认；用户更改要求时以新要求为准。

YOLOv5 的来源、固定阅读版本与许可入口见[说明](../object_detection/yolov5/source.md)。以后更换源码版本时，在新记录中注明版本差异，保留旧笔记的阅读依据。

仓库的 [AGENTS.md](../AGENTS.md) 保存上述协作约定，供后续在该项目中工作的助手读取。同步依赖当次工作会话执行；若远端访问失败，应保留本地记录并明确报告待同步状态。它不是定时任务，也不会采集其他未提供的会话内容。

## 提交到 GitHub

先查看本次修改，再按实际修改的文件暂存、提交。例如只更新一篇日志和索引时：

```powershell
git status
git diff
git add README.md journal/README.md journal/2026/2026-11-30.md
git commit -m "docs: record today's learning"
git push origin main
```

将示例日期替换为本次修改的日志文件。同时修改主题笔记、图片或成果档案时，逐项加入相关文件，先核对暂存差异再提交。

## 图片维护

裁剪动图和静态图由 `scripts/build_visuals.py` 生成，使用 Pillow 和仓库里附有许可的 DM Mono 字体。

```powershell
python scripts/build_visuals.py
```

封面摄影署名和图片来源见[素材说明](design.md)。
