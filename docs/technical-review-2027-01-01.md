# Technical Review — Total Conquest Offline
**Review date:** 2027-01-01  
**Repository:** https://github.com/arashrajabifar1-tech/total-Conquest-Offline  
**Scope:** Public repository inspection and public-source research. No original or modified APK/OBB was available for binary analysis or runtime testing.

## Executive summary

A third-party offline-patched build of Total Conquest 2.1.5a is already listed by the GooglyBlox Archive. The listing describes a 161.1 MB standard build and a 161.0 MB unlimited-resources build. It says first launch unpacks game data and recommends about 500 MB free storage. This is an unofficial preservation build, not a build produced or verified by this repository.

The repository currently contains research documentation and a read-only archive inventory utility. It does not contain an Android application project, game source, APK, OBB, offline game engine, or reproducible APK build pipeline. Therefore no new installable offline edition has been created by this repository yet.

The immediate practical opportunity is to inspect the existing offline build and compare it with a clean 2.1.5a APK, then identify safe size reductions. A complete, faithful original game under 20 MB is not a realistic target based on the available package sizes. A small installer with separate local game data may be possible, but it does not reduce the total game data required.

## 1. Repository audit

Before this review document was added, the default branch main contained five files:

- .gitignore
- README.md
- docs/offline-feasibility.md
- tests/test_apk_audit.py
- tools/apk_audit.py

There is no Android Gradle project, manifest, Kotlin/Java source, native source, asset directory, APK, OBB, CI workflow, or release artifact in the repository.

### Current analyzer capabilities

tools/apk_audit.py is read-only and uses Python's standard library. It currently reports:

- File size and SHA-256
- ZIP-compatible archive entry count and aggregate compression ratio
- File-extension counts
- Names of DEX and native-library entries
- Likely asset paths
- Thirty largest archive entries
- URL-like host strings found by a heuristic scan

The current test module has two synthetic tests: one checks a small ZIP inventory and URL host detection; the other checks that a non-ZIP input is reported. These tests do not establish that a real Total Conquest APK installs, launches, works offline, or can be optimized safely.

### Gaps to address before it can be called an APK auditor

1. Android binary XML is not decoded, so package/version, min/target SDK, permissions, components, and declared ABIs are not reported.
2. APK signing identity and certificate fingerprints are not verified.
3. Native libraries are identified by filename only; ELF architecture and dependencies are not parsed.
4. URL scanning is heuristic. It can miss obfuscated, encrypted, dynamically assembled, or native-code endpoints.
5. There is no parser for Gameloft .amz data packs or other proprietary containers.
6. There is no asset dependency map, duplicate-resource analysis, or safe-removal recommendation.
7. There is no device/emulator integration, installation test, logcat collection, airplane-mode test, or persistent-save test.
8. A missing input file can raise at path.stat() before the current archive-error handling; input validation should be added.
9. Tests do not cover malformed ZIPs, large archives, encrypted entries, unsupported compression methods, multiple APK splits, or malformed filenames.

Recommended low-dependency approach: keep the Python standard-library inventory as the core, then add optional adapters for Android SDK tools such as aapt2/apkanalyzer, apksigner, and optional decompilation tools. Optional tools should never be mandatory for a basic inventory.

## 2. Public-source findings

### Original Android release

Public archive listings identify the package as com.gameloft.android.ANMP.GloftKIHM, with version 2.1.5a as the last listed release. AppBrain reports an APK size of 29.87 MB, a last update in January 2021, and removal from Google Play on 2023-03-29. APK4Fun lists ARM64 and ARMv7 variants and a download size of about 29.87 MB.

Sources:
- https://www.appbrain.com/app/total-conquest/com.gameloft.android.ANMP.GloftKIHM
- https://www.apk4fun.com/apk/207/

### Existing unofficial offline build

The GooglyBlox Archive listing describes:

- Standard offline-patched 2.1.5a: 161.1 MB
- Unlimited-resources 2.1.5a: 161.0 MB
- The unlimited variant lists Token, Gold, Food, and Ambrosia as unlimited.
- The listing says first launch unpacks data and recommends about 500 MB free storage.
- The listing says the original app must be uninstalled first because the patched builds have a different signing identity.
- The listing describes CPU-controlled bases for multiplayer-style raids.
- The listing says Legions, Conquest, leagues, leaderboards, events, friends, chat, Facebook sign-in, and Google sign-in do not work.

These are claims made by the archive maintainer. This repository has not downloaded, verified, installed, or independently tested those APKs. Do not treat the listing as a security certification.

Source:
- https://archive.notaspider.dev/details/total-conquest-offline

### Large CDN data archive

A separate archive page reports 57 captured files totaling 6.10 GB, including Android data packs for multiple historical versions and device builds, plus promotional/configuration and development data. The archive explicitly says this is not a playable game: it contains assets, not the app or servers. This 6.10 GB figure is therefore not the required install size for one current game build.

Source:
- https://archive.notaspider.dev/details/total-conquest-cdn

## 3. Size assessment

The available listings give these reference points:

| Item | Listed size | Meaning |
|---|---:|---|
| Original 2.1.5a APK | ~29.87–31.3 MB | App package, not proof that all data is included |
| Existing offline-patched APK | ~161.0–161.1 MB | Unofficial patched package listing |
| First-launch free-space advice | ~500 MB | Archive maintainer's installation guidance |
| Multi-version CDN capture | 6.10 GB | Many data packs/versions; not one install |

The listed offline build is about 5.1–5.4 times the size of the listed original APK, depending on which public original-APK size figure is used. That strongly suggests offline preservation requires additional local content and/or patch data.

A sub-20-MB installer could theoretically be created by separating code from local asset packs, but the complete offline package would still need the assets. Recompressing an APK file externally is unlikely to produce a major reduction because APK entries are already compressed. Meaningful reductions require inspecting the actual assets and confirming dependencies before removing, downscaling, or transcoding anything.

Potential safe optimization candidates, subject to evidence:
- Remove unused ABI variants only after verifying the target device and all native dependencies.
- Remove duplicate or unused language/density resources only after runtime testing.
- Recompress textures/audio with quality and loading tests.
- Exclude content for unrelated devices/build variants only if the game does not reference it.
- Keep mandatory offline assets locally available; do not replace them with server downloads if the goal is fully offline operation.

No specific MB saving can responsibly be promised before comparing the actual APK and data files.

## 4. Offline behavior assessment

The public offline-build listing suggests that a playable preservation build exists with server-dependent social and competitive services removed or simulated. However, the actual implementation is unknown until its APK is inspected and executed.

A proper verification matrix must test:
1. Cold start with airplane mode enabled.
2. Tutorial and initial profile creation.
3. City load and construction.
4. Resource production and spending.
5. Troop training and upgrades.
6. Campaign and raid/battle flow.
7. Rewards and timers.
8. Save, force-stop, relaunch, and persistence.
9. Reboot and repeat offline launch.
10. Online-to-offline transition, if any feature still contacts a remote endpoint.

Record logcat and classify every failure as missing content, API/authentication, TLS/network, storage, compatibility, or crash. A static URL scan alone cannot prove offline behavior.

## 5. Security and distribution

- Do not commit commercial APK/OBB files, extracted proprietary assets, signing keys, tokens, or private account data to this public repository.
- Keep audit reports scrubbed of secrets and personal data.
- The listed offline APKs are unofficial and have a different signing identity from the original according to the archive page. Back up saves before replacing an existing install.
- A published SHA-256 is useful for file identity/integrity comparison; it is not a malware verdict.
- No APK in this project has been security-scanned or device-tested.

## 6. Recommended next steps

1. Obtain the original 2.1.5a APK and the existing offline-patched APK from a source the maintainer trusts; keep them out of the public repository.
2. Compare SHA-256, package name, version code, signing certificate, manifest, permissions, ABIs, DEX/native libraries, and archive entry sizes.
3. Identify the actual offline patch and local data layout; determine whether the 161 MB package embeds assets, downloads/unpacks them, or combines both.
4. Improve the audit tool with manifest/signature/ELF metadata, .amz detection, robust input handling, and tests.
5. Install and test on a controlled Android device/emulator with airplane mode and logcat.
6. Only then make a size-optimized personal build, retain a clean backup, and publish repository-owned tools and documentation. Do not publish the proprietary game binary without distribution permission.

## Final status

**Research status:** useful public-source evidence found; existing unofficial offline build identified.  
**Repository status:** analyzer and feasibility scaffold only.  
**Actual APK/OBB analysis:** not performed; no game binaries were supplied to this workflow.  
**Offline runtime verification:** not performed.  
**New optimized offline APK:** not built or released.  
**Most realistic next milestone:** inspect the actual offline-patched 2.1.5a package and create a measured optimization plan, rather than claiming an untested new release.

## 7. Evidence-based size estimate (updated 2027-01-01)

The archive page exposes these exact public size figures:

- Original APK: 31.3 MB.
- Offline-patched APK: 161.1 MB.
- Unlimited offline APK: 161.0 MB.
- First-launch guidance: keep 500 MB free.
- The CDN archive lists a late Samsung ETC data pack named `TotalConquest_update11_ANMP_SamsungGTi9300_1714_53573_214z_21423_27Aprill2020.amz` at 129.0 MB, and a closely related 2.1.4 pack at 128.8–129.0 MB.

The offline APK is 129.8 MB larger than the 31.3 MB original APK. The approximately 129.0 MB data-pack figure is strikingly close to that difference. This is strong circumstantial evidence that the offline build's additional bulk is predominantly bundled local game data, not solely patched executable code. It is not proof of the APK's internal composition because the APK itself was not obtained and inspected.

### Arithmetic scenarios (estimates, not tested builds)

| Packaging/optimization scenario | Approximate download footprint | What it means |
|---|---:|---|
| Current monolithic offline package | 161.1 MB | Public archive listing |
| Split installer + same data pack | ~31–33 MB installer + ~129 MB data | Installer looks ~80% smaller; total remains ~160–162 MB |
| Lossless/safe cleanup target | ~145–155 MB total | A cautious planning target only; actual savings depend on redundancy and compression |
| Moderate asset-quality reduction | ~120–140 MB total | Possible planning range, not demonstrated; may reduce texture/audio quality |
| Below 100 MB total | Not a credible promise | Requires cutting at least ~61 MB / 38% from the current bundle |
| Full faithful game below 20 MB | Not realistic on current evidence | The data pack alone is listed at ~129 MB |

Why the safe range is modest: APK and game asset packages commonly contain already compressed or GPU-compressed media. Recompressing the outer APK/ZIP does not necessarily reduce the underlying textures, audio, meshes, and binary game data. Android's official game-size guidance recommends inspecting individual asset weights before choosing optimization methods: https://developer.android.com/games/optimize/game-size

A Gameloft .amz file is described by file-format documentation as an Android game asset archive that can contain images, music, models, and textures: https://fileinfo.com/extension/amz. The exact compression and contents of Total Conquest's 129 MB .amz pack remain unverified here.

### Best current estimate

For a near-faithful offline build, use **145–155 MB** as a cautious optimization planning target, not a promise. A more aggressive **120–140 MB** may be worth investigating only if texture/audio quality reductions and asset pruning are acceptable. A split installer can reduce the APK file itself to roughly the original app size, but does not reduce total offline storage/download requirements.

The archive's download endpoint was inaccessible to the analysis environment, so no APK was downloaded, hashed locally, decompressed, scanned, or executed. The SHA-256 values on the archive page are publisher-provided reference hashes, not hashes independently reproduced in this review.
