#!/usr/bin/env python3
"""Read-only inventory of APK/OBB/ZIP archives. Standard library only."""
from __future__ import annotations
import argparse, collections, hashlib, json, math, re, sys, zipfile
from pathlib import Path
from urllib.parse import urlsplit

URL_RE = re.compile(rb'https?://[A-Za-z0-9._~:/?#\[\]@!$&\'()*+,;=%-]{8,}', re.I)
TEXT_EXTS = {'.xml', '.json', '.txt', '.ini', '.cfg', '.properties', '.html', '.js', '.dat'}

def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()

def inspect(path: Path) -> dict:
    base = {'file': path.name, 'bytes': path.stat().st_size,
            'sha256': sha256(path), 'kind': 'zip-compatible archive'}
    try:
        with zipfile.ZipFile(path) as z:
            infos = [i for i in z.infolist() if not i.is_dir()]
            ext = collections.Counter((Path(i.filename).suffix.lower() or '[no extension]') for i in infos)
            total_raw = sum(i.file_size for i in infos)
            total_zip = sum(i.compress_size for i in infos)
            largest = sorted(infos, key=lambda x: x.file_size, reverse=True)[:30]
            names = [i.filename for i in infos]
            native = [n for n in names if n.endswith(('.so', '.dll'))]
            dex = [n for n in names if re.search(r'(^|/)classes\d*\.dex$', n)]
            likely_assets = [n for n in names if n.startswith(('assets/', 'res/raw/', 'obb/', 'data/'))]
            urls, scanned = set(), 0
            for i in infos:
                if Path(i.filename).suffix.lower() in TEXT_EXTS or i.file_size <= 2_000_000:
                    try:
                        data = z.read(i)
                    except Exception:
                        continue
                    scanned += len(data)
                    for match in URL_RE.findall(data):
                        s = match[:500].decode('utf-8', 'ignore').rstrip('.,;)]}')
                        host = urlsplit(s).hostname
                        if host:
                            urls.add(host)
            base.update({
                'entries': len(infos), 'uncompressed_bytes': total_raw,
                'archive_payload_bytes': total_zip,
                'overall_compression_ratio': round(total_zip / total_raw, 4) if total_raw else None,
                'extensions_by_count': dict(ext.most_common()),
                'native_libraries': native, 'dex_files': dex,
                'likely_asset_entries': len(likely_assets),
                'largest_entries': [{'name': i.filename, 'bytes': i.file_size,
                    'compressed_bytes': i.compress_size} for i in largest],
                'url_hosts_found_in_scanned_content': sorted(urls),
                'bytes_scanned_for_url_strings': scanned,
                'note': 'Binary AndroidManifest.xml is not decoded; URL scan is heuristic and may miss obfuscated/dynamic endpoints.'
            })
    except (zipfile.BadZipFile, OSError) as e:
        base.update({'kind': 'not a readable ZIP archive', 'error': str(e)})
    return base

def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('files', nargs='+', type=Path)
    p.add_argument('--out', type=Path, help='write JSON report to this path')
    args = p.parse_args()
    results = [inspect(f) for f in args.files]
    report = {'tool': 'Total Conquest archive audit', 'schema_version': 1, 'files': results}
    rendered = json.dumps(report, indent=2, ensure_ascii=False)
    if args.out:
        args.out.write_text(rendered + '\n', encoding='utf-8')
        print(f'Wrote {args.out} ({args.out.stat().st_size} bytes)')
    else:
        print(rendered)
    return 0 if all('error' not in x for x in results) else 2

if __name__ == '__main__':
    raise SystemExit(main())
