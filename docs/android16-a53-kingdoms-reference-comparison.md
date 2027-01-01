# Galaxy A53 / Android 16 — Kingdoms Lords reference comparison

Date: 2027-01-01

## Decision

Do not copy `libKLMFnativeU.so` from Kingdoms Lords into Total Conquest. They are different games and expose different native interfaces. A library with a matching filename or architecture is not a compatible replacement.

The supplied Total Conquest 1.0.2 APK is not the right base for a self-contained offline revival: it contains only 32-bit `armeabi`, `armeabi-v7a`, and `x86` native libraries, and it is the stock client rather than the later community offline-preservation build. Its uploaded ZIP contains only that APK.

The existing project research identifies Total Conquest 2.1.5a offline as the better base: it includes both `arm64-v8a` and `armeabi-v7a`, and embeds the offline game data. Its archive-published SHA-256 is `366edcfde0e1851311cc71132b5fff8c04614e4dcf01c691ae0706d274f62ba8`. That file was not available in the current local workspace, so this is a base-selection recommendation, not a tested build.

## Direct binary observations

- Kingdoms Lords 2.0.2: `lib/arm64-v8a/libKLMFnativeU.so` is ELF64 AArch64. Its `PT_LOAD` alignment values are `0x10000` (64 KiB).
- Total Conquest 1.0.2: `lib/armeabi-v7a/libnativeU.so` and `libgenerator.so` are ELF32 ARM. Their `PT_LOAD` alignment values are `0x1000` (4 KiB).
- Total Conquest 1.0.2 has no `arm64-v8a` folder. This does not by itself prove it cannot run: Android can run 32-bit ARM apps on devices whose firmware exposes the 32-bit ABI. The actual A53 ABI list must be read from the phone.
- The 16 KiB page-size requirement is for 64-bit native libraries on 16 KiB-page devices. The supplied Total Conquest 1.0.2 APK has no 64-bit library to check. Do not claim the 32-bit 4 KiB alignment is the cause of the launch failure.

## What must be tested next

1. Obtain the exact 2.1.5a offline APK from the archive page and verify its SHA-256 before installation.
2. Inspect its manifest, ABI folders, ELF load alignment, signing certificate, and archive CRC.
3. On the Galaxy A53, record `getprop ro.product.cpu.abilist`, `getconf PAGE_SIZE`, and `dumpsys package <package>`.
4. Install the exact offline build as a clean test only after backing up any save data. Capture `logcat` from cold start.
5. Test first launch, city load, local save/relaunch, construction, training, battle, and airplane mode.

## Runtime test limitation

This workspace has no Android SDK emulator, ADB connection, or Galaxy A53 device session. ZIP/ELF static checks are not an emulator test and cannot establish that the game launches. No playable APK is generated or claimed by this audit.
