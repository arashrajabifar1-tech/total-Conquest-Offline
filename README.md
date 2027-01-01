# Total Conquest Offline Revival

Research and preservation workspace for studying the legacy Android game **Total Conquest** (package historically listed as `com.gameloft.android.ANMP.GloftKIHM`).

> This repository does not contain the commercial APK, OBB files, extracted game assets, proprietary source code, or a modified copy of the game. Obtain any game files lawfully and keep them locally.

## Current status

- [x] Repository initialized with reproducible APK/OBB inventory tools.
- [x] Read-only binary audit of the publicly listed 2.1.5a offline APK completed.
- [x] Measured size budget for conservative and aggressive ARM64 trimming profiles.
- [x] Conservative and experimental repacker profiles plus synthetic regression tests published.
- [x] Repack the actual source APK into conservative and experimental unsigned variants; both ZIP integrity checks passed.
- [ ] Align/sign and install a variant on a Galaxy A53 / Android 16.
- [ ] Runtime-test city loading, building, upgrades, troop training, battles, save/relaunch and airplane mode.

See [the full 30–40 MB target analysis](docs/30-40mb-target-analysis.md), including output hashes and validation limits, [the binary audit](docs/actual-apk-audit-2.1.5a.md), and [the size-reduction plan](docs/reduction-plan.md).

## Important size finding

The complete 2.1.5a offline APK is 161,077,293 bytes (161.08 MB decimal). The archive lists the original online client at 31.3 MB, but says that stock client stops at a server-connection error because the game's servers are gone. The offline-patched build includes the game data and is listed at 161.1 MB.

Measured unsigned output sizes:
- Conservative Galaxy A53 repack: 149.56 MB actual; ZIP CRC validation passed.
- Experimental silent / reduced-language repack: 113.47 MB actual; ZIP CRC validation passed, but gameplay is untested.
- Removing the Android-specific environment pack as well would still leave about 84.56 MB and risks broken visuals.

Therefore a complete, self-contained 30–40 MB offline build is not currently a realistic target. Achieving it would require deleting most of the core game resources or reworking the proprietary engine and asset pipeline. A small APK with separate external data is not a 30–40 MB complete offline game.

## Repacker

Requires Python 3.9+; no third-party packages.

Conservative Galaxy A53 build candidate:
~~~bash
python tools/tc_lite_repack.py original.apk TotalConquest-a53-unsigned.apk --profile galaxy-a53 --report report.json
~~~

Experimental profile (not proven playable; removes all sounds, CJK fonts, Arabic DLC and intro videos):
~~~bash
python tools/tc_lite_repack.py original.apk TotalConquest-a53-experimental-unsigned.apk --profile a53-experimental-minimal --report report.json
~~~

Both outputs are unsigned. Use Android SDK build-tools to zipalign, sign, and verify before installing. The repacker's unit tests use synthetic ZIP fixtures; they do not prove that the real game runs.

## Download the existing offline build

See [docs/download-guide.md](docs/download-guide.md) for third-party archive links, build variants, installation notes, and published SHA-256 values. The APK itself is hosted by the archive; this repository does not rehost it.

## APK / OBB inventory

~~~bash
python tools/apk_audit.py /path/to/base.apk --out audit.json
python tools/apk_audit.py /path/to/game.obb --out obb-audit.json
python tools/litelab_audit.py TotalConquest.apk --out report.json
~~~

For split installs, pass every APK to apk_audit.py. The tools inspect archive metadata locally; they do not upload, modify, or bypass authentication.

## Offline feasibility

See [docs/offline-feasibility.md](docs/offline-feasibility.md). A client-side patch cannot make server-authoritative gameplay offline by itself. If city state, battles, economy, progression, or account data are computed on unavailable servers, a legitimate standalone implementation would require independent replacement logic and data.

## Safety and rights

- Do not upload commercial APK/OBB files or extracted proprietary assets to this public repository.
- Do not publish signing keys, account tokens, private endpoints, or personal data.
- Keep original files unchanged and record SHA-256 locally.
- Only distribute original code, original assets, and materials you have permission to share.
- Never install an APK from an untrusted mirror merely because its filename says “offline” or “unlimited”.

## LiteLab audit app

Open the local-first browser app: [Total Conquest LiteLab](index.html). It reads APK/OBB ZIP-directory metadata on the device, reports largest entries and native ABI folders, and exports JSON. No selected game file is uploaded or modified.
