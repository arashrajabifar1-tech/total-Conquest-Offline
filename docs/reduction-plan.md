# Total Conquest — size-reduction plan

**Status: binary audit and two real APK repacks complete; signing and runtime validation pending.** The publicly listed 2.1.5a offline APK was downloaded and inspected: 161,077,293 bytes (161.08 MB decimal / 153.54 MiB). The main data container is 128,995,042 bytes, stored inside the APK without outer ZIP compression.

See [the measured binary audit](actual-apk-audit-2.1.5a.md) and the [30–40 MB target feasibility report](30-40mb-target-analysis.md).

## What the 31.3 MB client means

The archive lists the original online client APK at 31.3 MB and the offline-patched APK at 161.1 MB. The same archive states that the stock app stops at a server connection error because the original servers are gone. The offline build bundles the resources it needs. Therefore, the smaller original client is not a playable offline substitute.

## Measured component budget

| Component | Measured compressed size | Decision |
|---|---:|---|
| Main dlc_0.zip | 52.55 MiB | Core models, textures, shaders, data and Main.swf; preserve |
| Android android_dlc_1.zip | 27.60 MiB | Android environment assets; preserve for a playable build |
| sounds_0.zip | 16.75 MiB | 525 .mpc audio files; already compressed/stored |
| CJK font packs | ~13.68 MiB | Optional candidate for English-only experiment; fallback unverified |
| ARM32 native libraries | 9.37 MiB | Removable only in a 64-bit ARM build |
| Arabic DLC | 2.29 MiB | Optional only if Arabic assets are not required |
| Intro videos | ~3.24 MiB | Windows/legacy/MP4 variants; only conservative WMV removal is selected |

## Published profiles

The repacker in tools/tc_lite_repack.py supports three profiles:

1. **conservative** — keep every game resource; no device-specific removals.
2. **galaxy-a53** — remove ARM32 native libraries and the Windows WMV intro. Actual unsigned repack: 149.56 MB (ZIP CRC check passed). This keeps sounds, fonts, languages, Android resources, textures and game data.
3. **a53-experimental-minimal** — additionally remove the sound pack, four CJK font packs, Arabic DLC and all intro videos. Actual unsigned repack: 113.47 MB (ZIP CRC check passed; gameplay untested). The game may be silent, have missing text/resources, or fail. This is an untested experiment, not a release-quality playable build.

Commands:

~~~bash
python tools/tc_lite_repack.py original.apk TotalConquest-a53-unsigned.apk --profile galaxy-a53 --report report.json
python tools/tc_lite_repack.py original.apk TotalConquest-a53-experimental-unsigned.apk --profile a53-experimental-minimal --report report.json
~~~

The output is unsigned. Use zipalign and apksigner from Android SDK build-tools. A newly signed APK cannot update an installation signed by a different key.

## Why 30–40 MB cannot preserve the complete offline game

Even the destructive budget that also removes the Android-specific DLC is about 84.56 MB. That pack contains Android environment models and textures and removing it risks broken visuals. To shrink that scenario to 40 MB, approximately 44.6 MB more would have to be cut from the 55.1 MB compressed main DLC. This means deleting about 81% of the core resource pack. A 30 MB target would mean removing almost all of it.

The nested resource packs are already compressed. The 525 .mpc sound files are stored as-is in the inner ZIP. Repacking the outer APK or applying a second generic compressor cannot deliver a 75% reduction. Texture transcoding or resizing might save space, but the game engine's accepted texture formats, atlases, UV references and lightmaps have not been reverse-engineered or tested. Converting them blindly would risk broken rendering.

The honest boundary is: an original small installer with separately supplied data may exist, but the **complete all-in-one offline game** cannot be reduced to 30–40 MB using safe packaging-only changes.

## Tests and release gate

The current synthetic unit-test suite passes 6/6 cases for the concatenated AMZ container and resource filtering. The two actual repacked APKs also passed a full ZIP CRC check and AMZ fragment enumeration. These checks prove container integrity only; they do not prove the proprietary game still works. The outputs are unsigned and have not been installed.

Before describing any experimental APK as playable, test on Galaxy A53 / Android 16:
- Install, cold launch and create/load city.
- Inspect environment textures and lighting.
- Build and upgrade buildings.
- Train troops and enter a battle.
- Save, force-stop and relaunch.
- Repeat key flows with airplane mode enabled.
- For the experimental trim, verify whether missing sounds/fonts cause fatal loader errors.

The public repo contains tools and documentation only. It does not distribute the commercial game binary, extracted proprietary assets or signing keys.
