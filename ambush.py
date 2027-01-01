"""Example film "ambush": a 12-second sword fight, animated joint by joint, with lights, camera, particles and sound.

python ambush.py   writes the film and its job, which builds the arena first (blocks 84 to 116, height 238 to 250, -12 to 24)
"""
import random

from kit import *

CX, Y, CZ = 100, 240, 0          # hero's spot (floor is Y-1), looking south (+z); well above the clouds, which cut through at 200
X, Z = CX + .5, CZ + .5
END = 240
HIT1, HIT2, HIT3 = 88, 128, 167  # the ticks where the sword lands; everything else is timed from these
HOLD = 4                         # hit-stop: both fighters freeze this long on contact


def build_set():
    random.seed(4)
    c = ["time set midnight", "weather clear", "gamerule advance_time false", "gamerule advance_weather false",
         "gamerule spawn_mobs false",
         f"fill {CX-16} {Y} {CZ-12} {CX+16} {Y+10} {CZ+24} air",
         f"fill {CX-16} {Y-1} {CZ-12} {CX+16} {Y-1} {CZ+24} deepslate_tiles",
         f"fill {CX-16} {Y-2} {CZ-12} {CX+16} {Y-2} {CZ+24} deepslate"]
    for _ in range(45):
        x, z = random.randint(CX-14, CX+14), random.randint(CZ-10, CZ+22)
        block = random.choice(["cracked_deepslate_tiles", "polished_deepslate", "cobbled_deepslate"])
        c.append(f"fill {x} {Y-1} {z} {x + random.randint(0, 2)} {Y-1} {z + random.randint(0, 2)} {block}")
    for side in (-7, 7):                       # two rows of broken pillars with soul fire
        for z in (-5, 3, 11):
            top = Y + random.choice([3, 5, 6])
            c += [f"fill {CX+side} {Y} {CZ+z} {CX+side} {top} {CZ+z} deepslate_bricks",
                  f"setblock {CX+side} {Y} {CZ+z} chiseled_deepslate", f"setblock {CX+side} {top} {CZ+z} chiseled_deepslate",
                  f"setblock {CX+side} {top+1} {CZ+z} soul_lantern"]
    c += [f"fill {CX-12} {Y} {CZ+20} {CX+12} {Y+7} {CZ+20} deepslate_bricks",       # back wall with a gate
          f"fill {CX-2} {Y} {CZ+20} {CX+2} {Y+4} {CZ+20} air", f"fill {CX-1} {Y+5} {CZ+20} {CX+1} {Y+5} {CZ+20} air"]
    for x in list(range(CX-12, CX-4)) + list(range(CX+5, CX+13)):
        c.append(f"fill {x} {Y + random.randint(3, 7)} {CZ+20} {x} {Y+7} {CZ+20} air")
    for x in (-4, 4):
        c += [f"setblock {CX+x} {Y+3} {CZ+19} soul_wall_torch[facing=north]", f"setblock {CX+x} {Y} {CZ+18} soul_lantern"]
    # monsters from earlier nights, and lanterns that fell off during a rebuild: into the void, as a kill leaves smoke and loot behind
    c.append(f"tp @e[type=!player,x={CX},y={Y},z={CZ+6},distance=..60] {CX} -300 {CZ}")
    return stage(X, Y + 9, Z, *c)


# ---- hero poses: degrees (x, y, z) per joint; anchor's last numbers move the whole body, in pixels
IDLE = pose(right_arm=(12, -8, 6), right_elbow=(12, 0, 0), left_arm=(-4, 0, -6), left_elbow=(10, 0, 0), low_body=(-3, 0, 0),
            right_leg=(-6, 0, 3), left_leg=(8, 0, -3), left_knee=(-6, 0, 0), right_knee=(0, 0, 0), head=(-14, 0, 0), anchor=(0, 0, 0))
IDLE2 = pose(right_arm=(16, -8, 7), right_elbow=(14, 0, 0), left_arm=(-1, 0, -8), left_elbow=(12, 0, 0), low_body=(-5, 0, 0),
             right_leg=(-6, 0, 3), left_leg=(8, 0, -3), left_knee=(-6, 0, 0), right_knee=(0, 0, 0), head=(-20, 0, 0), anchor=(0, 0, 0, 0, -.2, 0))
GUARD = pose(right_arm=(48, -20, 0), right_elbow=(52, 0, 0), left_arm=(-15, 0, -12), left_elbow=(35, 0, 0), low_body=(-8, -15, 0),
             right_leg=(-15, 0, 0), right_knee=(-15, 0, 0), left_leg=(25, 0, 0), left_knee=(-25, 0, 0), head=(3, 15, 0), anchor=(0, 0, 0, 0, -.7, 0))
WIND = pose(right_arm=(150, 30, 0), right_elbow=(45, 0, 0), left_arm=(55, 0, -20), left_elbow=(30, 0, 0), low_body=(14, -45, 0),
            right_leg=(-32, 0, 0), right_knee=(-22, 0, 0), left_leg=(32, 0, 0), left_knee=(-38, 0, 0), head=(-6, 40, 0), anchor=(0, 0, 0, 0, -1.6, 0))
CONTACT = pose(right_arm=(72, 25, 0), right_elbow=(5, 0, 0), left_arm=(-40, 0, -20), left_elbow=(30, 0, 0), low_body=(-25, 25, 0),
               right_leg=(-35, 0, 0), right_knee=(-10, 0, 0), left_leg=(45, 0, 0), left_knee=(-50, 0, 0), head=(10, -20, 0), anchor=(0, 0, 0, 0, -2.5, 0))
FOLLOW = pose(right_arm=(20, 60, 0), right_elbow=(10, 0, 0), left_arm=(-55, 0, -25), left_elbow=(30, 0, 0), low_body=(-32, 55, 0),
              right_leg=(-40, 0, 0), right_knee=(-10, 0, 0), left_leg=(50, 0, 0), left_knee=(-60, 0, 0), head=(15, -40, 0), anchor=(0, 0, 0, 0, -3, 0))
DUCK = pose(right_arm=(-40, -20, 0), right_elbow=(20, 0, 0), left_arm=(30, 0, -15), left_elbow=(60, 0, 0), low_body=(-38, -35, 0),
            right_leg=(20, 0, 0), right_knee=(-85, 0, 0), left_leg=(75, 0, 0), left_knee=(-85, 0, 0), head=(28, 30, 0), anchor=(0, 0, 0, 0, -5, 0))
UPPER = pose(right_arm=(95, -5, 0), right_elbow=(8, 0, 0), left_arm=(-30, 0, -20), left_elbow=(25, 0, 0), low_body=(-6, 10, 0),
             right_leg=(-20, 0, 0), right_knee=(-10, 0, 0), left_leg=(28, 0, 0), left_knee=(-30, 0, 0), head=(12, -5, 0), anchor=(0, 0, 0, 0, -1, 0))
UPPER_END = pose(right_arm=(172, -10, 0), right_elbow=(5, 0, 0), left_arm=(-50, 0, -28), left_elbow=(20, 0, 0), low_body=(14, 28, 0),
                 right_leg=(-14, 0, 0), right_knee=(0, 0, 0), left_leg=(14, 0, 0), left_knee=(0, 0, 0), head=(28, -15, 0), anchor=(0, 0, 0, 0, 1.5, 0))
COIL = pose(right_arm=(-55, -35, 0), right_elbow=(25, 0, 0), left_arm=(60, 25, -10), left_elbow=(50, 0, 0), low_body=(-40, -40, 0),
            right_leg=(-40, 0, 0), right_knee=(-40, 0, 0), left_leg=(75, 0, 0), left_knee=(-80, 0, 0), head=(38, 35, 0), anchor=(0, 0, 0, 0, -4.5, 0))
SLASHED = pose(right_arm=(30, 75, 0), right_elbow=(0, 0, 0), left_arm=(-60, 0, -30), left_elbow=(20, 0, 0), low_body=(-42, 32, 0),
               right_leg=(-55, 0, 0), right_knee=(-10, 0, 0), left_leg=(70, 0, 0), left_knee=(-75, 0, 0), head=(32, -20, 0), anchor=(0, 0, 0, 0, -5, 0))
STAND = pose(right_arm=(8, -4, 12), right_elbow=(4, 0, 0), left_arm=(0, 0, -5), left_elbow=(6, 0, 0), low_body=(0, 0, 0),
             right_leg=(-4, 0, 2), right_knee=(0, 0, 0), left_leg=(5, 0, -2), left_knee=(0, 0, 0), head=(-10, 0, 0), anchor=(0, 0, 0))

# ---- zombie poses; the legs are left out while walking, so Minecraft's own walk moves them
SHAMBLE = pose(right_arm=(82, 6, 0), left_arm=(74, -6, 0), low_body=(-9, 0, 4), head=(6, 0, 10))
SHAMBLE2 = pose(right_arm=(74, 6, 0), left_arm=(84, -6, 0), low_body=(-9, 0, -4), head=(6, 0, -8))
REAR = pose(right_arm=(165, 0, 8), left_arm=(160, 0, -8), right_elbow=(20, 0, 0), left_elbow=(20, 0, 0), low_body=(14, 0, 0), head=(14, 0, 8))
SWIPE = pose(right_arm=(88, 25, 0), left_arm=(80, -25, 0), right_elbow=(5, 0, 0), left_elbow=(5, 0, 0), low_body=(-20, 0, 0), head=(12, 0, -8))
STRUCK = pose(right_arm=(60, -40, 20), left_arm=(30, 40, -45), low_body=(22, 35, 12), head=(25, 30, 20), right_leg=(-15, 0, 0), left_leg=(20, 0, 0), anchor=(6, 0, 0))
FLY = pose(right_arm=(130, -30, 30), left_arm=(120, 30, -50), low_body=(-18, 20, 0), head=(-20, 0, 15), right_leg=(35, 0, 0), left_leg=(55, 0, 0),
           right_knee=(-20, 0, 0), left_knee=(-45, 0, 0), anchor=(55, 25, 0, 0, 0, 0))
LYING = pose(right_arm=(20, 0, 65), left_arm=(150, 0, -30), low_body=(0, 0, 0), head=(0, 35, 0), right_leg=(10, 0, 10), left_leg=(25, 0, -6),
             right_knee=(0, 0, 0), left_knee=(-45, 0, 0), anchor=(90, 25, 0, 0, -13, 0))
KNEEL = pose(right_arm=(5, 0, 8), left_arm=(5, 0, -8), low_body=(-18, 0, 0), head=(-30, 0, 0), right_leg=(5, 0, 0), left_leg=(5, 0, 0),
             right_knee=(-95, 0, 0), left_knee=(-95, 0, 0), anchor=(0, 0, 0, 0, -6, 0))
FACEDOWN = pose(right_arm=(150, 0, 30), left_arm=(20, 0, -40), low_body=(0, 0, 0), head=(0, 60, 0), right_leg=(0, 0, 6), left_leg=(0, 0, -6),
                right_knee=(0, 0, 0), left_knee=(-15, 0, 0), anchor=(-90, 0, 0, 0, -13, 0))


def tumble(turns):
    """In the air: arms and legs thrown out, the whole body spinning backwards."""
    return pose(right_arm=(140, 0, 50), left_arm=(120, 0, -60), low_body=(15, 0, 0), head=(25, 0, 0), right_leg=(-25, 0, 0), left_leg=(45, 0, 0),
                right_knee=(-30, 0, 0), left_knee=(-60, 0, 0), anchor=(360 * turns, 0, 0))


def shamble(until, step=9):
    return [(t, SHAMBLE if t // step % 2 else SHAMBLE2) for t in range(0, until, step)]


def sound(tick, name, volume=1., pitch=1., at=(0, 1, 1)):
    return tick, f"playsound minecraft:{name} master @a {X + at[0]} {Y + at[1]} {Z + at[2]} {volume} {pitch}"


def particles(tick, name, at, spread=(0, 0, 0), speed=0., count=1):
    return tick, "particle minecraft:{} {} {} {} {} {} {} {} {} force".format(name, X + at[0], Y + at[1], Z + at[2], *spread, speed, count)


def hero():
    p = [(0, IDLE), (18, IDLE2), (36, IDLE), (50, IDLE, "cubic_inout"), (60, GUARD), (74, GUARD, "quad_out"),
         (HIT1 - 6, WIND), (HIT1 - 3, WIND, "quart_in"), (HIT1, CONTACT), (HIT1 + HOLD, CONTACT, "quart_out"), (HIT1 + 9, FOLLOW), (HIT1 + 14, FOLLOW),
         (HIT2 - 18, GUARD), (HIT2 - 14, GUARD, "quart_out"), (HIT2 - 9, DUCK), (HIT2 - 3, DUCK, "quart_in"), (HIT2, UPPER),
         (HIT2 + HOLD, UPPER, "quart_out"), (HIT2 + 9, UPPER_END), (HIT2 + 18, UPPER_END),
         (HIT2 + 26, GUARD), (HIT3 - 15, GUARD, "quart_out"), (HIT3 - 7, COIL), (HIT3 - 3, COIL, "exp_in"), (HIT3, SLASHED), (194, SLASHED, "cubic_inout"),
         (212, STAND), (END, STAND)]
    z = keys((0, Z), (HIT1 - 3, Z, "quart_in"), (HIT1, Z + .55), (HIT2 - 14, Z + .55, "quart_out"), (HIT2 - 9, Z + .3), (HIT2 - 3, Z + .3, "quart_in"),
             (HIT2, Z + .75), (HIT2 + 18, Z + .75, "sine_inout"), (HIT2 + 26, Z), (HIT3 - 15, Z, "quart_out"), (HIT3 - 7, Z - .35),
             (HIT3 - 3, Z - .35, "exp_in"), (HIT3 - 1, Z + 3.2), (HIT3 + 3, Z + 8.3, "quart_out"), (HIT3 + 9, Z + 8.9), (END, Z + 8.9))
    return actor("hero", person(), x=X, y=Y, z=z, pose=poses(*p), item="minecraft:diamond_sword", actions=effects())


def zombie(name, x, path, moves, y=None, hit=None, gone=END, yaw=180.):
    k = {}
    if hit:
        k["damage"] = keys((0, 0.), (hit, 0.), (hit + 1, 10.), (hit + 12, 0.))
    visible = keys((0, True), (gone, False), interp="constant", kind="boolean")
    return actor(name, person(ZOMBIE), x=x, y=y or Y, z=path, yaw=yaw, pose=poses(*moves), tracks={"visible": visible}, **k)


def zombies():
    a, b, c = HIT1, HIT2, HIT3
    one = zombie("zombie_1", X + .1,
                 keys((0, Z + 13), (a - 10, Z + 3.4), (a - 3, Z + 2.2), (a, Z + 2.0), (a + HOLD, Z + 2.0, "quart_out"), (a + 14, Z + 7.4), (END, Z + 7.4)),
                 shamble(a - 14) + [(a - 10, SHAMBLE), (a - 3, REAR), (a, STRUCK), (a + HOLD, STRUCK, "quad_out"), (a + 8, FLY), (a + 13, LYING, "bounce_out"), (END, LYING)],
                 y=keys((0, float(Y)), (a + HOLD, float(Y), "quad_out"), (a + 8, Y + .9, "quad_in"), (a + 13, float(Y))), hit=a, gone=a + 24)
    two = zombie("zombie_2", keys((0, X + 2.2), (HIT1 + 14, X + 1.7), (b - 14, X + .1), (END, X + .1)),
                 keys((0, Z + 16), (b - 26, Z + 4.2), (b - 14, Z + 2.2), (b - 8, Z + 1.75), (b + HOLD, Z + 1.75, "linear"), (b + 30, Z + 5.2)),
                 shamble(b - 28) + [(b - 26, SHAMBLE), (b - 15, REAR, "quart_in"), (b - 9, SWIPE), (b - 4, SWIPE), (b, STRUCK), (b + HOLD, STRUCK), (b + 30, tumble(1.6), "linear")],
                 y=keys((0, float(Y)), (b + HOLD, float(Y), "quad_out"), (b + 16, Y + 4.2, "quad_in"), (b + 30, float(Y))), hit=b, gone=b + 25)
    three = zombie("zombie_3", keys((0, X - 2.2), (b, X - 1.), (c - 18, X + .1)),
                   keys((0, Z + 17.5), (b, Z + 8.5), (c - 18, Z + 4.6), (END, Z + 4.6)),
                   shamble(c - 20) + [(c - 18, SHAMBLE), (c - 8, REAR), (c, STRUCK), (c + 3, STRUCK, "sine_inout"), (c + 16, SHAMBLE2), (196, SHAMBLE2, "quad_in"),
                                      (203, KNEEL), (206, KNEEL, "quad_in"), (212, FACEDOWN, "bounce_out"), (END, FACEDOWN)], hit=c, gone=226)
    return [one, two, three]


def effects():
    a, b, c = HIT1, HIT2, HIT3
    red = 'dust{color:[0.45,0.02,0.02],scale:1.1}'
    e = [sound(1, "item.elytra.flying", .3, .6), sound(2, "entity.zombie.ambient", 1, .75, (0, 1, 1)), sound(20, "entity.zombie.ambient", 1, .9, (2, 1, 1)),
         sound(8, "ambient.cave", .8, .8), sound(49, "entity.warden.heartbeat", 1, 1), sound(56, "item.armor.equip_netherite", .8, 1.3), sound(58, "item.trident.return", .5, 1.6),
         sound(65, "entity.warden.heartbeat", 1, 1.1), sound(74, "entity.zombie.ambient", 1, 1.1, (0, 1, 3)),
         # first hit
         sound(a - 3, "entity.player.attack.sweep", 1, 1.15), sound(a, "entity.player.attack.crit", 1, .8), sound(a, "item.mace.smash_ground", .7, 1.25), sound(a, "entity.zombie.hurt", 1, .95),
         particles(a, "crit", (0, 1.2, 1.8), (.15, .25, .15), .7, 30), particles(a, red, (0, 1.2, 1.9), (.2, .3, .2), 0, 20),
         sound(a + 13, "entity.generic.big_fall", .9, .8, (0, 0, 7)), sound(a + 13, "block.deepslate_tiles.break", .8, .7, (0, 0, 7)),
         particles(a + 13, 'block{block_state:"minecraft:deepslate_tiles"}', (0, .1, 7.2), (.5, .05, .7), .1, 40), particles(a + 13, "dust_plume", (0, .1, 7.2), (.6, .05, .7), .05, 25),
         particles(a + 24, "poof", (0, .3, 7.2), (.4, .1, .6), .02, 8), sound(a + 24, "entity.zombie.death", .35, .8, (0, 0, 7)),
         # duck and uppercut
         sound(b - 15, "entity.zombie.ambient", 1, 1.25), sound(b - 11, "entity.player.attack.sweep", .8, .7), sound(b - 9, "block.deepslate_tiles.step", 1, .8),
         sound(b - 3, "entity.player.attack.sweep", 1, 1.35), sound(b, "entity.player.attack.crit", 1, .9), sound(b, "item.mace.smash_ground", .8, 1.4), sound(b, "entity.zombie.hurt", 1, 1.1),
         particles(b, "crit", (0, 1.4, 1.6), (.15, .3, .15), .8, 35), particles(b, red, (0, 1.4, 1.7), (.2, .3, .2), 0, 24),
         sound(b + 5, "entity.breeze.jump", .7, .8),
         # the dash
         sound(c - 14, "block.beacon.power_select", .6, 1.7), sound(c - 12, "block.deepslate_tiles.step", 1, .7), sound(c - 3, "item.trident.riptide_1", .8, 1.35),
         particles(c - 3, "dust_plume", (0, .1, -.4), (.2, .05, .2), .1, 25), particles(c - 1, "dust_plume", (0, .1, 2.5), (.1, .02, 1.8), .08, 50),
         sound(c, "entity.player.attack.crit", 1, .7), sound(c, "item.mace.smash_ground_heavy", .7, 1.2), sound(c, "block.amethyst_block.resonate", 1, 1.5),
         particles(c, "electric_spark", (0, 1.1, 4.6), (.1, .2, .9), .4, 40),
         sound(c + 3, "block.deepslate_tiles.hit", 1, .6, (0, 0, 8)), particles(c + 4, 'block{block_state:"minecraft:deepslate_tiles"}', (0, .1, 7.6), (.2, .05, .8), .1, 40),
         # silence, then it falls
         sound(196, "entity.zombie.hurt", .5, .7, (0, 1, 4)), particles(196, red, (0, 1.1, 4.6), (.25, .1, .1), 0, 45), particles(196, "crit", (0, 1.1, 4.6), (.2, .1, .1), .5, 20),
         sound(203, "block.deepslate_tiles.fall", 1, .8, (0, 0, 4)), sound(212, "entity.generic.big_fall", .8, .75, (0, 0, 4)),
         sound(208, "item.armor.equip_chain", .6, 1.2, (0, 1, 9)), particles(226, "poof", (0, .3, 4), (.3, .15, .6), .03, 25), sound(226, "entity.zombie.death", .3, .7, (0, 0, 4))]
    e += [particles(t, "white_ash", (0, 3, 6), (8, 3, 8), 0, 60) for t in range(0, END, 4)]
    e += [particles(t, "soul", (0, .3, 13), (6, .2, 5), .02, 2) for t in range(0, END, 12)]
    for t in range(6, HIT1 - 6, 7):
        e.append(sound(t, "entity.zombie.step", .6, .8, (0, 0, 5 - 3 * t / 80)))
    busy, out = {}, []
    for t, text in sorted(e):
        out.append(command(t, text, busy.get(t, 0)))
        busy[t] = busy.get(t, 0) + 1
    return out


def flash(name, pos, tick, colour, peak):
    """A light that bursts on a hit."""
    k = keys((0, 0.), (tick - 1, 0.), (tick, peak, "quad_out"), (tick + 7, 0.), kind="float")
    return light(name, pos, {"intensity": k}, radius=9.0, color=rgb(colour), vl_enabled=False, shadows=False)   # shadows off: the slash arc would block it


def camera():
    a, b, c = HIT1, HIT2, HIT3
    return [
        # 1 wide push-in from behind   2 the hero's face, sword comes up   3 side on, first hit
        shot(0, 46, [(0, (X + 1.9, Y + 2.9, Z - 6.5), (X, Y + 1.5, Z + 8)), (46, (X + 1.0, Y + 1.5, Z - 3.2), (X - .2, Y + 1.5, Z + 8))], [(0, 58), (46, 52)], [(0, 0.), (46, -2.)]),
        shot(46, 26, [(0, (X - .5, Y + 1.05, Z + 2.5), (X, Y + 1.55, Z)), (26, (X - .8, Y + 1.25, Z + 2.0), (X, Y + 1.5, Z))], [(0, 42), (26, 36)]),
        shot(72, 32, [(0, (X - 4.4, Y + 1.0, Z + 1.3), (X, Y + 1.15, Z + 1.5)), (a - 72, (X - 3.3, Y + .9, Z + 1.0), (X, Y + 1.1, Z + 1.2)),
                      (a - 72 + HOLD, (X - 3.2, Y + .9, Z + 1.0), (X, Y + 1.1, Z + 1.3)), (32, (X - 3.9, Y + .8, Z + 2.8), (X, Y + .8, Z + 5.4))],
             [(0, 56), (a - 72, 50), (32, 58)], [(0, 0.), (a - 72, 3.), (32, -2.)]),
        # 4 low and close: duck, uppercut, follow it up
        shot(104, 44, [(0, (X - 3.5, Y + .5, Z + 2.1), (X, Y + 1.2, Z + 1.5)), (b - 104, (X - 3.1, Y + .35, Z + 1.9), (X, Y + 1.15, Z + 1.15)),
                       (b - 104 + HOLD, (X - 3.1, Y + .35, Z + 1.9), (X, Y + 1.3, Z + 1.2)), (b - 104 + 16, (X - 3.6, Y + .3, Z + 1.2), (X, Y + 3.5, Z + 1.8)),
                       (44, (X - 3.7, Y + .35, Z + 1.1), (X, Y + 3.0, Z + 2.2))], [(0, 66), (b - 104, 60), (44, 70)], [(0, 0.), (b - 104, -5.), (44, 2.)]),
        # 5 the dash, side on   6 the hero in front, the last zombie falls behind
        shot(148, 38, [(0, (X - 6.0, Y + .9, Z + 3.9), (X, Y + 1.2, Z + 4.1)), (c - 148 + 6, (X - 6.0, Y + .9, Z + 3.9), (X, Y + 1.2, Z + 4.1)),
                       (38, (X - 5.0, Y + .9, Z + 5.0), (X, Y + 1.1, Z + 6.0))], [(0, 62), (c - 148 - 3, 59), (c - 148 + 6, 59), (38, 54)]),
        shot(186, END - 186, [(0, (X - 1.3, Y + .75, Z + 11.0), (X - .1, Y + 1.0, Z + 8.4)), (26, (X - 1.2, Y + 1.2, Z + 11.2), (X - .2, Y + 1.45, Z + 8.4)),
                              (END - 186, (X - 1.0, Y + 1.5, Z + 11.9), (X - .3, Y + 1.5, Z + 8.4))], [(0, 46), (END - 186, 44)]),
        clip("cinematic:dof", 46, 26, 2, focus_distance=2.2, aperture=1.0),
        clip("cinematic:shake", a, 12, 2, intensity=1.1),
        clip("cinematic:shake", b, 12, 2, intensity=1.2),
        clip("cinematic:shake", c - 1, 12, 2, intensity=1.0),
        *impact(a, 3, .5), *impact(b, 3, .55), *impact(c, 3, .85),
        clip("cinematic:speed_lines", c - 9, 13, 5),
        clip("cinematic:afterimages", c - 4, 9, 6, count=6, base_opacity=.7, tint_strength=.3),
        clip("cinematic:letterbox", 0, END, 7),
        clip("cinematic:transition", END - 16, 16, 8),
    ]


def film():
    return {"camera": camera(), "replays": [
        hero(), *zombies(),
        light("key_warm", (X + 4, Y + 5, Z - 1), radius=16.0, intensity=.32, color=rgb(0xFFB46B), vl_enabled=False),
        light("gate_cyan", (X, Y + 4, CZ + 23), radius=22.0, intensity=.5, color=rgb(0x4FD8FF), vl_intensity=1.6),
        light("fill_cool", (X - 5, Y + 3.2, Z + 3), radius=15.0, intensity=.3, color=rgb(0x9FBCFF), vl_enabled=False, shadows=False),
        slash("slash_1", HIT1 - 1, 7, (X - .35, Y + 1.25, Z + .55), (3.4, 3.4), 90, (55, -35)),
        slash("slash_2", HIT2 - 1, 7, (X - .35, Y + 1.3, Z + .7), (3.4, 3.4), 90, (-60, 45)),
        slash("slash_3", HIT3 - 1, 9, (X - .4, Y + 1.0, Z + 4.4), (1.4, 10), 90, (88, 92)),
        flash("flash_1", (X - .6, Y + 1.4, Z + 1.6), HIT1, 0xFFE2B0, .7), flash("flash_2", (X - .6, Y + 1.6, Z + 1.5), HIT2, 0xFFE2B0, .7),
        flash("flash_3", (X - .8, Y + 1.3, Z + 4.6), HIT3, 0x9FE8FF, 1.2)]}


if __name__ == "__main__":
    save("ambush", film(), build_set())
