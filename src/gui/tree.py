from src.gui.icons import badged


def file_icon(path):
    name = path.split("/")[-1].lower()
    if name == "manifest.mf":
        return "file_manifest"
    if name == "fabric.mod.json":
        return "file_fabric"
    if name.endswith(".json") and "mixins" in name:
        return "file_mixins"
    for ending in ("class", "java", "json", "png", "txt"):
        if name.endswith("." + ending):
            return "file_" + ending
    return "file_unknown"


def field_icon(icons, field):
    if field["static"] and field["final"]:
        name, final = "constant", None
    else:
        name = "static_field" if field["static"] else "field"
        final = "final" if field["final"] else None
    return badged(icons, name, field["visibility"], final)


def method_icon(icons, method):
    if method["name"] == "<init>":
        name = "constructor"
    else:
        name = "static_method" if method["static"] else "method"
    final = "final" if method["final"] else None
    return badged(icons, name, method["visibility"], final)


def new_folder():
    return {"folders": {}, "classes": [], "files": []}


def has_classes(folder):
    if folder["classes"]:
        return True
    return any(has_classes(sub) for sub in folder["folders"].values())


def fill_tree(tree, classes, files, icons):
    tree.delete(*tree.get_children())
    top = new_folder()
    for c in classes:
        folder = top
        for part in c["name"].split("/")[:-1]:
            folder = folder["folders"].setdefault(part, new_folder())
        folder["classes"].append(c)
    for path in files:
        folder = top
        for part in path.split("/")[:-1]:
            folder = folder["folders"].setdefault(part, new_folder())
        folder["files"].append(path)
    add_folder(tree, "", top, icons)

    def set_folder_icon(name):
        item = tree.focus()
        if tree.tag_has("folder", item):
            tree.item(item, image=icons[name])

    tree.bind("<<TreeviewOpen>>", lambda event: set_folder_icon("open_folder"))
    tree.bind("<<TreeviewClose>>", lambda event: set_folder_icon("folder"))


def add_folder(tree, parent, folder, icons):
    for name in sorted(folder["folders"]):
        sub = folder["folders"][name]
        is_package = has_classes(sub)
        joiner = "." if is_package else "/"

        while len(sub["folders"]) == 1 and not sub["classes"] and not sub["files"]:
            child_name, child = next(iter(sub["folders"].items()))
            name = f"{name}{joiner}{child_name}"
            sub = child

        if is_package:
            item = tree.insert(parent, "end", text=name, open=False,
                               image=icons["package"])
        else:
            item = tree.insert(parent, "end", text=name, open=False,
                               image=icons["folder"], tags=("folder",))
        add_folder(tree, item, sub, icons)

    class_items = {}
    for c in sorted(folder["classes"], key=lambda c: (c["name"].count("$"), c["name"])):
        simple = c["name"].split("/")[-1]
        outer, _, inner = simple.rpartition("$")
        under = class_items.get(outer, parent) if outer else parent
        text = inner if outer else simple

        item = tree.insert(under, "end", text=text,
                           image=badged(icons, c["kind"], c["visibility"]),
                           values=("class", c["name"]), open=False)
        class_items[simple] = item

        for f in c["fields"]:
            tree.insert(item, "end", text=f"{f['name']} : {f['type']}",
                        image=field_icon(icons, f),
                        values=("field", c["name"], f["name"]))
        for m in c["methods"]:
            tree.insert(item, "end", text=m["label"],
                        image=method_icon(icons, m),
                        values=("method", c["name"], m["name"], m["desc"]))
    for path in sorted(folder["files"]):
        tree.insert(parent, "end", text=path.split("/")[-1],
                    image=icons[file_icon(path)],
                    values=("file", path))
