import json
import zipfile
import jpype
from src.mappings import load_yarn, parse_classes
from src.version import detect_version

from src.utils import start_java
start_java()
from org.objectweb.asm import ClassReader, ClassWriter
from org.objectweb.asm.tree import ClassNode, MethodInsnNode, FieldInsnNode
from java.util import HashMap
from org.objectweb.asm.commons import ClassRemapper, SimpleRemapper

def copy_jar(input_path, output_path):
    with zipfile.ZipFile(input_path) as jar:
        info = json.loads(jar.read("fabric.mod.json"))

        version = detect_version(info)
        print("Using mappings for", version)
        classes, methods, fields = parse_classes(load_yarn(version))

    names = HashMap()
    for old, new in classes.items():
        names.put(old, new)

    remapper = SimpleRemapper(names)

    with zipfile.ZipFile(input_path) as jar:
        with zipfile.ZipFile(output_path, "w") as out:
            for name in jar.namelist():
                data = jar.read(name)

                if name.endswith(".class"):
                    java_data = jpype.JArray(jpype.JByte)(data)
                    reader = ClassReader(java_data)
                    node = ClassNode()
                    reader.accept(node, 0)

                    for field in node.fields:
                        old = str(field.name)
                        if old in fields:
                            field.name = fields[old]

                    for method in node.methods:
                        old = str(method.name)
                        if old in methods:
                            method.name = methods[old]
                        for step in method.instructions.toArray():
                            if isinstance(step, MethodInsnNode):
                                old = str(step.name)
                                if old in methods:
                                    step.name = methods[old]
                            if isinstance(step, FieldInsnNode):
                                old = str(step.name)
                                if old in fields:
                                    step.name = fields[old]

                    writer = ClassWriter(0)
                    node.accept(ClassRemapper(writer, remapper))
                    data = bytes(writer.toByteArray())

                out.writestr(name, data)