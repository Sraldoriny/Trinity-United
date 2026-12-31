"""Stage a runnable installer from verified RC3 inputs. Does not touch the live game."""
import shutil,json,hashlib
from pathlib import Path
payload=Path("out/Payload")
release=Path("out/Installer")
files=json.loads(Path("RC3-files.json").read_text())["files"]
for key,h in files.items():
    f=payload/key.replace(chr(92),"/")
    if hashlib.sha256(f.read_bytes()).hexdigest()!=h:
        raise ValueError(f"Unexpected RC3 data in {f}")
if release.exists():
    raise FileExistsError("Move the previous out/Installer before staging again.")
for key in files:
    name=key.replace(chr(92),"/")
    dst=release/"Setup/Payload"/name
    dst.parent.mkdir(exist_ok=True,parents=True)
    shutil.copyfile(payload/name,dst)
for name in ["Manage.ps1","OpenSCP-LICENSE.txt"]:
    shutil.copyfile(name,release/"Setup"/name)
for name in ["Install.cmd","Check runtime.cmd","Uninstall.cmd","README.md","File-Explorer.png","EA-install-location.png"]:
    shutil.copyfile(name,release/name)
print("Local installer staged in out/Installer")
