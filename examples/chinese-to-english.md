# Chinese-to-English Revision

## Input

针对当前方法在小样本条件下性能不稳定的问题，本文提出 X 模型，并在 3 个公开数据集上开展了实验，结果表明 X 平均提高了 4.2 个百分点，说明本方法具有很好的泛化能力。

## Refined text

Existing methods show unstable performance when training data are limited. We therefore developed model X and evaluated it on three public datasets. Model X improved the target metric by an average of 4.2 percentage points. This result shows consistent gains across the evaluated datasets, although broader generalization requires validation in other settings.

## Why it is better

- `信息顺序`：把原句拆成问题、方法、结果和边界四个可独立核对的命题。
- `术语一致`：始终使用 `model X`，避免同一对象在英文中反复换名。
- `主张强度`：三个公开数据集支持“在已评估数据集上表现一致”，但不足以证明所有场景中的泛化能力。
- `格式保护`：保留 `3` 个数据集和平均 `4.2` 个百分点的结果。
