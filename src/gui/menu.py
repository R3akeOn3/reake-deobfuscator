import tkinter as tk


def create_menu(root, icons, select_jar, close_tab, go, remap_jar):
    menubar = tk.Menu(root)

    def add_menu(label):
        menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label=label, menu=menu)
        return menu

    def add_item(menu, label, icon, command=None):
        menu.add_command(label=label, image=icons[icon], compound="left",
                         command=command)

    file_menu = add_menu("File")
    add_item(file_menu, "Open JAR...", "open", select_jar)
    file_menu.add_command(label="Close tab", command=close_tab)
    file_menu.add_separator()
    add_item(file_menu, "Exit", "exit", root.destroy)

    navigation = add_menu("Navigation")
    add_item(navigation, "Back", "back", lambda: go(-1))
    add_item(navigation, "Forward", "forward", lambda: go(1))

    tools = add_menu("Tools")
    add_item(tools, "Remap", "remap", remap_jar)

    add_item(add_menu("Help"), "About", "about")

    root.bind("<Control-w>", lambda event: close_tab())
    root.config(menu=menubar)
