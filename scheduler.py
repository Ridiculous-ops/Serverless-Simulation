# scheduler.py

from node import EdgeNode
from dag_analyzer import calculate_priorities_eligibility, calculate_priorities_simple

def greedy_schedule_dag(tasks, cpu_cap, mem_cap, bandwidth, priority_method="eligibility"):
    """
    基于DAG的贪心调度算法：
    1. 计算任务优先级（基于关键路径或简单深度）
    2. 按优先级和依赖关系调度任务
    3. 优先将任务放入已有节点（减少状态传输）
    4. 考虑依赖关系，尽量将相关任务放在同一节点
    
    参数:
    - tasks: Task对象列表或字典（tid -> Task）
    - priority_method: "eligibility" 或 "simple"
    """
    nodes = []
    
    # 将tasks转换为字典格式（如果输入是列表）
    if isinstance(tasks, list):
        tasks_dict = {task.tid: task for task in tasks}
    else:
        tasks_dict = tasks
    
    if not tasks_dict:
        return nodes
    
    # 计算优先级
    if priority_method == "eligibility":
        calculate_priorities_eligibility(tasks_dict)
    else:
        calculate_priorities_simple(tasks_dict)
    
    # 初始化任务状态
    finished_tasks = set()
    ready_queue = []
    scheduled_tasks = set()
    
    # 找到所有源任务（没有前驱的任务）并加入就绪队列
    for tid, task in tasks_dict.items():
        if task.is_ready(finished_tasks):
            ready_queue.append(tid)
    
    # 按优先级排序就绪队列
    ready_queue.sort(key=lambda tid: tasks_dict[tid].priority, reverse=True)
    
    current_time = 0
    max_iterations = 10000  # 防止无限循环
    iteration = 0
    
    while (ready_queue or scheduled_tasks) and iteration < max_iterations:
        iteration += 1
        
        # 先推进时间，标记已完成的任务
        min_finish_time = float('inf')
        for tid in scheduled_tasks:
            if tid not in finished_tasks:
                task = tasks_dict[tid]
                if task.finish_time and task.finish_time < min_finish_time:
                    min_finish_time = task.finish_time
        
        if min_finish_time != float('inf') and min_finish_time > current_time:
            current_time = min_finish_time
            # 标记已完成的任务
            for tid in list(scheduled_tasks):
                if tid not in finished_tasks:
                    task = tasks_dict[tid]
                    if task.finish_time and task.finish_time <= current_time:
                        finished_tasks.add(tid)
        
        # 更新就绪队列：检查是否有新任务就绪
        for tid, task in tasks_dict.items():
            if tid not in scheduled_tasks and tid not in finished_tasks:
                if task.is_ready(finished_tasks) and tid not in ready_queue:
                    ready_queue.append(tid)
        
        # 如果没有就绪任务且没有正在执行的任务，结束
        if not ready_queue and not any(tid not in finished_tasks for tid in scheduled_tasks):
            break
        
        # 按优先级排序
        ready_queue.sort(key=lambda tid: tasks_dict[tid].priority, reverse=True)
        
        # 尝试调度就绪队列中的任务
        scheduled_this_round = False
        for tid in ready_queue[:]:  # 使用切片复制，避免修改时出错
            task = tasks_dict[tid]
            assigned = False
            
            # 计算实际开始时间：考虑前驱任务的完成时间和状态传输
            actual_start_time = current_time
            if task.predecessors:
                for pred_id in task.predecessors:
                    pred_task = tasks_dict[pred_id]
                    if pred_task.assigned_node is not None and pred_task.finish_time is not None:
                        # 如果前驱任务在不同节点，需要等待传输完成
                        if pred_task.assigned_node != task.assigned_node:
                            transfer_time = pred_task.state / nodes[pred_task.assigned_node].bandwidth
                            actual_start_time = max(actual_start_time, pred_task.finish_time + transfer_time)
                        else:
                            # 同一节点，只需等待前驱完成
                            actual_start_time = max(actual_start_time, pred_task.finish_time)
            
            # 策略1: 优先检查最后一个节点（如果能放入，可以减少节点数量）
            if nodes and nodes[-1].can_run(task):
                nodes[-1].assign(task)
                task.assigned_node = len(nodes) - 1
                task.start_time = actual_start_time
                task.finish_time = actual_start_time + task.compute
                assigned = True
                scheduled_this_round = True
            
            # 策略2: 检查是否有前驱任务在同一节点，优先放在那里（减少状态传输）
            elif task.predecessors:
                best_node_idx = None
                best_score = -1
                
                for pred_id in task.predecessors:
                    if pred_id in finished_tasks:
                        pred_task = tasks_dict[pred_id]
                        if pred_task.assigned_node is not None:
                            node_idx = pred_task.assigned_node
                            if nodes[node_idx].can_run(task):
                                # 评分：优先选择有前驱任务的节点
                                score = 1
                                if score > best_score:
                                    best_score = score
                                    best_node_idx = node_idx
                
                if best_node_idx is not None:
                    nodes[best_node_idx].assign(task)
                    task.assigned_node = best_node_idx
                    task.start_time = actual_start_time
                    task.finish_time = actual_start_time + task.compute
                    assigned = True
                    scheduled_this_round = True
            
            # 策略3: 从后往前检查所有节点，找到第一个能放入的节点
            if not assigned:
                for idx in range(len(nodes) - 1, -1, -1):
                    if nodes[idx].can_run(task):
                        nodes[idx].assign(task)
                        task.assigned_node = idx
                        task.start_time = actual_start_time
                        task.finish_time = actual_start_time + task.compute
                        assigned = True
                        scheduled_this_round = True
                        break
            
            # 策略4: 如果所有节点都放不下，创建新节点
            if not assigned:
                new_node = EdgeNode(cpu_cap, mem_cap, bandwidth)
                new_node.assign(task)
                task.assigned_node = len(nodes)
                task.start_time = actual_start_time
                task.finish_time = actual_start_time + task.compute
                nodes.append(new_node)
                assigned = True
                scheduled_this_round = True
            
            if assigned:
                ready_queue.remove(tid)
                scheduled_tasks.add(tid)
        
        # 如果没有新任务被调度且没有正在执行的任务，结束
        if not scheduled_this_round and not any(tid not in finished_tasks for tid in scheduled_tasks):
            break
    
    return nodes


def greedy_schedule(tasks, cpu_cap, mem_cap, bandwidth):

    nodes = []
    
    if not tasks:
        return nodes
    
    # 第一个任务总是放在新节点
    current_node = EdgeNode(cpu_cap, mem_cap, bandwidth)
    current_node.assign(tasks[0])
    nodes.append(current_node)

    for i in range(1, len(tasks)):
        task = tasks[i]
        assigned = False
        
        # 策略1: 优先检查最后一个节点（如果能放入，可以减少节点数量）
        if nodes[-1].can_run(task):
            nodes[-1].assign(task)
            assigned = True
        else:
            # 策略2: 从后往前检查所有节点，找到第一个能放入的节点
            # 这样尽量保持节点紧凑
            for idx in range(len(nodes) - 1, -1, -1):
                if nodes[idx].can_run(task):
                    nodes[idx].assign(task)
                    assigned = True
                    break
        
        # 策略3: 如果所有节点都放不下，创建新节点
        if not assigned:
            new_node = EdgeNode(cpu_cap, mem_cap, bandwidth)
            new_node.assign(task)
            nodes.append(new_node)

    return nodes
