# main.py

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

if __name__ == "__main__":
    # 环境参数
    CPU_CAP = 4
    MEM_CAP = 4
    BANDWIDTH = 10  # MB/s

    tasks = generate_tasks(8)

    baseline_nodes = no_split(tasks, CPU_CAP, MEM_CAP, BANDWIDTH)
    greedy_nodes = greedy_schedule(tasks, CPU_CAP, MEM_CAP, BANDWIDTH)

    baseline_cost = evaluate(baseline_nodes)
    greedy_cost = evaluate(greedy_nodes)

    print("Baseline cost:", baseline_cost)
    print("Greedy cost:  ", greedy_cost)
