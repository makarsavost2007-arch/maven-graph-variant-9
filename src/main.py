import sys
from xml.etree.ElementTree import ParseError
from config import options
from graph import bfs, fixture
from repository import Maven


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
    return bfs(root, children, a.depth, a.filter)


def main():
    a = options()
    graph = analyze(a)
    for node, edges in graph.items():
        print(node, "->", ", ".join(edges))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, OSError, ParseError) as error:
        sys.exit(f"Ошибка: {error}")
