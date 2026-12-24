# Trinity United · 8 km

Build across Cape Trinity as **one continuous 8 × 8 km city** in SimCity (2013). RC2 includes one-way roads, ramps, roundabouts, pedestrian paths, extended zoom, resource maps and adjustments for long-distance utilities and commuting.

**Release candidate 2** · Windows · EA app · Cities of Tomorrow required · Single-player only

<p align="center">
  <a href="https://github.com/Sraldoriny/Trinity-United/releases/download/v1.0.0-rc.2/Trinity-United-8km-RC2-Guide.zip"><img src="download.svg" width="460" alt="Download Trinity United RC2 for Windows as a ZIP"></a>
</p>

**[Download RC2 directly](https://github.com/Sraldoriny/Trinity-United/releases/download/v1.0.0-rc.2/Trinity-United-8km-RC2-Guide.zip)** · 24.5 MB · [Release notes](https://github.com/Sraldoriny/Trinity-United/releases/tag/v1.0.0-rc.2)

Right-click the downloaded ZIP and choose **Extract All**. Open **README.html** for the illustrated guide. GitHub’s automatic source archives are for developers.

> This project is not endorsed by or affiliated with EA or its licensors.

## See Trinity United in action

[![Watch Trinity United gameplay on YouTube](https://i.ytimg.com/vi/MgLwKzhiyjs/hqdefault.jpg)](https://www.youtube.com/watch?v=MgLwKzhiyjs)

[▶ Watch the 8 × 8 km city feature tour on YouTube](https://www.youtube.com/watch?v=MgLwKzhiyjs)

> [!IMPORTANT]
> Back up `Documents\SimCity\Games` before installing. Keep regular cities closed while the 8 km mod is active. The archive contains the OpenSCP R12 runtime, which loads inside SimCity. Use a clean game installation without other mods or a replacement `d3d9.dll`.

## Install in five steps

1. **Prepare the game.** If RC1 is installed, remove it with its own uninstaller first. Open unmodified SimCity in Single-player once, then quit completely.
2. **Find your game folder.** In your EA app library, open SimCity’s properties. Under **Install location**, select **Open folder**.

   ![EA app showing the SimCity install location and Open folder button](EA-install-location.png)

   Your path may differ from the example. In File Explorer, look for the **SimCity** and **SimCityData** folders side by side. Press **Ctrl + L** to highlight the full path in the address bar, then **Ctrl + C** to copy it.

   ![File Explorer showing the selected SimCity installation path](File-Explorer.png)

   Copy the path from your own PC. The screenshot shows `D:\Gamez\SimCity` as an example.

3. **Run the installer.** Right-click `Install.cmd` and choose **Run as administrator**. Approve the Windows prompt. When the terminal asks for **Game folder**, press **Ctrl + V** to paste the path you copied, then press **Enter**. Wait for **PASS** or **Already installed and verified**.
4. **Check the mod.** Launch SimCity normally from EA. At the Single-player menu, skip Resume and press **Alt + Tab**. Run `Check runtime.cmd` as administrator and paste the same path. Wait for **two PASS messages** confirming all eight files match and OpenSCP R12 is active. If either is missing, quit before opening a city.
5. **Start fresh.** Choose **Play → Create Game → Trinity United**. Name your region and claim **Trinity Bay**. There should be just one site.

## What to test

- [ ] Zone along roads across an old city boundary and check that buildings grow.
- [ ] Try a one-way loop, then check traffic and utility service across a highway.
- [ ] Compare the water, wind, oil and ore maps with the city’s actual production.
- [ ] Save, quit, reopen the same region and check roads, buildings and zoning.

**Known limits** — The ninth MegaTower was refused in testing. ControlNet shading may still end near the Academy. This build uses Utilities 05 and excludes the later Coverage 06 experiment.

## Return to regular cities

Close SimCity. Run `Uninstall.cmd` as administrator and paste the same game folder. Reinstall RC2 before opening an 8 km save. If setup reports a conflict or a different game build, stop and check `Setup/Details.txt`.

## Build from source

See [BUILD.md](BUILD.md) for the map builder, overlay tools, installer layout and required external inputs.

## Credits

Map integration, testing and installer by Sraldoriny. Original game by Maxis and Electronic Arts. The merged road package adapts the five community mods listed below. Additional icon and artwork credit goes to Banwashere (Ban).

- [OpenSCP R12 runtime and map tools](https://github.com/Fluffy-SC2013/fluffy-open-scp) — Fluffy_CX and the OpenSCP contributors
- [Project Akar 2.0 and Akar Roads Set 1.0.5](https://community.simtropolis.com/files/file/29715-project-akar-ui-enhancement/) — Yayie and the Project Akar team
- [UniDirectional Networks (UDoN) 1.9](https://community.simtropolis.com/files/file/29585-offline-only-mod-unidirectional-networks-udon/) — xoxide and contributors
- [Pedestrian Paths 2.0B](https://community.simtropolis.com/files/file/29473-offline-only-mod-%E2%80%9Cpedestrian-paths%E2%80%9D/) — xoxide and contributors
- [Coastline & Waterways Tools](https://community.simtropolis.com/files/file/29591-offline-only-mod-%E2%80%9Ccoastline-waterways-tools%E2%80%9D/) — xoxide and contributors

## Disclaimer

Trinity United is a free, unofficial, non-commercial mod for SimCity (2013). This project is not endorsed by or affiliated with EA or its licensors.

SimCity and Cities of Tomorrow belong to their respective owners. Third-party creators retain their rights. The MIT license in Setup/OpenSCP-LICENSE.txt covers OpenSCP. No blanket license is granted for the bundle.

Use this experimental build in offline single-player only. Back up your saves first. The runtime can cause crashes or conflicts. Use at your own risk.

Rights holders can request review or removal through [GitHub Issues](https://github.com/Sraldoriny/Trinity-United/issues). Identify the file and link to the original work. Keep personal information out of public reports.

## Verify the download

SHA-256 for `Trinity-United-8km-RC2-Guide.zip`

```text
7a8a78fdc3531fe4c9ea2653f5c19075d7a27f8c48e2f67f09eb59967856288e
```
