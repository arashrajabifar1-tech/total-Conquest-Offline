#!/usr/bin/env python3
"""Build conservative or experimental device-specific Total Conquest APK variants.

The tool removes only explicitly named package components. Experimental trimming
can make the game silent or remove language/intro resources. It does not modify
game logic or transcode proprietary game assets. Output is unsigned.
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import struct
import sys
import zipfile
from pathlib import Path

EOCD = b"PK\x05\x06"
LOCAL = b"PK\x03\x04"
SIGNATURE_SUFFIXES = (".RSA", ".DSA", ".EC")
CJK_FONTS = {
    "wqyzenhei.zip",
    "WenQuanGeZenHeiMono.zip",
    "rodinbokutohprodb.zip",
    "jejugothic.zip",
}
INTRO_MEDIA = {
    "TC_GL_logo_sound_v8_B.wmv",
    "TC_GL_logo_sound_v8_B.3gp",
    "TC_GL_logo_sound_v8_B.mp4",
}
EXPERIMENTAL_DROP = CJK_FONTS | INTRO_MEDIA | {
    "sounds_0.zip",
    "android_dlc_arabic1.zip",
}


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def inner_zip_spans(data: bytes) -> list[tuple[int, int, str]]:
    """Find concatenated single-entry ZIP fragments in tc_data.amz."""
    spans: list[tuple[int, int, str]] = []
    pos = 0
    while True:
        eocd = data.find(EOCD, pos)
        if eocd < 0:
            break
        pos = eocd + len(EOCD)
        if eocd + 22 > len(data):
            continue
        try:
            disk, cd_disk, on_disk, total, cd_size, cd_offset, comment_len = struct.unpack_from(
                "<HHHHIIH", data, eocd + 4
            )
            if disk or cd_disk or on_disk != total:
                continue
            start = eocd - cd_size - cd_offset
            end = eocd + 22 + comment_len
            if start < 0 or end > len(data) or not data.startswith(LOCAL, start):
                continue
            with zipfile.ZipFile(io.BytesIO(data[start:end])) as archive:
                entries = [item for item in archive.infolist() if not item.is_dir()]
                if len(entries) != 1:
                    continue
                name = entries[0].filename
                archive.read(entries[0])
            spans.append((start, end, name))
        except (ValueError, struct.error, OSError, zipfile.BadZipFile, RuntimeError):
            continue

    spans.sort()
    if not spans:
        raise ValueError("No valid inner ZIP fragments found in tc_data.amz")
    cursor = 0
    for start, end, _ in spans:
        if start < cursor or end <= start:
            raise ValueError(
                f"Overlapping ZIP fragments in tc_data.amz near byte {start}; refusing to rewrite"
            )
        cursor = end
    # Keep the non-ZIP AMZ header/index, gaps between fragments, and tail bytes.
    return spans


def logical_name(name: str) -> str:
    return name.rsplit(".split_", 1)[0] if ".split_" in name else name


def filter_tc_data(
    data: bytes, drop_resources: set[str] | None = None
) -> tuple[bytes, list[str], int]:
    spans = inner_zip_spans(data)
    drop_resources = drop_resources or set()
    output: list[bytes] = []
    removed: list[str] = []
    cursor = 0
    for start, end, name in spans:
        output.append(data[cursor:start])
        if logical_name(name) in drop_resources:
            removed.append(name)
        else:
            output.append(data[start:end])
        cursor = end
    output.append(data[cursor:])
    result = b"".join(output)
    if not result:
        raise ValueError("Refusing to create an empty tc_data.amz")
    return result, removed, len(spans)


def is_signature_file(name: str) -> bool:
    upper = name.upper()
    if not upper.startswith("META-INF/"):
        return False
    base = upper.rsplit("/", 1)[-1]
    return base == "MANIFEST.MF" or base.endswith(SIGNATURE_SUFFIXES)


def build(
    input_apk: Path,
    output_apk: Path,
    arm64_only: bool,
    drop_resources: set[str],
    profile: str,
) -> dict:
    if input_apk.resolve() == output_apk.resolve():
        raise ValueError("Input and output paths must differ")
    if output_apk.exists():
        raise FileExistsError(f"Output already exists: {output_apk}")
    original = input_apk.read_bytes()
    original_hash = sha256_bytes(original)
    removed: list[str] = []
    tc_count = 0
    tc_saved = 0
    output_apk.parent.mkdir(parents=True, exist_ok=True)

    with zipfile.ZipFile(io.BytesIO(original), "r") as src:
        names = src.namelist()
        if "assets/tc_data.amz" not in names:
            raise ValueError("Expected assets/tc_data.amz was not found")
        if not any(n.startswith("lib/arm64-v8a/") and n.endswith(".so") for n in names):
            raise ValueError("No ARM64 native libraries found; refusing ARM64-only build")

        tc_original = src.read("assets/tc_data.amz")
        tc_new, inner_removed, tc_count = filter_tc_data(tc_original, drop_resources)
        removed.extend("assets/tc_data.amz::" + n for n in inner_removed)
        tc_saved = len(tc_original) - len(tc_new)

        with zipfile.ZipFile(output_apk, "w", allowZip64=True) as dst:
            for info in src.infolist():
                name = info.filename
                if info.is_dir():
                    continue
                if arm64_only and name.startswith("lib/armeabi-v7a/") and name.endswith(".so"):
                    removed.append(name)
                    continue
                if is_signature_file(name):
                    removed.append(name)
                    continue
                payload = tc_new if name == "assets/tc_data.amz" else src.read(name)
                dst.writestr(info, payload, compress_type=info.compress_type, compresslevel=9)

    built = output_apk.read_bytes()
    warnings = [
        "Output APK is unsigned. Run zipalign and apksigner before installing.",
        "A successful ZIP rebuild is not proof of runtime compatibility.",
        "Test launch, city loading, construction, training, battle, save/load and airplane mode.",
    ]
    if arm64_only:
        warnings.insert(1, "Removing ARM32 libraries restricts this build to 64-bit ARM devices.")
    if profile == "a53-experimental-minimal":
        warnings.extend([
            "EXPERIMENTAL: the sound pack was removed; gameplay may be silent or the loader may fail.",
            "EXPERIMENTAL: CJK fonts, Arabic-specific DLC, and all three intro videos were removed.",
            "This profile is not validated as playable and is not expected to reach 30-40 MB.",
        ])
    return {
        "tool": "Total Conquest Lite Repacker",
        "schema_version": 2,
        "input": {"path": str(input_apk), "bytes": len(original), "sha256": original_hash},
        "output": {
            "path": str(output_apk),
            "bytes": len(built),
            "sha256": sha256_bytes(built),
            "signed": False,
        },
        "profile": {
            "name": profile,
            "arm64_only": arm64_only,
            "removed_resource_groups": sorted(drop_resources),
        },
        "inner_zip_fragments_seen": tc_count,
        "tc_data_bytes_saved_before_outer_recompression": tc_saved,
        "removed_entries": removed,
        "removed_entry_count": len(removed),
        "bytes_saved_net": len(original) - len(built),
        "warnings": warnings,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_apk", type=Path)
    parser.add_argument("output_apk", type=Path)
    parser.add_argument(
        "--profile",
        choices=("conservative", "galaxy-a53", "a53-experimental-minimal"),
        default="conservative",
    )
    parser.add_argument("--report", type=Path, help="write a JSON build report")
    args = parser.parse_args()

    arm64_only = args.profile in ("galaxy-a53", "a53-experimental-minimal")
    drop_resources: set[str] = set()
    if args.profile == "galaxy-a53":
        drop_resources = {"TC_GL_logo_sound_v8_B.wmv"}
    elif args.profile == "a53-experimental-minimal":
        drop_resources = set(EXPERIMENTAL_DROP)

    try:
        report = build(args.input_apk, args.output_apk, arm64_only, drop_resources, args.profile)
    except Exception as exc:
        print(f"ERROR: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 2
    rendered = json.dumps(report, indent=2, ensure_ascii=False)
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(rendered + "\n", encoding="utf-8")
    print(rendered)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
