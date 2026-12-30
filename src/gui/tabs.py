import tkinter as tk
from tkinter import ttk

from pygments import lex
from pygments.lexers import JavaLexer

MAX_TABS = 8

COLORS = {
    "Token.Keyword": "#7f0055",
    "Token.Keyword.Declaration": "#7f0055",
    "Token.Keyword.Namespace": "#7f0055",
    "Token.Keyword.Type": "#7f0055",
    "Token.Keyword.Constant": "#7f0055",
    "Token.Name.Attribute": "#0000c0",
    "constant": "#0000c0",
    "Token.Name.Decorator": "#646464",
    "Token.Literal.String": "#2a00ff",
    "Token.Literal.String.Char": "#2a00ff",
    "Token.Comment.Single": "#3f7f5f",
    "Token.Comment.Multiline": "#3f7f5f",
}


def color_tag(tokens, i):
    kind, piece = tokens[i]
    name = str(kind)
    if name not in ("Token.Name", "Token.Name.Attribute"):
        return name
    if len(piece) > 1 and piece.isupper():
        return "constant"
    if i + 1 < len(tokens) and tokens[i + 1][1] == "(":
        return "type" if piece[0].isupper() else "method"
    if piece[0].isupper():
        return "type"
    return name


def code_page(parent, text):
    view = tk.Text(parent, wrap="none", font=("Consolas", 10), borderwidth=0,
                   highlightthickness=0, padx=8, pady=6, width=1, height=1)
    scroll = ttk.Scrollbar(parent, command=view.yview)
    x_scroll = ttk.Scrollbar(parent, orient="horizontal", command=view.xview)
    view.config(yscrollcommand=scroll.set, xscrollcommand=x_scroll.set)
    x_scroll.pack(side="bottom", fill="x")
    scroll.pack(side="right", fill="y")
    view.pack(side="left", fill="both", expand=True)

    for tag, color in COLORS.items():
        view.tag_config(tag, foreground=color)
        if tag.startswith("Token.Keyword"):
            view.tag_config(tag, font=("Consolas", 10, "bold"))

    tokens = list(lex(text, JavaLexer()))
    for i, (kind, piece) in enumerate(tokens):
        view.insert("end", piece, color_tag(tokens, i))
    view.config(state="disabled")


def image_page(parent, data):
    image = tk.PhotoImage(master=parent, data=data)
    biggest = max(image.width(), image.height())
    if biggest < 128:
        image = image.zoom(128 // biggest)
    elif biggest > 600:
        image = image.subsample(biggest // 600 + 1)
    label = tk.Label(parent, image=image, bg="#f0f0f0")
    label.image = image
    label.pack(fill="both", expand=True)


def add_close_style(master):
    style = ttk.Style(master)
    cross = tk.PhotoImage(master=master, width=12, height=8)
    for i in range(8):
        cross.put("#555555", (i + 4, i))
        cross.put("#555555", (11 - i, i))
    master.close_image = cross

    style.element_create("close", "image", cross)
    style.layout("Closable.TNotebook", style.layout("TNotebook"))
    style.layout("Closable.TNotebook.Tab", [
        ("Notebook.tab", {"sticky": "nswe", "children": [
            ("Notebook.padding", {"side": "top", "sticky": "nswe", "children": [
                ("Notebook.label", {"side": "left", "sticky": ""}),
                ("close", {"side": "left", "sticky": ""}),
            ]}),
        ]}),
    ])
    style.configure("Closable.TNotebook.Tab", padding=(4, 2))


class Tabs:
    def __init__(self, parent, on_change):
        add_close_style(parent.winfo_toplevel())
        self.book = ttk.Notebook(parent, style="Closable.TNotebook")
        self.pages = {}
        self.book.bind("<<NotebookTabChanged>>",
                       lambda event: on_change(self.current()))
        self.book.bind("<Button-1>", self.click)
        self.book.bind("<Button-2>", self.middle_click)

    def open(self, key, title, icon, fill):
        if key not in self.pages:
            page = ttk.Frame(self.book)
            fill(page)
            if len(self.pages) >= MAX_TABS:
                self.close(next(iter(self.pages)))
            self.pages[key] = page
            self.book.add(page, text=title, image=icon, compound="left")
        self.book.select(self.pages[key])

    def current(self):
        selected = self.book.select()
        for key, page in self.pages.items():
            if str(page) == selected:
                return key
        return None

    def close(self, key):
        if key in self.pages:
            page = self.pages.pop(key)
            self.book.forget(page)
            page.destroy()

    def close_current(self):
        self.close(self.current())

    def clear(self):
        for key in list(self.pages):
            self.close(key)

    def key_at(self, x, y):
        try:
            page = self.book.tabs()[self.book.index(f"@{x},{y}")]
        except (tk.TclError, IndexError):
            return None
        for key, frame in self.pages.items():
            if str(frame) == page:
                return key
        return None

    def click(self, event):
        if "close" in self.book.identify(event.x, event.y):
            self.close(self.key_at(event.x, event.y))
            return "break"

    def middle_click(self, event):
        self.close(self.key_at(event.x, event.y))
