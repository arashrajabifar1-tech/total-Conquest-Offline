# Can the complete offline build fit in 30–40 MB?

**Finding: not with the current complete 2.1.5a offline data set.** The measured package is 161,077,293 bytes. A deliberately destructive trim built to about 113.47 MB, and removing the Android-specific asset pack as well only budgets about 84.6 MB. Reaching 30–40 MB would require removing most of the main game data, not just optional packaging overhead.

## Why the 31.3 MB number is misleading

The archive's [Total Conquest page](https://archive.notaspider.dev/details/total-conquest-offline) lists two distinct files:

- The **original client APK** is listed as 31.3 MB.
- The **2.1.5a offline-patched APK** is listed as 161.1 MB.

The same page says the stock app stops at "Unable to connect to the server" because the original servers are gone, while the offline-patched build embeds its data and needs about 500 MB free during first-launch extraction. Therefore the 31.3 MB original client is not an equivalent small offline build.

The archive describes the patched version as a community preservation build and names Gameloft as the game's copyright holder. This repository keeps its own tooling and analysis only; it does not rehost the game binary or extracted assets.

## Measured package

- Source file: TotalConquest-2.1.5a-offline.apk
- Size: 161,077,293 bytes (161.08 MB decimal / 153.54 MiB)
- SHA-256: 366edcfde0e1851311cc71132b5fff8c04614e4dcf01c691ae0706d274f62ba8
- Outer APK entries: 672
- assets/tc_data.amz: 128,995,042 bytes; stored without outer ZIP compression
- AMZ structure: 118 concatenated one-entry ZIP fragments, 61 logical resource names
- Main dlc_0.zip: about 55.10 MB of fragment bytes (52.55 MiB)
- Android android_dlc_1.zip: about 28.94 MB of fragment bytes (27.60 MiB)
- Sound sounds_0.zip: about 17.57 MB of fragment bytes (16.75 MiB); contains 525 .mpc files that are already stored in the inner ZIP

The main and Android resource packs are already compressed internally. The sound files are already compressed Musepack assets, so simply applying ZIP compression again is not a meaningful size strategy.

## Actual repack results

Both profiles below were run against the measured original APK using the published repacker code. The output ZIPs passed Python's full ZIP CRC test (ZipFile.testzip() returned None), and the retained AMZ fragments were successfully enumerated.

| Variant | Actual output size | SHA-256 | Container validation |
|---|---:|---|---|
| Conservative Galaxy A53 | 149,563,600 bytes (149.56 MB) | 1f9a80ced48383e99af73cda6c90e50a477de7daf0dc506a9085c240dddc3455 | ZIP CRC clean; 117 AMZ fragments |
| Experimental minimal A53 | 113,470,997 bytes (113.47 MB) | 4ee1ad729fd6a73ccacd329098dfa6e0984618e3e8900693a42aba72e779a092 | ZIP CRC clean; 95 AMZ fragments |

These files are **unsigned**. No APK alignment/signing tools were installed in the isolated build environment, so zipalign/apksigner could not be run. Neither output has been installed or gameplay-tested on a phone. The build results are recorded for verification; the game binaries themselves are not committed to this repository or rehosted as public release assets.

## Size budget and what was removed

| Variant | Removed components | Actual / estimated APK |
|---|---|---:|
| Original offline build | Nothing | 161.08 MB |
| Conservative Galaxy A53 | ARM32 native libraries + Windows WMV intro | **149.56 MB actual** |
| Experimental minimal A53 | ARM32 + all intro videos + sound pack + CJK fonts + Arabic DLC | **113.47 MB actual** |
| Destructive estimate | Everything above + Android-specific DLC | ~84.56 MB |

The experimental minimal profile is intentionally aggressive. It removes sound assets, Chinese/Japanese/Korean fonts, Arabic-specific game resources, and every intro video. The game may be silent, display missing text/assets, or fail to start. It is not declared playable.

Removing android_dlc_1.zip lowers the estimate to 84.56 MB, but that pack contains Android environment textures and models. Removing it risks broken scenes, textures, and lighting.

## Why 30–40 MB would damage the game

Even after the destructive experiment, a 40 MB target requires another roughly 44.6 MB to be removed. The core dlc_0.zip pack itself is only about 55.1 MB compressed and contains 2,986 resources: models, textures, shaders, animation-related assets, data and Main.swf. A 40 MB target would therefore require deleting about 81% of this core pack. A 30 MB target would require deleting almost all of it.

That is no longer routine APK optimization. It would produce a partial or broken game unless the game engine, asset references, and replacement resources were substantially reworked.

## Published build profiles

The repository tool supports:

### Conservative Galaxy A53 profile

~~~bash
python tools/tc_lite_repack.py original.apk TotalConquest-a53-unsigned.apk --profile galaxy-a53 --report report.json
~~~

Removes ARM32 native libraries and the Windows WMV intro only. Actual output from the measured APK: 149.56 MB. This preserves game sounds, fonts, languages, Android assets, textures, animations and the main game data.

### Experimental minimum-size profile

~~~bash
python tools/tc_lite_repack.py original.apk TotalConquest-a53-experimental-unsigned.apk --profile a53-experimental-minimal --report report.json
~~~

Also removes sounds_0.zip, the four CJK font packs, android_dlc_arabic1.zip, and all three intro videos. Actual output from the measured APK: 113.47 MB. It is an experiment only and has not been installed or gameplay-tested.

Both profiles produce an unsigned APK. Use Android SDK zipalign and apksigner before installation. A locally signed build will not update an installation signed with a different key; back up any save data first.

## Validation still required

A real build must be aligned, signed and tested on the target phone. At minimum: install, cold launch, load the city, view environment textures, build/upgrade, train troops, enter a battle, save/relaunch, and repeat with airplane mode enabled. The aggressive profile must also be checked for missing-audio and missing-font errors.

No final signed APK is attached or claimed as publicly released by this repository. Only original tooling, tests and measured findings are published. The proprietary game APK and its assets remain outside the public repository.
