"""四点教学分类器：两个输入、两个 ReLU 单元、一个输出分数。"""

import torch
from torch import nn


class TinyClassifier(nn.Module):
    def __init__(self):
        super().__init__()
        self.hidden = nn.Linear(2, 2)
        self.activation = nn.ReLU()
        self.output = nn.Linear(2, 1)

    def forward(self, inputs):
        features = self.activation(self.hidden(inputs))
        return self.output(features)  # 返回分数 z，尚未经过 Sigmoid。


def make_data():
    inputs = torch.tensor([[0, 0], [1, 1], [0, 1], [1, 0]], dtype=torch.float32)
    targets = torch.tensor([[0], [0], [1], [1]], dtype=torch.float32)
    return inputs, targets


def make_demo_model():
    model = TinyClassifier()
    # 从课堂给定的可分参数开始，观察优化过程，不采用随机初值发现分类规则。
    with torch.no_grad():
        model.hidden.weight.copy_(torch.tensor([[1.0, -1.0], [-1.0, 1.0]]))
        model.hidden.bias.zero_()
        model.output.weight.copy_(torch.tensor([[2.0, 2.0]]))
        model.output.bias.fill_(-1.0)
    return model
