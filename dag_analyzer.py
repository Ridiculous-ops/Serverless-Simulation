def find_all_paths(tasks_dict, start_id, end_id, path=None):
    """找到从start_id到end_id的所有路径"""
    if path is None:
        path = []
    path = path + [start_id]
    
    if start_id == end_id:
        return [path]
    
    if start_id not in tasks_dict:
        return []
    
    paths = []
    task = tasks_dict[start_id]
    for succ_id in task.successors:
        if succ_id not in path:
            extended_paths = find_all_paths(tasks_dict, succ_id, end_id, path)
            for p in extended_paths:
                paths.append(p)
    
    return paths


def find_longest_path(tasks_dict, start_id, end_id):
    """找到从start_id到end_id的最长路径（关键路径）"""
    all_paths = find_all_paths(tasks_dict, start_id, end_id)
    
    if not all_paths:
        return 0, []
    
    max_cost = 0
    critical_path = []
    
    for path in all_paths:
        cost = sum(tasks_dict[tid].compute for tid in path)
        if cost > max_cost:
            max_cost = cost
            critical_path = path
    
    return max_cost, critical_path


def find_source_tasks(tasks_dict):
    """找到所有源任务（没有前驱的任务）"""
    sources = []
    for tid, task in tasks_dict.items():
        if not task.predecessors:
            sources.append(tid)
    return sources


def find_sink_tasks(tasks_dict):
    """找到所有汇任务（没有后继的任务）"""
    sinks = []
    for tid, task in tasks_dict.items():
        if not task.successors:
            sinks.append(tid)
    return sinks


def calculate_priorities_eligibility(tasks_dict):
    """
    基于Eligibility Ordering计算任务优先级
    参考DAG调度分析中的eligibility算法
    """
    # 找到源和汇任务
    sources = find_source_tasks(tasks_dict)
    sinks = find_sink_tasks(tasks_dict)
    
    if not sources or not sinks:
        # 如果没有明确的源/汇，给所有任务分配默认优先级
        for tid, task in tasks_dict.items():
            task.priority = task.compute  # 使用计算时间作为优先级
        return
    
    # 找到关键路径（从第一个源到最后一个汇）
    start_id = sources[0]
    end_id = sinks[0]
    _, critical_path = find_longest_path(tasks_dict, start_id, end_id)
    
    # 分类节点
    critical_nodes = set(critical_path)
    if len(critical_path) > 2:
        critical_nodes.remove(critical_path[0])  # 移除源
        critical_nodes.remove(critical_path[-1])  # 移除汇
    
    # 找到关联节点（可能阻塞关键路径的节点）
    associated_nodes = set()
    candidate_nodes = set(tasks_dict.keys()) - critical_nodes
    
    for node_id in candidate_nodes:
        task = tasks_dict[node_id]
        # 检查是否有路径到达关键路径上的节点
        for crit_node in critical_nodes:
            paths = find_all_paths(tasks_dict, node_id, crit_node)
            if paths:
                associated_nodes.add(node_id)
                break
    
    # 非关键节点
    non_critical_nodes = set(tasks_dict.keys()) - critical_nodes - associated_nodes
    
    # 分配优先级
    # 关键节点：最高优先级（1000+）
    EO_ELIG_BASE_C = 1000
    EO_ELIG_BASE_A = 100
    EO_ELIG_BASE_NC = 1
    
    # 关键节点：按计算时间升序（小的先执行）
    critical_list = [(tid, tasks_dict[tid].compute) for tid in critical_nodes]
    critical_list.sort(key=lambda x: x[1])
    for offset, (tid, _) in enumerate(critical_list):
        tasks_dict[tid].priority = EO_ELIG_BASE_C + offset
    
    # 关联节点：按计算时间升序
    associated_list = [(tid, tasks_dict[tid].compute) for tid in associated_nodes]
    associated_list.sort(key=lambda x: x[1])
    for offset, (tid, _) in enumerate(associated_list):
        tasks_dict[tid].priority = EO_ELIG_BASE_A + offset
    
    # 非关键节点：按计算时间升序
    non_critical_list = [(tid, tasks_dict[tid].compute) for tid in non_critical_nodes]
    non_critical_list.sort(key=lambda x: x[1])
    for offset, (tid, _) in enumerate(non_critical_list):
        tasks_dict[tid].priority = EO_ELIG_BASE_NC + offset
    
    # 源和汇任务
    if start_id in tasks_dict:
        tasks_dict[start_id].priority = EO_ELIG_BASE_C - 1
    if end_id in tasks_dict:
        tasks_dict[end_id].priority = EO_ELIG_BASE_C + 1000


def calculate_priorities_simple(tasks_dict):
    """
    简单的优先级计算：基于计算时间和依赖深度
    """
    def get_depth(tid, visited=None):
        """计算任务的依赖深度"""
        if visited is None:
            visited = set()
        if tid in visited:
            return 0
        visited.add(tid)
        
        task = tasks_dict[tid]
        if not task.predecessors:
            return 0
        
        max_depth = 0
        for pred_id in task.predecessors:
            depth = get_depth(pred_id, visited.copy())
            max_depth = max(max_depth, depth)
        
        return max_depth + 1
    
    # 计算每个任务的深度和优先级
    for tid, task in tasks_dict.items():
        depth = get_depth(tid)
        # 优先级 = 深度 * 1000 + 计算时间（深度优先，计算时间大的优先）
        task.priority = depth * 1000 + task.compute

