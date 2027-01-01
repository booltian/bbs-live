"""Builds the "BBS Test" copy of Minecraft 1.21.11 in Prism Launcher.

python setup.py "$env:APPDATA\\PrismLauncher\\instances\\BBS Test"   (PowerShell; close Prism Launcher first)
Every file comes from Modrinth, pinned to one version and checked against its SHA-512.
"""
import hashlib
import json
import sys
import urllib.request
from pathlib import Path

LOADER = "0.20.1"
FILES = {  # Modrinth version id -> folder
    "aBAd8A8F": "mods",         # Fabric API 0.141.7
    "rkdTcxoT": "mods",         # Sodium 0.8.14: the exact version Iris 1.10.8 asks for
    "ka9PDlsN": "mods",         # Iris 1.10.8
    "EwbK2XQL": "mods",         # BBS FS 2.7
    "cGCj7zGC": "mods",         # BBS Cinematic Addon 1.2.0
    "RN2uZMyZ": "mods",         # BBS POV Add-on 1.1.2 (beta)
    "MMLMh1rm": "mods",         # IRLights BBS Addon 1.1.8 (never the standalone IRLights: it clashes with BBS FS)
}
SHADER = ("complementary-reimagined", "r5.9.3")  # current when IRLights 1.1.8 came out; it patches the pack's code


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "mod-setup/1.0"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def api(path):
    return json.loads(get("https://api.modrinth.com/v2/" + path))


def save(version, folder):
    f = next((f for f in version["files"] if f["primary"]), version["files"][0])
    data = get(f["url"])
    if hashlib.sha512(data).hexdigest() != f["hashes"]["sha512"]:
        sys.exit(f"Checksum mismatch: {f['filename']}")
    folder.mkdir(parents=True, exist_ok=True)
    (folder / f["filename"]).write_bytes(data)
    print("ok", f["filename"], len(data) // 1024, "KB")


if len(sys.argv) < 2:
    sys.exit(__doc__)
root = Path(sys.argv[1])
if not root.parent.exists():
    sys.exit(f"{root.parent} is not there. Start Prism Launcher once, then close it and run this again.")
if (root / "instance.cfg").exists():      # written last: a setup that broke off can simply run again
    sys.exit(f"{root} already exists; nothing changed.")
game = root / "minecraft"
for vid, folder in FILES.items():
    save(api("version/" + vid), game / folder)
slug, number = SHADER
save(next(v for v in api(f"project/{slug}/version") if v["version_number"] == number), game / "shaderpacks")

(root / "mmc-pack.json").write_text(json.dumps({"formatVersion": 1, "components": [
    {"uid": "net.minecraft", "version": "1.21.11", "important": True},
    {"uid": "net.fabricmc.fabric-loader", "version": LOADER},
]}, indent=4))
(root / "instance.cfg").write_text(
    "[General]\nConfigVersion=1.3\nInstanceType=OneSix\nname=BBS Test\niconKey=default\n"
    "OverrideMemory=true\nMinMemAlloc=1024\nMaxMemAlloc=6144\n")
print("Done:", root)
