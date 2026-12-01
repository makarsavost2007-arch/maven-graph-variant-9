"""Чтение XML POM из HTTP-репозитория стандартными средствами Python."""

import re
from functools import lru_cache
from urllib.request import urlopen
from xml.etree import ElementTree as ET

from config import PART


def expand(value, props):
    seen = set()
    while "${" in value:
        if value in seen:
            raise ValueError(f"Цикл свойств: {value}")
        seen.add(value)
        value = re.sub(r"\$\{([^}]+)\}", lambda m: props[m[1]], value)
    return value


class Maven:
    def __init__(self, base):
        self.base = base.rstrip("/")
        self.loading = set()

    @lru_cache(maxsize=None)
    def model(self, coordinate):
        if coordinate in self.loading:
            raise ValueError("Цикл родительских POM")
        self.loading.add(coordinate)
        try:
            return self.read(coordinate)
        finally:
            self.loading.remove(coordinate)

    def read(self, coordinate):
        group, artifact, version = coordinate.split(":")
        if not all(re.fullmatch(PART, s) for s in (group, artifact, version)):
            raise ValueError(f"Неподдерживаемая координата: {coordinate}")
        group_path = group.replace(".", "/")
        url = f"{self.base}/{group_path}/{artifact}/{version}/{artifact}-{version}.pom"
        with urlopen(url, timeout=20) as response:
            root = ET.fromstring(response.read())
        for element in root.iter():
            element.tag = element.tag.rsplit("}", 1)[-1]
        props, managed, deps = {}, {}, {}
        parent = root.find("parent")
        if parent is not None:
            key = ":".join(parent.findtext(k, "") for k in
                           ("groupId", "artifactId", "version"))
            props, managed, deps = (x.copy() for x in self.model(key))
        props.update({"project.version": version, "project.groupId": group,
                      "project.artifactId": artifact, "pom.version": version})
        props.update({x.tag: (x.text or "").strip()
                      for x in root.findall("properties/*")})
        for dep in root.findall("dependencyManagement/dependencies/dependency"):
            name, ver = self.fields(dep, props)
            if dep.findtext("scope") == "import":
                managed.update(self.model(name + ":" + ver)[1])
            else:
                managed[name] = ver
        for dep in root.findall("dependencies/dependency"):
            name, ver = self.fields(dep, props)
            if dep.findtext("scope", "compile") not in ("compile", "runtime"):
                deps.pop(name, None)
                continue
            if dep.findtext("optional", "false").strip() == "true":
                deps.pop(name, None)
                continue
            deps[name] = ver or managed.get(name, "")
            if not deps[name]:
                raise ValueError(f"Не задана версия {name} в {coordinate}")
        return props, managed, deps

    @staticmethod
    def fields(dep, props):
        parts = [expand(dep.findtext(k, "").strip(), props)
                 for k in ("groupId", "artifactId", "version")]
        return ":".join(parts[:2]), parts[2]

    def children(self, key):
        return [f"{name}:{ver}" for name, ver in self.model(key)[2].items()]
