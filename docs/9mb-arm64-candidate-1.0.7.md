# 9 MB ARM64 candidate: Total Conquest 1.0.7

## Goal
Keep the small legacy client footprint (about 9 MB) while investigating whether it can run on modern ARM64-only Android devices. This is not a claim that a playable offline build has been produced.

## Candidate located
A Firecrawl-indexed AAPKS listing for package `com.gameloft.android.GAND.GloftTCMF` reports:
- Version: 1.0.7 (version code 10700)
- APK size: 9.15 MB
- ABI list: `arm64-v8a`, `armeabi`, `armeabi-v7a`, `x86`, `x86_64`
- SHA-256 reported by the listing: `7d35024460855c55586a8a2fcdf405030967fe683ce91f1d71732af4b09a6487`
- SHA-1 reported by the listing: `9e77ea8bfedce0b0cfbb424bc31edf558f4be4cf`

A separate HappyMod search result also lists version 1.0.7 at 9.15 MB and the same ABI set. These are third-party catalog claims, not independent verification of the APK bytes.

## Important distinction
The previously inspected 1.0.2 APK in this workspace had only 32-bit ARM and x86 native libraries and no `arm64-v8a` directory. That finding does not establish the ABI contents of 1.0.7. Do not copy native libraries from Kingdoms & Lords or from the 161 MB offline preservation build into the 1.0.2 package: native libraries are game/engine-specific and must match the JNI/native interfaces.

Android's 64-bit guidance says native libraries must be built from source for the target ABI; adding an ABI folder or renaming a 32-bit ELF does not create a valid 64-bit library. Reference: https://developer.android.com/google/play/requirements/64-bit

## Next validation gates
1. Obtain the exact 1.0.7 APK from a lawful, trusted source.
2. Verify its SHA-256 against the published value above, then inspect its manifest, package/version, signing certificate, ZIP integrity and native ELF headers.
3. Confirm that `lib/arm64-v8a` contains the game's required native libraries (not merely an unrelated library).
4. Compare the 1.0.7 DEX/resources/native components with the locally inspected 1.0.2 and the known-working Kingdoms & Lords reference.
5. Test install and launch on the Galaxy A53 / Android 16, then collect logcat for any failure.
6. Only if 1.0.7 lacks a needed compatible library should a rebuild/port be considered; that requires the relevant source code or a clean-room reimplementation of the required interface.

## Current status
- Candidate identified: yes, based on third-party catalog metadata.
- APK bytes independently acquired and verified: no.
- ARM64 ELF verified: no.
- APK rebuilt: no.
- Galaxy A53 runtime test: no.
- Offline gameplay verified: no.

Do not publish commercial APK/OBB files, extracted proprietary assets, or signing keys in this repository.
