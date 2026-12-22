# Trinity United · 8 km

Build across Cape Trinity as **one continuous 8 × 8 km city** in SimCity (2013). RC2 includes one-way roads, ramps, roundabouts, pedestrian paths, extended zoom, resource maps and adjustments for long-distance utilities and commuting.

**Private playtest** · Windows · EA app · Cities of Tomorrow required · Single-player only

## Get RC2

**[Download the RC2 installer ZIP](Trinity-United-8km-RC2-Guide.zip)** — 24.5 MB

If GitHub opens a file preview, choose **Download raw file**. Extract the installer ZIP with **Extract All** and keep the extracted files together. The folder contains an illustrated `README.html`, a map and a testing checklist.

> [!IMPORTANT]
> Back up `Documents\SimCity\Games` before installing. Keep regular cities closed while the 8 km mod is active. The archive contains the OpenSCP R12 runtime, which loads inside SimCity. Use a clean game installation without other mods or a replacement `d3d9.dll`.

## Install in five steps

1. **Prepare the game.** If RC1 is installed, remove it with its own uninstaller first. Open unmodified SimCity in Single-player once, then quit completely.
2. **Find your game folder.** In your EA app library, open SimCity’s properties. Under **Install location**, select **Open folder**.

   ![EA app showing the SimCity install location and Open folder button](EA-install-location.png)

   Your path may differ from the example. In File Explorer, look for the **SimCity** and **SimCityData** folders side by side. Press **Ctrl + L**, then **Ctrl + C** to copy the address.

3. **Run the installer.** Right-click `Install.cmd` and choose **Run as administrator**. Approve the Windows prompt. At **Game folder**, press **Ctrl + V**, then **Enter**. Wait for **PASS** or **Already installed and verified**.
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

## Credits and verification

OpenSCP R12 and map tools by Fluffy_CX. The road package combines Project Akar, Akar Roads Set, UDoN 1.9, Pedestrian Path, and Coastline and Waterways. See `Setup/Credits.txt` and `Setup/OpenSCP-LICENSE.txt` in the ZIP. Keep this bundle private while redistribution permissions remain unverified.

The ZIP’s SHA-256 checksum is `92524d549fda6c2f2543e5e5b98bea8959bf476c620d7141e3fbc579502495b0`.
