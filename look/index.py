"""python3 look/index.py GAME_FOLDER: every picture of the screens, for the other tools here.

Writes orig/NAME.png, as a browser shows it, and index.json: NAME -> its path in the game, the type
of its element, the size of a cell, how many cells there are, and the elements that show it."""
import io
import json
import sys
from collections import defaultdict
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import convert  # noqa: E402


def main() -> None:
    game = convert.files_in(Path(sys.argv[1]))
    (HERE / "orig").mkdir(exist_ok=True)
    index, pixels = {}, {}
    for pack in ("lobby", "room", "single", "shop"):
        shown = defaultdict(list)               # path: its elements
        for screen, path in convert.PACKS[pack].items():
            for item in elements(convert.read_screen(game[path])):
                for key in ("picture", "thumb"):
                    if key in item:
                        shown[item[key]].append((screen, key, item))
        for path in sorted(set(shown) - convert.SKIPPED):
            if path.endswith((".hsv", ".hef")):
                continue                        # animations
            picture = io.BytesIO(convert.convert(game[path].read_bytes())[0])
            image = Image.open(picture).convert("RGBA")
            name = name_of(path, image.tobytes(), index, pixels)
            names = [f"{screen}/{item['name']}" for screen, _, item in shown[path]]
            if name in index:
                index[name]["shown"] += names
                continue
            _, key, item = shown[path][0]
            across, down = cells_of(item, key)
            image.save(HERE / f"orig/{name}.png")
            pixels[name] = image.tobytes()
            index[name] = {"path": path, "type": item["type"], "shown": names,
                           "cell": [image.width // across, image.height // down],
                           "cells": [across, down]}
    (HERE / "index.json").write_text(json.dumps(index, ensure_ascii=False, indent=1))
    print(len(index), "pictures")


def elements(items: list[dict]):
    for item in items:
        yield item
        yield from elements(item.get("inside", []))


def name_of(path: str, image: bytes, index: dict, pixels: dict) -> str:
    """The file's name, with its folder before it if another picture has that name already."""
    *folders, file = path.split("/")
    name = file.rsplit(".", 1)[0].replace(" ", "")
    while name in index and index[name]["path"] != path and pixels[name] != image:
        name = f"{folders.pop()}-{name}"
    return name


def cells_of(item: dict, key: str) -> tuple[int, int]:
    """Across and down: the states of a button, or parts."""
    across, down = (item.get("split") or [1, 1])[:2]
    if item["type"] == "Button":
        return 4, 1
    if item["type"] in ("Radio", "CheckBox", "CheckButton"):
        return 8, 1
    if item["type"] == "ScrollBar":
        return 4, 4                             # up, track, thumb, down
    if key == "thumb":
        return 4, down
    return (across, 2) if item["type"] == "SlideBar" else (across, down)


if __name__ == "__main__":
    main()
