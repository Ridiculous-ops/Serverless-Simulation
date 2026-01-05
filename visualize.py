# visualize.py
# 可视化DAG调度结果

def print_gantt_chart(nodes, tasks_dict):
    """
    打印简单的Gantt图，显示任务在节点上的执行时间
    """
    print("\n=== Gantt图 ===")
    
    # 找到所有任务的执行时间范围
    all_times = []
    for task in tasks_dict.values():
        if task.start_time is not None and task.finish_time is not None:
            all_times.append((task.start_time, task.finish_time, task.tid, task.assigned_node))
    
    if not all_times:
        print("没有时间信息")
        return
    
    # 按节点分组
    node_tasks = {}
    for start, finish, tid, node_idx in all_times:
        if node_idx not in node_tasks:
            node_tasks[node_idx] = []
        node_tasks[node_idx].append((start, finish, tid))
    
    # 打印每个节点的Gantt图
    for node_idx in sorted(node_tasks.keys()):
        tasks = sorted(node_tasks[node_idx], key=lambda x: x[0])
        print(f"\n节点 {node_idx}:")
        
        # 创建时间轴
        max_time = max(finish for _, finish, _ in tasks)
        time_scale = max(50, int(max_time))
        
        # 打印时间刻度
        print("时间: ", end="")
        for t in range(0, int(max_time) + 1, max(1, int(max_time / 10))):
            print(f"{t:4d}", end="")
        print()
        
        # 打印每个任务
        for start, finish, tid in tasks:
            bar_length = int((finish - start) / max_time * time_scale) if max_time > 0 else 1
            bar = "█" * max(1, bar_length)
            print(f"T{tid:2d}: {bar} [{start:.1f}-{finish:.1f}]")


def print_dependency_graph(tasks_dict):
    """
    打印DAG依赖关系图（文本形式）
    """
    print("\n=== DAG依赖关系图 ===")
    
    # 找到所有源任务
    sources = [tid for tid, task in tasks_dict.items() if not task.predecessors]
    
    def print_node(tid, visited, indent=""):
        if tid in visited:
            return
        visited.add(tid)
        
        task = tasks_dict[tid]
        preds_str = f" <- {task.predecessors}" if task.predecessors else ""
        print(f"{indent}T{tid} (compute={task.compute}, state={task.state}MB){preds_str}")
        
        for succ_id in task.successors:
            print_node(succ_id, visited, indent + "  ")
    
    visited = set()
    for source_id in sources:
        print_node(source_id, visited)


def print_resource_usage(nodes):
    """
    打印资源使用情况
    """
    print("\n=== 资源使用情况 ===")
    total_cpu_used = 0
    total_mem_used = 0
    total_cpu_cap = 0
    total_mem_cap = 0
    
    for i, node in enumerate(nodes):
        total_cpu_used += node.cpu_used
        total_mem_used += node.mem_used
        total_cpu_cap += node.cpu_cap
        total_mem_cap += node.mem_cap
        
        cpu_util = (node.cpu_used / node.cpu_cap * 100) if node.cpu_cap > 0 else 0
        mem_util = (node.mem_used / node.mem_cap * 100) if node.mem_cap > 0 else 0
        
        print(f"节点 {i}: CPU {node.cpu_used}/{node.cpu_cap} ({cpu_util:.1f}%), "
              f"MEM {node.mem_used}/{node.mem_cap} ({mem_util:.1f}%)")
    
    if total_cpu_cap > 0:
        overall_cpu_util = (total_cpu_used / total_cpu_cap * 100)
        overall_mem_util = (total_mem_used / total_mem_cap * 100) if total_mem_cap > 0 else 0
        print(f"\n总体: CPU {total_cpu_used}/{total_cpu_cap} ({overall_cpu_util:.1f}%), "
              f"MEM {total_mem_used}/{total_mem_cap} ({overall_mem_util:.1f}%)")


def visualize_schedule(nodes, tasks_dict, algorithm_name):
    """
    综合可视化调度结果
    """
    print(f"\n{'='*60}")
    print(f"{algorithm_name} - 详细可视化")
    print(f"{'='*60}")
    
    print_dependency_graph(tasks_dict)
    print_resource_usage(nodes)
    print_gantt_chart(nodes, tasks_dict)

