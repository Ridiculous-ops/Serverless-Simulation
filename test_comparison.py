# test_comparison.py
# 用于比较 baseline 和贪心算法的调度结果

from task import Task
from baseline import no_split
from scheduler import greedy_schedule
from evaluator import evaluate

def generate_tasks(n):
    tasks = []
    for i in range(n):
        tasks.append(
            Task(
                tid=i,
                compute=10,
                state=50 if i % 2 == 0 else 10,  # 偶数任务状态大
                cpu=1,
                mem=1
            )
        )
    return tasks

def print_schedule(nodes, algorithm_name):
    """打印调度结果"""
    print(f"\n{algorithm_name} 调度结果:")
    print(f"节点数量: {len(nodes)}")
    for i, node in enumerate(nodes):
        print(f"  节点 {i}:")
        print(f"    CPU使用: {node.cpu_used}/{node.cpu_cap}")
        print(f"    MEM使用: {node.mem_used}/{node.mem_cap}")
        print(f"    任务: {[t.tid for t in node.tasks]}")
        if node.tasks:
            print(f"    最后一个任务的状态: {node.tasks[-1].state} MB")

if __name__ == "__main__":
    # 环境参数
    CPU_CAP = 4
    MEM_CAP = 4
    BANDWIDTH = 10  # MB/s

    tasks = generate_tasks(8)
    print(f"任务列表 (共{len(tasks)}个):")
    for t in tasks:
        print(f"  任务{t.tid}: compute={t.compute}, state={t.state}MB, cpu={t.cpu}, mem={t.mem}")

    print(f"\n环境配置: CPU={CPU_CAP}, MEM={MEM_CAP}, Bandwidth={BANDWIDTH}MB/s")

    baseline_nodes = no_split(tasks, CPU_CAP, MEM_CAP, BANDWIDTH)
    greedy_nodes = greedy_schedule(tasks, CPU_CAP, MEM_CAP, BANDWIDTH)

    print_schedule(baseline_nodes, "Baseline (no_split)")
    print_schedule(greedy_nodes, "Greedy")

    baseline_cost = evaluate(baseline_nodes)
    greedy_cost = evaluate(greedy_nodes)

    print(f"\n成本比较:")
    print(f"  Baseline cost: {baseline_cost}")
    print(f"  Greedy cost:   {greedy_cost}")
    print(f"  差异: {greedy_cost - baseline_cost:.1f}")

    # 详细成本分解
    print(f"\n成本分解:")
    baseline_compute = sum(t.compute for node in baseline_nodes for t in node.tasks)
    baseline_transfer = sum(baseline_nodes[i].tasks[-1].state / baseline_nodes[i].bandwidth 
                           for i in range(len(baseline_nodes) - 1) if baseline_nodes[i].tasks)
    print(f"  Baseline: 计算={baseline_compute}, 传输={baseline_transfer:.1f}, 总计={baseline_cost}")

    greedy_compute = sum(t.compute for node in greedy_nodes for t in node.tasks)
    greedy_transfer = sum(greedy_nodes[i].tasks[-1].state / greedy_nodes[i].bandwidth 
                         for i in range(len(greedy_nodes) - 1) if greedy_nodes[i].tasks)
    print(f"  Greedy:   计算={greedy_compute}, 传输={greedy_transfer:.1f}, 总计={greedy_cost}")

