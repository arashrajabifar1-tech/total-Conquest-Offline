# Total Conquest — size-reduction plan

**Status: binary audit completed; runtime validation pending.** The public standard offline 2.1.5a APK was downloaded and inspected. Its measured size is 161,077,293 bytes (153.54 MiB), and `assets/tc_data.amz` is 123.02 MiB. See [the measured APK audit](actual-apk-audit-2.1.5a.md).

## Evidence-based findings

| Component | Measured size | Assessment |
|---|---:|---|
| `dlc_0.zip` core resources | 53.69 MiB | Required game models, textures and data; preserve |
| `android_dlc_1.zip` | 27.71 MiB | Android-specific resources; preserve |
| `sounds_0.zip` | 16.99 MiB | 525 `.mpc` files; already stored in inner ZIP; do not blindly transcode |
| CJK font packs | ~13.8 MiB | Potential English-only reduction; references/fallback not verified |
| ARM32 native libraries | ~9.37 MiB | Removable in an ARM64-only Galaxy A53 variant if runtime test passes |
| WMV intro variant | ~1.66 MiB | Windows format; conservative Android candidate |
| 3GP and MP4 intro variants | ~1.89 MiB combined | Keep until Android runtime path is confirmed |
| Locale strings | ~1.24 MiB | 30 locale entries; optional-language stripping needs loader verification |

## Implemented conservative repacker

`tools/tc_lite_repack.py` now:
- Validates the concatenated one-entry ZIP fragments inside `assets/tc_data.amz`.
- Removes ARM32 native libraries for the `galaxy-a53` profile.
- Removes the Windows WMV intro variant for that profile.
- Preserves core game data, Android assets, sounds, fonts, animations, textures and locale strings.
- Removes stale APK signature files and emits an unsigned APK plus a JSON report.

Example:
```bash
python tools/tc_lite_repack.py TotalConquest-2.1.5a-offline.apk TotalConquest-2.1.5a-a53-lite-unsigned.apk --profile galaxy-a53 --report build-report.json
```

Then zipalign and sign using Android SDK build-tools. See the full audit for commands and signing caveats.

## Next optimization experiments

1. **CJK fonts:** inspect `LoadingData.xml`, font configuration and runtime fallback; if English-only is confirmed, build a separate experimental profile removing Chinese/Japanese/Korean font packs and matching locale strings.
2. **Textures:** identify large TGA atlases and test reduced-resolution variants one at a time. Do not downscale lightmaps/atlases without checking UVs and visual quality.
3. **Audio:** inspect sound manifests and codec support before considering removal or transcoding. Current `.mpc` files are already stored in the inner archive.
4. **Animations/models:** preserve until references and resource lookup behavior are understood.

## Why this will not become a 4 MB APK

Space Codet Pinball's 31.2 MB to 4.33 MB reduction was a different asset/profile problem. Total Conquest's offline build embeds more than 123 MiB of game data, including thousands of models/textures, Android-specific assets, and hundreds of sound files. Removing only optional packaging overhead cannot bring the complete offline game down to 4 MB without removing or replacing most of the game. A tiny installer with separately downloaded assets would not be a fully offline, all-in-one APK.

## Validation still required

- Run repacker tests.
- Build the ARM64 Lite APK from the exact source APK.
- zipalign, sign and verify.
- Install on Galaxy A53 / Android 16.
- Test cold launch, city loading, construction, upgrades, troop training, combat, save/relaunch and airplane mode.
- Compare output size and crash/logcat behavior against the untouched original.

The public repository contains original analysis code and documentation only, not the commercial APK or extracted proprietary assets.
