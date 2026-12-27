import zipfile
import jpype
from src.mappings import load_yarn, parse_classes
import src.main as main
main.start_java()
from org.objectweb.asm import ClassReader, ClassWriter
from org.objectweb.asm.tree import ClassNode, MethodInsnNode, FieldInsnNode
from java.util import HashMap
from org.objectweb.asm.commons import ClassRemapper, SimpleRemapper

def copy_jar(input_path, output_path):
    classes, methods, fields = parse_classes(load_yarn("1.21.11"))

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

if __name__ == "__main__":
    copy_jar("featherleap-1.0.0.jar", "copy.jar")
    print("done")