def _new_folder():
    return {"folders": {}, "classes": [], "files": []}


def _has_classes(folder):
    if folder["classes"]:
        return True
    return any(_has_classes(sub) for sub in folder["folders"].values())


def fill_tree(tree, classes, files):
    tree.delete(*tree.get_children())
    top = _new_folder()
    for c in classes:
        folder = top
        for part in c["name"].split("/")[:-1]:
            folder = folder["folders"].setdefault(part, _new_folder())
        folder["classes"].append(c)
    for path in files:
        folder = top
        for part in path.split("/")[:-1]:
            folder = folder["folders"].setdefault(part, _new_folder())
        folder["files"].append(path)
    _add_folder(tree, "", top)


def _add_folder(tree, parent, folder):
    for name in sorted(folder["folders"]):
        sub = folder["folders"][name]
        is_package = _has_classes(sub)
        joiner = "." if is_package else "/"

        while len(sub["folders"]) == 1 and not sub["classes"] and not sub["files"]:
            child_name, child = next(iter(sub["folders"].items()))
            name = f"{name}{joiner}{child_name}"
            sub = child

        item = tree.insert(parent, "end", text=name, open=False)
        _add_folder(tree, item, sub)

    class_items = {}
    for c in sorted(folder["classes"], key=lambda c: (c["name"].count("$"), c["name"])):
        simple = c["name"].split("/")[-1]
        outer, _, inner = simple.rpartition("$")
        under = class_items.get(outer, parent) if outer else parent
        text = inner if outer else simple

        item = tree.insert(under, "end", text=text,
                           values=("class", c["name"]), open=False)
        class_items[simple] = item

        for f in c["fields"]:
            tree.insert(item, "end", text=f"{f['name']} : {f['type']}",
                        values=("field", c["name"], f["name"]))
        for m in c["methods"]:
            tree.insert(item, "end", text=m["label"],
                        values=("method", c["name"], m["name"], m["desc"]))
    for path in sorted(folder["files"]):
        tree.insert(parent, "end", text=path.split("/")[-1],
                    values=("file", path))
