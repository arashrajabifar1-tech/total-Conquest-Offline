# Total Conquest — realistic size-reduction plan

**Status: preliminary; not an APK-level audit.** The archive maintainer lists the offline-patched standard v2.1.5a at **161.1 MB**, the original v2.1.5a APK at **31.3 MB**, and says first launch unpacks game data and needs about **500 MB free**. The advertised download-size difference is roughly **129.8 MB**. This is not proof that the difference is removable waste. It may include required assets, offline replacement data, or both.

## Real candidates to investigate

| Candidate | Potential | Proof needed before modifying |
|---|---|---|
| Multiple native ABI folders (lib/<abi>/*.so) | High when multiple architectures are bundled | Identify all target devices and compatible ABIs. Build/test a separate variant; never remove the only compatible library. |
| Duplicate assets with identical hashes | Medium | Confirm the runtime does not load both paths independently. |
| WAV/AIFF/BMP/TGA assets | Medium–high in some games | Measure actual files; transcode only if the engine supports the new format and every affected scene/audio path is tested. |
| Text/XML/JSON/config stored uncompressed | Usually low–medium | Compare DEFLATE output; preserve exact bytes/encoding and test the loader. |
| Unused language/resource variants | Low–medium | Trace references and test all shipped locales/configurations. |
| Debug symbols, maps, profiling output | High if accidentally shipped | Prove they are not needed for runtime, crash reporting or symbolication. |
| PNG/JPEG/WebP/OGG/MP3/MP4/DEX/SO/ZIP | Usually low for ZIP recompression | Already compressed or executable; asset conversion or ABI changes require rebuild and regression tests. |

## What does not solve the problem

- Zipping the 161 MB APK only changes the download wrapper; after extraction the full APK is still needed.
- Repacking an APK without considering signatures can invalidate its Android signature.
- Deleting a large file by name/size can break resource lookup, level loading, UI, audio or progression.
- Removing network calls does not replace server-authoritative game state or gameplay logic.

## Required measurement sequence

1. Obtain the exact offline APK and stock APK; retain originals and record SHA-256.
2. Run `python tools/apk_audit.py file.apk --out report.json --test-crc`.
3. Compare both archives by entry path and per-entry SHA-256 to isolate added/changed data.
4. Classify the extra payload: art/audio, ABI libraries, duplicate data, offline replacement tables/code, etc.
5. Rank only evidenced candidates and estimate actual savings.
6. Build a separate experimental copy, re-sign it, then test launch, tutorial, city, construction, troop training, battle, save/relaunch and airplane mode.

## Realistic target

Do not promise “under 50 MB” before inspecting the archives. The 31.3 MB stock installer likely obtains data elsewhere; the offline build may embed data that the stock installer downloads later. The useful target may be a smaller installer plus required offline assets, or a reduction of genuinely redundant assets—not a guaranteed tiny all-in-one build.

## Current blocker

Binary download of the 161.1 MB file failed in this environment. Its internal entries have **not** yet been inspected; exact savings cannot honestly be stated. The browser app reads ZIP metadata locally, and the Python CLI performs deeper read-only inspection. Provide the actual APK/OBB for a conclusive comparison.
