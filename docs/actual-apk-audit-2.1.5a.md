# Actual binary audit — Total Conquest Offline 2.1.5a

**Status:** read-only inspection of the publicly listed standard offline APK completed. The source archive reports 161.1 MB. The downloaded file was 161,077,293 bytes (153.54 MiB). This audit does not claim the APK was installed or gameplay-tested.

## Integrity and outer APK

- Downloaded file: `TotalConquest-2.1.5a-offline.apk`
- Size: 161,077,293 bytes (153.54 MiB)
- SHA-256: `366edcfde0e1851311cc71132b5fff8c04614e4dcf01c691ae0706d274f62ba8`
- ZIP entries: 672
- Main game data: `assets/tc_data.amz`, 128,995,042 bytes (123.02 MiB)
- Native libraries: both `arm64-v8a` and `armeabi-v7a`; combined native payload about 19.17 MiB.
- ARM32 (`armeabi-v7a`) payload: about 9.37 MiB compressed. A 64-bit-only variant is a plausible Galaxy A53 candidate because the APK also contains ARM64 libraries. This is not a universal build.

## Inside tc_data.amz

The AMZ file is a concatenation of 118 one-entry ZIP fragments representing 61 logical resources. The fragments can be enumerated and reassembled by filename. Important logical resources:

| Resource | Approximate packed size | Notes |
|---|---:|---|
| `dlc_0.zip` | 53.69 MiB | 2,986 core entries; contains game models, textures, Main.swf and data tables |
| `android_dlc_1.zip` | 27.71 MiB | 102 Android-specific entries; includes large TGA environment textures |
| `sounds_0.zip` | 16.99 MiB | 525 audio entries; mostly `.mpc`, stored in the inner ZIP |
| `grobold.ttf` | 8.51 MiB | Main/branding font candidate; do not remove without font-reference testing |
| `wqyzenhei.zip` | 6.21 MiB | CJK font pack candidate |
| `WenQuanGeZenHeiMono.zip` | 4.97 MiB | CJK font pack candidate |
| `rodinbokutohprodb.zip` | 1.86 MiB | Japanese font candidate |
| `TC_GL_logo_sound_v8_B.wmv` | 1.66 MiB | Windows intro-video variant |
| `TC_GL_logo_sound_v8_B.3gp` | 1.13 MiB | Legacy/mobile intro-video variant; keep pending runtime check |
| `TC_GL_logo_sound_v8_B.mp4` | 0.76 MiB | MP4 intro-video variant |
| `strings.zip` | 1.24 MiB | 30 locale string entries |
| `jejugothic.zip` | 0.74 MiB | Korean font candidate |
| `android_dlc_arabic1.zip` | 2.30 MiB | Arabic-specific game resources; preserve |
| `PalatinoSansArabic-Bold.zip` | 0.11 MiB | Arabic font; preserve |
| `Quark-Bold.zip` | 0.02 MiB | Small font; preserve pending references |

The sound pack contains 525 Musepack-style `.mpc` files and is already stored inside its inner ZIP. Blindly recompressing the outer APK will not materially reduce these sounds. Transcoding audio is not safe unless the game engine's supported codecs and sound manifest are verified.

## Evidence-ranked reduction candidates

### Conservative first build

1. Remove `lib/armeabi-v7a/` for the Galaxy A53 64-bit-only build: estimated 9.37 MiB saved.
2. Remove only the Windows `.wmv` intro variant: estimated 1.66 MiB saved.
3. Keep MP4 and 3GP until Android runtime references are established.
4. Keep all fonts, strings, sounds, animation/model files and textures.

Expected gross reduction before outer-ZIP effects: about 11.0 MiB. From the measured 161,077,293-byte source, that suggests a first-pass output around 149.5 MB decimal (about 142.6 MiB), subject to exact APK repacking overhead. This is intentionally conservative, not a dramatic reduction.

### Aggressive candidates — not enabled by default

- CJK fonts (`wqyzenhei`, `WenQuanGeZenHeiMono`, `rodinbokutohprodb`, `jejugothic`) total roughly 13.8 MiB. They may be removable for an English-only build, but font fallback and locale references have not yet been proven. Do not delete them until the loader/manifests and in-game text are tested.
- `strings.zip` contains 30 locale files (about 1.24 MiB). Removing non-target locales may save some space, but exact English locale identity and fallback behavior must be checked first.
- Large TGA textures in `android_dlc_1.zip` include several 5.33 MiB source images. Downscaling could save more, but can visibly reduce quality and may break atlases/UVs or lighting maps. Not part of the conservative build.
- The audio pack is 16.99 MiB. Removing sounds or converting `.mpc` assets without updating and validating the engine sound tables risks silent scenes or crashes.

## Build tool

`tools/tc_lite_repack.py` builds an **unsigned** experimental APK from a locally supplied original:
```bash
python tools/tc_lite_repack.py TotalConquest-2.1.5a-offline.apk TotalConquest-2.1.5a-a53-lite-unsigned.apk --profile galaxy-a53 --report build-report.json
```

The `galaxy-a53` profile removes ARM32 native libraries and the Windows WMV intro variant. It does not touch core assets, animations, sound, fonts, locale strings or textures. The script validates the concatenated ZIP fragments before rewriting, preserves the non-ZIP AMZ header/index and any inter-fragment bytes, and refuses overlapping or malformed fragments.

Before installation, use Android SDK build-tools:
```bash
zipalign -f -v 4 TotalConquest-2.1.5a-a53-lite-unsigned.apk TotalConquest-2.1.5a-a53-lite-aligned.apk
apksigner sign --ks YOUR_TEST_KEYSTORE.jks --out TotalConquest-2.1.5a-a53-lite.apk TotalConquest-2.1.5a-a53-lite-aligned.apk
apksigner verify --verbose TotalConquest-2.1.5a-a53-lite.apk
```

A new signing key means Android will not install it as an in-place update over an APK signed by a different key. Back up game data before uninstalling/reinstalling.

## What remains unverified

- APK installation and launch on the Galaxy A53 / Android 16.
- Game startup, city loading, construction, upgrades, troop training, battle, save/relaunch and airplane-mode behavior.
- Whether any additional CJK font, language, animation, sound or texture can be removed safely.
- Actual final output size after rebuilding and signing.

The original APK is not stored in this public repository. Only analysis notes and original tooling are committed.
