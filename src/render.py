"""Три представления одного списка смежности."""

from html import escape
from math import cos, sin, tau


def ascii_tree(graph):
    root = next(iter(graph))
    lines = [root]
    seen = {root}
    stack = [(root, "", iter(enumerate(graph[root])))]
    while stack:
        node, prefix, items = stack[-1]
        item = next(items, None)
        if item is None:
            stack.pop()
            continue
        i, child = item
        last = i == len(graph[node]) - 1
        mark = " [seen]" if child in seen else ""
        lines.append(prefix + ("`-- " if last else "|-- ") + child + mark)
        if child not in seen:
            seen.add(child)
            indent = prefix + ("    " if last else "|   ")
            stack.append((child, indent, iter(enumerate(graph[child]))))
    return "\n".join(lines)


def mermaid(graph):
    ids = {node: f"n{i}" for i, node in enumerate(graph)}
    lines = ["flowchart LR"]
    for node, key in ids.items():
        lines.append(f'  {key}["{node}"]')
    for node, targets in graph.items():
        lines.extend(f"  {ids[node]} --> {ids[t]}" for t in targets)
    return "\n".join(lines) + "\n"


def svg(graph):
    width = max(map(len, graph)) * 8 + 30
    radius = max(80, len(graph) * (width + 35) / tau)
    center = radius + width / 2 + 45
    size = int(center * 2 + 1)
    pos = {}
    for i, node in enumerate(graph):
        angle = tau * i / len(graph)
        pos[node] = (center - radius * cos(angle), center + radius * sin(angle))
    lines = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}">',
             '<defs><marker id="arrow" markerWidth="8" markerHeight="8" '
             'refX="7" refY="4" orient="auto"><path d="M0 0 L8 4 L0 8Z" '
             'fill="#405678"/></marker></defs>']
    for node, targets in graph.items():
        x, y = pos[node]
        for target in targets:
            u, v = pos[target]
            dx, dy = u - x, v - y
            if node == target:
                path = f"M{x-12} {y-16} c-26 -45 50 -45 24 0"
            else:
                scale = 1 / max(abs(dx) / (width / 2), abs(dy) / 16)
                path = f"M{x+dx*scale} {y+dy*scale} L{u-dx*scale} {v-dy*scale}"
            lines.append(f'<path d="{path}" fill="none" stroke="#405678" '
                         'marker-end="url(#arrow)"/>')
    for node, (x, y) in pos.items():
        lines.append(f'<rect x="{x-width/2}" y="{y-16}" width="{width}" '
                     'height="32" rx="6" fill="#e1efff" stroke="#38547a"/>')
        lines.append(f'<text x="{x}" y="{y+5}" text-anchor="middle" '
                     f'font-family="monospace" font-size="12">{escape(node)}</text>')
    return "\n".join(lines + ["</svg>"]) + "\n"

