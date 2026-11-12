#!/usr/bin/env python3
"""Vast Star's held models: real shapes built from cuboids (a rounded orb in a tilted ring, a three-axis star, a
sprouting egg), each with a small texture of its own drawn here. The inventory keeps the flat sprite: the item
definition picks the shape for every other display context (`minecraft:select` on `minecraft:display_context`,
the way vanilla's trident does it).
"""
import math

T = "#shape"


def mix(a, b, t):
    return tuple(round(x + (y - x) * t) for x, y in zip(a, b))


def shade(c, k):
    return tuple(max(0, min(255, round(v * k))) for v in c)


def blank():
    return [[(0, 0, 0, 0)] * 16 for _ in range(16)]


def box(f, t, uv, rotation=None, faces=None, uv_rot=None):
    """A cuboid from `f` to `t` whose faces all show texture region `uv` (or `faces`: {side: uv})."""
    out = {"from": list(f), "to": list(t), "faces": {}}
    for side in ("north", "south", "east", "west", "up", "down"):
        region = (faces or {}).get(side, uv)
        face = {"uv": list(region), "texture": T}
        if uv_rot and side in uv_rot:
            face["rotation"] = uv_rot[side]
        out["faces"][side] = face
    if rotation:
        out["rotation"] = rotation
    return out


def held_model(texture, elements):
    return {"parent": "minecraft:item/generated", "textures": {"shape": texture, "particle": texture},
            "elements": elements,
            # Held and dropped the way a block is (it is a solid thing, centred like one), a little larger.
            "display": {
                "gui": {"rotation": [30, 225, 0], "scale": [0.625, 0.625, 0.625]},
                "ground": {"rotation": [0, 0, 0], "translation": [0, 3, 0], "scale": [0.3, 0.3, 0.3]},
                "fixed": {"rotation": [0, 0, 0], "scale": [0.6, 0.6, 0.6]},
                "head": {"rotation": [0, 0, 0], "translation": [0, 0, 0], "scale": [0.8, 0.8, 0.8]},
                "thirdperson_righthand": {"rotation": [75, 45, 0], "translation": [0, 2.5, 0], "scale": [0.4, 0.4, 0.4]},
                "thirdperson_lefthand": {"rotation": [75, 45, 0], "translation": [0, 2.5, 0], "scale": [0.4, 0.4, 0.4]},
                "firstperson_righthand": {"rotation": [0, 45, 0], "translation": [0, 0, 0], "scale": [0.42, 0.42, 0.42]},
                "firstperson_lefthand": {"rotation": [0, 225, 0], "translation": [0, 0, 0], "scale": [0.42, 0.42, 0.42]},
            }}


# ---- the orb (the five cores) ------------------------------------------------------------------------------


def orb_texture(inner, outer, ring):
    """Rows 0-11: the orb's skin, lit from the top left; columns 13-15 of rows 0-2: the ring; 13-15 of 4-6: glow."""
    px = blank()
    for y in range(12):
        for x in range(12):
            t = min(1.0, math.hypot(x - 3, y - 3) / 12.0)
            c = mix(inner, outer, t)
            # A little grain, so the faces read as matter, not flat colour.
            if (x * 7 + y * 3) % 5 == 0:
                c = shade(c, 0.92)
            px[y][x] = (*c, 255)
    for y in range(3):
        for x in range(13, 16):
            px[y][x] = (*shade(ring, 1.1 if y == 0 else 0.9 if y == 2 else 1.0), 255)
    for y in range(4, 7):
        for x in range(13, 16):
            px[y][x] = (*mix(inner, (255, 255, 255), 0.5), 255)
    return px


def ball(f_y, t_y, radius, uv, centre=8.0):
    """A ball of `radius` sliced into one-pixel layers from `f_y` to `t_y`; each layer is a square with its
    corners cut (two crossed slabs), so it reads round from every side."""
    els = []
    for y in range(f_y, t_y):
        mid = y + 0.5 - centre
        r = math.sqrt(max(0.0, radius * radius - mid * mid))
        if r < 1:
            continue
        a = round(r * 2) / 2
        b = round(r * 0.72 * 2) / 2
        els.append(box((centre - a, y, centre - b), (centre + a, y + 1, centre + b), uv))
        if a != b:
            els.append(box((centre - b, y, centre - a), (centre + b, y + 1, centre + a), uv))
    return els


def orb_elements():
    skin = (0, 0, 12, 12)
    ring = (13, 0, 16, 3)
    els = ball(3, 13, 5.2, skin)
    # A thin ring round the orb's waist, tipped toward the viewer.
    tilt = {"angle": 22.5, "axis": "x", "origin": [8, 8, 8]}
    for f, t in (((1.5, 7.75, 1.5), (14.5, 8.25, 2)), ((1.5, 7.75, 14), (14.5, 8.25, 14.5)),
                 ((1.5, 7.75, 2), (2, 8.25, 14)), ((14, 7.75, 2), (14.5, 8.25, 14))):
        els.append(box(f, t, ring, rotation=tilt))
    return els


# ---- the star ------------------------------------------------------------------------------------------------


def star_texture(colours):
    """Band k (rows 3k..3k+2, k < 4): white at the middle fading to colour k at both ends. Rows 12-15: the heart."""
    px = blank()
    for k, col in enumerate(colours):
        for y in range(3 * k, 3 * k + 3):
            for x in range(16):
                t = abs(x - 7.5) / 7.5
                c = mix((255, 250, 235), col, min(1.0, t * 1.3))
                if y == 3 * k + 2:
                    c = shade(c, 0.8)
                px[y][x] = (*c, 255)
    for y in range(12, 16):
        for x in range(16):
            px[y][x] = (*mix((255, 255, 255), (255, 236, 190), ((x + y) % 4) / 6), 255)
    return px


def star_elements():
    band = [(0, 3 * k, 16, 3 * k + 2) for k in range(4)]
    tip = [(0, 3 * k, 2, 3 * k + 2) for k in range(4)]
    heart = (4, 12, 12, 16)
    els = [box((5.5, 5.5, 5.5), (10.5, 10.5, 10.5), heart)]
    # The long points: across, up and through.
    els.append(box((0, 7, 7), (16, 9, 9), band[0], faces={"east": tip[0], "west": tip[0]}))
    els.append(box((7, 0, 7), (9, 16, 9), band[1], faces={"up": tip[1], "down": tip[1]},
                   uv_rot={"north": 90, "south": 90, "east": 90, "west": 90}))
    els.append(box((7, 7, 2), (9, 9, 14), band[3], faces={"north": tip[3], "south": tip[3]},
                   uv_rot={"east": 90, "west": 90, "up": 90, "down": 90}))
    # The short points on the diagonals.
    for angle in (45, -45):
        els.append(box((2.5, 7.25, 7.25), (13.5, 8.75, 8.75), band[2], faces={"east": tip[2], "west": tip[2]},
                       rotation={"angle": angle, "axis": "z", "origin": [8, 8, 8]}))
    return els


# ---- the seed --------------------------------------------------------------------------------------------------


def seed_texture(shell, glow, core, leaf):
    """Rows 0-11, columns 0-11: the shell, glowing at its middle; 12-15 of 0-3: the leaf; 12-15 of 4-7: the heart."""
    px = blank()
    for y in range(12):
        for x in range(12):
            d = math.hypot(x - 5.5, y - 6.5) / 7.5
            c = mix(glow, shell, min(1.0, d))
            if (x + 2 * y) % 7 == 0:
                c = shade(c, 1.12)
            px[y][x] = (*c, 255)
    for y in range(4):
        for x in range(12, 16):
            px[y][x] = (*shade(leaf, 1.15 if y < 2 else 0.85), 255)
    for y in range(4, 8):
        for x in range(12, 16):
            px[y][x] = (*core, 255)
    return px


def seed_elements():
    shell = (0, 0, 12, 12)
    leaf = (12, 0, 16, 4)
    els = [
        # An egg: wide in the middle, narrower at both ends.
        box((5, 2, 5), (11, 12, 11), shell),
        box((4, 4, 4), (12, 10, 12), shell),
        box((6, 1, 6), (10, 13, 10), shell),
        # The sprout: a stem and two leaves.
        box((7.5, 13, 7.5), (8.5, 15, 8.5), leaf),
        box((8.5, 14, 7.5), (11, 15, 8.5), leaf, rotation={"angle": 22.5, "axis": "z", "origin": [8.5, 14, 8]}),
        box((5, 14.5, 7.5), (7.5, 15.5, 8.5), leaf, rotation={"angle": -22.5, "axis": "z", "origin": [7.5, 14.5, 8]}),
    ]
    return els


def item_definition(flat_model, held_model_id):
    """The flat sprite in the inventory, the shape everywhere else."""
    return {"model": {"type": "minecraft:select", "property": "minecraft:display_context",
                      "cases": [{"when": ["gui"], "model": {"type": "minecraft:model", "model": flat_model}}],
                      "fallback": {"type": "minecraft:model", "model": held_model_id}}}
