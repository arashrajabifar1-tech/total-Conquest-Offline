# Total Conquest small-build recheck — 2027-01-01

## Result

The previously reported 9.15 MB / 1.0.7 / ARM64 candidate is **not verified**. Treat the old catalog snippet as stale or mismatched until the exact APK bytes are acquired and checked. No 1.0.7 APK has been independently obtained in this workspace, and no 9 MB build is currently certified as ARM64 or playable on the Galaxy A53.

## What current sources actually show

1. The live AAPKS Total Conquest page now identifies package \`com.gameloft.android.ANMP.GloftKIHM\`, version \`2.1.2m\` (21233), size 32.9 MB, and describes 32-bit ARM/x86 native code. Its all-versions page shows one version. This is not the legacy \`com.gameloft.android.GAND.GloftTCMF\` package or a 9 MB 1.0.7 build.
2. Aptoide's package lookup returned no listing/version history for \`com.gameloft.android.GAND.GloftTCMF\`. Its generic Total Conquest search surfaced the other package (\`ANMP.GloftKIHM\`), not the old \`GAND\` package.
3. A Spaces.im file titled “Total Conquest 1.0.7 Mod (Rus)” is listed at 9.2 MB, but its own description calls it a Java port and a mod with unlimited crowns. The author says it was tested on Android 4.2.2 and crashed after 1–2 minutes in that test. This is not evidence of an official Gameloft native ARM64 build.
4. A 4PDA collection titled “Java ports of games on Android” lists these separate Total Conquest APK candidates:
   - \`Total_Conquest_320x480(v1.0.0).apk\` — 5.43 MB
   - \`Total_Conquest_480x800(v1.0.0).apk\` — 8.03 MB
   - \`Total_Conquest_480x800(v1.1.0).apk\` — 8.09 MB
   - \`Total_Conquest_Free(v1.0.2).apk\` — 8.75 MB

   These are community Java-port builds, not verified original Android APKs. The 480x800 v1.1.0 and Free v1.0.2 attachment URLs are linked below. The binary download could not be completed from this workspace, so their bytes, package IDs, signatures, and runtime behaviour remain unchecked.

## Download links discovered (not mirror-hosted by this repository)

- 4PDA collection post: https://4pda.to/forum/index.php?showtopic=984789&st=2480
- 4PDA 480x800 v1.1.0 (listed 8.09 MB): https://4pda.to/forum/dl/post/19111053/Total_Conquest_480x800%28v1.1.0%29.apk
- 4PDA Free v1.0.2 (listed 8.75 MB): https://4pda.to/forum/dl/post/19111054/Total_Conquest_Free%28v1.0.2%29.apk
- Spaces.im 1.0.7 Mod (Rus), listed 9.2 MB: https://spaces.im/files/view/75660189/?Link_id=590723&Scp=54226098

## Static audit of the locally available reference APKs

The included \`tools/audit_apk_candidate.py\` was run against the local Total Conquest 1.0.2 and Kingdoms & Lords 2.0.2 APKs. It validates ZIP CRCs, hashes the file, enumerates native \`.so\` entries, and reports ELF class/machine/PT_LOAD alignment. It does not install or execute an APK, decode the binary manifest, or verify the signing certificate.

| File | Size | ZIP CRC | ABI folders | Native result |
|---|---:|---|---|---|
| Total Conquest 1.0.2 | 9,173,592 bytes | Pass | armeabi, armeabi-v7a, x86 | ARM/x86 ELF32 only; no arm64-v8a |
| Kingdoms & Lords 2.0.2 | 10,320,871 bytes | Pass | arm64-v8a, armeabi, armeabi-v7a, x86, x86_64 | arm64-v8a library is ELF64 AArch64; LOAD alignment 0x10000 |

SHA-256 values from these exact local files:

- Total Conquest 1.0.2: \`903f49382c20e38cb259b745f95820ab63a7f3f14fc04c72483ace936210ebc7\`
- Kingdoms & Lords 2.0.2: \`9e0db92e3240b3fdddd014cba3dc64e7dcb3c645e0c7dcb8f0f8318fa50e903b\`

Do not copy \`libKLMFnativeU.so\` from Kingdoms & Lords into Total Conquest: matching architecture does not make unrelated game-native interfaces compatible.

## Engineering status and next gates

- Started: a dependency-free APK ZIP/ELF audit utility, tested successfully on both local reference APKs.
- Not done: obtaining the 8–9 MB Java-port APK bytes; independent package/signature/hash analysis; installing or running it on Android 16; validating offline gameplay.
- Next: obtain one exact 4PDA Java-port APK file, audit it before installation, inspect its manifest and DEX/native layout, then test on the A53. Prefer the 480x800 build for the phone's display; keep the Free 8.75 MB build as a comparison candidate.
- Do not add the commercial game APK or proprietary game assets to this repository. Store only original audit tooling, reports, hashes, and source links unless redistribution rights are established.

## Decision

The 1.0.7 ARM64 claim is withdrawn pending binary verification. The small Java-port APKs are now the most promising compact candidates to inspect, but they are not yet validated as a playable replacement.
