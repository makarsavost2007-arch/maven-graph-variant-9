from collections import deque
import json
import re
from pathlib import Path


def fixture(path, version):
    graph = json.loads(Path(path).read_text(encoding="utf-8"))[version]
    if not isinstance(graph, dict):
        raise ValueError("Ожидается список смежности в виде объекта JSON")
    for node, targets in graph.items():
        if not re.fullmatch("[A-Z]+", node) or not isinstance(targets, list):
            raise ValueError(f"Некорректная запись {node}")
        if any(not isinstance(t, str) or t not in graph for t in targets):
            raise ValueError(f"Неизвестная вершина в записи {node}")
    return graph


def bfs(root, children, depth, skip):
    graph = {root: []}
    queue = deque([(root, 0)])
    while queue:
        node, level = queue.popleft()
        if level == depth:
            continue
        for target in dict.fromkeys(children(node)):
            if skip and skip in target.split(":")[int(":" in target)]:
                continue
            graph[node].append(target)
            if target not in graph:
                graph[target] = []
                queue.append((target, level + 1))
    return graph


def transpose(graph):
    result = {name: [] for name in graph}
    for node, targets in graph.items():
        for target in targets:
            result[target].append(node)
    return result
