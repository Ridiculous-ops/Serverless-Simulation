# evaluator.py

def evaluate(nodes):
    """
    评估调度结果（简单版本，用于向后兼容）
    """
    total_compute = 0
    total_transfer = 0

    for node in nodes:
        for task in node.tasks:
            total_compute += task.compute

    # 线性函数链：只考虑相邻 task 的状态传输
    for i in range(len(nodes) - 1):
        last_task = nodes[i].tasks[-1]
        total_transfer += last_task.state / nodes[i].bandwidth

    return total_compute + total_transfer


def evaluate_dag(nodes, tasks_dict):
    """
    评估DAG调度结果，考虑依赖延迟
    参数:
    - nodes: 节点列表
    - tasks_dict: 任务字典 (tid -> Task)
    
    返回: (总成本, 详细信息字典)
    
    注意：总成本 = makespan（包含所有计算和依赖延迟）
    或者：总成本 = 计算时间 + 依赖传输成本（不重复计算）
    """
    total_compute = 0
    dependency_transfers = 0  # 依赖导致的传输成本
    makespan = 0
    
    # 计算总计算时间和makespan
    for node in nodes:
        for task in node.tasks:
            total_compute += task.compute
            if task.finish_time:
                makespan = max(makespan, task.finish_time)
    
    # 计算依赖导致的传输成本（前驱和后继在不同节点）
    # 注意：这里只计算依赖传输，不计算节点间的顺序传输（因为依赖传输更重要）
    dependency_transfer_set = set()  # 避免重复计算同一条边
    for tid, task in tasks_dict.items():
        if task.predecessors:
            for pred_id in task.predecessors:
                pred_task = tasks_dict[pred_id]
                # 如果前驱和后继任务不在同一节点，需要状态传输
                if (pred_task.assigned_node is not None and task.assigned_node is not None and
                    pred_task.assigned_node != task.assigned_node):
                    # 使用(pred_node, succ_node)作为唯一标识
                    edge_key = (pred_task.assigned_node, task.assigned_node)
                    if edge_key not in dependency_transfer_set:
                        transfer_time = pred_task.state / nodes[pred_task.assigned_node].bandwidth
                        dependency_transfers += transfer_time
                        dependency_transfer_set.add(edge_key)
    
    # 总成本：使用makespan（因为它已经包含了所有延迟）或者计算时间+依赖传输
    # 这里使用makespan，因为它更准确地反映了实际完成时间
    total_cost = makespan if makespan > 0 else (total_compute + dependency_transfers)
    
    details = {
        'compute': total_compute,
        'dependency_transfers': dependency_transfers,
        'makespan': makespan,
        'num_nodes': len(nodes),
        'total_cost': total_cost
    }
    
    return total_cost, details
