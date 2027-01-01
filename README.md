# BBS Live

🌟 Like it? Starring the project helps more people find it!

[![Github Stars badge](https://img.shields.io/github/stars/booltian/bbs-live?logo=github&style=social)](https://github.com/booltian/bbs-live/) [![Github Issues badge](https://img.shields.io/github/issues/booltian/bbs-live?logo=github)](https://github.com/booltian/bbs-live/issues)

Make Minecraft films from files. You describe a scene in a short Python script (actors, poses, camera, lights, sound), and
BBS Live builds the set, plays the film and exports the video, while Minecraft runs with no window and no sound.

It drives [BBS FS](https://modrinth.com/mod/bbs-fs), the animation mod. Films made here are normal BBS films, so you can
open them in the BBS editor and carry on by hand.

![A sunrise over a pillager outpost, an allay flying free at night, a sword fight, the same fight in first person, and a flower for a pillager](media/demo.webp)

_All of it was filmed in the game with BBS Live, while the game had no window._

## 🎬 Films

Every pose, cut, light, sound and block is in the script. Turn the sound on.

### A day in the life of a pillager

https://github.com/user-attachments/assets/b08832bc-dc86-44cc-8824-98b866f1acb2

One minute, no fighting. He hears an allay in its cage all day, lets it go at night, and finds out in the morning whether it
comes back. Real Minecraft mobs, a sun that crosses the sky in one shot, and a tune played on note blocks. Its mountain takes
about two minutes to build. Script: [`watchman.py`](watchman.py)

### A sword fight

https://github.com/user-attachments/assets/bdc67c4e-e076-4314-b970-572e88a159e4

Twelve seconds, animated joint by joint, with hit-stops, sword arcs and camera shake. Script: [`ambush.py`](ambush.py)

### Through the hero's eyes

https://github.com/user-attachments/assets/5dbb36e2-2575-4ed7-a327-16df408077a8

The same place in first person, with the hand, hotbar and hearts. Script: [`eyes.py`](eyes.py)

## ✨ Features

- **Actors**: players with any skin (elbows and knees too) or real Minecraft mobs, posed joint by joint, with held items
- **Camera**: moves, cuts, zoom, roll, focus blur, shake, letterbox, speed lines, afterimages
- **First person**: the view through an actor's eyes, with the hand, hotbar and hearts
- **Light**: colored lights that exist only in the film, and the sun, moved smoothly through the day
- **Sound, music and particles**: any Minecraft command, on any tick; the game's sound goes into the video
- **The set**: built with commands before the film starts

It also fixes one bug: the BBS POV add-on loses the first-person hand when shaders are on. With BBS Live installed, it shows.

## 📸 Screenshots

| A sun you can move | Lights that exist only in the film |
|:---:|:---:|
| ![Sunrise behind a pillager outpost on a snowy peak above the clouds](media/watchman-dawn.jpg) | ![The allay is free, under northern lights](media/watchman-free.jpg) |
| **Real mobs that act** | **Cameras anywhere** |
| ![The pillager holds the flower the allay brought](media/watchman-gift.jpg) | ![The watchman looks down at the cage](media/watchman-ledge.jpg) |
| **Fights, joint by joint** | **First person** |
| ![Uppercut](media/uppercut.jpg) | ![Through the hero's eyes](media/eyes.jpg) |

## ⚙️ Install

### What you need

- Windows and Minecraft: Java Edition. The game copy may use up to 6 GB of memory
- [Prism Launcher](https://prismlauncher.org), installed for your user in its normal folder, signed in to your account. Let it download Java by itself
  (it does, unless you chose a Java of your own): BBS Live is built with that one
- [Python](https://www.python.org/downloads/) 3.10 or newer, on your PATH, with Pillow: `python -m pip install pillow`. Not the one from the Microsoft Store:
  Windows can hide the files it makes from Prism Launcher
- [FFmpeg](https://ffmpeg.org) on your PATH (BBS uses it to write videos). Just installed it? Close Prism Launcher and PowerShell, and open them again

BBS Live is made for one exact set of versions, which the setup script installs. It has been tested on one PC.

### Set up

Get BBS Live with **Code → Download ZIP** and unpack it into a folder that can stay where it is. The commands below are for PowerShell, in that folder.

**1. Make the game copy.** Close Prism Launcher first. This makes a separate Minecraft 1.21.11 called "BBS Test" and downloads the
mods from Modrinth. Your other copies are not touched. If a download breaks off, run it again.

```powershell
python setup.py "$env:APPDATA\PrismLauncher\instances\BBS Test"
```

**2. Start it once by hand.** Open "BBS Test" in Prism Launcher and create a creative world called `New World`. Use a fresh
world, never one you care about: the films replace blocks, remove mobs, change the time and turn off mob spawning.

**3. Make the shader pack for film lights.** In the world, press <kbd>0</kbd> to open BBS, then open its settings, the
lightbulb tab and **Shader Patcher**. Pick Complementary and the patch for it, press **Validate**, then **Patch**. Leave BBS,
press <kbd>O</kbd> and choose the pack ending in `_IRLights`. The game freezes for a few seconds the first time.

**4. Build BBS Live.** Close the game first. If you ever move the folder, do this step again.

```powershell
python live.py build
```

## 🎛️ Usage

Start the game. Prism Launcher shows its small "Please wait" window for a few seconds. The game itself shows none and leaves your mouse
alone. The command ends when the world is ready.

```powershell
python live.py start
```

Write one of the examples to a file, then run it. The last lines show where the video is.

```powershell
python ambush.py
python live.py run films/ambush.job
```

When you are done:

```powershell
python live.py stop
```

### Your first film

Save this as `first.py` next to `kit.py`. A player waves at the camera under a warm light, for three seconds.

```python
from kit import *

X, Y, Z = 0.5, 240, 0.5         # a stage in the sky, above the clouds

stage_steps = stage(X, Y + 5, Z, "time set midnight", "fill -8 239 -8 8 239 8 polished_deepslate")

up = dict(low_body=(0, 0, 0), left_arm=(0, 0, -6), head=(-5, 0, 0))
wave = poses((0, pose(right_arm=(0, 0, 6), **up)), (12, pose(right_arm=(165, 0, -5), **up)), (20, pose(right_arm=(165, 0, -40), **up)),
             (28, pose(right_arm=(165, 0, -5), **up)), (36, pose(right_arm=(165, 0, -40), **up)), (50, pose(right_arm=(0, 0, 6), **up)))

film = {
    "camera": [shot(0, 60, moves=[(0, (X + 3, Y + 1.4, Z + 4), (X, Y + 1.2, Z)), (60, (X + 1, Y + 1.6, Z + 3), (X, Y + 1.4, Z))], fov=[(0, 60), (60, 45)])],
    "replays": [
        actor("steve", person(), x=X, y=Y, z=Z, yaw=0, pose=wave, actions=[command(12, f"playsound minecraft:block.bell.use master @a {X} {Y} {Z}")]),
        light("warm", (X + 2, Y + 3, Z + 3), radius=14.0, intensity=0.4, color=rgb(0xFFB46B)),
    ],
}
save("first", film, stage_steps)
```

```powershell
python first.py
python live.py run films/first.job
```

20 ticks make one second. Yaw 0 looks south (+z). In a pose, +x swings a limb forward; on a mob it swings back.

## 🧱 The building blocks (`kit.py`)

| Block | What it makes |
|---|---|
| `actor`, with `person` or `mob` | a player with a skin, or a real mob, with an item, path and poses |
| `pose`, `poses`, `keys` | joint angles in degrees, and how things change over time |
| `shot`, `impact` | a camera shot; a white flash with a punch-in for hits |
| `first_person`, `pov` | an actor to look through, and the shot that does it |
| `light`, `sun`, `slash` | a film light; the time of day; a sword arc |
| `command` | any Minecraft command at a tick |
| `clip` | any other BBS camera clip, such as `cinematic:shake` |
| `stage`, `save` | the set, and the files `live.py` runs |

## 📋 Jobs

A job is a text file with one step per line. `save()` writes one for you, but you can write your own. Write full paths to files, and film names
without spaces.

| Step | What it does |
|---|---|
| `load <film> <file.json>` | save the file as a BBS film and open it. **Replaces a film of the same name** |
| `open <film>`, `dump <film> <file.json>` | open a film you already have; write a film to a file |
| `export` | export the open film as a video |
| `seek <tick>`, `shot <file.png>` | go to a tick; save that picture |
| `set <setting> <value>` | a BBS video setting for this session, such as `videoWidth 1920`, `videoHeight 1080` or `videoMotionBlur 2`. Your saved settings stay as they are |
| `cmd <command>` | run a Minecraft command |
| `close`, `wait <ticks>` | close the BBS screen; wait |
| `record <actor>`, `stop` | act as that actor (0 is the first), with the steps below |
| `key <name> <ticks>`, `tap <name>`, `turn <yaw> <pitch> <ticks>`, `look <yaw> <pitch>`, `slot <0-8>` | play the character: `forward`, `back`, `left`, `right`, `jump`, `sneak`, `sprint`, `attack`, `use` |
| `shaders on`/`off`, `pack <name>` | shaders |
| `show`, `hide`, `window <file.png>` | bring the game window back, hide it, or take a picture of all of it |

A job may take up to an hour. Export at 1280x720 without motion blur while you work. Full HD with motion blur took about eight times as long here.

## 💡 Things I learned

- **Quiet scenes**: alternate wide shots and close-ups, move the camera a little and slowly, and act with small head turns. A Minecraft face cannot change, so a pause does the work.
- **Music**: put every cut on a beat. In `watchman.py` one beat is 16 ticks.
- **Sound that vanishes**: Minecraft sends a sound only to players within 16 blocks. Move the player along with the camera (`tp`), as a spectator so nobody sees them.
- **Mobs**: a held item does not follow a posed arm. `watchman.py` uses a separate prop for the flower.
- **Appearing actors**: show or hide someone only on a cut, and have walkers already walking when the shot starts.
- **Hits**: show a clear wind-up, freeze both fighters for about 4 ticks on contact, then send the loser flying.
- **Flashes**: two ticks of white is enough.
- **Lights**: an intensity of 0.2 to 0.5 is plenty; 2 burns out. For a light that must reach fighters behind a sword arc, set `shadows=False`.
- **Sets**: clouds cut through anything near height 200. The examples stand at 230 or higher, and `watchman.py` uses the clouds as a sea.
- **Changing a set**: use `close` first. BBS puts back every block that changed while a film was open.

## ↩️ Undo what the examples change

They leave an arena in the sky around x 100, z 6, a mountain around x 406, z 408 with peaks around it, and your first film a
platform around x 0, z 0. They also leave you in spectator or creative mode. To put the world's rules back, run these in the game chat:

```
/gamerule advance_time true
/gamerule advance_weather true
/gamerule spawn_mobs true
```

## 📚 Learn BBS

- [The Ultimate Guide to BBS mod](https://www.youtube.com/watch?v=X7bTb7QI-V8), [How to animate in Minecraft](https://www.youtube.com/watch?v=5IcL8DbkA2Y) and [Fighting, pt. 1](https://www.youtube.com/watch?v=pS5iRFGyZXM) by McHorse, who made BBS
- [BBS FS, a version for creating animations](https://www.youtube.com/watch?v=yY5uE3PVd5Y) by McHorse
- [Guide To BBS Mod](https://www.youtube.com/watch?v=IVzgFtnM6WU) by SEasYOS
- [Easiest way to make a fight scene](https://www.youtube.com/watch?v=32bbkmBFlN8) by Ch. Pro Gaming

Made by others with BBS, not with this tool (their titles or descriptions say so):

- [ASH, official trailer](https://www.youtube.com/watch?v=wu7KfsYlTyk), a crime series by Harvin Navarin, made with BBS FS and IRLights
- [Love In Paradise](https://www.youtube.com/watch?v=immDBXh7lrw), a scene from EPIC: The Musical by KatOnline
- [VERITY, behind the scenes](https://www.youtube.com/watch?v=_orOsTpj-G4) by Mob +
- [Before I Met You](https://www.youtube.com/watch?v=_juurb0Az8M), a remix of a short film by Lui
- [PILLAGER ATTACK!](https://www.youtube.com/watch?v=FzIJ-OgWb10), a short film by FieryPERSN
- [BBS FSPaint cinematic showcase](https://www.youtube.com/watch?v=rcmECw36XAo) by mandarinov1

## Credits

BBS Live only drives these mods. None of their files are in this repo; the setup script downloads them from their Modrinth pages.

- [BBS FS](https://modrinth.com/mod/bbs-fs) by Wemppy, based on [BBS mod](https://modrinth.com/mod/bbs-mod) by McHorse
- [BBS Cinematic Addon](https://modrinth.com/mod/bbs-cinematic-addon) by SG7997, [BBS POV Add-on](https://modrinth.com/mod/bbs-pov-add-on) by Glaxium and
  [IRLights BBS Addon](https://modrinth.com/mod/irlights-bbs-addon) by qualet
- [Iris](https://modrinth.com/mod/iris) by coderbot and IMS, [Sodium](https://modrinth.com/mod/sodium) by jellysquid3, [Fabric API](https://modrinth.com/mod/fabric-api) by FabricMC and
  [Complementary Reimagined](https://modrinth.com/shader/complementary-reimagined) by EminGT

The zombie skin is made on your PC from your own copy of the game. The sword arc picture was made for this project.

BBS Live was made with an AI, Claude.

BBS Live is under the [MIT license](LICENSE). It is not made or approved by Mojang, Microsoft or the makers of these mods.
