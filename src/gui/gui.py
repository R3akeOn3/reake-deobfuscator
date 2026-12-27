import ctypes
import tkinter as tk
import zipfile
from tkinter import filedialog, messagebox, ttk
from pygments import lex
from pygments.lexers import JavaLexer

from src.gui.menu import create_menu
from src.gui.tree import fill_tree
import src.main as main

try:
    ctypes.windll.shcore.SetProcessDpiAwareness(1)
except Exception:
    pass

root = tk.Tk()

root.title("Reake Deobfuscator")
root.geometry("1000x600")
root.minsize(800, 500)

style = ttk.Style()
style.theme_use("vista") 
top_bar = ttk.Frame(root, padding=(10, 6))
top_bar.pack(side="top", fill="x")
def add_tool(text, command):
    btn = ttk.Button(top_bar, text=text, width=3, command=command)
    btn.pack(side="left", padx=2)
    return btn

add_tool("Open", lambda: print("Open clicked"))
add_tool("Remap", lambda: print("Remap clicked"))
add_tool("Strings", lambda: print("Find strings clicked"))
add_tool("Save", lambda: print("Save clicked"))
ttk.Separator(root).pack(fill="x")

main_area = ttk.Frame(root, padding=8)
main_area.pack(fill="both", expand=True)

panes = ttk.PanedWindow(main_area, orient="horizontal")
panes.pack(fill="both", expand=True)

style.layout("Treeview", [("Treeview.treearea", {"sticky": "nswe"})])
style.configure("Treeview", rowheight=22)

def make_box(parent):
    """A box with the same thin grey outline for both sides."""
    return tk.Frame(parent, bg="white", highlightthickness=1,
                    highlightbackground="#d0d0d0", highlightcolor="#d0d0d0")

tree_box = make_box(panes)
tree = ttk.Treeview(tree_box, show="tree")
tree_scroll = ttk.Scrollbar(tree_box, command=tree.yview)
tree.config(yscrollcommand=tree_scroll.set)
tree_scroll.pack(side="right", fill="y")
tree.pack(side="left", fill="both", expand=True)
panes.add(tree_box, weight=1)

code_box = make_box(panes)
code_view = tk.Text(code_box, wrap="none", font=("Consolas", 10),
                    borderwidth=0, highlightthickness=0, padx=8, pady=6,
                    width=1, height=1)
scroll = ttk.Scrollbar(code_box, command=code_view.yview)
x_scroll = ttk.Scrollbar(code_box, orient="horizontal", command=code_view.xview)
code_view.config(yscrollcommand=scroll.set, xscrollcommand=x_scroll.set)
x_scroll.pack(side="bottom", fill="x")   # sideways, for long lines
scroll.pack(side="right", fill="y")
code_view.pack(side="left", fill="both", expand=True)
panes.add(code_box, weight=4)
code_view.tag_config("Token.Keyword.Declaration", foreground="#0000ff")
code_view.tag_config("Token.Name.Class", foreground="#267f99")
code_view.tag_config("Token.Literal.String", foreground="#a31515")
code_view.tag_config("Token.Comment.Single", foreground="#008000")
code_view.config(state="disabled")

current_jar = None
decompiled = False


def show_text(text):
    """Replace what the code box shows."""
    code_view.config(state="normal")
    code_view.delete("1.0", "end")
    for kind, piece in lex(text, JavaLexer()):
        code_view.insert("end", piece, str(kind))
    code_view.config(state="disabled")
    code_view.yview_moveto(0)


def show_class(class_name):
    """Show the decompiled .java file for a class like com/example/Foo."""
    if not decompiled:
        show_text("// Still decompiling... click the class again when it's done.")
        return

    outer_name = class_name.split("$")[0]
    java_file = main.ROOT / "out" / (outer_name + ".java")

    if java_file.exists():
        show_text(java_file.read_text(encoding="utf-8", errors="replace"))
    else:
        show_text(f"// No decompiled file found:\n// {java_file}")


def show_jar_file(path):
    """Show a non-class file from the jar, like META-INF/MANIFEST.MF."""
    with zipfile.ZipFile(current_jar) as jar:
        data = jar.read(path)
    if b"\0" in data:
        show_text(f"// {path} is not a text file ({len(data)} bytes)")
    else:
        show_text(data.decode("utf-8", errors="replace"))


def on_tree_click(event):
    item = tree.focus()
    values = tree.item(item, "values")
    if not values:
        return

    kind = values[0]
    if kind in ("class", "field", "method"):
        show_class(values[1])
    elif kind == "file":
        show_jar_file(values[1])


tree.bind("<<TreeviewSelect>>", on_tree_click)


def select_jar():
    global current_jar, decompiled
    jar_path = filedialog.askopenfilename(filetypes=[("JAR files", "*.jar")])
    if jar_path:
        try:
            current_jar = jar_path
            decompiled = False
            show_text("")

            main.start_java()
            classes, files = main.read_jar(jar_path)
            fill_tree(tree, classes, files)

            messagebox.showinfo("Info", f"Decompiling {jar_path.split('/')[-1]}...\nClick OK to continue.")
            main.main(jar_path)
            decompiled = True
            messagebox.showinfo("Success", "Deobfuscation completed successfully!")
        except Exception as e:
            messagebox.showerror("Error", f"An error occurred: {e}")

create_menu(root, select_jar)

root.mainloop()