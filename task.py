
class Task:
    def __init__(self, tid, compute, state, cpu, mem, predecessors=None, successors=None):
        self.tid = tid
        self.compute = compute      # 计算时间
        self.state = state          # 状态大小 (MB)
        self.cpu = cpu
        self.mem = mem
        
        # DAG依赖关系
        self.predecessors = predecessors if predecessors is not None else []  # 前驱任务ID列表
        self.successors = successors if successors is not None else []        # 后继任务ID列表
        
        # 调度状态
        self.ready = False          # 是否就绪（所有前驱任务已完成）
        self.finished = False       # 是否完成
        self.priority = 0           # 优先级（用于调度）
        self.start_time = None      # 开始执行时间
        self.finish_time = None     # 完成时间
        self.assigned_node = None   # 分配的节点

    def is_ready(self, finished_tasks):
        if not self.predecessors:
            return True
        return all(pred_id in finished_tasks for pred_id in self.predecessors)

    def __repr__(self):
        deps = f"->{self.successors}" if self.successors else ""
        return f"Task{self.tid}{deps}"
