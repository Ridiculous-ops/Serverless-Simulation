# baseline.py

from node import EdgeNode

def no_split(tasks, cpu_cap, mem_cap, bandwidth):
    nodes = []
    if not tasks:
        return nodes
    
    current_node = EdgeNode(cpu_cap, mem_cap, bandwidth)
    
    for t in tasks:
        if current_node.can_run(t):
            current_node.assign(t)
        else:
            # 如果当前节点放不下，创建新节点
            nodes.append(current_node)
            current_node = EdgeNode(cpu_cap, mem_cap, bandwidth)
            current_node.assign(t)
    
    nodes.append(current_node)
    return nodes
