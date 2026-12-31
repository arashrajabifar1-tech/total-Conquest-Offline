# Offline feasibility and investigation plan

## What must be separated

1. **APK** — executable code, resources, manifest, and sometimes some assets.
2. **Split APKs** — base plus ABI, screen-density, or language splits. A base APK alone may not be installable or complete.
3. **OBB / expansion data** — large art, audio, levels, and other packaged content, often stored separately.
4. **Downloaded data** — content fetched after first launch and stored in app-private storage.
5. **Server state** — accounts, city progression, economy, battles, matchmaking, events, rankings, and social features.

A game can have a small APK and still require hundreds of megabytes of data.

## Read-only inspection sequence

- Record SHA-256 and exact byte size of every APK, split, OBB, and app data backup.
- Inventory archive entries and largest files with `tools/apk_audit.py`.
- Record package name, version, min SDK, target SDK, ABIs, signing certificate, permissions, and install format using trusted Android tooling.
- Install only a trusted, legally obtained copy on a test device or emulator.
- Test first launch in airplane mode, then online launch, then airplane mode again.
- Record which screens and actions work: boot, tutorial, save/load, city, construction, troop training, battle, rewards, and restart persistence.
- Capture logcat errors and classify each failure as missing asset, missing service, authentication, TLS/API, or crash.

## Offline decision tree

- If only optional social features fail, document those limitations; do not claim full offline support.
- If the client has local gameplay and local persistence but requires a startup check, investigate a lawful configuration or service replacement only where permitted.
- If authoritative state or gameplay rules live on the server, a real offline edition needs an independently implemented local game engine and save model. Merely blocking network calls or editing a URL will not provide that.
- Do not bypass paid entitlements, account security, or access controls.

## Under-20-MB plan

First measure the base APK separately from all required data. Possible legitimate reductions include unused ABI splits, unused languages, duplicate resources, oversized textures/audio, and debug symbols. Use lossless or visually tested asset compression. Keep a full-quality local backup.

A complete game under 20 MB may be unrealistic if the original assets alone exceed that size. The practical target may be a small installer plus optional downloadable asset packs, or a newly authored lightweight remake.

## Current evidence limitation

No original Total Conquest APK, split APK set, OBB, or device log has yet been supplied to this repository workflow. Therefore the actual data contents, offline launch behavior, and achievable size reduction are **not yet verified**.
