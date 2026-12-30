import json
import subprocess
import sys
import zipfile
from pathlib import Path

import jpype
import jpype.imports

from src.version import detect_version
from src.utils import ROOT, class_kind, short_type, start_java, visibility

VINEFLOWER = next((ROOT / "tools").glob("vineflower*.jar"))

def read_jar(jar_path):
    from org.objectweb.asm import ClassReader, Opcodes, Type
    from org.objectweb.asm.tree import ClassNode

    classes = []
    files = []

    with zipfile.ZipFile(jar_path) as jar:
        for name in jar.namelist():
            if name.endswith("/"):
                continue
            if not name.endswith(".class"):
                files.append(name)
            #  if name.endswith(".json"):
            #       if name == "fabric.mod.json":
            #           content = jar.read("fabric.mod.json")
            #           file = json.loads(content)
            #           detect_version(file)
                continue

            node = ClassNode()
            data = jpype.JArray(jpype.JByte)(jar.read(name))
            ClassReader(data).accept(node, 0)

            simple_name = str(node.name).split("/")[-1]

            fields = []
            for field in node.fields:
                fields.append({
                    "name": str(field.name),
                    "type": short_type(Type.getType(field.desc)),
                    "static": bool(field.access & Opcodes.ACC_STATIC),
                    "final": bool(field.access & Opcodes.ACC_FINAL),
                    "visibility": visibility(field.access),
                })

            methods = []
            for method in node.methods:
                if method.name == "<clinit>":
                    continue
                params = ", ".join(short_type(t) for t in Type.getArgumentTypes(method.desc))
                if method.name == "<init>":
                    label = f"{simple_name.split('$')[-1]}({params})"
                else:
                    ret = short_type(Type.getReturnType(method.desc))
                    label = f"{method.name}({params}) : {ret}"
                methods.append({
                    "name": str(method.name),
                    "desc": str(method.desc),
                    "label": label,
                    "static": bool(method.access & Opcodes.ACC_STATIC),
                    "final": bool(method.access & Opcodes.ACC_FINAL),
                    "visibility": visibility(method.access),
                })

            access = node.access
            for inner in node.innerClasses:
                if inner.name == node.name:
                    access = inner.access

            classes.append({
                "name": str(node.name),
                "interface": bool(node.access & Opcodes.ACC_INTERFACE),
                "kind": class_kind(node),
                "visibility": visibility(access),
                "fields": fields,
                "methods": methods,
            })

    return classes, files


def decompile(jar_path, out_dir):
    out_dir.mkdir(exist_ok=True)
    subprocess.run(
        ["java", "-jar", str(VINEFLOWER), "-log=WARN", str(jar_path), str(out_dir)],
        check=True,
    )


def main(name):
    jar_path = Path(name)

    start_java()
    decompile(jar_path, ROOT / "out")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: python main.py <input.jar>")
    start_java()
    found_classes, _ = read_jar(sys.argv[1])
    for c in found_classes:
        print(c["name"])
    main(sys.argv[1])
