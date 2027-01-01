# Actual binary audit — Total Conquest Offline 2.1.5a

**Status:** read-only inspection of the publicly listed standard offline APK completed. The source archive reports 161.1 MB. The measured file was 161,077,293 bytes (153.54 MiB). The APK was inspected, but it has not been installed or gameplay-tested. See [30–40 MB target analysis](30-40mb-target-analysis.md) for the exact trimming budget.

## Integrity and outer APK

- File: TotalConquest-2.1.5a-offline.apk
- Size: 161,077,293 bytes (161.08 MB decimal / 153.54 MiB)
- SHA-256: 366edcfde0e1851311cc71132b5fff8c04614e4dcf01c691ae0706d274f62ba8
- ZIP entries: 672
- Main game data: assets/tc_data.amz, 128,995,042 bytes, stored without outer ZIP compression
- AMZ structure: 118 concatenated one-entry ZIP fragments representing 61 logical resources
- Native libraries: both arm64-v8a and armeabi-v7a
- Compressed ARM32 native payload: 9,826,617 bytes (9.37 MiB). A 64-bit-only variant is a possible Galaxy A53 candidate, not a universal build.

## Major resources inside tc_data.amz

| Resource | Approximate compressed size | Notes |
|---|---:|---|
| dlc_0.zip | 52.55 MiB | 2,986 core entries: models, textures, shaders, animation-related data and Main.swf |
| android_dlc_1.zip | 27.60 MiB | 102 Android-specific entries, including environment textures and models |
| sounds_0.zip | 16.75 MiB | 525 .mpc audio entries, already stored inside the inner ZIP |
| grobold.ttf | 5.07 MiB | Main/branding font candidate; preserve |
| wqyzenhei.zip | 6.15 MiB | CJK font pack candidate |
| WenQuanGeZenHeiMono.zip | 4.94 MiB | CJK font pack candidate |
| rodinbokutohprodb.zip | 1.86 MiB | Japanese font candidate |
| jejugothic.zip | 0.73 MiB | Korean font candidate |
| android_dlc_arabic1.zip | 2.29 MiB | Arabic-specific assets |
| TC_GL_logo_sound_v8_B.wmv | 1.55 MiB | Windows intro-video variant |
| TC_GL_logo_sound_v8_B.3gp | 0.94 MiB | Legacy/mobile intro-video variant |
| TC_GL_logo_sound_v8_B.mp4 | 0.75 MiB | MP4 intro-video variant |
| strings.zip | 1.22 MiB | 30 locale string entries |

The sound pack contains 525 Musepack-style .mpc files and is already stored inside its inner ZIP. Blindly recompressing these sounds will not materially reduce their size. Transcoding them is unsafe unless codec support and sound manifests are verified.

## Actual size budgets

These values were calculated from the actual compressed fragment sizes and APK native-library entries. The two repacker profiles were also run against the actual source APK; exact unsigned output sizes and hashes are recorded in docs/30-40mb-target-analysis.md. Alignment/signing would shift the final value.

| Profile | What is removed | Estimated APK |
|---|---|---:|
| Original offline | Nothing | 161.08 MB |
| Conservative Galaxy A53 | ARM32 libraries + WMV intro | 149.56 MB actual |
| Experimental minimum A53 | ARM32 + all intro videos + sounds + CJK fonts + Arabic DLC | 113.47 MB actual |
| Destructive experiment | Above + Android-specific DLC | 84.56 MB |

Even the destructive experiment is more than twice the requested 30–40 MB range. The 84.56 MB scenario removes Android-specific environment textures/models and is not recommended as a playable build. To reach 40 MB after that, another ~44.6 MB would need to be cut from the 55.1 MB compressed core dlc_0.zip pack; that is about 81% of the core game resources.

## Repacker profiles

The repository tool validates the AMZ fragments, preserves the leading non-ZIP header and inter-fragment bytes, and removes only explicitly selected resources.

Conservative Galaxy A53:
~~~bash
python tools/tc_lite_repack.py original.apk TotalConquest-a53-unsigned.apk --profile galaxy-a53 --report report.json
~~~

Experimental minimum-size:
~~~bash
python tools/tc_lite_repack.py original.apk TotalConquest-a53-experimental-unsigned.apk --profile a53-experimental-minimal --report report.json
~~~

The experimental profile removes sounds_0.zip, the four CJK font packs, android_dlc_arabic1.zip, and all three intro-video resources. It may result in missing audio, missing text, or startup/gameplay failure. It has not been installed or verified.

Before installation, use Android SDK build-tools:
~~~bash
zipalign -f -v 4 input-unsigned.apk output-aligned.apk
apksigner sign --ks YOUR_TEST_KEYSTORE.jks --out output-signed.apk output-aligned.apk
apksigner verify --verbose output-signed.apk
~~~

A new signing key means Android will not install the result as an in-place update over an APK signed by a different key. Back up save data before uninstalling/reinstalling.

## What remains unverified

- A real repack output's final aligned/signed size.
- APK installation and launch on Galaxy A53 / Android 16.
- City loading, environment textures, construction, upgrades, troop training, battle, save/relaunch and airplane-mode behavior.
- Whether the experimental profile can start or progress without sound/font/Arabic resources.

The original APK and extracted proprietary assets are not stored in this public repository. The two actual repack outputs were generated in an isolated temporary build workspace and passed ZIP CRC checks, but remain unsigned and have not been installed/gameplay-tested. Only original tooling, synthetic tests and analysis notes are published.
