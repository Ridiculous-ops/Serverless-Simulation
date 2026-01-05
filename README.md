# Serverless DAG调度仿真系统

这是一个结合了DAG调度分析和serverless仿真系统的工具，实现了基于贪心算法的DAG任务调度。

## 功能特性

1. **DAG任务支持**：支持有依赖关系的任务图（DAG）
2. **多种调度算法**：
   - Baseline算法：简单的资源分配
   - 简单贪心算法：不考虑依赖关系的贪心调度
   - DAG贪心算法（Eligibility优先级）：基于关键路径分析的优先级调度
   - DAG贪心算法（简单优先级）：基于依赖深度的优先级调度
3. **资源约束**：考虑CPU、内存和带宽限制
4. **成本评估**：计算总成本，包括计算时间、状态传输和依赖延迟

## 文件结构

- `task.py`: Task类，支持DAG依赖关系
- `node.py`: EdgeNode类，表示边缘节点（资源容器）
- `scheduler.py`: 调度算法实现
- `dag_analyzer.py`: DAG分析工具（关键路径、优先级计算）
- `evaluator.py`: 评估函数
- `baseline.py`: Baseline调度算法
- `main_dag.py`: 主程序，包含测试用例和比较功能

## 使用方法

### 基本使用

```bash
cd /home/wukuangzheng/serverless/sim
python3 main_dag.py [测试用例编号]
```

测试用例：
- `1`: 简单DAG (T0->T1->T3, T0->T2->T3)
- `2`: 并行DAG (T0->T1/T2/T3->T4)
- `3`: 线性链 (T0->T1->T2->T3->T4)

### 编程接口

#### 创建DAG任务

```python
from task import Task

tasks = {}
tasks[0] = Task(tid=0, compute=10, state=20, cpu=1, mem=1,
                predecessors=[], successors=[1, 2])
tasks[1] = Task(tid=1, compute=15, state=30, cpu=1, mem=1,
                predecessors=[0], successors=[3])
# ...
```

#### 运行调度

```python
from scheduler import greedy_schedule_dag
from evaluator import evaluate_dag

# 环境参数
CPU_CAP = 4
MEM_CAP = 4
BANDWIDTH = 10  # MB/s

# 调度
nodes = greedy_schedule_dag(tasks, CPU_CAP, MEM_CAP, BANDWIDTH,
                            priority_method="eligibility")

# 评估
cost, details = evaluate_dag(nodes, tasks)
print(f"总成本: {cost}")
print(f"计算时间: {details['compute']}")
print(f"传输时间: {details['transfer']}")
print(f"依赖延迟: {details['dependency_delays']}")
print(f"Makespan: {details['makespan']}")
```

## 算法说明

### DAG贪心调度算法

1. **优先级计算**：
   - Eligibility方法：基于关键路径分析，将任务分为关键节点、关联节点和非关键节点
   - 简单方法：基于依赖深度和计算时间

2. **调度策略**：
   - 优先将任务放入最后一个节点（减少节点数量）
   - 优先将任务与前驱任务放在同一节点（减少状态传输）
   - 从后往前检查所有节点，找到第一个能放入的节点
   - 如果所有节点都放不下，创建新节点

3. **依赖处理**：
   - 只有所有前驱任务完成后，任务才能被调度
   - 考虑依赖延迟（前驱和后继任务在不同节点时的状态传输时间）

## 评估指标

- **总成本** = 计算时间 + 状态传输时间 + 依赖延迟
- **Makespan**：所有任务完成的最长时间
- **节点数量**：使用的边缘节点数量

## 示例输出

```
=== DAG任务信息 ===
任务数量: 4
源任务: [0]
汇任务: [3]
关键路径长度: 33
关键路径: [0, 1, 3]

=== DAG贪心(Eligibility) 调度结果 ===
节点数量: 1
节点 0:
  CPU使用: 4/4
  MEM使用: 4/4
  任务: [0, 1, 2, 3]
    T0: [0.0 - 10.0]
    T1: [0.0 - 15.0]
    T2: [0.0 - 12.0]
    T3: [0.0 - 8.0]
DAG贪心(Eligibility)成本: 45.00
  详细: 计算=45.0, 传输=0.0, 依赖延迟=0.0, makespan=15.0
```

## 注意事项

1. 任务必须定义完整的依赖关系（predecessors和successors）
2. 确保DAG是有效的（无环）
3. 资源约束必须合理（任务资源需求不能超过节点容量）

