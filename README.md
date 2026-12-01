# Liquid Cold Plate Optimization

液冷板几何参数多目标优化项目，采用高斯过程回归（GPR）代理模型与期望超体积改进（EHVI）主动学习。算法框架按此前讨论的目标论文方法迁移；论文中的具体参数和实验数据不会直接照搬。

> 当前版本是算法与数据接口骨架。它可以生成初始设计、读取 Fluent 结果、训练代理模型并推荐下一批待仿真结构；尚未自动修改 CAD/SAT，也尚未自动启动 Fluent。

## 优化变量

- `amplitude_mm`：波浪流道振幅
- `channel_width_mm`：流道宽度
- `channel_height_mm`：流道高度
- `wavelength_mm`：波长

## 优化目标

默认同时最小化：

- `pressure_drop_pa`：压降（Pa）
- `thermal_resistance_k_per_w`：热阻（K/W）

请先确定热阻的统一计算定义；若实际采用最高温度、平均温度或温差作为目标，应在配置中替换目标列，并保证各 CFD 工况的边界条件一致。

## 数据量建议（项目起步规划）

建议先做 30–36 组 LHS 初始 CFD 样本，再以每轮 2 组进行 5–8 轮主动学习，最后用 5–8 组独立仿真验证 Pareto 候选。预计总量约 45–60 组。这是针对当前四个设计变量的工程起步预算，不是原论文的固定要求；应根据模型误差、Pareto 前沿稳定性和仿真成本调整。

## 快速开始

建议 Python 3.10/3.11：

```bash
python -m venv .venv
# Windows
.venv\\Scripts\\activate
# macOS/Linux
source .venv/bin/activate
pip install -r requirements.txt
```

先编辑 `config.yaml`，把四个变量的 `min`、`max` 改成真实 CAD 可行范围。当前值留空是有意的，避免猜测你的几何尺寸和制造约束。

生成初始设计：

```bash
python -m src.main initial-design --n 32 --out data/initial_designs.csv
```

把 `data/simulations_template.csv` 复制为本地 `data/simulations.csv`，录入每组已收敛 Fluent 仿真对应的输入参数和结果。然后检查：

```bash
python -m src.main check-data --data data/simulations.csv
```

推荐下一轮 2 组候选：

```bash
python -m src.main propose --data data/simulations.csv --batch-size 2 --out data/proposed_round_01.csv
```

候选参数仍需经过 CAD 几何检查与 Fluent 仿真；仿真收敛后再把结果追加到 CSV。EHVI 推荐点不是已验证的最优结构。

## Fluent 自动化尚需的信息

目前你使用 ANSYS Fluent 2022 R1，现有几何格式为 SAT。SAT 通常是几何交换文件，仅凭它不能确定如何自动修改流道振幅、宽度、高度和波长。后续需要基准参数化 CAD 模型/脚本、网格方案、边界条件、热负荷、材料参数及结果导出方式，才能编写兼容 2022 R1 的几何更新和 Fluent journal 自动化流程。

## 目录

```text
config.yaml
data/                  # CFD数据模板（真实结果本地保存）
fluent/                # Fluent 2022 R1自动化接入说明
src/                   # LHS、GPR、EHVI、命令行程序
tests/                 # 基础测试
requirements.txt
```

本地 `data/simulations.csv` 和候选结果已加入 `.gitignore`，避免未发表数据误推送到公开仓库。
