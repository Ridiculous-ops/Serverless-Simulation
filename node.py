# node.py

class EdgeNode:
    def __init__(self, cpu_cap, mem_cap, bandwidth):
        self.cpu_cap = cpu_cap
        self.mem_cap = mem_cap
        self.bandwidth = bandwidth

        self.cpu_used = 0
        self.mem_used = 0
        self.tasks = []

    def can_run(self, task):
        return (self.cpu_used + task.cpu <= self.cpu_cap and
                self.mem_used + task.mem <= self.mem_cap)

    def assign(self, task):
        self.tasks.append(task)
        self.cpu_used += task.cpu
        self.mem_used += task.mem
