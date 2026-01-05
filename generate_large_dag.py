# generate_large_dag.py
# 生成大规模DAG测试用例

import random
from task import Task


def generate_parallel_dag(num_levels=5, tasks_per_level=4, compute_range=(10, 50), 
                          state_range=(20, 100), cpu_range=(1, 2), mem_range=(1, 2)):
    """
    生成并行DAG：多层结构，每层多个并行任务
    例如：level0 -> level1 -> level2 -> ...
    """
    tasks = {}
    task_id = 0
    
    # 第一层：源任务
    level0_tasks = []
    for i in range(tasks_per_level):
        tasks[task_id] = Task(
            tid=task_id,
            compute=random.randint(*compute_range),
            state=random.randint(*state_range),
            cpu=random.randint(*cpu_range),
            mem=random.randint(*mem_range),
            predecessors=[],
            successors=[]
        )
        level0_tasks.append(task_id)
        task_id += 1
    
    prev_level = level0_tasks
    
    # 中间层
    for level in range(1, num_levels - 1):
        current_level = []
        for i in range(tasks_per_level):
            # 每个任务随机连接前一层的一些任务
            num_preds = random.randint(1, min(3, len(prev_level)))
            preds = random.sample(prev_level, num_preds)
            
            tasks[task_id] = Task(
                tid=task_id,
                compute=random.randint(*compute_range),
                state=random.randint(*state_range),
                cpu=random.randint(*cpu_range),
                mem=random.randint(*mem_range),
                predecessors=preds,
                successors=[]
            )
            # 更新前驱任务的successors
            for pred_id in preds:
                tasks[pred_id].successors.append(task_id)
            
            current_level.append(task_id)
            task_id += 1
        prev_level = current_level
    
    # 最后一层：汇任务
    for i in range(tasks_per_level):
        num_preds = random.randint(1, min(3, len(prev_level)))
        preds = random.sample(prev_level, num_preds)
        
        tasks[task_id] = Task(
            tid=task_id,
            compute=random.randint(*compute_range),
            state=random.randint(*state_range),
            cpu=random.randint(*cpu_range),
            mem=random.randint(*mem_range),
            predecessors=preds,
            successors=[]
        )
        for pred_id in preds:
            tasks[pred_id].successors.append(task_id)
        task_id += 1
    
    return tasks


def generate_chain_dag(num_tasks=20, compute_range=(10, 50), state_range=(20, 100),
                       cpu_range=(1, 2), mem_range=(1, 2)):
    """
    生成链式DAG：T0 -> T1 -> T2 -> ... -> Tn
    """
    tasks = {}
    
    # 第一个任务
    tasks[0] = Task(
        tid=0,
        compute=random.randint(*compute_range),
        state=random.randint(*state_range),
        cpu=random.randint(*cpu_range),
        mem=random.randint(*mem_range),
        predecessors=[],
        successors=[1]
    )
    
    # 中间任务
    for i in range(1, num_tasks - 1):
        tasks[i] = Task(
            tid=i,
            compute=random.randint(*compute_range),
            state=random.randint(*state_range),
            cpu=random.randint(*cpu_range),
            mem=random.randint(*mem_range),
            predecessors=[i-1],
            successors=[i+1]
        )
    
    # 最后一个任务
    tasks[num_tasks - 1] = Task(
        tid=num_tasks - 1,
        compute=random.randint(*compute_range),
        state=random.randint(*state_range),
        cpu=random.randint(*cpu_range),
        mem=random.randint(*mem_range),
        predecessors=[num_tasks - 2],
        successors=[]
    )
    
    return tasks


def generate_fork_join_dag(num_branches=8, compute_range=(10, 50), state_range=(20, 100),
                          cpu_range=(1, 2), mem_range=(1, 2)):
    """
    生成Fork-Join DAG：一个源任务 -> 多个并行分支 -> 一个汇任务
    """
    tasks = {}
    
    # 源任务
    tasks[0] = Task(
        tid=0,
        compute=random.randint(*compute_range),
        state=random.randint(*state_range),
        cpu=random.randint(*cpu_range),
        mem=random.randint(*mem_range),
        predecessors=[],
        successors=list(range(1, num_branches + 1))
    )
    
    # 并行分支
    branch_tasks = []
    for i in range(1, num_branches + 1):
        tasks[i] = Task(
            tid=i,
            compute=random.randint(*compute_range),
            state=random.randint(*state_range),
            cpu=random.randint(*cpu_range),
            mem=random.randint(*mem_range),
            predecessors=[0],
            successors=[num_branches + 1]
        )
        branch_tasks.append(i)
    
    # 汇任务
    tasks[num_branches + 1] = Task(
        tid=num_branches + 1,
        compute=random.randint(*compute_range),
        state=random.randint(*state_range),
        cpu=random.randint(*cpu_range),
        mem=random.randint(*mem_range),
        predecessors=branch_tasks,
        successors=[]
    )
    
    return tasks


def generate_complex_dag(num_tasks=30, avg_degree=2, compute_range=(10, 50),
                        state_range=(20, 100), cpu_range=(1, 2), mem_range=(1, 2)):
    """
    生成复杂DAG：随机连接的任务图
    """
    tasks = {}
    random.seed(42)  # 固定随机种子以便复现
    
    # 创建所有任务（先不设置依赖）
    for i in range(num_tasks):
        tasks[i] = Task(
            tid=i,
            compute=random.randint(*compute_range),
            state=random.randint(*state_range),
            cpu=random.randint(*cpu_range),
            mem=random.randint(*mem_range),
            predecessors=[],
            successors=[]
        )
    
    # 随机添加依赖关系（确保是DAG，无环）
    for i in range(1, num_tasks):
        # 每个任务随机选择前驱（只能选择编号更小的任务，保证无环）
        num_preds = random.randint(0, min(avg_degree, i))
        if num_preds > 0:
            preds = random.sample(range(i), num_preds)
            tasks[i].predecessors = preds
            for pred_id in preds:
                tasks[pred_id].successors.append(i)
    
    return tasks


if __name__ == "__main__":
    # 测试生成
    print("生成并行DAG (5层，每层4个任务)...")
    tasks1 = generate_parallel_dag(5, 4)
    print(f"生成了 {len(tasks1)} 个任务")
    
    print("\n生成链式DAG (20个任务)...")
    tasks2 = generate_chain_dag(20)
    print(f"生成了 {len(tasks2)} 个任务")
    
    print("\n生成Fork-Join DAG (8个分支)...")
    tasks3 = generate_fork_join_dag(8)
    print(f"生成了 {len(tasks3)} 个任务")
    
    print("\n生成复杂DAG (30个任务)...")
    tasks4 = generate_complex_dag(30)
    print(f"生成了 {len(tasks4)} 个任务")

