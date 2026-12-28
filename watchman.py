"""Example film "watchman": a day in the life of a pillager, without a fight. Real Minecraft mobs, a moving sun and a tune on note blocks.

python watchman.py   writes the film and its job, which builds the set first: a snowy peak around x 406, z 408 (height 190 to 262)
"""
import functools, math, random

from kit import *

GX, GZ, G = 406, 408, 229        # middle of the peak; G is the top block, feet stand on G + 1. Clouds hang at 192, below it
F = G + 1
TOWER = (393, G, 393)            # corner of Minecraft's own outpost tower, 15 x 21 x 15
LEDGE = (406.78, 243.0, 400.5)   # the gap in the top railing, facing the sunrise (+x)
CAGE = (415.0, F, 406.0)         # middle of the cage; its gate is on the west side, at x 413
LX, LY, LZ = LEDGE
LY -= .55                        # sitting: hips on top of the log, coat hidden inside it

# ---- the shots and how long they last. One beat of the music is 16 ticks, so every cut lands on a beat
LENGTH = dict(dawn=96, ledge=80, face=64, down=48, cage=64, day=112, camp=80, bars=64, gate=64, free=64, rise=96, alone=64, again=96, gift=80, end=112)
AT, END = {}, 0
for _name, _length in LENGTH.items():
    AT[_name] = END
    END += _length
DAWN, LEDGE_AT, FACE, DOWN, CAGE_AT, DAY, CAMP, BARS, GATE, FREE, RISE, ALONE, AGAIN, GIFT, LAST = AT.values()


def hill(cx, cz, radius, top, flat, seed, step=1, base=190):
    """A mountain made of columns: flat in the middle, then steeper and steeper."""
    r = random.Random(seed)
    waves = [(r.uniform(.05, .22), r.uniform(.05, .22), r.uniform(0, 6.3), r.uniform(.5, 1.3)) for _ in range(6)]
    c = []
    for z in range(cz - radius, cz + radius, step):
        run = None
        for x in range(cx - radius, cx + radius + step, step):
            d = math.hypot(x - cx, z - cz)
            rough = sum(a * math.sin(x * i + z * j + p) for i, j, p, a in waves)
            edge = max(0, d + rough * 1.6 - flat) / (radius - flat)
            h = round(top - (top - base) * edge ** 1.35 + (rough * .8 if edge > .12 else 0))
            h = min(h, top + 2) if d < radius and h > base else None
            if run and run[2] != h:
                a, b, k = run
                c += [f"fill {a} {base} {z} {b} {k - 1} {z + step - 1} stone", f"fill {a} {k} {z} {b} {k} {z + step - 1} grass_block"]
                run = None
            if h is not None:
                run = (run[0] if run else x, x + step - 1, h)
    return c


def build_set():
    tx, ty, tz = TOWER
    c = ["time set 0", "weather clear", "gamerule advance_time false", "gamerule advance_weather false", "gamerule spawn_mobs false"]
    c += [f"fill {x} {y} {z} {x + 23} {y + 11} {z + 23} air" for x in range(358, 454, 24) for z in range(360, 456, 24) for y in range(190, 266, 12)]
    c += hill(GX, GZ, 48, G, 24, 3)
    c += [f"fillbiome {x} {y} {z} {x + 23} {y + 23} {z + 23} snowy_taiga" for x in range(358, 454, 24) for z in range(360, 456, 24) for y in (190, 214, 238)]
    c += [f"place template pillager_outpost/watchtower {tx} {ty} {tz}", f"place template pillager_outpost/feature_cage2 411 {F} 402",
          f"place template pillager_outpost/feature_tent1 397 {F} 417", f"place template pillager_outpost/feature_tent2 414 {F} 420 180",
          f"place template pillager_outpost/feature_targets 421 {F} 391", f"place template pillager_outpost/feature_logs 395 {F} 409",
          "fill 390 229 390 425 243 425 air replace jigsaw", f"fill {tx} {G} {tz} {tx + 14} {G} {tz + 14} grass_block replace air",
          f"setblock 406 {F + 13} 400 barrier",       # keeps the snow off the ledge; taken away below
          *(f"fill {a} {F + 1} {b} {c_} {F + 2} {d} iron_bars" for a, b, c_, d in ((413, 405, 413, 406), (416, 405, 416, 406), (414, 404, 415, 404), (414, 407, 415, 407))),
          f"fill 414 {F + 3} 405 415 {F + 3} 406 iron_bars", f"fill 413 {F} 405 413 {F} 406 dark_oak_fence_gate[facing=west]",
          f"setblock 407 {F} 420 campfire", f"fill 404 {F} 422 405 {F} 422 stripped_dark_oak_log[axis=x]", f"fill 409 {F} 422 410 {F} 422 stripped_dark_oak_log[axis=x]"]
    # on the ground, not at F: the hill already slopes here. Only where the slope is gentle, or no spruce grows
    for x, z in ((385, 392), (383, 400), (390, 386), (396, 381), (427, 390), (430, 396), (384, 424), (390, 431), (425, 428), (431, 420), (380, 410), (412, 383)):
        c.append(f"execute positioned {x} {F} {z} positioned over motion_blocking_no_leaves run place feature spruce ~ ~ ~")
    c += [f"place feature freeze_top_layer {x} {F} {z}" for x in range(352, 464, 16) for z in range(352, 464, 16)]
    c += [f"setblock 406 {F + 13} 400 air", f"setblock 406 {F + 14} 400 air", "kill @e[type=item,x=406,y=230,z=408,distance=..60]"]
    return stage(406, F + 20, 408, *c)


def peaks():
    """Far mountains for depth. They come last: that far out, the world takes longer to load."""
    c = []
    for x, z, radius, top, seed in ((512, 470, 26, 222, 5), (540, 372, 34, 236, 6), (470, 300, 24, 216, 7), (372, 292, 30, 230, 8), (290, 440, 30, 226, 9)):
        c += hill(x, z, radius, top, 2, seed, step=2)
        c += [f"fillbiome {a} 190 {b} {a + 27} 240 {b + 17} snowy_taiga" for a in range(x - radius, x + radius, 28) for b in range(z - radius, z + radius, 18)]
        c += [f"place feature freeze_top_layer {a} 230 {b}" for a in range(x - radius, x + radius, 16) for b in range(z - radius, z + radius, 16)]
    return "\nwait 200\n" + "\n".join("cmd " + k for k in c)


# ---- the watchman. A mob's joints: +x swings a limb back and tips the head down, +y turns the head to its right
def sit(head=(4, 0, 0), swing=0, right=(-14, 0, 5), left=(-14, 0, -5)):
    """On the ledge: legs over the edge, swinging a little."""
    return pose(head=head, body=(0, 0, 0), right_arm=right, left_arm=left, right_leg=(-80 + swing, 6, 0), left_leg=(-80 - swing, -6, 0))


def stand(head=(0, 0, 0), right=(0, 0, 4), left=(0, 0, -4)):
    return pose(head=head, body=(0, 0, 0), right_arm=right, left_arm=left)      # no legs: Minecraft walks them


def legs(start, end, *heads):
    """Sitting still is never quite still: the legs swing every 20 ticks, and the head follows heads=(tick, head)."""
    out = []
    for t in range(start, end, 10):
        a, b = [h for h in heads if h[0] <= t][-1], next((h for h in heads if h[0] > t), None)
        k = 0 if b is None else (t - a[0]) / (b[0] - a[0])
        k = k * k * (3 - 2 * k)
        head = [p + ((b or a)[1][i] - p) * k for i, p in enumerate(a[1])]
        out.append((t, sit(head, 7 * math.sin((t - start) / 20 * math.pi))))
    return out


OUT, CALM, CAGEWARD = (4, 0, 0), (9, -8, 0), (26, 44, 0)
FLOWER = GIFT + 40


def watchman():
    spots = {n: [] for n in ("x", "y", "z", "yaw")}
    for path in (  # tick, x, y, z, yaw
            [(0, LX, LY, LZ, 270), (CAMP - 1, LX, LY, LZ, 270)],
            [(CAMP, 401.2, F, 414.6, 255), (BARS - 1, 410.8, F, 412.0, 255)],
            [(BARS, 409.9, F, 406.0, 270), (BARS + 30, 411.75, F, 406.0, 270), (FREE + 6, 411.75, F, 406.0, 270), (FREE + 20, 411.2, F, 406.0, 270), (AGAIN - 1, 411.2, F, 406.0, 270)],
            [(AGAIN, LX, LY, LZ, 270), (END, LX, LY, LZ, 270)]):
        for i, (t, *v) in enumerate(path):
            for n, value in zip(spots, v):
                spots[n].append((t, float(value), "constant" if i == len(path) - 1 else "linear" if path[0][0] == CAMP else "sine_inout"))
    p = legs(0, CAMP, (0, OUT), (LEDGE_AT + 30, CALM), (LEDGE_AT + 44, CALM), (LEDGE_AT + 58, CAGEWARD), (FACE, CAGEWARD), (FACE + 10, OUT), (FACE + 26, OUT), (FACE + 42, CAGEWARD), (DAY, CAGEWARD), (DAY + 20, OUT))
    p[-1] = (CAMP - 1, p[-1][1], "constant")
    p += [(CAMP, stand((6, 0, 0))), (CAMP + 40, stand((6, 0, 0))), (CAMP + 56, stand((10, 22, 0))), (BARS - 1, stand((10, 22, 0)), "constant"),
          (BARS, stand((6, 0, 0))), (BARS + 30, stand((10, 0, 0))), (BARS + 46, stand((20, 6, 7))), (GATE + 8, stand((20, 6, 7))),
          (GATE + 28, stand((16, 0, 0), right=(-62, -8, 0))), (GATE + 40, stand((16, 0, 0), right=(-66, 6, 0))), (GATE + 54, stand((12, 0, 0), right=(-20, 0, 6))),
          (FREE + 6, stand((12, 0, 0))), (FREE + 18, stand((2, 0, 0), (10, 0, 12), (10, 0, -12))), (FREE + 46, stand((-4, 0, 0), (4, 0, 8), (4, 0, -8))), (RISE + 4, stand((-8, 0, 0))),
          (RISE + 40, stand((-58, -18, 0))), (ALONE + 14, stand((-62, -14, 0))), (ALONE + 40, stand((14, 0, 0), (0, 0, 2), (0, 0, -2))), (AGAIN - 1, stand((24, 0, 0), (0, 0, 2), (0, 0, -2)), "constant")]
    tail = legs(AGAIN, END + 10, (AGAIN, (16, -6, 0)), (AGAIN + 40, (16, -6, 0)), (AGAIN + 58, (6, 62, 0)), (GIFT + 16, (0, 58, 0)), (FLOWER + 8, (14, 40, 0)), (LAST - 8, (24, 12, 0)), (LAST + 30, (8, 46, 0)), (LAST + 56, (2, 0, 0)))
    for t, q in tail:            # the right hand takes the flower
        k = max(0, min(1, (t - FLOWER + 24) / 20))
        q["pose"]["right_arm"]["r"] = [math.radians(-14 - 40 * k), math.radians(-14 * k), math.radians(5)]
    hands = keys((0, {}), (CAMP, {"id": "minecraft:crossbow", "count": 1}), (BARS, {}), interp="constant", kind="item_stack")      # laid down for good
    return actor("watchman", mob("pillager"), **{n: keys(*v) for n, v in spots.items()}, pose=poses(*p, *tail), item_slot_0=hands, actions=score())


# ---- the allay: a path, a little bobbing, and a blue light that goes with it
def allay_path():
    cx, cy, cz = CAGE
    path = [(0, cx + .3, cy + 1.3, cz, 60), (CAGE_AT, cx + .3, cy + 1.3, cz + .3, 90), (CAGE_AT + 18, cx - .4, cy + 1.0, cz - .3, 120), (CAGE_AT + 34, cx - .3, cy + 1.3, cz - .2, 124),
            (DAY, cx - .3, cy + 1.3, cz - .2, 124), (BARS, cx + .1, cy + .9, cz + .45, 40), (BARS + 30, cx - .75, cy + .95, cz + .42, 85), (BARS + 50, cx - .8, cy + 1.1, cz + .36, 90),
            (GATE + 40, cx - .55, cy + 1.1, cz + .05, 90), (GATE + 56, cx - .6, cy + .3, cz, 90), (FREE + 4, cx - .6, cy + .25, cz, 90), (FREE + 20, 412.7, cy + .35, cz, 90), (FREE + 34, 412.5, cy + 1.3, cz, 90), (FREE + 46, 412.4, cy + 1.45, cz, 90)]
    for i in range(1, 9):        # once around him, then up along the tower
        a = i / 8 * 2 * math.pi
        path.append((FREE + 46 + i * 4, 411.2 + 1.3 * math.cos(a), cy + 1.45 + i * .14, cz + 1.3 * math.sin(a), 90 + i * 45))
    for i in range(1, 13):
        a, up = i / 12 * 3.5 * math.pi, i / 12
        path.append((RISE + 14 + i * 5, 411.2 + 1.5 * up + (1.3 + .8 * up) * math.cos(a), cy + 2.6 + 30 * up ** 1.6, cz + (1.3 + .8 * up) * math.sin(a), 450 + a * 57.3))
    path += [(AGAIN - 1, 408, 290, 404, 1100), (AGAIN, 413.5, 236.5, 406.5, 1230), (AGAIN + 30, 412.6, 238.5, 406.0, 1200), (AGAIN + 56, 408.9, 243.95, 402.3, 1210), (AGAIN + 76, 408.1, 243.7, 401.9, 1210),
             (GIFT + 20, 408.1, 243.4, 401.95, 1210), (FLOWER, 407.95, 243.25, 401.5, 1210), (FLOWER + 14, 407.9, 243.45, 401.95, 1210), (LAST, 407.6, 243.45, 401.75, 1200), (LAST + 30, 407.3, 243.4, 401.6, 1170), (END, 407.3, 243.4, 401.6, 1170)]
    return path


def allay():
    path = allay_path()
    def at(t, i):
        a = [p for p in path if p[0] <= t][-1]
        b = next((p for p in path if p[0] > t), a)
        k = (t - a[0]) / (b[0] - a[0]) if b is not a else 0
        k = k * k * (3 - 2 * k) if not RISE - 18 < t < AGAIN else k
        return a[i] + (b[i] - a[i]) * k
    bob = lambda t: .07 * math.sin(t / 26 * 2 * math.pi)
    ticks = sorted({*range(0, END, 6), *(p[0] for p in path)})
    k = {n: [(t, at(t, i) + (bob(t) if n == "y" else 0), "constant" if t == AGAIN - 1 else "linear") for t in ticks] for i, n in ((1, "x"), (2, "y"), (3, "z"), (4, "yaw"))}
    here = keys((0, True), (AGAIN - 20, False), (AGAIN + 20, True), interp="constant", kind="boolean")
    hands = keys((0, {}), (AGAIN, {"id": "minecraft:poppy", "count": 1}), (FLOWER, {}), interp="constant", kind="item_stack")
    look_up = keys((0, 0.), (CAGE_AT + 30, 0.), (CAGE_AT + 44, -48.), (DAY, 0.), (BARS + 40, 0.), (BARS + 52, -14.), (FREE, 0.), (END, 0.), interp="sine_inout")
    body = actor("allay", {**mob("allay"), "shaderShadow": False}, **{n: keys(*v) for n, v in k.items()}, pitch=look_up, item_slot_0=hands, tracks={"visible": here})
    glow = light("allay_light", (0, 0, 0), {"intensity": keys((0, .2), (DAY, .2), (CAMP, .34), (RISE + 60, .34), (AGAIN - 24, 0.), (AGAIN + 20, 0.), (AGAIN + 40, .2), (END, .2), kind="float")}, radius=11.0, color=rgb(0x55CCFF), vl_enabled=False)
    glow["keyframes"] = {**{n: keys(*k[n]) for n in "xz"}, "y": keys(*((t, y + .75, *e) for t, y, *e in k["y"]))}
    return [body, glow]


def crossbow(name, x, y, z, turn, start, end):
    """His crossbow, laid flat: beside him while he sits on watch, then in the snow by the cage. The next morning it is gone."""
    flat = {"t": [0., 0., 0.], "s": [.8, .8, .8], "r": [math.radians(90), 0., math.radians(turn)], "r2": [0., 0., 0.]}
    a = actor(name, {"id": "bbs:item", "item_stack": {"id": "minecraft:crossbow", "count": 1}, "transform": flat}, x=x, y=y, z=z,
              tracks={"visible": keys((0, start == 0), (start, True), (end, False), interp="constant", kind="boolean")})
    return {**a, "shadow": False}


def flower():
    """A held item does not follow a posed mob's arm, so once given, the flower is a prop of its own: from the allay's hands into his."""
    path = [(FLOWER, 407.7, 243.35, 401.35), (FLOWER + 12, 407.25, 243.29, 400.68)]
    scale = {"t": [0., 0., 0.], "s": [.6, .6, .6], "r": [math.radians(8), 0., 0.], "r2": [0., 0., 0.]}
    a = actor("flower", {"id": "bbs:block", "block_state": {"Name": "minecraft:poppy"}, "transform": scale}, yaw=90, **{n: keys(*((p[0], p[i]) for p in path), interp="sine_inout") for i, n in ((1, "x"), (2, "y"), (3, "z"))},
              tracks={"visible": keys((0, False), (FLOWER, True), interp="constant", kind="boolean")})
    return {**a, "shadow": False}


# ---- the others: a patrol, someone practising, and two by the fire who never look up
def others():
    day = lambda a, b: {"visible": keys((0, False), (a, True), (b, False), interp="constant", kind="boolean")}
    c = [actor(f"patrol_{i}", mob("pillager"), x=keys((DAY, 395. - 2.6 * i), (CAMP, 423. - 2.6 * i)), y=F, z=426.2, yaw=270, item="minecraft:crossbow", tracks=day(DAY, CAMP)) for i in range(3)]
    c.append(actor("archer", mob("pillager"), x=415., y=F, z=392.5, yaw=270, item="minecraft:crossbow", tracks=day(0, CAMP)))
    chat = lambda s, a: poses(*((t, pose(head=(8 + a * (t // 20 % 2), s * (12 + 10 * (t // 40 % 2)), 0), body=(0, 0, 0), right_arm=(-30 - 12 * (t // 20 % 3), 0, 0), left_arm=(-30, 0, 0), right_leg=(-82, 8, 0), left_leg=(-82, -8, 0))) for t in range(DAY, AGAIN, 20)))
    for i, (x, yaw, s) in enumerate(((405.0, 200., 1), (410.0, 160., -1))):
        c.append(actor(f"fire_{i}", mob("pillager"), x=x, y=F + .42, z=422.35, yaw=yaw, pose=chat(s, 6), tracks=day(DAY, AGAIN)))
    return c


# ---- camera
@functools.cache
def camera():
    A = lambda n: LENGTH[n]
    face = (LX + .1, LY + 1.62, LZ)
    shots = [
        shot(0, A("dawn"), [(0, (347, 239, 427), (404, 241, 402)), (A("dawn"), (355, 240.5, 423), (404, 241.5, 402))], [(0, 50), (A("dawn"), 47)]),
        shot(LEDGE_AT, A("ledge"), [(0, (402.0, 244.9, 398.4), (409, 243.9, 401.2)), (A("ledge"), (403.4, 244.6, 399.0), (409, 243.8, 401.2))], [(0, 58), (A("ledge"), 54)]),
        shot(FACE, A("face"), [(0, (408.95, 243.9, 403.1), face), (A("face"), (408.75, 243.85, 402.8), face)], [(0, 42), (A("face"), 38)]),
        shot(DOWN, A("down"), [(0, (406.7, 246.1, 399.0), (413.7, 230, 405.0)), (A("down"), (406.85, 245.7, 399.1), (414.0, 230, 405.3))], [(0, 58), (A("down"), 50)]),
        shot(CAGE_AT, A("cage"), [(0, (413.9, 231.9, 401.5), (415, 231.45, 406)), (A("cage"), (414.3, 231.7, 402.1), (414.9, 231.55, 406))], [(0, 48), (A("cage"), 44)]),
        shot(DAY, A("day"), [(0, (404, 241, 459), (406, 238.5, 405)), (A("day"), (404.5, 240, 453), (406, 238.5, 405))], [(0, 52), (A("day"), 50)]),
        shot(CAMP, A("camp"), [(0, (406.4, 231.5, 426.8), (407.2, 231.6, 410)), (A("camp"), (407.4, 231.4, 426.4), (408.8, 231.6, 410))], [(0, 50), (A("camp"), 47)]),
        shot(BARS, A("bars"), [(0, (415.75, 231.35, 405.35), (411.5, 231.45, 406.05)), (A("bars"), (415.6, 231.4, 405.2), (411.5, 231.5, 406.05))], [(0, 60), (A("bars"), 52)]),
        shot(GATE, A("gate"), [(0, (413.3, 231.9, 411.2), (413.4, 231.25, 406)), (A("gate"), (413.4, 231.7, 410.6), (413.4, 231.2, 406))], [(0, 48), (A("gate"), 44)]),
        shot(FREE, A("free"), [(0, (408.9, 231.2, 409.2), (412.0, 231.6, 406)), (A("free"), (408.7, 231.0, 409.5), (411.8, 231.8, 406))], [(0, 50), (A("free"), 54)]),
        shot(RISE, A("rise"), [(0, (409.7, 230.6, 410.6), (411.2, 232.0, 406)), *((14 + i * 5, (409.7 - i * .02, 230.6, 410.6 + i * .03), (411.2 + i / 8, F + 2 + 27 * (i / 12) ** 1.6, 406)) for i in range(0, 13, 3)), (A("rise"), (409.4, 230.6, 411.0), (412.8, F + 32, 406))], [(0, 62), (A("rise"), 68)]),
        shot(ALONE, A("alone"), [(0, (413.6, 231.75, 407.1), (411.2, 231.55, 406)), (A("alone"), (413.9, 231.7, 407.3), (411.2, 231.45, 406))], [(0, 42), (A("alone"), 42)]),
        shot(AGAIN, A("again"), [(0, (402.0, 244.9, 398.4), (409, 243.9, 401.2)), (A("again"), (403.4, 244.6, 399.0), (409, 243.8, 401.5))], [(0, 58), (A("again"), 54)]),
        shot(GIFT, A("gift"), [(0, (410.5, 244.3, 402.4), (407.15, 243.8, 401.05)), (A("gift"), (410.1, 244.2, 402.1), (407.15, 243.8, 401.05))], [(0, 46), (A("gift"), 42)]),
        shot(LAST, A("end"), [(0, (411.4, 244.3, 402.0), (407.0, 243.8, 401.0)), (A("end"), (457, 251, 414), (406, 240.5, 401.5))], [(0, 46), (A("end"), 50)])]
    dof = lambda at, length, distance, aperture: clip("cinematic:dof", at, length, 2, focus_distance=distance, aperture=aperture)
    return [*shots, dof(FACE, A("face"), 3.0, 1.0), dof(BARS, A("bars"), 4.1, .8), dof(ALONE, A("alone"), 2.6, 1.0), dof(GIFT, A("gift"), 3.3, .8),
            clip("cinematic:letterbox", 0, END, 7), clip("cinematic:transition", 0, 24, 8, transition_type=1), clip("cinematic:transition", AGAIN - 16, 16, 8),
            clip("cinematic:transition", AGAIN, 20, 8, transition_type=1), clip("cinematic:transition", END - 30, 30, 8),
            sun((0, -.62), (LEDGE_AT - 1, -.1, "constant"), (LEDGE_AT, .05), (DAY - 1, .75, "constant"), (DAY, .9), (CAMP - 1, 12.7, "constant"), (CAMP, 12.75), (BARS - 1, 13.2, "constant"),
                (BARS, 14.6), (AGAIN - 1, 15.6, "constant"), (AGAIN, 23.5), (END, 24.05))]


# ---- sound and music, all from the game itself
def lens(t):
    """Where the camera is at that tick, and where it looks. The music plays there, so it stays equally loud."""
    for c in reversed([c for c in camera() if c["type"] == "bbs:keyframe"]):
        if c["tick"] <= t:
            out = []
            for n in ("x", "y", "z", "yaw", "pitch"):
                ks, u = c[n]["keyframes"], t - c["tick"]
                a = [k for k in ks if k["tick"] <= u][-1]
                b = next((k for k in ks if k["tick"] > u), a)
                out.append(a["value"] + (b["value"] - a["value"]) * ((u - a["tick"]) / (b["tick"] - a["tick"]) if b is not a else 0))
            return out


def note(t, sound, n, volume):
    """n: half steps on a note block, 0 to 24 (12 is no change in pitch)."""
    x, y, z = lens(t)[:3]
    return t, f"playsound minecraft:block.note_block.{sound} master @a {x:.1f} {y:.1f} {z:.1f} {min(1, volume * 1.6):.2f} {2 ** ((n - 12) / 12):.4f}"


def sound(t, name, volume=1., pitch=1., at=None):
    x, y, z = at or lens(t)[:3]
    return t, f"playsound minecraft:{name} master @a {x:.1f} {y:.1f} {z:.1f} {volume} {pitch}"


def particles(t, name, at, spread=(0, 0, 0), speed=0., count=1):
    return t, "particle minecraft:{} {:.2f} {:.2f} {:.2f} {} {} {} {} {} force".format(name, *at, *spread, speed, count)


CHORDS = {"I": (0, 7, 12, 16), "vi": (9, 16, 21, 12), "IV": (5, 12, 17, 21), "V": (7, 14, 19, 11), "iii": (4, 11, 16, 19)}


def score():
    e = []
    def chord(t, name, beats=2, volume=.3):                  # a broken chord on the harp over one low guitar note
        c = CHORDS[name]
        e.append(note(t, "guitar", c[0], volume + .15))
        e.extend(note(t + i * 8, "harp", c[(0, 1, 2, 3, 2, 1, 2, 3)[i % 8]], volume * (1 if i % 2 == 0 else .75)) for i in range(int(beats * 2)))
    def tune(t, *notes, volume=.5, sound="iron_xylophone"):  # notes: (beats after t, half step)
        e.extend(note(t + round(b * 16), sound, n, volume) for b, n in notes)
    def call(t, volume=.4, last=21):                         # the allay's three notes
        tune(t, (0, 14), (.5, 16), (1, last), volume=volume, sound="bell")
        e.append(sound(t, "block.amethyst_block.chime", volume * .8, 1.2))
    # morning: two low notes, then the call from below
    e.extend([note(8, "guitar", 0, .5), note(40, "guitar", 9, .45), note(56, "harp", 16, .25), note(72, "guitar", 5, .45), note(88, "harp", 12, .25)])
    call(LEDGE_AT + 40)
    e.extend([note(FACE + 8, "guitar", 0, .4), sound(FACE + 44, "entity.pillager.ambient", .35, .85, LEDGE)])
    call(DOWN + 8, .3)
    call(CAGE_AT + 32, .45, 19)
    # the day runs past
    for i, c in enumerate(("I", "iii", "IV", "V", "vi", "IV", "V")):
        chord(DAY + i * 16, c, 1, .3 + .02 * i)
    tune(DAY, (0, 16), (1, 14), (2, 12), (3, 14), (4, 16), (5, 21), (6, 19), volume=.35)
    # evening and night: slow and low
    e.extend([note(CAMP, "guitar", 9, .5), note(CAMP + 16, "harp", 16, .25), note(CAMP + 32, "guitar", 5, .45), note(CAMP + 48, "harp", 12, .25), note(CAMP + 64, "guitar", 0, .4)])
    e.extend([note(BARS + 16, "harp", 16, .3), note(BARS + 32, "harp", 14, .3)])
    call(BARS + 48, .3, 19)
    e.extend([note(GATE + 8, "guitar", 9, .4), note(GATE + 24, "guitar", 5, .4)])
    # free: the call becomes a tune
    chord(FREE + 8, "I", 2, .25)
    chord(FREE + 40, "V", 1.5, .3)
    call(FREE + 32, .4)
    for i, c in enumerate(("IV", "V", "vi")):
        chord(RISE + i * 32, c, 2, .4)
    tune(RISE, (0, 21), (.5, 19), (1, 21), (2, 23), (2.5, 21), (3, 19), (4, 16), (5, 14), volume=.6)
    e.extend([note(ALONE + 16, "harp", 9, .3), note(ALONE + 40, "guitar", 9, .4)])
    # morning again: the same call, and this time an answer
    e.extend([note(AGAIN + 8, "guitar", 0, .5)])
    call(AGAIN + 40)
    chord(AGAIN + 64, "IV", 2, .28)
    chord(GIFT, "I", 2, .3)
    chord(GIFT + 32, "IV", 1, .3)
    tune(GIFT + 40, (0, 24), (1, 21), (2, 23), volume=.5)
    chord(GIFT + 48, "V", 2, .32)
    for i, c in enumerate(("I", "iii", "IV", "V")):
        chord(LAST + i * 16, c, 1, .36)
    tune(LAST, (0, 24), (1, 23), (2, 21), (3, 19), (4, 16), volume=.55)
    e.extend([note(LAST + 64, "guitar", 0, .55), note(LAST + 72, "harp", 7, .3), note(LAST + 80, "harp", 12, .3), note(LAST + 88, "harp", 16, .25)])
    # the world: wind, fire, steps, the gate, the allay's voice
    e.extend(sound(t, "item.elytra.flying", .09, .55) for t in (2, LEDGE_AT, DOWN, AGAIN, LAST))
    e.extend(sound(t, "item.elytra.flying", .05, .5) for t in (CAMP, BARS, GATE + 20, FREE + 20, RISE + 40, ALONE + 10))
    e.extend(sound(t, "block.campfire.crackle", .9, 1., (407, 231, 420)) for t in range(CAMP, BARS, 13))
    e.extend(sound(t, "block.snow.step", .5, .9 + .1 * (t // 7 % 2), (405, 230, 412)) for t in range(CAMP + 3, BARS, 7))
    e.extend(sound(t, "block.snow.step", .5, .9 + .1 * (t // 7 % 2), (411, 230, 406)) for t in range(BARS + 2, BARS + 30, 7))
    e.extend([sound(CAMP + 20, "entity.pillager.ambient", .5, 1.1, (405, 231, 422)), sound(CAMP + 46, "entity.pillager.ambient", .5, .95, (410, 231, 422)), sound(CAMP + 62, "entity.pillager.celebrate", .3, 1.05, (405, 231, 422)),
              sound(CAGE_AT + 10, "entity.allay.ambient_without_item", .6, 1., CAGE), sound(BARS + 44, "entity.allay.ambient_without_item", .5, 1.05, CAGE),
              sound(GATE + 32, "block.wooden_trapdoor.open", .3, .7, (413, 231, 406)), sound(GATE + 40, "block.fence_gate.open", .8, .8, (413, 231, 406)),
              (GATE + 40, f"fill 413 {F} 405 413 {F} 406 dark_oak_fence_gate[facing=east,open=true]"),
              sound(FREE + 44, "entity.allay.ambient_with_item", .7, 1.1, (412, 231, 406)), sound(RISE + 14, "entity.breeze.jump", .25, 1.5, (411, 232, 406)),
              sound(AGAIN + 60, "entity.allay.ambient_with_item", .6, 1.05, LEDGE), sound(FLOWER, "entity.allay.item_given", .7, 1., LEDGE), sound(FLOWER, "block.amethyst_block.chime", .6, 1.5, LEDGE)])
    for t in range(0, END, 4):   # light snow, well in front of the lens
        x, y, z, yaw, pitch = lens(t)
        yaw, pitch = math.radians(yaw), math.radians(pitch)
        if not DAY <= t < CAMP:
            e.append(particles(t, "white_ash", (x + 11 * math.sin(yaw) * math.cos(pitch), y + 2 - 11 * math.sin(pitch), z - 11 * math.cos(yaw) * math.cos(pitch)), (3, 2, 3), 0, 25))
    glow = [p for p in allay_path() if RISE - 20 < p[0] <= RISE + 76]
    e.extend(particles(p[0], "end_rod", p[1:4], (.1, .1, .1), .01, 3) for p in glow)
    e.append(particles(FLOWER + 10, "heart", (407.9, 244.5, 401.9)))
    # sounds only reach a player nearby, so the player goes along with the camera (as a spectator: no body, no shadow)
    e.extend((max(0, t - 1), "tp @a {:.1f} {:.1f} {:.1f}".format(*lens(t)[:3])) for t in {*AT.values(), *range(LAST, END, 6)})
    used, out = {}, []
    for t, text in sorted(e, key=lambda k: (k[0], not k[1].startswith("tp"))):
        out.append(command(int(t), text, used.get(t, 0)))
        used[t] = used.get(t, 0) + 1
    return out


def film():
    fire = keys(*((t, .34 + .05 * math.sin(t * 1.7) + .03 * math.sin(t * .9)) for t in range(CAMP - 20, AGAIN, 3)), kind="float")
    return {"camera": camera(), "replays": [
        watchman(), *allay(), flower(), crossbow("crossbow_watch", 405.6, F + 13.05, 400.1, 20, 0, CAMP), crossbow("crossbow_snow", 411.5, F + .18, 407.0, 100, GATE, AGAIN), *others(),
        light("moon", (413.6, 233.6, 408.4), {"intensity": keys((0, 0.), (ALONE, .3), (AGAIN, 0.), interp="constant", kind="float")}, radius=8.0, color=rgb(0x9FBCFF), vl_enabled=False),
        light("fire", (407.5, F + 1.3, 420.5), {"intensity": fire}, radius=14.0, color=rgb(0xFF9A45), vl_enabled=False)]}


if __name__ == "__main__":
    save("watchman", film(), build_set() + peaks() + "\ncmd gamemode spectator\nwait 100")
