import argparse
import re
from pathlib import Path
from urllib.parse import urlparse

CENTRAL = "https://repo.maven.apache.org/maven2"
PART = r"[A-Za-z0-9_][A-Za-z0-9_.+-]*"


def options():
    p = argparse.ArgumentParser(description="Граф зависимостей Maven")
    p.add_argument("--package", required=True)
    p.add_argument("--repo", default=CENTRAL)
    p.add_argument("--test-repo", action="store_true")
    p.add_argument("--version", required=True)
    p.add_argument("--output", type=Path, default=Path("graph.svg"))
    p.add_argument("--ascii", action="store_true")
    p.add_argument("--depth", type=int, default=5)
    p.add_argument("--filter", default=None)
    p.add_argument("--reverse", metavar="PACKAGE")
    a = p.parse_args()
    pattern = r"[A-Z]+" if a.test_repo else f"{PART}:{PART}"
    if not re.fullmatch(pattern, a.package):
        p.error("неверное имя пакета")
    if not re.fullmatch(PART, a.version):
        p.error("нужна конкретная версия")
    if a.depth < 0 or a.filter == "":
        p.error("глубина должна быть >= 0, фильтр — непустой")
    if a.output.suffix.lower() != ".svg" or not a.output.parent.is_dir():
        p.error("нужен путь .svg в существующем каталоге")
    if a.test_repo and not Path(a.repo).is_file():
        p.error("нет файла тестового репозитория")
    url = urlparse(a.repo)
    if not a.test_repo and (url.scheme not in ("http", "https") or not url.netloc):
        p.error("нужен HTTP(S) URL репозитория")
    return a
