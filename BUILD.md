# Building Trinity United RC2

Players can use the [Windows installer](https://github.com/Sraldoriny/Trinity-United/releases/download/v1.0.0-rc.2/Trinity-United-8km-RC2-Guide.zip). The command files in this checkout are installer source. Run them only after staging the installer.

## Required inputs

- Windows, Rust with Cargo (edition 2024), Python 3.11 or newer and Node.js. Leave Python assertions enabled.
- An installed English-language EA copy of SimCity (2013) with Cities of Tomorrow, unmodified game packages and single-player scripts revision 287520926. Start Single-player once, then quit.
- A sibling checkout of [OpenSCP](https://github.com/Fluffy-SC2013/fluffy-open-scp) named `scp`. This build targets the native 8K R12 API, contract `openscp.native-8k/2026-12-14-r12`. The workspace must expose the three crates listed in Cargo.toml and the corresponding `crates/sc-map/src/native_8k/d3d9.dll`. The exact upstream commit was not recorded. Newer releases may have different APIs. The runtime binary is an external input.
- For the overlay step, obtain the five original road mods from the links in the README. Place the five extracted package files directly in `inputs/` using the exact names under `roads` in inputs.json. Use the high-resolution Akar package. Leave the game scripts supplied with third-party mods out of this folder.

## Build from the repository root

Set the game folder to the directory containing SimCity and SimCityData. For example, in PowerShell

```powershell
$env:SIMCITY_ROOT = 'C:\Program Files\EA Games\SimCity'
cargo run --locked
python audit.py
python overlays.py
python stage.py
```

Stop if any command fails. Use a fresh checkout for a repeat build. These steps write to the working directory. They do not install into the game.

1. The Rust builder reads local game data and assembles the single city, transport routes, resource fields, artwork, map selector and runtime configuration.
2. The audit checks the generated JavaScript, terrain, water depth and routes. It requires the external runtime to match the builder receipt.
3. The Python overlay builder merges road inputs and applies the camera, service, worker and tower settings. It checks all eight output files against RC2 using SHA-256. A mismatch indicates incompatible inputs or a changed build.
4. The staging script puts the installer in `out/Installer` and includes the Markdown guide. The published ZIP also has illustrated documentation and a map checklist. This process verifies the mod payload, not a byte-identical ZIP.

The original game, OpenSCP runtime and community road mods are separate inputs. Keep local inputs, generated packages and saves out of commits. The included OpenSCP license applies to OpenSCP only.
