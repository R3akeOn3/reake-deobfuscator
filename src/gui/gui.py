import ctypes
import tkinter as tk
import zipfile
from tkinter import filedialog, messagebox, ttk

from src.gui.icons import SCALE, make_icons
from src.gui.menu import create_menu
from src.gui.tabs import Tabs, code_page, image_page
from src.gui.tree import file_icon, fill_tree
import src.main as main
from src.utils import ROOT, start_java
from src.remap import copy_jar

try:
    ctypes.windll.shcore.SetProcessDpiAwareness(1)
except Exception:
    pass

root = tk.Tk()

root.title("Reake Deobfuscator")
root.geometry("1000x600")
root.minsize(800, 500)

icons = make_icons()

style = ttk.Style()
style.theme_use("vista") 
top_bar = ttk.Frame(root, padding=(4, 2))
top_bar.pack(side="top", fill="x")


def add_tool(name, command):
    btn = ttk.Button(top_bar, image=icons[name], command=command,
                     style="Toolbutton")
    btn.pack(side="left")
    return btn


def add_divider():
    ttk.Separator(top_bar, orient="vertical").pack(side="left", fill="y", padx=4)


add_tool("open", lambda: select_jar())
add_tool("save", lambda: print("Save clicked"))
add_divider()
add_tool("remap", lambda: remap_jar())
add_tool("strings", lambda: print("Find strings clicked"))
add_divider()
add_tool("back", lambda: go(-1))
add_tool("forward", lambda: go(1))
ttk.Separator(root).pack(fill="x")

main_area = ttk.Frame(root, padding=4)
main_area.pack(fill="both", expand=True)

panes = ttk.PanedWindow(main_area, orient="horizontal")
panes.pack(fill="both", expand=True)

style.layout("Treeview", [("Treeview.treearea", {"sticky": "nswe"})])
style.configure("Treeview", rowheight=16 * SCALE + 4)

def make_box(parent):
    return tk.Frame(parent, bg="white", highlightthickness=1,
                    highlightbackground="#d0d0d0", highlightcolor="#d0d0d0")

tree_box = make_box(panes)
tree = ttk.Treeview(tree_box, show="tree")
tree_scroll = ttk.Scrollbar(tree_box, command=tree.yview)
tree.config(yscrollcommand=tree_scroll.set)
tree_scroll.pack(side="right", fill="y")
tree.pack(side="left", fill="both", expand=True)
panes.add(tree_box, weight=1)

tabs = Tabs(panes, lambda key: remember(key))
panes.add(tabs.book, weight=3)


def place_divider(event):
    if event.width > 600:
        panes.unbind("<Configure>")
        root.after_idle(panes.sashpos, 0, 300)


panes.bind("<Configure>", place_divider)

history = []
position = -1

current_jar = None
decompiled = False


def open_class(class_name):
    outer_name = class_name.split("$")[0]
    java_file = ROOT / "out" / (outer_name + ".java")

    if not decompiled:
        text = "// Not decompiled yet."
    elif java_file.exists():
        text = java_file.read_text(encoding="utf-8", errors="replace")
    else:
        text = f"// No decompiled file found:\n// {java_file}"

    title = outer_name.split("/")[-1] + ".class"
    tabs.open(("class", outer_name), title, icons["file_class"],
              lambda page: code_page(page, text))
    root.title(f"{title} - Reake Deobfuscator")


def open_file(path):
    title = path.split("/")[-1]

    def fill(page):
        with zipfile.ZipFile(current_jar) as jar:
            data = jar.read(path)
        if path.lower().endswith((".png", ".gif")):
            try:
                image_page(page, data)
                return
            except tk.TclError:
                pass
        if b"\0" in data:
            code_page(page, f"// {path} is not a text file ({len(data)} bytes)")
        else:
            code_page(page, data.decode("utf-8", errors="replace"))

    tabs.open(("file", path), title, icons[file_icon(path)], fill)
    root.title(f"{title} - Reake Deobfuscator")


def open_key(key):
    kind, value = key
    if kind == "class":
        open_class(value)
    else:
        open_file(value)


def remember(key):
    global position
    if key is None:
        root.title("Reake Deobfuscator")
        return
    root.title(f"{key[1].split('/')[-1]} - Reake Deobfuscator")
    if position >= 0 and history[position] == key:
        return
    del history[position + 1:]
    history.append(key)
    position = len(history) - 1


def go(step):
    global position
    if 0 <= position + step < len(history):
        position += step
        open_key(history[position])


def reset_tabs():
    global position
    tabs.clear()
    history.clear()
    position = -1


def on_tree_click(event):
    item = tree.focus()
    values = tree.item(item, "values")
    if not values:
        return

    kind = values[0]
    if kind in ("class", "field", "method"):
        open_class(values[1])
    elif kind == "file":
        open_file(values[1])


tree.bind("<<TreeviewSelect>>", on_tree_click)
tree.bind("<Double-1>", on_tree_click)


def select_jar():
    jar_path = filedialog.askopenfilename(filetypes=[("JAR files", "*.jar")])
    if jar_path:
        load_jar(jar_path)

def load_jar(jar_path):
    global current_jar, decompiled
    try:
        current_jar = jar_path
        decompiled = False
        reset_tabs()
    
        start_java()
        classes, files = main.read_jar(jar_path)
        fill_tree(tree, classes, files, icons)
    
        main.main(jar_path)
        decompiled = True
        if classes:
            first = min(classes, key=lambda c: (c["name"].count("/"), c["name"]))
            open_class(first["name"])
        messagebox.showinfo("Success", "Decompilation completed successfully!")
    except Exception as e:
        messagebox.showerror("Error", f"An error occurred: {e}")


def remap_jar():
    if current_jar is None:
        messagebox.showinfo("Remap", "Open a JAR first!")
        return
    new_name = current_jar.removesuffix('.jar') + "+remapped.jar"
    try:
        copy_jar(current_jar, new_name)
    except Exception as e:
        messagebox.showerror("Remap", f"Remapping failed: {e}")
        return
    messagebox.showinfo("Remap", f"Done! Saved as {new_name}")
    load_jar(new_name)

create_menu(root, icons, select_jar, tabs.close_current, go, remap_jar)

root.mainloop()