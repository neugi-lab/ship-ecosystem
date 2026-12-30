#!/usr/bin/env python3
"""Ecosystem logos v2: MotherShip proper branding, NOT a UFO.

Rangga verdict 30 Des 2026: the old dotted ship (wide flat disc hull +
dome + keel triangle) reads as a UFO / caveman drawing. Rebuilt as a
capital ship in side profile on the same strict dot grid and palette as
the MotherShip icon: bone #f3f1ea, orange #f97002, navy #0b0e14, faint
dot field. Pointed nose, long hull, bridge tower, rear fins, orange
portholes, orange engine trail. Same ship in every lane; only the
insignia under the hull changes, same dot diameter.

Outputs SVG + PNG 512 per lane + contact sheet. Requires Pillow.
"""
import os

BONE = "#f3f1ea"
ORANGE = "#f97002"
NAVY = "#0b0e14"
FIELD = "#1c2233"
OUT = os.path.join(os.path.dirname(__file__), "..", "assets")
CANVAS = 512

# Capital ship, side profile, nose to the right. 30 cols.
# W bone hull, O orange (portholes, stripe, fins, engine).
SHIP = [
    ".................WWW..............",  # bridge tower
    "................WOOOW.............",  # bridge windows
    "................WWWWW.............",
    "...WW...........WWWWW.............",  # rear top fin, swept
    "..WWWW.........WWWWWWWW...........",
    ".WWWWWW...WWWWWWWWWWWWWWWW........",  # upper hull taper
    "..WWWWWWWWWWWWWWWWWWWWWWWWWWWW....",
    "OO.WWWWWOWWWOWWWOWWWOWWWWWWWWWW...",  # engine, portholes, nose
    "OO.WWWWWWWWWWWWWWWWWWWWWWWWWWWW...",
    "..WWWWWWWWWWWWWWWWWWWWWWWWWW......",
    "...OOOOOOOOOOOOOOOOOOOOOO.........",  # orange hull stripe
    ".WWWWWW......WWWWWWWWW............",  # rear bottom fin, swept
    "..WWWW........WWWW................",
    ".OO...............................",  # engine trail
    "O.................................",
]
W = max(len(r) for r in SHIP)
SHIP = [r.ljust(W, ".") for r in SHIP]
assert all(len(r) == W for r in SHIP)
NDOTS = sum(c != "." for r in SHIP for c in r)

PITCH = 13.5
RADIUS = 6.1
SHIP_X = (CANVAS - (W - 1) * PITCH) / 2
SHIP_Y = 120.0
MOTIF_Y = 392.0
MP = 22.0


def ship_dots():
    # Rotate the whole ship -18 degrees: a capital ship climbing,
    # nose up-right, engine trail down-left. Not a saucer, not a sub.
    import math
    cx, cy = CANVAS / 2, 215.0
    a = math.radians(-18)
    dots = []
    for row, line in enumerate(SHIP):
        for col, ch in enumerate(line):
            if ch != ".":
                x = SHIP_X + col * PITCH - cx
                y = SHIP_Y + row * PITCH - cy
                dots.append((cx + x * math.cos(a) - y * math.sin(a),
                             cy + x * math.sin(a) + y * math.cos(a),
                             ORANGE if ch == "O" else BONE))
    return dots


def grid(points, color=ORANGE):
    return [(CANVAS / 2 + x * MP, MOTIF_Y + y * MP, color) for x, y in points]


def ecosystem():
    return grid([(-3, 0), (-1, 0), (1, 0), (3, 0)])


def warp():
    dots = []
    chevron = [(-1, -2), (0, -1), (1, 0), (0, 1), (-1, 2)]
    for offset, color in ((-3.4, BONE), (-1.1, ORANGE), (1.2, ORANGE)):
        dots += [(CANVAS / 2 + (offset + x) * MP, MOTIF_Y + y * MP, color)
                 for x, y in chevron]
    return dots


def shipdock():
    dots = []
    for side in (-4.5, 4.5):
        dots += grid([(side, y) for y in (-2, -1, 0, 1)], BONE)
    dots += grid([(x, 2) for x in range(-4, 5)])
    return dots


def shipvoyage():
    dots = grid([(-5, 2), (-4, 1.4), (-3, 0.8), (-2, 0.2), (-1, -0.4), (0, -1)])
    dots += grid([(2.4, -2), (2.4, -1), (2.4, 0), (1.4, -1), (3.4, -1)], BONE)
    return dots


def pod():
    import math
    dots = []
    for i in range(16):
        a = 2 * math.pi * i / 16
        dots.append((CANVAS / 2 + 2.6 * MP * math.cos(a),
                     MOTIF_Y + 2.6 * MP * math.sin(a), BONE))
    dots += grid([(-1.2, 0), (-0.4, 0.8), (0.4, 0), (1.2, -0.9)])
    return dots


LANES = {"logo": ecosystem, "warpbrowser": warp, "shipdock": shipdock,
         "shipvoyage": shipvoyage, "pod": pod}


def field_dots():
    return [(x, y) for x in range(16, CANVAS, 32) for y in range(16, CANVAS, 32)]


def write_svg(name, dots):
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {CANVAS} {CANVAS}" '
             f'role="img" aria-label="NeuGI MotherShip dotted capital ship, {name}">',
             f'<rect width="{CANVAS}" height="{CANVAS}" fill="{NAVY}"/>']
    parts += [f'<circle cx="{x}" cy="{y}" r="1.6" fill="{FIELD}"/>' for x, y in field_dots()]
    parts += [f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{RADIUS}" fill="{c}"/>'
              for x, y, c in dots]
    parts.append("</svg>")
    path = os.path.join(OUT, name + ".svg")
    with open(path, "w") as f:
        f.write("\n".join(parts))
    return path


def render_png(dots, size=CANVAS):
    from PIL import Image, ImageDraw
    img = Image.new("RGB", (size, size), NAVY)
    d = ImageDraw.Draw(img)
    s = size / CANVAS
    for x, y in field_dots():
        d.ellipse([(x - 1.6) * s, (y - 1.6) * s, (x + 1.6) * s, (y + 1.6) * s], fill=FIELD)
    for x, y, c in dots:
        d.ellipse([(x - RADIUS) * s, (y - RADIUS) * s,
                   (x + RADIUS) * s, (y + RADIUS) * s], fill=c)
    return img


def main():
    os.makedirs(OUT, exist_ok=True)
    imgs = []
    for name, motif in LANES.items():
        dots = ship_dots() + motif()
        write_svg(name, dots)
        img = render_png(dots)
        img.save(os.path.join(OUT, name + ".png"))
        imgs.append(img)
        print(name, len(dots), "dots")
    from PIL import Image
    sheet = Image.new("RGB", (CANVAS * len(imgs), CANVAS), NAVY)
    for i, img in enumerate(imgs):
        sheet.paste(img, (i * CANVAS, 0))
    sheet.save(os.path.join(OUT, "logo-contact.png"))
    # small-size legibility check
    imgs[0].resize((64, 64)).resize((256, 256), resample=0).save(
        os.path.join(OUT, "logo-64-check.png"))
    print("ship dots:", NDOTS, "contact sheet done")


if __name__ == "__main__":
    main()
