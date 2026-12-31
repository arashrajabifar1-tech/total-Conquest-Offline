#!/usr/bin/env python3
"""Read-only APK/OBB/ZIP inventory, SHA-256, CRC check and safe DEFLATE probe."""
from __future__ import annotations
import argparse, collections, hashlib, json, re, zlib, zipfile
from pathlib import Path

SKIP = {'.7z','.apk','.avif','.bz2','.dex','.flac','.gif','.gz','.jpg','.jpeg',
        '.m4a','.mkv','.mov','.mp3','.mp4','.ogg','.opus','.pdf','.png','.rar',
        '.so','.webm','.webp','.woff','.woff2','.xz','.zip','.zst'}
REVIEW = {'.wav','.aiff','.aif','.bmp','.tga','.tif','.tiff'}
TEXT = {'.xml','.json','.txt','.ini','.cfg','.csv','.js','.html','.yaml','.yml','.properties'}

def sha256(path):
    h=hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda:stream.read(1024*1024),b''): h.update(block)
    return h.hexdigest()

def category(name):
    p=name.lower(); ext=Path(p).suffix.lower()
    if re.match(r'^lib/[^/]+/.+\.so$',p): return 'native_library'
    if re.search(r'(^|/)(values|locales?|assets/i18n)[-_][a-z]{2,3}',p): return 'localization'
    if ext in {'.dbg','.map','.pdb','.prof','.sym'} or '/debug/' in p: return 'debug_candidate'
    if ext in REVIEW: return 'media_review_candidate'
    if ext in SKIP: return 'already_compressed_or_binary'
    if ext in TEXT: return 'text_or_config'
    return 'other'

def audit(path, max_entry=16*1024*1024, budget=128*1024*1024, test_crc=True):
    out={'file':path.name,'bytes':path.stat().st_size,'sha256':sha256(path)}
    with zipfile.ZipFile(path) as z:
        items=[i for i in z.infolist() if not i.is_dir()]
        cats=collections.Counter(); raw_by_cat=collections.Counter()
        abis=collections.Counter(); largest=[]; saved_total=0; scanned=0
        for info in items:
            kind=category(info.filename); cats[kind]+=1; raw_by_cat[kind]+=info.file_size
            m=re.match(r'^lib/([^/]+)/.+\.so$',info.filename,re.I)
            if m: abis[m.group(1)]+=1
            largest.append({'path':info.filename,'raw_bytes':info.file_size,
                            'packed_bytes':info.compress_size,'method':info.compress_type,
                            'category':kind})
            ext=Path(info.filename).suffix.lower()
            if (ext not in SKIP and not (info.flag_bits&1) and info.file_size
                and info.file_size<=max_entry and info.file_size<=budget-scanned):
                co=zlib.compressobj(9,wbits=-15); packed=0
                with z.open(info) as src:
                    for block in iter(lambda:src.read(1024*1024),b''):
                        scanned+=len(block); packed+=len(co.compress(block))
                packed+=len(co.flush())
                saved_total+=max(0,info.compress_size-packed)
        bad=z.testzip() if test_crc else None
        out.update({'archive_readable':True,'entry_count':len(items),
            'uncompressed_payload_bytes':sum(i.file_size for i in items),
            'compressed_entry_payload_bytes':sum(i.compress_size for i in items),
            'categories_by_count':dict(cats.most_common()),
            'categories_by_raw_bytes':dict(raw_by_cat.most_common()),
            'native_abis':dict(abis),'largest_entries':sorted(largest,key=lambda x:x['raw_bytes'],reverse=True)[:40],
            'bounded_deflate_screening':{'estimated_savings_bytes':saved_total,'scanned_bytes':scanned,
                'note':'Only eligible uncompressed/not-precompressed entries within the scan budget. Not a guaranteed APK reduction.'},
            'crc_test':'not_run' if not test_crc else ('passed' if bad is None else 'failed:'+bad),
            'read_only':True,'warning':'Any APK edit requires rebuild/re-sign and runtime verification.'})
    return out

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('files',nargs='+',type=Path)
    p.add_argument('--out',type=Path)
    p.add_argument('--no-crc',action='store_true')
    p.add_argument('--max-entry-mib',type=int,default=16)
    p.add_argument('--scan-budget-mib',type=int,default=128)
    a=p.parse_args()
    if a.max_entry_mib<1 or a.scan_budget_mib<1: p.error('scan limits must be positive')
    reports=[]
    for path in a.files:
        try:
            if not path.is_file(): raise FileNotFoundError(path)
            reports.append(audit(path,a.max_entry_mib*1048576,a.scan_budget_mib*1048576,not a.no_crc))
        except Exception as e: reports.append({'file':str(path),'error':type(e).__name__+': '+str(e)})
    text=json.dumps({'tool':'Total Conquest LiteLab','schema_version':1,'read_only':True,'files':reports},ensure_ascii=False,indent=2)+'\n'
    if a.out: a.out.parent.mkdir(parents=True,exist_ok=True); a.out.write_text(text,encoding='utf-8'); print('Wrote',a.out)
    else: print(text,end='')
    return 0 if all(x.get('archive_readable') for x in reports) else 2

if __name__=='__main__': raise SystemExit(main())
