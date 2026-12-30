import requests
import zipfile
from pathlib import Path

MAPPINGS_DIR = Path(__file__).parent.parent / "mappings"


def download_mappings(version, path):
    builds = requests.get(f"https://meta.fabricmc.net/v2/versions/yarn/{version}", timeout=30)
    builds.raise_for_status()
    found = builds.json()
    if not found:
        raise ValueError(f"No Yarn mappings exist for Minecraft {version}")
    build = found[0]["version"]

    mappings = requests.get(f"https://maven.fabricmc.net/net/fabricmc/yarn/{build}/yarn-{build}-v2.jar", timeout=60)
    mappings.raise_for_status()

    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, 'wb') as file:
        file.write(mappings.content)


def load_yarn(version):
    path = MAPPINGS_DIR / f"mappings+{version}.jar"
    if not path.exists():
        download_mappings(version, path)

    with zipfile.ZipFile(path) as jar:
        for name in jar.namelist():
            if name.endswith(".tiny"):
                return jar.read(name).decode("utf-8")
    raise ValueError(f"No .tiny file found in {path}")


def parse_classes(text):
    classes = {}
    methods = {}
    fields = {}

    for line in text.splitlines():
        parts = line.split("\t")
        if len(parts) < 3:
            continue
        if parts[0] == "c":
            classes[parts[1]] = parts[2]
        elif parts[1] == "m" and len(parts) >= 5:
            methods[parts[3]] = parts[4]
        elif parts[1] == "f" and len(parts) >= 5:
            fields[parts[3]] = parts[4]
    return classes, methods, fields
