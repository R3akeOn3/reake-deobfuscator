import tkinter as tk
from pathlib import Path

ICON_DIR = Path(__file__).parents[2] / "assets" / "icons"

SCALE = 1
GAP = 3

BADGE_SPOTS = {
    "public": (11, 11),
    "private": (11, 11),
    "protected": (11, 11),
    "static": (11, 0),
    "final": (0, 0),
}

def load(name):
    return tk.PhotoImage(file=ICON_DIR / f"{name}.png")

def finish(image):
    if SCALE > 1:
        image = image.zoom(SCALE)
    wider = tk.PhotoImage(width=image.width() + GAP, height=image.height())
    wider.tk.call(wider, "copy", image)
    return wider

def make_icons():
    icons = {}
    for file in ICON_DIR.glob("*.png"):
        name = file.stem
        if name.startswith("badge_"):
            continue
        image = load(name)
        icons[name] = image if name == "app" else finish(image)
    return icons

def badged(icons, name, *badges):
    badges = [b for b in badges if b]
    if not badges:
        return icons[name]

    key = "+".join([name] + badges)
    if key not in icons:
        image = load(name)
        for badge in badges:
            stamp = load(f"badge_{badge}")
            image.tk.call(image, "copy", stamp, "-to", *BADGE_SPOTS[badge])
        icons[key] = finish(image)
    return icons[key]
