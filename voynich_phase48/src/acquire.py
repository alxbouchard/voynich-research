"""Acquire exact pinned public sources; verify Git blob SHA-1 before storing."""
import hashlib
import json
from pathlib import Path
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
manifest = json.loads((ROOT / 'sources/UPSTREAM.json').read_text())
for entry in manifest['files']:
    path = entry['path']
    url = 'https://raw.githubusercontent.com/{}/{}/{}'.format(
        manifest['repository'], manifest['commit'], path)
    data = urllib.request.urlopen(url, timeout=30).read()
    digest = hashlib.sha1(b'blob ' + str(len(data)).encode() + b'\0' + data).hexdigest()
    assert len(data) == entry['size'] and digest == entry['sha'], path
    dest = ROOT / 'sources/upstream' / path
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(data)
    print(path, len(data), digest)
