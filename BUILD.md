# RC3.1 developer notes

Players should use the [Windows ZIP](https://github.com/Sraldoriny/Trinity-United/releases/download/v1.0.0-rc.3.1/Trinity-United-8km-RC3.1.zip) and its illustrated guide.

The executable installer source is Manage.ps1. The three CMD launchers expect it in Setup. The installer checks the EA files, backs up four packages and applies the expansion delta plus eight records from the verified Roads02 and Counts payloads. Manage.ps1 pins the extra package hashes and DBPF offsets. RC3.1 shares the RC3 receipt for direct upgrades. RC3-files.json records all 14 mod hashes plus the before and after expansion hashes. The game and full expansion scripts are excluded.

## Stage a matching local installer

1. On Windows with Python 3.11 or newer, extract the release and copy its Setup/Payload to out/Payload.
2. Run python stage.py from this directory. The script checks the hashes and stages the installer in out/Installer. Use the release ZIP for the illustrated guide.
3. To rebuild the transport and quota packages separately, set SIMCITY_ROOT to the matching EA folder with SimCityUserData/EcoGame populated. Supply the intermediate RC2 Plus road package in inputs/001_TrinityUnited_Roads02.package and run python rc3.py before staging. The intermediate input has SHA-256 669720673f80540af0dd1ff97791a8b8c596130510b9abb5858943a6609e14b5. This development input is separate from the public RC2 release.

The map compiler, overlays.py, audit.py and inputs.json describe the original RC2 pipeline. They cannot regenerate all RC3 maps or the merged intermediate road pack. The full source archive alone cannot produce a playable release. The [RC2 tag](https://github.com/Sraldoriny/Trinity-United/tree/v1.0.0-rc.2) preserves the matching original instructions and installer.
