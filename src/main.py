import subprocess
import sys
import zipfile
from pathlib import Path

import jpype
import jpype.imports

ROOT = Path(__file__).parent.parent
ASM_JARS = [str(p) for p in (ROOT / "lib").glob("*.jar")]
VINEFLOWER = next((ROOT / "tools").glob("vineflower*.jar"))


def start_java():
    """Start Java with ASM. It can only start once per program."""
    if not jpype.isJVMStarted():
        jpype.startJVM(classpath=ASM_JARS)


def short_type(asm_type):
    """java.lang.String -> String, int stays int."""
    return str(asm_type.getClassName()).split(".")[-1].split("$")[-1]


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
                })

            classes.append({
                "name": str(node.name),
                "interface": bool(node.access & Opcodes.ACC_INTERFACE),
                "fields": fields,
                "methods": methods,
            })

    return classes, files


def decompile(jar_path, out_dir):
    """Run Vineflower so you can read the code."""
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
        sys.exit("usaage: python main.py <input.jar>")
    start_java()
    found_classes, _ = read_jar(sys.argv[1])
    for c in found_classes:
        print(c["name"])
    main(sys.argv[1])
