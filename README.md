# Total Conquest Offline Revival

Research and preservation workspace for studying the legacy Android game **Total Conquest** (package historically listed as `com.gameloft.android.ANMP.GloftKIHM`).

> This repository does not contain the commercial APK, OBB files, extracted game assets, proprietary source code, or a modified copy of the game. Obtain any game files lawfully and keep them locally.

## Current status

- [x] Repository initialized with a reproducible APK/OBB inventory tool.
- [x] Documents the difference between an APK, split APKs, and external OBB/data.
- [x] Provides a cautious offline-feasibility checklist.
- [ ] Inspect a legally obtained APK/OBB supplied by the maintainer.
- [ ] Verify whether the game can launch and progress without its original services.
- [x] Complete a read-only binary audit of the public 2.1.5a offline APK; see [measured findings](docs/actual-apk-audit-2.1.5a.md).\n- [ ] Runtime-test the conservative ARM64 Lite build on a compatible device.
- [ ] Build an independently authored offline companion/prototype if the original server-side logic cannot be recovered.

## Small legacy build candidate (unverified)

A community post lists a ~10 MB Total Conquest v1.0.2 Crown-mod candidate. Its offline behavior and Android 16 compatibility are **not verified**. Open the [experimental download page](download.html) or see [docs/small-legacy-build-candidate.md](docs/small-legacy-build-candidate.md) for original source links, contradictions in offline claims, and safety checks. This repository does not host the APK.

## Download the existing offline build

See [docs/download-guide.md](docs/download-guide.md) for the archive links, build variants, installation notes, and published SHA-256 values. The APK itself is hosted by the third-party archive; this repository does not rehost it.

## First audit

Requires Python 3.9+; no third-party packages.

```bash
python tools/apk_audit.py /path/to/base.apk --out audit.json
python tools/apk_audit.py /path/to/game.obb --out obb-audit.json
```

For split installs, pass every APK:

```bash
python tools/apk_audit.py base.apk config.arm64_v8a.apk config.xxhdpi.apk --out split-audit.json
```

The report lists archive contents, largest files, extensions, compression ratios, native libraries, DEX files, likely asset directories, and URL-like strings. It does not modify the input files or bypass authentication.

## Size target

The under-20-MB target is initially an **APK delivery target**, not a promise that the complete game (including assets) can fit under 20 MB. A small installer can still require a much larger OBB or downloaded asset pack. The audit must establish the actual baseline before any optimization target is accepted.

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

Deep audit:
```bash
python tools/litelab_audit.py TotalConquest.apk --out report.json
```

See [the size-reduction plan](docs/reduction-plan.md). Current archive size claims are documented separately from actual binary analysis: the 161.1 MB APK has not yet been obtained in this environment, so no exact reduction figure is claimed. The local source bundle includes the updated read-only analyzer and tests.
