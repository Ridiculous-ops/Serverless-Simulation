# main_dag.py
# Serverless DAG调度仿真主程序

from task import Task
from scheduler import greedy_schedule_dag, greedy_schedule
from evaluator import evaluate, evaluate_dag
from baseline import no_split
from dag_analyzer import find_longest_path, find_source_tasks, find_sink_tasks
from visualize import visualize_schedule
from generate_large_dag import generate_parallel_dag, generate_chain_dag, generate_fork_join_dag, generate_complex_dag


def generate_dag_tasks_example1():
    """
    生成一个简单的DAG任务示例
    任务图: T0 -> T1 -> T3
            T0 -> T2 -> T3
    """
    tasks = {}
    
    # T0: 源任务
    tasks[0] = Task(tid=0, compute=10, state=20, cpu=1, mem=1, 
                    predecessors=[], successors=[1, 2])
    
    # T1: 中间任务
    tasks[1] = Task(tid=1, compute=15, state=30, cpu=1, mem=1,
                    predecessors=[0], successors=[3])
    
    # T2: 中间任务
    tasks[2] = Task(tid=2, compute=12, state=25, cpu=1, mem=1,
                    predecessors=[0], successors=[3])
    
    # T3: 汇任务
    tasks[3] = Task(tid=3, compute=8, state=15, cpu=1, mem=1,
                    predecessors=[1, 2], successors=[])
    
    return tasks


def generate_dag_tasks_example2():
    """
    生成一个更复杂的DAG任务示例
    任务图: T0 -> T1 -> T4
            T0 -> T2 -> T4
            T0 -> T3 -> T4
    """
    tasks = {}
    
    # T0: 源任务
    tasks[0] = Task(tid=0, compute=5, state=10, cpu=1, mem=1,
                    predecessors=[], successors=[1, 2, 3])
    
    # T1, T2, T3: 并行任务
    tasks[1] = Task(tid=1, compute=20, state=40, cpu=2, mem=2,
                    predecessors=[0], successors=[4])
    
    tasks[2] = Task(tid=2, compute=18, state=35, cpu=2, mem=2,
                    predecessors=[0], successors=[4])
    
    tasks[3] = Task(tid=3, compute=15, state=30, cpu=1, mem=1,
                    predecessors=[0], successors=[4])
    
    # T4: 汇任务
    tasks[4] = Task(tid=4, compute=10, state=20, cpu=1, mem=1,
                 predecessors=[1, 2, 3], successors=[])
    
    return tasks


def generate_dag_tasks_example3():
    """
    生成一个线性链式DAG任务示例
    任务图: T0 -> T1 -> T2 -> T3 -> T4
    """
    tasks = {}
    
    tasks[0] = Task(tid=0, compute=10, state=20, cpu=1, mem=1,
                    predecessors=[], successors=[1])
    
    tasks[1] = Task(tid=1, compute=15, state=30, cpu=1, mem=1,
                    predecessors=[0], successors=[2])
    
    tasks[2] = Task(tid=2, compute=12, state=25, cpu=1, mem=1,
                    predecessors=[1], successors=[3])
    
    tasks[3] = Task(tid=3, compute=18, state=35, cpu=1, mem=1,
                    predecessors=[2], successors=[4])
    
    tasks[4] = Task(tid=4, compute=8, state=15, cpu=1, mem=1,
                    predecessors=[3], successors=[])
    
    return tasks


def print_dag_info(tasks_dict):
    """打印DAG任务信息"""
    print("\n=== DAG任务信息 ===")
    print(f"任务数量: {len(tasks_dict)}")
    
    sources = find_source_tasks(tasks_dict)
    sinks = find_sink_tasks(tasks_dict)
    print(f"源任务: {sources}")
    print(f"汇任务: {sinks}")
    
    if sources and sinks:
        longest, path = find_longest_path(tasks_dict, sources[0], sinks[0])
        print(f"关键路径长度: {longest}")
        print(f"关键路径: {path}")
    
    print("\n任务详情:")
    for tid in sorted(tasks_dict.keys()):
        task = tasks_dict[tid]
        preds = task.predecessors if task.predecessors else []
        succs = task.successors if task.successors else []
        print(f"  T{tid}: compute={task.compute}, state={task.state}MB, "
              f"cpu={task.cpu}, mem={task.mem}, "
              f"preds={preds}, succs={succs}, priority={task.priority}")


def print_schedule_result(nodes, tasks_dict, algorithm_name):
    """打印调度结果"""
    print(f"\n=== {algorithm_name} 调度结果 ===")
    print(f"节点数量: {len(nodes)}")
    
    for i, node in enumerate(nodes):
        print(f"\n节点 {i}:")
        print(f"  CPU使用: {node.cpu_used}/{node.cpu_cap}")
        print(f"  MEM使用: {node.mem_used}/{node.mem_cap}")
        print(f"  任务: {[t.tid for t in node.tasks]}")
        
        # 显示任务执行时间
        for task in node.tasks:
            if task.start_time is not None and task.finish_time is not None:
                print(f"    T{task.tid}: [{task.start_time:.1f} - {task.finish_time:.1f}]")


def compare_algorithms(tasks_dict, cpu_cap, mem_cap, bandwidth):
    """比较不同调度算法的性能"""
    print("\n" + "="*60)
    print("开始调度比较")
    print("="*60)
    
    # 1. Baseline: 所有任务放在一个节点（如果可能）
    print("\n[1] Baseline (no_split) 调度...")
    tasks_list = list(tasks_dict.values())
    baseline_nodes = no_split(tasks_list, cpu_cap, mem_cap, bandwidth)
    baseline_cost = evaluate(baseline_nodes)
    print_schedule_result(baseline_nodes, tasks_dict, "Baseline")
    print(f"Baseline成本: {baseline_cost:.2f}")
    
    # 2. 简单贪心调度（忽略依赖关系）
    print("\n[2] 简单贪心调度（忽略依赖）...")
    simple_greedy_nodes = greedy_schedule(tasks_list, cpu_cap, mem_cap, bandwidth)
    simple_greedy_cost = evaluate(simple_greedy_nodes)
    print_schedule_result(simple_greedy_nodes, tasks_dict, "简单贪心")
    print(f"简单贪心成本: {simple_greedy_cost:.2f}")
    
    # 3. DAG贪心调度 - Eligibility优先级
    print("\n[3] DAG贪心调度 (Eligibility优先级)...")
    dag_greedy_nodes_elig = greedy_schedule_dag(tasks_dict, cpu_cap, mem_cap, bandwidth, 
                                                 priority_method="eligibility")
    dag_cost_elig, dag_details_elig = evaluate_dag(dag_greedy_nodes_elig, tasks_dict)
    print_schedule_result(dag_greedy_nodes_elig, tasks_dict, "DAG贪心(Eligibility)")
    print(f"DAG贪心(Eligibility)成本: {dag_cost_elig:.2f}")
    print(f"  详细: 计算={dag_details_elig['compute']:.1f}, "
          f"依赖传输={dag_details_elig['dependency_transfers']:.1f}, "
          f"makespan={dag_details_elig['makespan']:.1f}")
    
    # 可视化最佳DAG调度结果（在计算完所有算法后）
    
    # 4. DAG贪心调度 - 简单优先级
    print("\n[4] DAG贪心调度 (简单优先级)...")
    dag_greedy_nodes_simple = greedy_schedule_dag(tasks_dict, cpu_cap, mem_cap, bandwidth,
                                                   priority_method="simple")
    dag_cost_simple, dag_details_simple = evaluate_dag(dag_greedy_nodes_simple, tasks_dict)
    print_schedule_result(dag_greedy_nodes_simple, tasks_dict, "DAG贪心(简单)")
    print(f"DAG贪心(简单)成本: {dag_cost_simple:.2f}")
    print(f"  详细: 计算={dag_details_simple['compute']:.1f}, "
          f"依赖传输={dag_details_simple['dependency_transfers']:.1f}, "
          f"makespan={dag_details_simple['makespan']:.1f}")
    
    # 总结
    print("\n" + "="*60)
    print("调度结果总结")
    print("="*60)
    print(f"Baseline成本:        {baseline_cost:.2f}")
    print(f"简单贪心成本:        {simple_greedy_cost:.2f}")
    print(f"DAG贪心(Eligibility): {dag_cost_elig:.2f}")
    print(f"DAG贪心(简单):       {dag_cost_simple:.2f}")
    
    best_algorithm = min([
        ("Baseline", baseline_cost),
        ("简单贪心", simple_greedy_cost),
        ("DAG贪心(Eligibility)", dag_cost_elig),
        ("DAG贪心(简单)", dag_cost_simple)
    ], key=lambda x: x[1])
    
    print(f"\n最佳算法: {best_algorithm[0]} (成本: {best_algorithm[1]:.2f})")
    
    # 可视化最佳DAG调度结果
    if dag_cost_elig <= dag_cost_simple:
        visualize_schedule(dag_greedy_nodes_elig, tasks_dict, "DAG贪心(Eligibility)")
    else:
        visualize_schedule(dag_greedy_nodes_simple, tasks_dict, "DAG贪心(简单)")


if __name__ == "__main__":
    # 环境参数
    CPU_CAP = 4
    MEM_CAP = 4
    BANDWIDTH = 10  # MB/s
    
    print("="*60)
    print("Serverless DAG调度仿真系统")
    print("="*60)
    print(f"\n环境配置:")
    print(f"  CPU容量: {CPU_CAP}")
    print(f"  内存容量: {MEM_CAP}")
    print(f"  带宽: {BANDWIDTH} MB/s")
    
    # 选择测试用例
    print("\n选择测试用例:")
    print("  1. 简单DAG (T0->T1->T3, T0->T2->T3) - 4个任务")
    print("  2. 并行DAG (T0->T1/T2/T3->T4) - 5个任务")
    print("  3. 线性链 (T0->T1->T2->T3->T4) - 5个任务")
    print("  4. 大规模并行DAG (5层x4任务) - 约20个任务")
    print("  5. 大规模链式DAG - 20个任务")
    print("  6. Fork-Join DAG (8分支) - 10个任务")
    print("  7. 复杂随机DAG - 30个任务")
    print("  8. 超大规模并行DAG (8层x6任务) - 约48个任务")
    print("  9. 超大规模链式DAG - 50个任务")
    
    import sys
    if len(sys.argv) > 1:
        choice = int(sys.argv[1])
    else:
        choice = 4  # 默认使用大规模测试
    
    if choice == 1:
        tasks_dict = generate_dag_tasks_example1()
    elif choice == 2:
        tasks_dict = generate_dag_tasks_example2()
    elif choice == 3:
        tasks_dict = generate_dag_tasks_example3()
    elif choice == 4:
        tasks_dict = generate_parallel_dag(5, 4, compute_range=(10, 30), state_range=(20, 60))
    elif choice == 5:
        tasks_dict = generate_chain_dag(20, compute_range=(10, 30), state_range=(20, 60))
    elif choice == 6:
        tasks_dict = generate_fork_join_dag(8, compute_range=(10, 30), state_range=(20, 60))
    elif choice == 7:
        tasks_dict = generate_complex_dag(30, avg_degree=2, compute_range=(10, 30), state_range=(20, 60))
    elif choice == 8:
        tasks_dict = generate_parallel_dag(8, 6, compute_range=(10, 30), state_range=(20, 60))
    elif choice == 9:
        tasks_dict = generate_chain_dag(50, compute_range=(10, 30), state_range=(20, 60))
    else:
        tasks_dict = generate_parallel_dag(5, 4)
    
    print_dag_info(tasks_dict)
    compare_algorithms(tasks_dict, CPU_CAP, MEM_CAP, BANDWIDTH)

