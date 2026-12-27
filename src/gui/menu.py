import tkinter as tk

from src.mappings import download_mappings

def create_menu(root, select_jar):
    menubar = tk.Menu(root)

    file_menu = tk.Menu(menubar, tearoff=0)
    file_menu.add_command(label="Open JAR...", command=select_jar)
    file_menu.add_separator()
    file_menu.add_command(label="Download mappings", command=lambda: download_mappings("1.21.1", "mappings.jar"))
    file_menu.add_separator()
    file_menu.add_command(label="Exit", command=root.destroy)
    menubar.add_cascade(label="File", menu=file_menu)

    help_menu = tk.Menu(menubar, tearoff=0)
    help_menu.add_command(label="About")
    menubar.add_cascade(label="Help", menu=help_menu)


    root.config(menu=menubar)