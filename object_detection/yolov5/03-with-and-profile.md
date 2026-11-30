# with、上下文管理与计时对象

[← 目标检测笔记](../README.md) · [来源与版本](source.md) · [下一篇：卷积](04-convolution-and-training.md)

## with 怎样使用

`with` 用于让对象管理一段代码进入前和退出时的操作。它不是循环，代码块不会因为 `with` 而反复执行。

教学示例：

```python
with open("test.txt", "r", encoding="utf-8") as f:
    content = f.read()
    print(content)
```

`open(...)` 先打开文件，再进入上下文，在代码块内读取；退出时自动关闭。进入成功后，即使代码块抛出异常，也会执行退出操作。异常是否继续向外传播，由退出方法的返回值决定。

## 怎么才算支持上下文管理

对于普通 `with`，对象的类需要实现或继承上下文管理协议：

| 方法 | 作用 |
| --- | --- |
| `__enter__(self)` | 进入时调用；返回值可以交给 `as` 后的变量 |
| `__exit__(self, exc_type, exc_value, traceback)` | 退出时调用；接收异常信息 |

正常退出时，三个异常参数均为 `None`。出现异常时，`__exit__` 返回真值可抑制该异常；返回 `None` 或假值则继续传播。若 `__enter__` 本身失败，相应的 `__exit__` 不会执行。

## 计时对象就是程序里的秒表

上游创建了三个 `Profile` 实例：

```python
dt = (Profile(), Profile(), Profile())
```

`dt[0]` 统计预处理，`dt[1]` 统计推理代码块，`dt[2]` 统计 NMS。每只“秒表”保存开始时间、本次耗时和累计耗时。

上游 `Profile` 中的关键方法：

```python
def __enter__(self):
    self.start = self.time()
    return self

def __exit__(self, type, value, traceback):
    self.dt = self.time() - self.start
    self.t += self.dt
```

因此 `with dt[0]:` 依次执行：记录开始时间 → 执行预处理代码 → 计算并累计耗时。

- `dt[0].dt`：这一次代码块的耗时，单位为秒。
- `dt[0].t`：这只计时对象累计记录的耗时。
- 外层变量 `dt` 是三个对象组成的元组，内部属性 `.dt` 是单次耗时，二者含义不同。

该类的 `time()` 在 CUDA 可用时会先同步 GPU，再取得时间，避免只计到异步任务提交的时间。推理块如果同时创建目录或保存特征图，这些操作也会计入该块耗时。

## as 接收什么

```python
with dt[0] as timer:
    ...
```

这里 `__enter__()` 返回 `self`，所以 `timer` 就是 `dt[0]`。一般情况下，`as` 接收的是进入方法的返回值，不保证总是原对象。
