"""Drives the "BBS Test" copy of Minecraft without the screen. Example films: watchman.py, ambush.py and eyes.py, made with kit.py.

python live.py build            compile the add-on (the game must be closed)
python live.py start [world]    install the add-on, start the game hidden and wait for the world
python live.py run <file.job>   run a job (steps: see README.md) and print the result
python live.py stop             save and close the game
"""
import os, shutil, subprocess, sys, time, zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
PRISM = Path(os.environ["APPDATA"]) / "PrismLauncher"
GAME = PRISM / "instances/BBS Test/minecraft"
JAVAC = PRISM / "java/java-runtime-delta/bin/javac.exe"
LAUNCHER = Path(os.environ["LOCALAPPDATA"]) / "Programs/PrismLauncher/prismlauncher.exe"
TEXTURES = GAME / "config/bbs/assets/textures/bbslive"
JAR, INBOX, OUT = HERE / "bbs-live.jar", HERE / "inbox", HERE / "out"


def build():
    if not JAVAC.exists():
        sys.exit(f"Java is missing: {JAVAC}\nLet Prism Launcher download it: turn that on in its settings, under Java, then start BBS Test once by hand.")
    jars = list((GAME / ".fabric/remappedJars").rglob("client-intermediary.jar"))[:1]
    if not jars:
        sys.exit("Start BBS Test once by hand first: Fabric makes a file then that this needs.")
    classes = HERE / "build"
    shutil.rmtree(classes, ignore_errors=True)
    classes.mkdir()
    jars += (GAME / "mods").glob("*.jar")
    jars += (GAME / ".fabric/processedMods").glob("*.jar")
    for part in ("net/fabricmc", "org/joml", "org/lwjgl", "com/mojang", "com/google/code/gson"):
        jars += (PRISM / "libraries" / part).rglob("*.jar")
    args = classes / "javac.args"      # Windows cuts off a command line of this length on some PCs
    args.write_text('-cp "' + os.pathsep.join(j.as_posix() for j in jars) + '"', encoding="utf8")
    subprocess.run([JAVAC, "-proc:none", "-nowarn", "--release", "21", "-d", classes, f"@{args}", *(HERE / "src").rglob("*.java")], check=True)
    with zipfile.ZipFile(JAR, "w") as z:
        for f in (HERE / "src").glob("*.json"):
            z.write(f, f.name)
        z.writestr("dir.txt", str(HERE))
        for c in classes.rglob("*.class"):
            z.write(c, c.relative_to(classes).as_posix())
    print("built", JAR)


def zombie_skin():
    """Minecraft's zombie texture has no left arm and leg of its own (the game mirrors them); a player model needs them."""
    from PIL import Image
    jar = next((PRISM / "libraries/com/mojang/minecraft/1.21.11").glob("*client*.jar"))
    with zipfile.ZipFile(jar) as z, z.open("assets/minecraft/textures/entity/zombie/zombie.png") as f:
        skin = Image.open(f).convert("RGBA")
    skin.paste(skin.crop((40, 16, 56, 32)), (32, 48))
    skin.paste(skin.crop((0, 16, 16, 32)), (16, 48))
    skin.save(TEXTURES / "zombie.png")


def running():
    """The game keeps this file open, and Windows deletes no open file."""
    try:
        (HERE / "running").unlink(missing_ok=True)
        return False
    except PermissionError:
        return True


def run(text, timeout=3600, starting=False):      # a minute of film in Full HD with motion blur can take 20 minutes
    if not starting and not running():
        sys.exit("the game is not running: python live.py start")
    INBOX.mkdir(exist_ok=True)
    OUT.mkdir(exist_ok=True)
    name = str(time.time_ns())
    tmp = INBOX / (name + ".tmp")
    tmp.write_text(text, encoding="utf8")
    tmp.rename(INBOX / (name + ".job"))
    result, end = OUT / (name + ".result"), time.time() + timeout
    crashes = set((GAME / "crash-reports").glob("*.txt"))
    while not result.exists():
        crash = set((GAME / "crash-reports").glob("*.txt")) - crashes
        alive = running()
        starting = starting and not alive
        closed = not alive and not starting and not result.exists()
        if crash or closed or time.time() > end:
            (INBOX / (name + ".job")).unlink(missing_ok=True)
            sys.exit(f"the game crashed: {crash.pop()}" if crash else "the game was closed" if closed else "no answer from the game, it may still be running hidden: python live.py stop")
        time.sleep(0.2)
    state, _, log = result.read_text(encoding="utf8").partition("\n")
    result.unlink()
    print(log + state)
    return state == "done"


def main():
    what = sys.argv[1] if len(sys.argv) > 1 else ""
    if what == "build":
        build()
    elif what == "start":
        world = sys.argv[2] if len(sys.argv) > 2 else "New World"
        if running():
            sys.exit("the game is running already")
        shutil.copy2(JAR, GAME / "mods" / JAR.name)
        shutil.copytree(HERE / "art", TEXTURES, dirs_exist_ok=True)
        zombie_skin()
        (HERE / "hide").touch()       # last: after a start that failed, a game you open yourself must not hide
        subprocess.Popen([LAUNCHER, "--launch", "BBS Test", "--world", world], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        sys.exit(not run("world\nwait 40", 240, starting=True))
    elif what == "run" and len(sys.argv) > 2:
        sys.exit(not run(Path(sys.argv[2]).read_text(encoding="utf8")))
    elif what == "stop":
        sys.exit(not run("quit", 30))
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
