# 9 MB ARM64 candidate: Total Conquest 1.0.7 — RECHECK REQUIRED

**Status as of 2027-01-01: unverified lead; previous ARM64 claim withdrawn pending APK bytes.**

An earlier indexed AAPKS snippet appeared to report package \`com.gameloft.android.GAND.GloftTCMF\`, version 1.0.7, 9.15 MB, ARM64 plus other ABIs, and SHA-256 \`7d35024460855c55586a8a2fcdf405030967fe683ce91f1d71732af4b09a6487\`. Those details have not been reproduced from the live listing or from an APK file and must not be treated as facts about a verified binary.

The current AAPKS listing is a different package: \`com.gameloft.android.ANMP.GloftKIHM\`, version 2.1.2m, 32.9 MB, with 32-bit ARM/x86 native code. Its live version history lists one upload. Aptoide does not return the old GAND package. A small 9.2 MB Spaces.im listing is a modified Java port, not verified stock Gameloft ARM64. A 4PDA Java-port archive lists smaller builds at 5.43 MB, 8.03 MB, 8.09 MB and 8.75 MB; they are now the best compact candidates to inspect, but no APK bytes have been acquired here.

See the corrected evidence and direct source links in [9mb-candidate-recheck-2027-01-01.md](9mb-candidate-recheck-2027-01-01.md). The static audit helper is [audit_apk_candidate.py](../tools/audit_apk_candidate.py).

Do not copy native libraries from Kingdoms & Lords. The game-native interfaces are different.

## Verification gate

- Exact APK bytes acquired: no
- SHA-256 verified: no
- Manifest/package/version verified: no
- Signing certificate verified: no
- ARM64 ELF for the game verified: no
- Galaxy A53 / Android 16 launch tested: no
- Offline gameplay tested: no

No playable 1.0.7 ARM64 build is claimed or published.
