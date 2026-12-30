#!/usr/bin/env python3
"""Generate ecosystem logos in the MotherShip proper style.

One identity, extracted from the MotherShip icon (mothership-icon-v32-qc):
a dotted spaceship on a strict dot grid, bone #f3f1ea and orange #f97002
on navy #0b0e14, faint dot field behind. Every lane reuses the exact
same ship (142 dots); only the insignia under the keel changes, drawn
with dots of the same diameter. No thin arcs, no small-dot curves.

Outputs SVG (repo) and PNG 512 (QC / favicon source) per lane.
Requires Pillow for PNG; SVG is written regardless.
"""
import math
import os

BONE = "#f3f1ea"
ORANGE = "#f97002"
NAVY = "#0b0e14"
FIELD = "#1c2233"

# The MotherShip, row by row on a 23-wide grid. W = bone, O = orange.
SHIP = [
    "..........WWWW.........",  # dome
    ".........WWOOWW........",
    "........WWOOOOWW.......",
    "........WWWOOWWW.......",
    ".........WWWWWW........",
    "...WWWWWWWWWWWWWWWWW...",
    ".WWWWWWWWWWWWWWWWWWWWW.",
    "WWWWWWWOWWWOWWWOWWWWWWW",
    "..WWWWWWWWWWWWWWWWWWW..",
    "......OOOOOOOOOOO......",  # keel
    ".......OOOOOOOOO.......",
    "........OOOOOOO........",
    ".........O.O.O.........",  # engine dots
]
assert all(len(r) == 23 for r in SHIP), [len(r) for r in SHIP]
assert sum(c != "." for r in SHIP for c in r) == 142

CANVAS = 512
PITCH = 17.5          # ship dot pitch
RADIUS = 7.2          # ship dot radius (diameter/pitch like the icon)
SHIP_W = 22 * PITCH
SHIP_X = (CANVAS - SHIP_W) / 2
SHIP_Y = 76.0
MOTIF_Y = 368.0       # insignia baseline zone under the keel
MP = 22.0             # motif grid pitch, same dot diameter


def ship_dots():
    dots = []
    for row, line in enumerate(SHIP):
        for col, ch in enumerate(line):
            if ch == ".":
                continue
            dots.append((SHIP_X + col * PITCH, SHIP_Y + row * PITCH,
                         ORANGE if ch == "O" else BONE))
    return dots


def grid(points, color=ORANGE):
    """Motif points on a coarse grid centred on the canvas."""
    return [(CANVAS / 2 + x * MP, MOTIF_Y + y * MP, color) for x, y in points]


def warp():
    # Three warp chevrons in the same dot language, bone then orange.
    dots = []
    chevron = [(-1, -2), (0, -1), (1, 0), (0, 1), (-1, 2)]
    for offset, color in ((-3.4, BONE), (-1.1, ORANGE), (1.2, ORANGE)):
        dots += [(CANVAS / 2 + (offset + x) * MP, MOTIF_Y + y * MP, color)
                 for x, y in chevron]
    return dots


def shipdock():
    # Dock cradle: two bone posts and an orange base the ship rests on.
    dots = []
    for side in (-4.5, 4.5):
        for y in (-2, -1, 0, 1):
            dots.append((CANVAS / 2 + side * MP, MOTIF_Y + y * MP, BONE))
    for x in [i / 2 for i in range(-9, 10, 2)]:
        dots.append((CANVAS / 2 + x * MP, MOTIF_Y + 2 * MP, ORANGE))
    return dots


def shipvoyage():
    # Voyage trail: orange dots stepping up to a bone destination star.
    dots = [(CANVAS / 2 + x * MP, MOTIF_Y + y * MP, ORANGE)
            for x, y in [(-5, 2), (-4, 2), (-3, 1), (-2, 1), (-1, 0), (0, 0), (1, -1), (2, -1)]]
    sx, sy = CANVAS / 2 + 4.2 * MP, MOTIF_Y - 1.8 * MP
    dots.append((sx, sy, BONE))
    for dx, dy in [(MP * 0.95, 0), (-MP * 0.95, 0), (0, MP * 0.95), (0, -MP * 0.95)]:
        dots.append((sx + dx, sy + dy, BONE))
    return dots


def pod():
    # Proof seal: bone ring of dots, orange check inside.
    dots = []
    for i in range(16):
        a = math.radians(i * 22.5)
        dots.append((CANVAS / 2 + 2.7 * MP * math.cos(a),
                     MOTIF_Y + 0.4 * MP + 2.7 * MP * math.sin(a), BONE))
    check = [(-1.5, 0.2), (-0.9, 0.9), (-0.3, 1.4), (0.3, 0.5), (0.9, -0.5), (1.5, -1.4)]
    dots += [(CANVAS / 2 + x * MP, MOTIF_Y + 0.4 * MP + y * MP, ORANGE)
             for x, y in check]
    return dots


def ecosystem():
    # The fleet: four orange lane dots under the keel.
    return grid([(-3, 0.4), (-1, 0.4), (1, 0.4), (3, 0.4)])


LANES = {
    "logo": ("NeuGI MotherShip dotted spaceship", ecosystem),
    "warpbrowser": ("NeuGI WarpBrowser dotted spaceship with warp streaks", warp),
    "shipdock": ("NeuGI ShipDock dotted spaceship in a dock cradle", shipdock),
    "shipvoyage": ("NeuGI ShipVoyage dotted spaceship on a voyage trail", shipvoyage),
    "pod": ("NeuGI Proof of Done dotted spaceship with proof seal", pod),
}


def field_dots():
    dots = []
    step = 32
    for y in range(step // 2, CANVAS, step):
        for x in range(step // 2, CANVAS, step):
            dots.append((x, y))
    return dots


def write_svg(path, label, dots):
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {CANVAS} {CANVAS}" '
        f'role="img" aria-label="{label}">',
        f'<rect width="{CANVAS}" height="{CANVAS}" rx="96" fill="{NAVY}"/>',
    ]
    parts.append(
        f'<defs><pattern id="field" width="32" height="32" '
        f'patternUnits="userSpaceOnUse">'
        f'<circle cx="16" cy="16" r="1.6" fill="{FIELD}"/></pattern></defs>'
        f'<rect width="{CANVAS}" height="{CANVAS}" rx="96" fill="url(#field)"/>')
    parts += [f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{RADIUS}" fill="{c}"/>'
              for x, y, c in dots]
    parts.append("</svg>")
    with open(path, "w") as fh:
        fh.write("".join(parts) + "\n")


def write_png(path, dots, size=512):
    from PIL import Image, ImageDraw
    scale = 4  # supersample, then downscale for clean dot edges
    img = Image.new("RGB", (CANVAS * scale, CANVAS * scale), NAVY)
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle([0, 0, CANVAS * scale - 1, CANVAS * scale - 1],
                           radius=96 * scale, fill=NAVY)
    for x, y in field_dots():
        r = 1.6 * scale
        draw.ellipse([(x * scale - r, y * scale - r), (x * scale + r, y * scale + r)],
                     fill=FIELD)
    for x, y, c in dots:
        r = RADIUS * scale
        draw.ellipse([(x * scale - r, y * scale - r), (x * scale + r, y * scale + r)],
                     fill=c)
    img.resize((size, size), Image.LANCZOS).save(path)


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    assets = os.path.join(here, "..", "assets")
    ship = ship_dots()
    for name, (label, motif) in LANES.items():
        dots = ship + motif()
        write_svg(os.path.join(assets, f"{name}.svg"), label, dots)
        try:
            write_png(os.path.join(assets, f"{name}.png"), dots)
        except ImportError:
            print(f"{name}: SVG only (Pillow missing)")
            continue
        print(f"{name}: {len(dots)} dots -> assets/{name}.svg + .png")


if __name__ == "__main__":
    main()
