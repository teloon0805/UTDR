"""运行 CPU 四点教学训练，保存真实数值、首步梯度和训练后权重。"""

import argparse
import csv
import json
import platform
from pathlib import Path

import matplotlib
import torch
from torch import nn

from model import make_data, make_demo_model
from plot_results import plot_results


HERE = Path(__file__).resolve().parent


def snapshot(model):
    return {name: value.detach().clone() for name, value in model.named_parameters()}


def as_lists(values):
    return {name: value.tolist() for name, value in values.items()}


def measure(model, inputs, targets, loss_fn):
    with torch.no_grad():
        scores = model(inputs)
        probabilities = torch.sigmoid(scores)
        predictions = (probabilities > 0.5).float()
        true_probabilities = torch.where(targets.bool(), probabilities, 1-probabilities)
        return {
            "loss": loss_fn(scores, targets).item(),
            "accuracy": (predictions == targets).float().mean().item(),
            "mean_true_probability": true_probabilities.mean().item(),
            "p_B": probabilities.flatten().tolist(),
            "predictions": predictions.flatten().int().tolist(),
        }


def run(steps=200, learning_rate=0.1):
    torch.manual_seed(0)
    torch.set_num_threads(1)
    inputs, targets = make_data()
    model = make_demo_model()
    model.train()
    # 该损失把 Sigmoid 和二分类交叉熵合并，输入是分数 z。
    loss_fn = nn.BCEWithLogitsLoss()
    optimizer = torch.optim.SGD(model.parameters(), lr=learning_rate, momentum=0, weight_decay=0)
    result_dir = HERE / "results"
    result_dir.mkdir(exist_ok=True)

    with torch.no_grad():
        features = model.activation(model.hidden(inputs))
        shapes = {"inputs": list(inputs.shape), "hidden_features": list(features.shape),
                  "scores": list(model(inputs).shape), "targets": list(targets.shape)}
    initial = measure(model, inputs, targets, loss_fn)
    history = []

    def record(step, measurements):
        history.append({"step": step, **{key: measurements[key] for key in
                        ["loss", "accuracy", "mean_true_probability"]}})

    record(0, initial)
    first_update = None
    for step in range(1, steps+1):
        before = snapshot(model) if step == 1 else None

        # 重点阅读这五行：清梯度、前向、算损失、反向、更新参数。
        optimizer.zero_grad()
        scores = model(inputs)
        loss = loss_fn(scores, targets)
        loss.backward()

        if step == 1:
            after_backward = snapshot(model)
            unchanged = all(torch.equal(before[name], after_backward[name]) for name in before)
            if not unchanged:
                raise RuntimeError("参数在执行优化器更新前发生了变化。")
            first_update = {
                "before": as_lists(before),
                "gradients": {name: value.grad.detach().tolist()
                              for name, value in model.named_parameters()},
                "after_backward": as_lists(after_backward),
                "parameters_unchanged_after_backward": unchanged,
            }

        optimizer.step()
        if step == 1:
            first_update["after_step"] = as_lists(snapshot(model))
        record(step, measure(model, inputs, targets, loss_fn))

    final = measure(model, inputs, targets, loss_fn)
    torch.save(model.state_dict(), result_dir / "weights.pt")
    reloaded = make_demo_model()
    reloaded.load_state_dict(torch.load(result_dir / "weights.pt", weights_only=True, map_location="cpu"))
    reloaded.eval()
    with torch.no_grad():
        reload_difference = (reloaded(inputs)-model(inputs)).abs().max().item()
    if reload_difference != 0:
        raise RuntimeError("重新加载权重后，预测分数与保存前不一致。")

    with (result_dir / "history.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(history[0]))
        writer.writeheader()
        writer.writerows(history)
    run_data = {
        "purpose": "Assistant-run teaching demonstration; no generalization evaluation.",
        "environment": {"python": platform.python_version(), "torch": torch.__version__,
                        "matplotlib": matplotlib.__version__, "device": "cpu"},
        "configuration": {"steps": steps, "learning_rate": learning_rate, "batch_size": 4,
                          "optimizer": "SGD", "momentum": 0, "weight_decay": 0,
                          "seed": 0, "initialization": "manual classroom parameters"},
        "inputs": inputs.tolist(), "targets": targets.flatten().int().tolist(),
        "shapes": shapes,
        "parameter_count": sum(value.numel() for value in model.parameters()),
        "initial": initial, "first_update": first_update, "final": final,
        "final_parameters": as_lists(snapshot(model)),
        "checkpoint_reload_max_abs_score_difference": reload_difference,
    }
    (result_dir / "run.json").write_text(json.dumps(run_data, indent=2, ensure_ascii=False)+"\n",
                                         encoding="utf-8")
    plot_results(result_dir)
    print("Shapes:", shapes)
    print(f"Initial loss={initial['loss']:.6f}, accuracy={initial['accuracy']:.1%}")
    print(f"Final   loss={final['loss']:.6f}, accuracy={final['accuracy']:.1%}")
    print("Parameters unchanged after backward:", first_update["parameters_unchanged_after_backward"])
    print("First hidden weight:", first_update["before"]["hidden.weight"][0][0],
          "gradient:", first_update["gradients"]["hidden.weight"][0][0],
          "after step:", first_update["after_step"]["hidden.weight"][0][0])
    print("Checkpoint reload score difference:", reload_difference)
    print("Saved results:", result_dir)
    return run_data


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--steps", type=int, default=200)
    parser.add_argument("--learning-rate", type=float, default=0.1)
    args = parser.parse_args()
    if args.steps < 1 or args.learning_rate <= 0:
        parser.error("更新次数和学习率须为正数。")
    run(args.steps, args.learning_rate)
