"""Pinned external transcriptions. No document application or third-party code."""
import csv
import hashlib
import io
from pathlib import Path
import re
from urllib.parse import urlsplit
import urllib.request
import xml.etree.ElementTree as XML
import zipfile

HERE = Path(__file__).resolve().parent
MAX_SIZE = 18_000_000
HOSTS = {'gams.uni-graz.at', 'services.cudl.lib.cam.ac.uk', 'folgerpedia.folger.edu'}


def manifest():
    with (HERE/'data/manifest.csv').open(encoding='utf-8', newline='') as rows:
        for row in csv.DictReader(rows):
            name = row['file']
            if (not re.fullmatch(r'[a-zA-Z0-9-]+\.(xml|docx)', name)
                    or Path(name).stem != row['source']):
                raise ValueError(name)
            if row['status'] == '200':
                yield row


def check(row, data):
    if (len(data) > MAX_SIZE or len(data) != int(row['bytes']) or
            hashlib.sha256(data).hexdigest() != row['sha256']):
        raise ValueError('Source differs from manifest: '+row['file'])


def safe_url(url):
    u = urlsplit(url)
    if u.scheme != 'https' or u.netloc not in HOSTS:
        raise ValueError('Unexpected origin')
    return url


class SafeRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return super().redirect_request(req, fp, code, msg, headers, safe_url(newurl))


def recover(directory, fetch=False):
    client = urllib.request.build_opener(SafeRedirect)
    directory.mkdir(parents=True, exist_ok=True)
    ok, errors = 0, []
    for row in manifest():
        path = directory/row['file']
        try:
            if not path.exists() and fetch:
                with client.open(safe_url(row['url']), timeout=45) as source:
                    data = source.read(MAX_SIZE+1)
                check(row, data)
                with path.open('xb') as f:
                    f.write(data)
            check(row, path.read_bytes())
            ok += 1
        except (OSError, ValueError, TimeoutError) as exc:
            errors.append((path.name, str(exc)))
    print(f'{ok} matching source files, {len(errors)} unavailable or changed')
    for name, error in errors:
        print(name, error)
    if errors:
        raise SystemExit(1)


def parse(data):
    if b'<!DOCTYPE' in data.upper() or b'<!ENTITY' in data.upper():
        raise ValueError('Refusing DTD or entity declarations')
    return XML.fromstring(data)


def read(directory, row):
    data = (directory/row['file']).read_bytes()
    check(row, data)
    if row['group'] != 'F':
        return parse(data)
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        name = 'word/document.xml'
        if z.namelist().count(name) != 1 or z.getinfo(name).file_size > 25_000_000:
            raise ValueError('Unexpected DOCX')
        root = parse(z.read(name))
    return [' '.join(''.join(t.text or '' for t in p.findall('.//{*}t')).split())
            for p in root.findall('.//{*}p')]


def save(file, records, header=None):
    records = list(records)
    file.parent.mkdir(exist_ok=True, parents=True)
    with file.open('w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, header or list(records[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(records)


def table(file):
    with file.open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


if __name__ == '__main__':
    import argparse
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('directory', type=Path)
    p.add_argument('--fetch', action='store_true', help='retrieve missing public sources only')
    args = p.parse_args()
    recover(args.directory, args.fetch)
