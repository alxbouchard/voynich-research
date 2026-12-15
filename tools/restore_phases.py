#!/usr/bin/env python3
"""Audit records or stage one Voynich research phase. Never runs research code."""
import argparse
import csv
import gzip
import hashlib
import json
import re
import sys
import tempfile
import zipfile
from collections import Counter
from functools import lru_cache
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

ROOT = Path(__file__).resolve().parents[1]
PHASES = range(37, 52)
HERE = ROOT / 'reproduction'
EMBEDDED = {'file', 'gzip', 'packed'}
HOSTS = {'collections.library.yale.edu', 'pure.mpg.de', 'www.voynich.nu',
         'www.ic.unicamp.br', 'ic.unicamp.br', 'raw.githubusercontent.com'}


def require(ok, detail):
    if not ok:
        raise ValueError(str(detail))


def sha(b):
    return hashlib.sha256(b).hexdigest()


def safe(p):
    require(re.fullmatch('[A-Za-z0-9_.$/-]+', p) and not p.startswith('/')
            and not set(p.split('/')) & {'', '.', '..', '.git'}, 'unsafe path ' + p)
    return p


def rows(name):
    with (HERE / name).open(encoding='utf-8', newline='') as stream:
        return list(csv.DictReader(stream))


def read(p):
    return json.loads(p.read_bytes())


def check(b, r):
    require(len(b) == int(r['bytes']) and sha(b) == r['sha256'],
            'size or SHA-256 mismatch for ' + r.get('path', r.get('name', '?')))
    return b


def project_file(name):
    p = (ROOT / safe(name)).resolve()
    require(ROOT in p.parents, name)
    return p


ARCHIVES = {int(v['phase']): v for v in rows('archives.csv')}
PACKS = {r['path']: r for r in rows('payloads.csv')}


def ledger():
    files = {i: {} for i in PHASES}
    for row in rows('files.csv'):
        i = int(row['phase'])
        p = safe(row['path'])
        require(p not in files[i], (i, p))
        require(row['storage'] in EMBEDDED | {'image', 'remote', 'manual', 'runtime', 'local'}, p)
        require(re.fullmatch('[0-9a-f]{64}', row['sha256']) and int(row['bytes']) >= 0, p)
        files[i][p] = row
    return files


@lru_cache(maxsize=1)
def unpack(name):
    spec = PACKS[name]
    payload = gzip.decompress(check(project_file(name).read_bytes(), spec))
    require(len(payload) == int(spec['expanded']), name)
    return payload


def content(r):
    kind, src = r['storage'], r['source']
    require(kind in EMBEDDED, r['path'])
    if kind == 'packed':
        index = int(r['offset'])
        require(index >= 0, r['path'])
        b = unpack(src)[index:index + int(r['bytes'])]
    else:
        b = project_file(src).read_bytes()
        if kind == 'gzip':
            b = gzip.decompress(b)
    return check(b, r)


def compare_inventory(i, entries):
    folder = ROOT / f'voynich_phase{i}'
    if i < 51:
        a = ARCHIVES[i]
        m = a['manifest']
        require(len(entries) == int(a['files']) and entries[m]['sha256'] == a['manifest_sha256'], m)
        data = json.loads(content(entries[m]))['files']
        if isinstance(data, list):
            by_name = {r['path']: r for r in data}
            require(len(by_name) == len(data), i)
            data = by_name
        require(set(data) == set(entries) - {m}, i)
        for p, v in data.items():
            require((v['sha256'], v.get('size', v.get('bytes'))) ==
                    (entries[p]['sha256'], int(entries[p]['bytes'])), p)
    if i != 50:
        hashes = json.loads(content(entries['FREEZE.json']))['files']
        for p, digest in hashes.items():
            require(entries[p]['sha256'] == digest, (i, p))
        if i == 51:
            old = json.loads(content(entries['REGISTRATION.json']))
            require(len(hashes) == 242 and set(entries) == set(hashes) | {'FREEZE.json', 'REGISTRATION.json'}
                    and sum(not p.startswith('runtime/') for p in hashes) ==
                    old['verified_tracked_frozen_files'] == 139 and old['runs_existed_at_check'] is False, i)
    docs = (folder / 'REPRODUCTION.md').read_text(encoding='utf-8')
    mentions = set()
    for block in re.findall(r'```[^\n]*\n(.*?)\n```', docs, re.S):
        for script in re.findall(r'[a-zA-Z0-9_./-]+\.py\b', block):
            if script == 'tools/restore_phases.py':  # Public staging command added after delivery.
                require(project_file(script).is_file(), script)
                continue
            p = script.removeprefix(folder.name + '/')
            require(p in entries and entries[p]['storage'] == 'file'
                    and entries[p]['source'] == folder.name + '/' + p, (i, p))
            mentions.add(p)
    return len(mentions)


def audit(files, original=None):
    total, scripts, counts, found, anchored = 0, 0, [], [], 0
    old = (ROOT / 'docs/PIECES_REFERENCES.md').read_text(encoding='utf-8')
    historical = dict(re.findall(
        r'\*\*(voynich_phase(?:3[789]|4\d|5[01])/[^*]+)\*\*\s+SHA-256 `(\w+)`', old))
    for i, entries in files.items():
        n = compare_inventory(i, entries)
        counts.append(n)
        for p, r in entries.items():
            full = f'voynich_phase{i}/{p}'
            if full in historical:
                require(historical[full] == r['sha256'], full)
                anchored += 1
            if r['storage'] in EMBEDDED:
                b = content(r)
                total += 1
                if (p.startswith('src/') or p.startswith('development/') or '/' not in p) and p.endswith('.py'):
                    require(r['source'] == full, full)
                    compile(b, p, 'exec')
                    scripts += 1
            if r['storage'] == 'remote':
                validate_url(r['source'])
        if original and i in ARCHIVES:
            verify_zip(original / ARCHIVES[i]['name'], i, entries)
            found.append(i)
        stats = Counter(r['storage'] for r in entries.values())
        print(i, 'scripts in commands', n, 'entries', len(entries), dict(sorted(stats.items())))
    require((sum(counts[:-1]), counts[-1]) == (46, 4), counts)
    extra = 'voynich_phase51/research_notes/anchor_search/SOURCE_CHECKS.json'
    require(sha(project_file(extra).read_bytes()) == historical[extra], extra)
    require((anchored, total, scripts) == (62, 1811, 82), (anchored, total, scripts))
    print(f'OK   {scripts} project Python files compiled, 46 + 4 distinct command paths')
    print(f'     {total}/{sum(map(len,files.values()))} entries supplied, {anchored} prior hash matches + 1 later source note')
    if found:
        print('     original ZIP files and all members verified', len(found))
    print('     No experiment executed.')


def verify_zip(path, phase, entries):
    check(path.read_bytes(), ARCHIVES[phase])
    with zipfile.ZipFile(path) as z:
        members = [p for p in z.namelist() if not p.endswith('/')]
        require(len({p.partition('/')[0] for p in members}) == 1, path.name)
        names = {safe(p.partition('/')[2]): p for p in members}
        require(len(names) == len(members) and set(names) == set(entries), path.name)
        for p, member in names.items():
            check(z.read(member), entries[p])
    return names


def validate_url(url):
    parsed = urlsplit(url)
    require(parsed.scheme == 'https' and parsed.netloc in HOSTS and not parsed.query and not parsed.fragment,
            'unexpected source URL ' + url)
    if parsed.netloc == 'raw.githubusercontent.com':
        require(re.match(r'^/[^/]+/[^/]+/[0-9a-f]{40}/', parsed.path), url)


class FixedHosts(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        validate_url(newurl)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def download(r):
    url = r['source']
    validate_url(url)
    req = Request(url, headers={'User-Agent': 'VoynichResearch-reproduction/1.0'})
    with build_opener(FixedHosts).open(req, timeout=45) as response:
        validate_url(response.url)
        return check(response.read(int(r['bytes']) + 1), r)


def save(target, p, b):
    out = target / safe(p)
    out.parent.mkdir(exist_ok=True, parents=True)
    with out.open('xb') as f:
        f.write(b)


def build_runtime(folder, frozen):
    """Recompute the 103 files as bytes. Do not import any downloaded code."""
    changes = {c['path']: c for c in read(folder / 'COMPATIBILITY.json')}
    originals = read(folder / 'source_manifest.json')
    require(len(changes) == 4 and len(originals) == 103, 'runtime manifest')
    for m in originals:
        rel = safe(m['dest'] + '/' + m['path'])
        b = (folder / 'upstream' / rel).read_bytes()
        header = b'blob ' + str(len(b)).encode() + b'\0'
        require(hashlib.sha1(header + b).hexdigest() == m['sha'] and len(b) == m['size'], rel)
        if rel in changes:
            delta = changes.pop(rel)
            old = delta['old'].encode()
            require(sha(b) == delta['before_sha256'] and b.count(old) == 1, rel)
            b = b.replace(old, delta['new'].encode())
            require(sha(b) == delta['after_sha256'], rel)
        check(b, frozen['runtime/' + rel])
        save(folder, 'runtime/' + rel, b)
    require(not changes, 'unused compatibility edits')


def phase49_links(root, files):
    """Match the historical sibling layout used by the three Python audits."""
    idx = 'artifacts/file_index.json'
    record = read(root / 'voynich_phase49/sources/TARGET_PROVENANCE.json')['inherited_source_record']
    require(record in read(ROOT / idx), 'phase 10 index')
    save(root, idx, (ROOT / idx).read_bytes())
    b = project_file(record['stored_path']).read_bytes()
    check(gzip.decompress(b), record)
    save(root, record['stored_path'], b)
    for phase in (44, 45, 47):
        for p in ('sources/ZL.txt', 'sources/IT.txt'):
            save(root, f'voynich_phase{phase}/' + p, content(files[phase][p]))


def stage(args, files):
    i, dest, inputs = args.phase, args.destination.absolute(), args.inputs
    require(not dest.exists() and not dest.is_symlink(), 'destination must be new')
    require(dest.parent.is_dir(), 'create parent directory first')
    entries = files[i]
    compare_inventory(i, entries)
    if inputs:
        require(inputs.is_dir(), 'supply the folder containing the original inputs')
    if args.archive:
        require(i in ARCHIVES, 'no original zip for phase 51')
        members = verify_zip(args.archive, i, entries)
    with tempfile.TemporaryDirectory(prefix='.prepare-', dir=dest.parent) as tmp:
        workspace = Path(tmp) / 'staged'
        folder = workspace / f'voynich_phase{i}'
        missing = []
        for p, r in entries.items():
            kind = r['storage']
            if kind in ('runtime', 'image', 'local'):
                continue
            if kind in EMBEDDED:
                b = content(r)
            elif inputs and (inputs / p).is_file():
                b = check((inputs / p).read_bytes(), r)
            elif args.archive:
                with zipfile.ZipFile(args.archive) as z:
                    b = check(z.read(members[p]), r)
            elif args.download and kind == 'remote':
                try:
                    b = download(r)
                except (OSError, ValueError) as exc:
                    raise ValueError(f"{p} from {r['source']} ({exc})") from exc
            else:
                missing.append((p, r['source']))
                continue
            save(folder, p, b)
        if missing:
            for p, url in missing[:8]:
                print(p, url, file=sys.stderr)
            raise ValueError(f'{len(missing)} external files absent. See reproduction/files.csv')
        if any(r['storage'] == 'image' for r in entries.values()):
            if args.archive:
                with zipfile.ZipFile(args.archive) as z:
                    for p, r in entries.items():
                        if r['storage'] == 'image':
                            save(folder, p, check(z.read(members[p]), r))
            else:
                from restore_panels import make_panels
                make_panels(i, folder)
        if i in (50, 51):
            build_runtime(folder, files[51])
        if i == 49:
            phase49_links(workspace, files)
        restored = 0
        for p, r in entries.items():
            if r['storage'] != 'local':
                check((folder / p).read_bytes(), r)
                restored += 1
        dest.mkdir()
        for child in workspace.iterdir():
            child.rename(dest / child.name)
    print(f'OK   {restored}/{len(entries)} records verified in {dest / folder.name}')
    if i == 50:
        print('     27 local run artifacts omitted. Verified 103 runtime files against phase 51.')
    print('     No research program or downloaded code executed.')


def main():
    app = argparse.ArgumentParser(description=__doc__)
    commands = app.add_subparsers(dest='command', required=True)
    test = commands.add_parser('audit', help='verify committed content and inventories')
    test.add_argument('--archives', type=Path, help='also verify all original ZIPs in this folder')
    generate = commands.add_parser('stage', help='reconstruct into a new folder without running the study')
    generate.add_argument('phase', type=int, choices=PHASES)
    generate.add_argument('destination', type=Path)
    group = generate.add_mutually_exclusive_group()
    group.add_argument('--inputs', type=Path, help='phase folder with external files at their original paths')
    group.add_argument('--archive', type=Path, help='exact original phase ZIP (37 to 50)')
    generate.add_argument('--download', action='store_true', help='opt in to public HTTPS sources with pinned hashes')
    args = app.parse_args()
    files = ledger()
    if args.command == 'audit':
        audit(files, args.archives)
    else:
        stage(args, files)


if __name__ == '__main__':
    try:
        main()
    except (ValueError, OSError, ImportError, zipfile.BadZipFile) as exc:
        sys.exit(f'ERROR {exc}')
