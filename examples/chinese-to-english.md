# Chinese-to-English Revision

## Input

针对当前方法在小样本条件下性能不稳定的问题，本文提出 X 模型，并在 3 个公开数据集上开展了实验，结果表明 X 平均提高了 4.2 个百分点，说明本方法具有很好的泛化能力。

## Refined text

Existing methods show unstable performance when training data are limited. We therefore developed model X and evaluated it on three public datasets. Across these evaluations, model X improved the target metric by an average of 4.2 percentage points. This average result does not by itself establish generalization beyond the evaluated datasets.

## Why it is better

- `信息顺序`：把原句拆成问题、方法、结果和边界四个可独立核对的命题。
- `术语一致`：始终使用 `model X`，避免同一对象在英文中反复换名。
- `主张强度`：平均提升不代表每个数据集都获得一致提升，也不足以证明已评估数据集之外的泛化能力。
- `格式保护`：保留 `3` 个数据集和平均 `4.2` 个百分点的结果。
