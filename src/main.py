import sys
from xml.etree.ElementTree import ParseError
from config import options
from graph import bfs, fixture, transpose
from repository import Maven
from render import ascii_tree, mermaid, svg


def analyze(a):
    if a.test_repo:
        data = fixture(a.repo, a.version)
        root = a.package
        if root not in data:
            raise ValueError(f"Нет пакета {root}")
        children = data.__getitem__
    else:
        root = a.package + ":" + a.version
        children = Maven(a.repo).children
    graph = bfs(root, children, a.depth, a.filter)
    if a.reverse:
        index = transpose(data if a.test_repo else graph)
        if a.reverse not in index:
            raise ValueError(f"Нет пакета в графе: {a.reverse}")
        return bfs(a.reverse, index.__getitem__, a.depth, a.filter)
    return graph


def main():
    a = options()
    graph = analyze(a)
    a.output.with_suffix(".mmd").write_text(mermaid(graph), encoding="utf-8")
    a.output.write_text(svg(graph), encoding="utf-8")
    if a.ascii:
        print(ascii_tree(graph))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, OSError, ParseError) as error:
        sys.exit(f"Ошибка: {error}")
