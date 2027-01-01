"""python3 look/measure.py NAME [CELL[,ROW]] [x0,y0,x1,y1]: a picture of the original in numbers.

rows     the colour that most of each row has, as a gradient from top to bottom for CSS. Letters and
         icons do not count if they cover less than half of the row.
columns  the same from left to right
sides    the colour that is laid over that of the row, from the edge inwards
corner   the pixels of the upper left corner; '.' is empty

A cell is a state of a button: 0 normal, 1 disabled, 2 under the mouse, 3 pressed, 4-7 the same when
checked; or a part of another picture."""
import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("name")
    parser.add_argument("cell", nargs="?", default="0", help="its column, or column,row")
    parser.add_argument("part", nargs="?", help="x0,y0,x1,y1 in the cell")
    args = parser.parse_args()

    known = json.loads((HERE / "index.json").read_text())[args.name]
    print(args.name, known["type"], "cell", known["cell"], "cells", known["cells"], known["path"])
    width, height = known["cell"]
    column, row = map(int, args.cell.split(",") if "," in args.cell else (args.cell, 0))
    left, top, right, bottom = map(int, args.part.split(",")) if args.part else (0, 0, width, height)
    x, y = column * width, row * height
    picture = Image.open(HERE / f"orig/{args.name}.png")
    cell = np.asarray(picture.crop((x + left, y + top, x + right, y + bottom)))
    height, width = cell.shape[:2]

    rows, columns = commonest(cell), commonest(cell.transpose(1, 0, 2))
    print(f"rows ({height}, from y={top}):\n"
          f"  linear-gradient({gradient([colour for colour, _ in rows])})")
    drawn = [f"{top + at}:{share:.0%}" for at, (_, share) in enumerate(rows) if share < .5]
    if drawn:
        print("  rows where that colour covers less than half (something is drawn there, "
              "or it goes over from left to right):", " ".join(drawn))
    print(f"columns ({width}, from x={left}):\n"
          f"  linear-gradient(to right, {gradient([colour for colour, _ in columns])})")

    middle = slice(int(height * .3), max(int(height * .7), int(height * .3) + 1))
    ground = np.array([colour for colour, _ in rows])[middle]
    for side, inwards in (("left", 1), ("right", -1)):
        edge = cell[middle, ::inwards]
        layers = [laid_over(edge[:, at], ground) for at in range(min(8, width // 3))]
        if any(layers):
            print(f"{side} side, colour laid over that of the row, from the edge inwards: "
                  + ", ".join(f"{at}: {layer or '-'}" for at, layer in enumerate(layers)))

    print("corner:")
    size = min(9, width, height)
    for line in cell[:size, :size]:
        print("  " + " ".join((as_hex(pixel)[1:] if pixel[3] else ".").ljust(8) for pixel in line))


def commonest(lines) -> list:
    """For each line the colour of most pixels, and how many have it: those within 3 of it."""
    found = []
    for line in lines:
        pixels = multiplied(line)
        samples = pixels[np.linspace(0, len(pixels) - 1, min(len(pixels), 120)).astype(int)]
        near = (np.abs(pixels[:, None] - samples[None]).max(2) <= 3).sum(0)
        same = np.abs(pixels - samples[near.argmax()]).max(1) <= 3
        found.append((np.median(line[same].astype(float), axis=0), same.mean()))
    return found


def gradient(colours: list, tolerance: float = 1.6) -> str:
    """As few stops as possible: no colour is further than that from the line between its two."""
    points = np.array([multiplied(colour) for colour in colours])
    stops, first = [], 0
    while first < len(points):
        last = first
        while last + 1 < len(points):
            part = np.linspace(0, 1, last + 2 - first)[:, None]
            straight = points[first] * (1 - part) + points[last + 1] * part
            if np.abs(straight - points[first:last + 2]).max() > tolerance:
                break
            last += 1
        begin, end = colours[first], colours[last]
        if np.abs(begin - end).max() <= 1:
            stops.append(f"{as_hex(begin)} {first}px {last + 1}px")
        else:
            stops.append(f"{as_hex(begin)} {first + .5:g}px, {as_hex(end)} {last + .5:g}px")
        first = last + 1
    return ", ".join(stops)


def laid_over(pixels, ground) -> str | None:
    """Which colour over the ground gives these pixels: a see-through one, or one of their own."""
    if np.median(np.abs(multiplied(pixels) - multiplied(ground)), 0).max() < 1.5:
        return None
    if min(pixels[:, 3].min(), ground[:, 3].min()) < 255:
        return as_hex(np.median(pixels.astype(float), 0)) + " itself"
    above, below = pixels[:, :3].astype(float), ground[:, :3].astype(float)
    if np.ptp(below, 0).max() > 6:              # by how much less it changes than the ground
        change = below - below.mean(0)
        alpha = 1 - (change * (above - above.mean(0))).sum() / max((change * change).sum(), 1e-9)
        if .03 < alpha < 1.02:
            colour = (above.mean(0) - (1 - alpha) * below.mean(0)) / alpha
            return as_hex(np.clip([*colour, 255 * min(alpha, 1)], 0, 255))
    return as_hex([*np.median(above, 0), 255]) + " itself"


def multiplied(colours):
    """By their alpha, so that they can be compared."""
    colours = np.asarray(colours).astype(float)
    return np.concatenate([colours[..., :3] * colours[..., 3:] / 255, colours[..., 3:]], -1)


def as_hex(colour) -> str:
    red, green, blue, alpha = (int(round(part)) for part in map(float, colour))
    return f"#{red:02x}{green:02x}{blue:02x}" + ("" if alpha == 255 else f"{alpha:02x}")


if __name__ == "__main__":
    main()
