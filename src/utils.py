from pathlib import Path

import jpype
import jpype.imports

ROOT = Path(__file__).parent.parent
ASM_JARS = [str(p) for p in (ROOT / "lib").glob("*.jar")]


def start_java():
    if not jpype.isJVMStarted():
        jpype.startJVM(classpath=ASM_JARS)


def short_type(asm_type):
    return str(asm_type.getClassName()).split(".")[-1].split("$")[-1]


def visibility(access):
    from org.objectweb.asm import Opcodes

    if access & Opcodes.ACC_PUBLIC:
        return "public"
    if access & Opcodes.ACC_PRIVATE:
        return "private"
    if access & Opcodes.ACC_PROTECTED:
        return "protected"
    return None


def class_kind(node):
    from org.objectweb.asm import Opcodes

    access = node.access
    parent = str(node.superName)

    if access & Opcodes.ACC_ANNOTATION:
        return "annotation"
    if access & Opcodes.ACC_INTERFACE:
        return "interface"
    if access & Opcodes.ACC_ENUM:
        return "enum"
    if parent == "java/lang/Record":
        return "record"
    if parent.endswith(("Exception", "Error")) or parent == "java/lang/Throwable":
        return "exception_class"
    if access & Opcodes.ACC_ABSTRACT:
        return "abstract_class"
    if "$" in str(node.name):
        return "inner_class"
    if access & Opcodes.ACC_FINAL:
        return "final_class"
    return "class"
