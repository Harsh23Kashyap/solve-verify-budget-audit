"""Acquire pinned public archives and verify source hashes before preparation."""
import hashlib
import json
from pathlib import Path
import urllib.request

ROOT=Path(__file__).resolve().parents[1]
source=ROOT/'sources';source.mkdir(exist_ok=True)
manifest=json.loads((ROOT/'study/source-acquisition.json').read_text())
for row in manifest:
    target=source/row['file'];partial=target.with_suffix(target.suffix+'.part')
    if target.exists():
        with target.open('rb') as stream:assert hashlib.file_digest(stream,'sha256').hexdigest()==row['sha256']
        continue
    if partial.exists():raise SystemExit('Partial acquisition exists; inspect it instead of overwriting.')
    digest=hashlib.sha256();size=0
    with urllib.request.urlopen(row['source_url'],timeout=90) as response,partial.open('xb') as output:
        while chunk:=response.read(2**20):
            output.write(chunk);digest.update(chunk);size+=len(chunk)
    assert size==row['bytes'] and digest.hexdigest()==row['sha256']
    partial.rename(target)
(source/'acquisition-complete.json').write_text(json.dumps(manifest,indent=2)+'\n')
print('Both pinned source archives verified.')
