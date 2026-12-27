"""Building blocks for BBS films written as plain files. End a film script with save(), then run its job with live.py.

Everything here returns the same data BBS itself saves, so a film made with it opens in the BBS editor as usual.
20 ticks = 1 second. Angles are given in degrees.
"""
import json, math
from pathlib import Path

STEVE = "minecraft:textures/entity/player/wide/steve.png"
ZOMBIE = "assets:textures/bbslive/zombie.png"      # made by live.py start, from the game's own texture


def stage(x, y, z, *commands):
    """Steps that take the player to a spot, wait until it has loaded, then run Minecraft commands there: the set of a film."""
    go = f"cmd tp @s {x} {y} {z}"
    # close first: BBS puts back every block that changed while a film was open. Go twice: the player falls while the place loads
    return "\n".join(["close", "wait 20", "cmd gamemode creative", go, "wait 100", go, *("cmd " + c for c in commands)])


def save(name, film, before=""):
    """Writes films/<name>.json (the film) and films/<name>.job (the steps in before, then open the film and export the video)."""
    folder = Path(__file__).resolve().parent / "films"
    folder.mkdir(exist_ok=True)
    (folder / f"{name}.json").write_text(json.dumps(film), encoding="utf8")
    (folder / f"{name}.job").write_text(f"{before}\nset videoExportMinecraftSounds true\nload {name} {folder / name}.json\nexport\n", encoding="utf8")
    print(f"written; now run: python live.py run films/{name}.job")


def rgb(c):
    """BBS keeps colours as signed ARGB numbers."""
    return (0xFF000000 | c) - (1 << 32)


def keys(*pairs, interp="linear", kind="double"):
    """Keyframes from (tick, value) or (tick, value, easing out of that key)."""
    return {"type": kind, "keyframes": [{"tick": float(p[0]), "value": p[1], "interp": p[2] if len(p) > 2 else interp} for p in pairs]}


def pose(fix=1.0, **bones):
    """bone=(x, y, z) turns the bone; bone=(x, y, z, tx, ty, tz) also moves it (in pixels).

    fix 1 = only this pose counts, 0 = it is added on top of Minecraft's own walk and idle movement.
    """
    return {"pose": {b: {"r": [math.radians(a) for a in v[:3]], "r2": [0., 0., 0.], "s": [1., 1., 1.],
                         "t": [float(a) for a in (*v[3:], 0, 0, 0)[:3]], "fix": fix, "color": -1, "lighting": 0.} for b, v in bones.items()}}


def poses(*pairs, interp="sine_inout"):
    return keys(*pairs, interp=interp, kind="pose")


def clip(kind, tick, length, layer, **settings):
    return {"type": kind, "tick": tick, "duration": length, "layer": layer, **settings}


def command(tick, text, layer=0):
    """Runs a Minecraft command at that tick (sounds, particles, blocks)."""
    return clip("bbs:command", tick, 1, layer, command=text)


def actor(name, form, *, x, y, z, yaw=0., pose=None, item=None, actions=(), tracks=None, **channels):
    """x, y, z, yaw: a number, or keys(...). tracks: other animated settings of the form, such as visible."""
    k = {n: v if isinstance(v, dict) else keys((0, float(v))) for n, v in (("x", x), ("y", y), ("z", z), ("yaw", yaw))}
    k["bodyYaw"] = k["headYaw"] = k["yaw"]
    k["grounded"] = keys((0, 1.))
    if item:
        k["item_main_hand"] = keys((0, {"id": item, "count": 1}), interp="constant", kind="item_stack")
    k.update(channels)
    properties = dict(tracks or {})
    if pose:
        properties["pose"] = pose
    return {"id": name, "label": name, "enabled": True, "form": form, "keyframes": k, "properties": properties, "actions": list(actions)}


def first_person(name, *, x, y, z, yaw, pitch, items, swings=(), steps=(), slot=0, **channels):
    """The actor whose eyes the pov() shot looks through (needs the BBS POV add-on).

    items: the hotbar from the left. swings: ticks at which the arm swings. steps: (from, to) ticks spent walking, for the bob.
    """
    swing, bob, phase = [(0, 0.)], [(0, 0.)], [(0, 0.)]
    for t in swings:
        swing += [(t - 1, 0.), *((t + i, (i + 1) / 6) for i in range(5)), (t + 5, 0.)]
    for a, b in steps:
        bob += [(a, 0.), (a + 6, .1), (b - 4, .1), (b + 2, 0.)]
        phase += [(a, phase[-1][1]), (b, phase[-1][1] + .13 * (b - a))]
    k = {"pov_hand_right_swing_progress": keys(*swing, kind="float"), "pov_hand_bob_strength": keys(*bob, kind="float"), "pov_hand_bob_phase": keys(*phase, kind="float"),
         "selected_slot": keys((0, slot), interp="constant", kind="integer"), "hotbar_slots": keys((0, True), interp="constant", kind="boolean"), "pitch": pitch}
    for i, item in enumerate(items):
        k[f"item_slot_{i}"] = keys((0, {"id": item, "count": 1}), interp="constant", kind="item_stack")
    a = actor(name, {"id": "bbs:model", "model": "player/steve", "texture": STEVE}, x=x, y=y, z=z, yaw=yaw, item=items[slot], **k, **channels)
    return {**a, "fp": True, "bbs_pov_enabled": True}


def pov(tick, length, number, fov=70.0, **settings):
    """The shot through a first_person() actor's eyes. number: the actor's place in the film's list, from 0."""
    return clip("bbs_pov:pov", tick, length, 0, selector=number, fov=float(fov), **settings)


def person(texture=STEVE):
    """BBS's Steve with elbows and knees, wearing any player skin."""
    return {"id": "bbs:model", "model": "player/steve_bends", "texture": texture, "parts": []}


def mob(kind):
    """A real Minecraft mob, such as "pillager". Its joints turn the other way from person(): +x swings a limb back and tips the head down."""
    return {"id": "bbs:mob", "mobId": f"minecraft:{kind}", "mobNbt": "", "bone_tracks": False}


def sun(*pairs, interp="linear"):
    """Moves the sun through the film. (tick, hour): 0 sunrise, 6 noon, 12 sunset, 18 midnight."""
    return clip("bbs:curve", 0, int(pairs[-1][0]), 9, channels={"sun_rotation": keys(*pairs, interp=interp)})


def slash(name, tick, length, pos, size, yaw, turn, colour=0xFFFFFF, flip=1):
    """A sword arc: a flat crescent that sweeps by turn=(from, to) degrees, grows a little and fades."""
    def at(angle, k):
        return {"t": [0., 0., 0.], "s": [size[0] * k * flip, size[1] * k, 1.], "r": [0., 0., math.radians(angle)], "r2": [0., 0., 0.]}
    form = {"id": "bbs:billboard", "texture": "assets:textures/bbslive/slash.png", "billboard": False, "shading": False, "lighting": 0., "shaderShadow": False}
    solid, clear = rgb(colour), colour
    return {"id": name, "label": name, "enabled": True, "shadow": False, "form": form,
            "keyframes": {**{n: keys((0, float(v))) for n, v in zip("xyz", pos)}, **{n: keys((0, float(yaw))) for n in ("yaw", "bodyYaw", "headYaw")}},
            "properties": {"visible": keys((0, False), (tick, True), (tick + length, False), interp="constant", kind="boolean"),
                           "transform": keys((tick, at(turn[0], .85), "quart_out"), (tick + length, at(turn[1], 1.1)), kind="transform"),
                           "color": keys((tick, solid), (tick + length * .5, solid), (tick + length, clear), kind="color")}}


def light(name, pos, tracks=None, **form):
    """A light that exists only in the film (IRLights point light). Intensity 0.2 to 0.5 is plenty; 2 burns out."""
    return {"id": name, "label": name, "enabled": True, "shadow": False, "form": {"id": "irlite:point_light", **form},
            "keyframes": {n: keys((0, float(v))) for n, v in zip("xyz", pos)}, "properties": tracks or {}}


def look(cam, at):
    dx, dy, dz = (at[i] - cam[i] for i in range(3))
    return math.degrees(math.atan2(-dx, dz)) + 180, -math.degrees(math.atan2(dy, math.hypot(dx, dz)))


def impact(tick, layer, flash=.5, punch=18.0):
    """Two ticks of white, then the camera punches in and settles."""
    return [clip("cinematic:impact_frame", tick, 2, layer, flash_intensity=flash, punch_in_fov=0.0, shake_enabled=False, freeze_duration=0),
            clip("cinematic:impact_frame", tick, 9, layer + 1, flash_enabled=False, punch_in_fov=punch, shake_enabled=False, freeze_duration=0)]


def shot(tick, length, moves, fov, roll=((0, 0.),), interp="sine_inout"):
    """A camera shot. moves: (tick, camera position, point it looks at). BBS's camera yaw is Minecraft's plus 180."""
    ch = {n: [] for n in ("x", "y", "z", "yaw", "pitch")}
    last = None
    for t, cam, at in moves:
        yaw, pitch = look(cam, at)
        if last is not None:
            yaw = last + (yaw - last + 180) % 360 - 180      # never spin the long way round
        last = yaw
        for n, v in zip(ch, (*map(float, cam), yaw, pitch)):
            ch[n].append((t, v))
    c = clip("bbs:keyframe", tick, length, 0, **{n: keys(*v, interp=interp) for n, v in ch.items()})
    c.update(fov=keys(*((t, float(f)) for t, f in fov), interp=interp), roll=keys(*roll, interp=interp), distance=keys((0, 0.)))
    return c
