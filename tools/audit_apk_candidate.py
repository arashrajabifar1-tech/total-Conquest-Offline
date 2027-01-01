#!/usr/bin/env python3
"""Dependency-free static APK ZIP and native ELF audit; never executes the APK."""
from __future__ import annotations
import argparse, hashlib, json, struct, zipfile
from pathlib import Path

MACHINES = {3: "x86", 40: "ARM", 62: "x86_64", 183: "AArch64"}
ABI_INFO = {"armeabi": "legacy ARM 32-bit", "armeabi-v7a": "ARMv7 32-bit",
            "arm64-v8a": "AArch64 64-bit", "x86": "x86 32-bit", "x86_64": "x86-64 64-bit"}


def elf_info(data: bytes) -> dict:
    info = {"is_elf": False, "file_bytes": len(data)}
    if len(data) < 16 or data[:4] != b"\x7fELF":
        return info
    cls, enc = data[4], data[5]
    if cls not in (1, 2) or enc not in (1, 2):
        return {**info, "is_elf": True, "error": "unsupported ELF class or byte order"}
    endian = "<" if enc == 1 else ">"
    try:
        machine = struct.unpack_from(endian + "H", data, 18)[0]
        if cls == 1:
            phoff = struct.unpack_from(endian + "I", data, 28)[0]
            entsize = struct.unpack_from(endian + "H", data, 42)[0]
            count = struct.unpack_from(endian + "H", data, 44)[0]
            fmt = endian + "IIIIIIII"
        else:
            phoff = struct.unpack_from(endian + "Q", data, 32)[0]
            entsize = struct.unpack_from(endian + "H", data, 54)[0]
            count = struct.unpack_from(endian + "H", data, 56)[0]
            fmt = endian + "IIQQQQQQ"
        need = struct.calcsize(fmt)
        if entsize < need:
            raise ValueError("program-header entry is too small")
        aligns = []
        for i in range(count):
            off = phoff + i * entsize
            if off + need > len(data):
                raise ValueError("program-header table is truncated")
            ph = struct.unpack_from(fmt, data, off)
            if ph[0] == 1:  # PT_LOAD
                aligns.append(f"0x{int(ph[7]):x}")
        info.update({"is_elf": True, "elf_class": 32 if cls == 1 else 64,
                     "byte_order": "little" if enc == 1 else "big",
                     "machine_id": machine, "machine": MACHINES.get(machine, f"unknown ({machine})"),
                     "pt_load_alignments": aligns})
    except (struct.error, ValueError) as exc:
        info.update({"is_elf": True, "error": str(exc)})
    return info


def audit(path: Path) -> dict:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    result = {"file": path.name, "file_bytes": path.stat().st_size,
              "sha256": digest.hexdigest(), "zip_valid": False,
              "zip_test_error": None, "entry_count": 0, "abis_present": [],
              "native_libraries": [], "signature_entries": [],
              "limitations": ["Static ZIP/ELF triage only; does not install or execute the APK.",
                              "Does not decode AndroidManifest.xml or verify the signer certificate.",
                              "A valid ZIP/hash does not prove the APK is safe or playable."]}
    with zipfile.ZipFile(path) as zf:
        entries = zf.infolist()
        result["entry_count"] = len(entries)
        bad = zf.testzip()
        result["zip_valid"] = bad is None
        if bad:
            result["zip_test_error"] = f"CRC failure: {bad}"
        abis, libs, sigs = set(), [], []
        for entry in entries:
            name = entry.filename
            if name.startswith("META-INF/") and name.lower().endswith((".rsa", ".dsa", ".ec", ".sf")):
                sigs.append(name)
            if name.startswith("lib/") and name.endswith(".so"):
                parts = name.split("/")
                abi = parts[1] if len(parts) > 2 else "unknown"
                abis.add(abi)
                libs.append({"path": name, "abi": abi,
                             "abi_description": ABI_INFO.get(abi, "unrecognized ABI"),
                             **elf_info(zf.read(entry))})
        result["abis_present"] = sorted(abis)
        result["native_libraries"] = libs
        result["signature_entries"] = sorted(sigs)
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("apk", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if not args.apk.is_file():
        parser.error(f"file not found: {args.apk}")
    report = json.dumps(audit(args.apk), indent=2, ensure_ascii=False) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(report, encoding="utf-8")
    print(report, end="")
    return 0 if json.loads(report)["zip_valid"] else 2

if __name__ == "__main__":
    raise SystemExit(main())
