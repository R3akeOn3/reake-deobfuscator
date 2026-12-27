import requests
import zipfile
from pathlib import Path

def download_mappings(version, path):
    builds = requests.get(f"https://meta.fabricmc.net/v2/versions/yarn/{version}")

    mappings = requests.get(f"https://maven.fabricmc.net/net/fabricmc/yarn/{builds.json()[0]['version']}/yarn-{builds.json()[0]['version']}-v2.jar")

    mappings.raise_for_status()
    with open(path, 'wb') as file:
        file.write(mappings.content)


def load_yarn(version):
    if not Path(f"mappings/mappings+{version}.jar").exists():
        download_mappings(version, f"mappings/mappings+{version}.jar")

    with zipfile.ZipFile(f"mappings/mappings+{version}.jar") as jar:
        for name in jar.namelist():
            if name.endswith("/"):
                continue
            if not name.endswith(".tiny"):
                continue

            data = jar.read(name)
    return data.decode("utf-8")


def parse_classes(text):
    classes = {}
    methods = {}
    fields = {}

    for line in text.splitlines():
        parts = line.split("\t")
        if parts[0] == "c":
            classes[parts[1]] = parts[2]
        elif parts[1] == "m":
            methods[parts[3]] = parts[4]
        elif parts[1] == "f":
            fields[parts[3]] = parts[4]
    return classes, methods, fields


if __name__ == "__main__":
    classes, methods, fields = parse_classes(load_yarn("1.21.1"))
    print(methods["method_31920"])  