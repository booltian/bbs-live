"""Example film "eyes": six seconds of the same fight through the hero's eyes, with the hand, the hotbar and the hearts.

python eyes.py   writes the film and its job
"""
from ambush import *

LAST = 120
A, B = 42, 78        # the ticks where the sword lands


def hero_eyes():
    yaw = keys((0, 0.), (A + 6, 0., "cubic_inout"), (A + 18, 62.), (B + 8, 62., "cubic_inout"), (B + 24, 0.), (LAST, 0.))
    pitch = keys((0, 6.), (A - 5, 4., "quad_out"), (A - 1, 0., "quart_out"), (A + 2, 9., "sine_inout"), (A + 14, 5.), (B - 5, 5., "quad_out"), (B - 1, 1., "quart_out"),
                 (B + 2, 10., "sine_inout"), (B + 16, 3.), (LAST, 0.))
    z = keys((0, Z - 4.5), (26, Z - .4), (B + 20, Z - .4, "sine_inout"), (LAST, Z + 2))
    red = 'dust{color:[0.45,0.02,0.02],scale:1.1}'
    e = [sound(2, "entity.zombie.ambient", 1, .8), sound(1, "item.armor.equip_netherite", .8, 1.2), sound(B - 16, "entity.zombie.ambient", 1, 1.15)]
    e += [sound(t, "block.deepslate_tiles.step", .7, .9) for t in (4, 10, 16, 22, B + 24, B + 31, B + 38)]
    for t, at in ((A, (0, 1.2, 1.9)), (B, (-1.7, 1.2, .9))):
        e += [sound(t - 2, "entity.player.attack.sweep", 1, 1.2), sound(t, "entity.player.attack.crit", 1, .85), sound(t, "item.mace.smash_ground", .6, 1.3), sound(t, "entity.zombie.hurt", 1, 1),
              particles(t, "crit", at, (.15, .25, .15), .6, 22), particles(t, red, at, (.2, .3, .2), 0, 16), sound(t + 13, "entity.generic.big_fall", .8, .8)]
    e += [particles(t, "white_ash", (0, 3, 6), (8, 3, 8), 0, 60) for t in range(0, LAST, 4)]
    busy, out = {}, []
    for t, text in sorted(e):
        out.append(command(t, text, busy.get(t, 0)))
        busy[t] = busy.get(t, 0) + 1
    return first_person("eyes", x=X, y=Y, z=z, yaw=yaw, pitch=pitch, items=["minecraft:diamond_sword", "minecraft:shield", "minecraft:golden_apple"],
                        swings=(A - 2, B - 2), steps=((0, 26), (B + 20, LAST - 2)), actions=out)


def thrown(hit):
    return [(hit, STRUCK), (hit + 3, STRUCK, "quad_out"), (hit + 8, FLY), (hit + 13, LYING, "bounce_out"), (LAST, LYING)]


def rise(hit):
    return keys((0, float(Y)), (hit + 3, float(Y), "quad_out"), (hit + 8, Y + .9, "quad_in"), (hit + 13, float(Y)))


def film():
    one = zombie("zombie_1", X, keys((0, Z + 9), (A - 8, Z + 2.4), (A, Z + 1.7), (A + 3, Z + 1.7, "quart_out"), (A + 14, Z + 7)),
                 shamble(A - 12) + [(A - 8, SHAMBLE), (A - 3, REAR), *thrown(A)], y=rise(A), hit=A, gone=A + 26)
    two = zombie("zombie_2", keys((0, X - 7), (B - 8, X - 2.2), (B, X - 1.6), (B + 3, X - 1.6, "quart_out"), (B + 14, X - 5.6)),
                 keys((0, Z + 4), (B - 8, Z + .8), (B, Z + .5), (B + 3, Z + .5, "quart_out"), (B + 14, Z + 2.6)),
                 shamble(B - 12) + [(B - 8, SHAMBLE), (B - 3, REAR), *thrown(B)], y=rise(B), hit=B, gone=B + 26, yaw=-118.)
    return {"camera": [pov(0, LAST, 0, fov=72),
                       clip("cinematic:shake", A, 9, 2, intensity=.7), clip("cinematic:shake", B, 9, 2, intensity=.8),
                       *impact(A, 3, .3, 8.), *impact(B, 3, .3, 8.), clip("cinematic:transition", LAST - 14, 14, 8)],
            "replays": [hero_eyes(), one, two,
                        light("key_warm", (X + 4, Y + 5, Z - 1), radius=16.0, intensity=.32, color=rgb(0xFFB46B), vl_enabled=False),
                        light("gate_cyan", (X, Y + 4, CZ + 23), radius=22.0, intensity=.5, color=rgb(0x4FD8FF), vl_intensity=1.6),
                        light("fill_cool", (X - 1.5, Y + 3, Z - 3.5), radius=14.0, intensity=.35, color=rgb(0x9FBCFF), vl_enabled=False, shadows=False),
                        flash("flash_1", (X - .4, Y + 1.8, Z + .4), A, 0xFFE2B0, .6), flash("flash_2", (X - .4, Y + 1.8, Z + .2), B, 0xFFE2B0, .6)]}


if __name__ == "__main__":
    save("eyes", film(), build_set())
