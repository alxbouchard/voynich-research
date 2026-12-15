"""Verify pinned upstream blobs and the documented CPU runtime delta."""
from pathlib import Path
import hashlib, json
ROOT=Path(__file__).resolve().parent
manifest=json.loads((ROOT/'source_manifest.json').read_text())
changes=json.loads((ROOT/'COMPATIBILITY.json').read_text())
expected_edits={c['path']:c for c in changes}
for e in manifest:
    relative=e['dest']+'/'+e['path']
    original=(ROOT/'upstream'/relative).read_bytes()
    blob=hashlib.sha1(b'blob '+str(len(original)).encode()+b'\0'+original).hexdigest()
    assert blob==e['sha'] and len(original)==e['size'],relative
    expected=original
    if relative in expected_edits:
        c=expected_edits[relative]
        original_text=original.decode()
        assert original_text.count(c['old'])==1,relative
        expected=original_text.replace(c['old'],c['new']).encode()
        assert hashlib.sha256(expected).hexdigest()==c['after_sha256'],relative
    if (ROOT/'runtime'/relative).exists():
        assert (ROOT/'runtime'/relative).read_bytes()==expected,relative
source=ROOT/'inputs/uga-heb.small.no_spe.cog'
b=source.read_bytes()
assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()=='e512824bc946f1c841eb7bbc105a7101207c5a11'
protocol=json.loads((ROOT/'SMOKE_PROTOCOL.json').read_text())
for name,sha in protocol['files'].items():
    assert hashlib.sha256((ROOT/'smoke_data'/name).read_bytes()).hexdigest()==sha,name
result={'status':'PASS','upstream_blobs':len(manifest),'data_blobs':1,'declared_runtime_edits':len(changes),'smoke_files':len(protocol['files'])}
(ROOT/'INTEGRITY.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result))
