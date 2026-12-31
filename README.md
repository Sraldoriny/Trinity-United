# Trinity United · 8 km

Build one 8 × 8 km city in Trinity United, Whitewater United or Flatwater, or connect four cities across Viridian United in SimCity (2013).

**Release candidate 3.1** · Windows · EA app · Cities of Tomorrow required · Single-player only

<p align="center">
  <a href="https://github.com/Sraldoriny/Trinity-United/releases/download/v1.0.0-rc.3.1/Trinity-United-8km-RC3.1.zip"><img src="download.svg" width="460" alt="Download Trinity United RC3.1 for Windows as a ZIP"></a>
</p>

**[Download RC3.1 directly](https://github.com/Sraldoriny/Trinity-United/releases/download/v1.0.0-rc.3.1/Trinity-United-8km-RC3.1.zip)** · 70.6 MB · [Release notes](https://github.com/Sraldoriny/Trinity-United/releases/tag/v1.0.0-rc.3.1)

Right-click the downloaded ZIP and choose **Extract All**. Open **README.html** for the illustrated guide. GitHub’s automatic source archives are for developers.

> This project is not endorsed by or affiliated with EA or its licensors.

## RC3.1 startup fix

RC3.1 fixes a startup conflict that could bring back the shared limits for landmarks and houses of worship, prevent bulldozing regional highways, or interrupt power, water and sewage along highways and bridges. The maps, road tools, MegaTower changes and OpenSCP R12 runtime stay the same.

**Upgrading from RC3**

Already using the official RC3 installer? Back up your saves, close SimCity and extract RC3.1 into a new folder. Run its Install.cmd as administrator with your usual game path. You can keep your RC3 cities. Use only the RC3.1 uninstaller from now on.

## See Trinity United in action

[![Watch Trinity United gameplay on YouTube](https://i.ytimg.com/vi/MgLwKzhiyjs/hqdefault.jpg)](https://www.youtube.com/watch?v=MgLwKzhiyjs)

[▶ Watch the 8 × 8 km city feature tour on YouTube](https://www.youtube.com/watch?v=MgLwKzhiyjs)

> [!IMPORTANT]
> Back up `Documents\SimCity\Games` before installing. Keep regular cities closed while the 8 km mod is active. The archive contains the OpenSCP R12 runtime, which loads inside SimCity. Use a clean game installation or official RC3 without other mods or a replacement `d3d9.dll`.

## Install in five steps

1. **Prepare the game.** For a first install, remove older mods such as RC2 and open unmodified SimCity in Single-player once, then quit. Official RC3 users can upgrade directly.
2. **Find your game folder.** In your EA app library, open SimCity’s properties. Under **Install location**, select **Open folder**.

   ![EA app showing the SimCity install location and Open folder button](EA-install-location.png)

   Your path may differ from the example. In File Explorer, look for the **SimCity** and **SimCityData** folders side by side. Press **Ctrl + L** to highlight the full path in the address bar, then **Ctrl + C** to copy it.

   ![File Explorer showing the selected SimCity installation path](File-Explorer.png)

   Copy the path from your own PC. The screenshot shows `D:\Gamez\SimCity` as an example.

3. **Run the installer.** Right-click `Install.cmd` and choose **Run as administrator**. Approve the Windows prompt. When the terminal asks for **Game folder**, press **Ctrl + V** to paste the path you copied, then press **Enter**. Wait for **PASS** or **RC3.1 installed and verified**.
4. **Check the mod.** Launch SimCity normally from EA. At the Single-player menu, skip Resume and press **Alt + Tab**. Run `Check runtime.cmd` as administrator and paste the same path. Wait for **two PASS messages** confirming all 14 mod files, four packages and backups match and OpenSCP R12 is active. If either is missing, quit before opening a city.
5. **Choose a city.** For a new city, choose **Play → Create Game** and select a region. Claim one city. For a first run, try **Flatwater → Test Harbor**.


## What’s new in RC3

**Three more regions** join Trinity United. Choose Whitewater United for a river valley, Flatwater for a flat building site with water, or Viridian United for four connected 8 × 8 km cities. Switch corners in Region View. Viridian starts with 22 highway exits and a simplified network of 789 segments per city. Road and rail elevations have been adjusted at crossings and borders.

**Highways and exits** now include the regional-style Trinity Highway and a large placeable interchange. Turn the mouse wheel to rotate it in 30° steps without zooming. Placement clears trees under the ramps. Extend the short arm with an ordinary street and connect highways to the other two ends. Newly placed exits use three removable internal roads so you can bulldoze and rebuild on the same spot.

**Road and rail editing** lets you bulldoze highway and regional rail sections inside the city. The roads menu has fewer empty tools, and Trains uses a single track tool. Build and remove tracks, place passenger stations and carry power, water and sewage across highway bridges. Keep at least one route out of town.

**Larger cities** get faster freight deliveries and longer worker searches alongside RC2’s extended camera, long-distance utilities, one-way roads, ramps, roundabouts, pedestrian paths and waterway tools.

**More landmarks and MegaTowers** can share a city. RC3 raises the shared limits and supports more than eight towers, including Elite bases. Original building information, demolition and floor rules stay in place. Individual unlocks and uniqueness rules can still apply. The counter ceiling of 999,999 doesn’t guarantee the game can handle that many buildings.

**A leaner setup** keeps the OpenSCP R12 map runtime. The experimental Great Works and extra crash add-on are excluded. Setup backs up three script packages in AppData and SimCity_Game.package in SimCityData before applying changes to your local files. These settings affect all offline cities. Keep the .Trinity-RC3.original and .Trinity-RC3.1.original files beside the originals.

## Before playing

Use the Windows EA app version of SimCity (2013) with Cities of Tomorrow in offline single-player. Back up your cities, uninstall RC2 with its own uninstaller and start a fresh region if coming from RC2. Existing saves keep their old networks and may retain invisible roads from earlier tests. Avoid loading regular cities or experimental Great Works saves with RC3 active.

Large cities can still slow down or crash. ControlNet coverage may fall short over long distances. RC3 was playtested on the development PC. A second-PC test is still welcome.


## Restore or repair

Keep the extracted folder. Run all CMD files as administrator under the Windows account you play with. If EA restores a supported stock package, close SimCity and run Install.cmd again. If setup reports an unknown version, keep your backups and report the exact message.

To return to normal cities, quit and run RC3.1’s Uninstall.cmd as administrator. It removes the matching mod files and restores all four packages. Keep the mod installed to play 8 km cities.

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

SHA-256 for Trinity-United-8km-RC3.1.zip

~~~text
2e0676c6d1c5555277898c6be67868f5dfa2cbcb6321833d3debeaa76b243056
~~~

[Developer notes](BUILD.md)
