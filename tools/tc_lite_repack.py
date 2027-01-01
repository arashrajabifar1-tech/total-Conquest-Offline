#!/usr/bin/env python3
"""Build a conservative, device-specific Total Conquest APK variant.

This tool only removes explicitly selected package components. It does not
modify proprietary game logic or transcode game assets. The output is unsigned
and must be zipaligned and signed with Android build-tools before installation.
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
SIGNATURE_SUFFIXES = (".RSA", ".DSA", ".EC", ".SF")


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
                # Force a read so malformed/false-positive ZIP signatures fail.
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
    # Preserve any leading index/header, inter-fragment metadata, and trailing
    # bytes verbatim. The real AMZ container begins with a non-ZIP header.
    return spans


def filter_tc_data(data: bytes, drop_wmv: bool) -> tuple[bytes, list[str], int]:
    spans = inner_zip_spans(data)
    output: list[bytes] = []
    removed: list[str] = []
    cursor = 0
    for start, end, name in spans:
        output.append(data[cursor:start])
        logical_name = name.rsplit(".split_", 1)[0] if ".split_" in name else name
        if drop_wmv and logical_name.lower().endswith(".wmv"):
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


def build(input_apk: Path, output_apk: Path, arm64_only: bool, drop_wmv: bool) -> dict:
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
        tc_new, inner_removed, tc_count = filter_tc_data(tc_original, drop_wmv)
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
                # Keep each entry's original compression method and metadata.
                dst.writestr(info, payload, compress_type=info.compress_type, compresslevel=9)

    built = output_apk.read_bytes()
    return {
        "tool": "Total Conquest Lite Repacker",
        "schema_version": 1,
        "input": {"path": str(input_apk), "bytes": len(original), "sha256": original_hash},
        "output": {"path": str(output_apk), "bytes": len(built), "sha256": sha256_bytes(built),
                   "signed": False},
        "profile": {"arm64_only": arm64_only, "drop_wmv_intro": drop_wmv},
        "inner_zip_fragments_seen": tc_count,
        "tc_data_bytes_saved_before_outer_recompression": tc_saved,
        "removed_entries": removed,
        "removed_entry_count": len(removed),
        "bytes_saved_net": len(original) - len(built),
        "warnings": [
            "Output APK is unsigned. Run zipalign and apksigner before installing.",
            "Removing ARM32 libraries restricts this build to 64-bit ARM devices.",
            "The WMV intro variant is removed only when --drop-wmv is selected.",
            "No fonts, language strings, sound effects, animations, textures, or core game data were removed.",
            "A successful build is not proof of runtime compatibility; test launch, save/load, construction, training and battles."
        ]
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_apk", type=Path)
    parser.add_argument("output_apk", type=Path)
    parser.add_argument("--profile", choices=("conservative", "galaxy-a53"), default="conservative")
    parser.add_argument("--drop-wmv", action="store_true", help="remove the Windows WMV intro variant")
    parser.add_argument("--report", type=Path, help="write a JSON build report")
    args = parser.parse_args()
    arm64_only = args.profile == "galaxy-a53"
    drop_wmv = args.drop_wmv or args.profile == "galaxy-a53"
    try:
        report = build(args.input_apk, args.output_apk, arm64_only, drop_wmv)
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
