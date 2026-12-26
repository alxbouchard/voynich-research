"""Local evidence checks only. No downloads and no image decoders required."""
import csv
from collections import Counter
from hashlib import sha256
from pathlib import Path
from random import Random
import re
from urllib.parse import urlsplit
from xml.etree import ElementTree

from controles import check

HERE = Path(__file__).resolve().parent
TEXTOR = '675b28cf05679cf3f05a02ae220e84fb4202eee9e9b12a8695f29a45a31fbcb8'
HOSTS = frozenset("""
    viewer.onb.ac.at api.onb.ac.at weblioteca.uv.es digi.vatlib.it
    ica.themorgan.org cudl.lib.cam.ac.uk images.lib.cam.ac.uk
    www.digitale-sammlungen.de api.digitale-sammlungen.de www.cesura.info
""".split())


def csvfile(name, key):
    items = {}
    with (HERE / (name + '.csv')).open(encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f):
            check(None not in r and None not in r.values(), name)
            check(r[key] and r[key] not in items, name + ' key')
            items[r[key]] = r
    return items


def check_url(url):
    a = urlsplit(url)
    check(a.scheme == 'https' and a.netloc in HOSTS and not re.search(r'\s', url), 'source')


def jpeg_size(data):
    """Read the JPEG SOF dimensions from a hash-verified local file."""
    check(data.startswith(b'\xff\xd8'), 'not JPEG')
    i = 2
    while i < len(data) and data[i] == 255:
        i += 1
        while i < len(data) and data[i] == 255:
            i += 1
        check(i+3 <= len(data), 'JPEG header')
        code = data[i]
        n = int.from_bytes(data[i+1:i+3], 'big')
        check(n >= 2 and i+1+n <= len(data), 'JPEG segment')
        if code in (192, 193, 194):
            check(n >= 8, 'JPEG frame size')
            return (int.from_bytes(data[i+6:i+8], 'big'), int.from_bytes(data[i+4:i+6], 'big'))
        if code in (217, 218):
            break
        i += 1+n
    raise ValueError("unsupported or missing SOF")


def audit_index(folder):
    views = csvfile('vues', 'vue')
    images = csvfile('images', 'image')
    sources = csvfile('metadonnees', 'fichier')
    check(len(sources) == 45 and sources['textor.xml']['sha256'] == TEXTOR, 'metadata')
    for r in sources.values():
        check_url(r['lien'])
        check(int(r['octets']) > 0 and re.fullmatch('[a-f0-9]{64}', r['sha256']), 'metadata size')
    ranges = {'M': (1, 37), 'V': (2, 38), 'O': (2, 39), 'R': (12, 48),
              'W': (1, 224), 'T': (1, 177), 'H': (125, 157)}
    expected = {b+str(i).zfill(len(str(last))) for b, (first, last) in ranges.items()
                for i in range(first, last+1)}
    check(set(views) == expected, 'view ranges')
    uses = {'base': '', 'grand': 'z', 'verso_precedent': 't', 'detail': 'a'}
    check(set(views) == {k for k, r in images.items() if r['usage'] == 'base'}, 'base')
    check({r['vue'] for r in images.values() if r['usage'] == 'verso_precedent'} ==
          {k for k, v in views.items() if k[0] in 'VOR' and v['type'] == 'episode'},
          'facing pages')
    for key, r in images.items():
        v = r['vue']
        check(v in views and key == v + uses[r['usage']], key)
        if r['usage'] == 'verso_precedent':
            check(r['cote'] == str(int(v[1:])-1) + 'v', key)
        else:
            check(r['cote'] == views[v]['cote'], key)
        check_url(r['notice'])
        check_url(r['facsimile'])
        w, h = int(r['largeur']), int(r['hauteur'])
        check(min(w, h) > 0 and re.fullmatch('[a-f0-9]{64}', r['sha256']), key)
        if folder is not None:
            buf = (folder / (key + '.jpg')).read_bytes()
            check(sha256(buf).hexdigest() == r['sha256'], key + ' SHA-256')
            check(jpeg_size(buf) == (w, h), key + ' dimensions')
    shuffled = ['W%03d' % i for i in range(12, 218)]
    Random(1944).shuffle(shuffled)
    order = csvfile('ordre', 'rang')
    check([int(x) for x in order] == list(range(1, 207)), 'review numbers')
    check(shuffled == [r['vue'] for r in order.values()], 'review order')
    check(set(shuffled) == {k for k, v in views.items() if v['type'] == 'miniature'},
          'Vienna scenes')
    inventory = dict(vues=len(views), images=len(images), metadonnees=len(sources),
                     usages=dict(Counter(r['usage'] for r in images.values())),
                     vues_par_volume=dict(Counter(k[0] for k in views)),
                     vues_par_type=dict(Counter(v['type'] for v in views.values())),
                     empreintes_distinctes=len({r['sha256'] for r in images.values()}),
                     ordre_relecture=len(shuffled))
    if folder is not None:
        print(f"{len(images)} local JPEG digests and dimensions checked")
    return views, images, inventory


def tei_positions(path):
    data = path.read_bytes()
    # Textor embeds the export date in its TEI header. Accept a date-only
    # difference after strict verification of the entire normalized document.
    if sha256(data).hexdigest() != TEXTOR:
        date = rb'<date when="(\d{4}-\d\d-\d\d)">Generato da Textor 3\.0\.2 il \1</date>'
        fixed, n = re.subn(date, b'<date when="2026-12-26">Generato da Textor 3.0.2 il 2026-12-26</date>', data)
        check(n == 1 and sha256(fixed).hexdigest() == TEXTOR, 'unexpected Textor version')
        print("Textor header date changed, all remaining bytes match")
    else:
        print("Exact 2026-12-26 Textor export")
    ps = ElementTree.fromstring(data).findall('.//{*}p[@n]')
    check([int(p.get('n')) for p in ps] == list(range(1, 35)), 'TEI numbering')
    positions = {}
    for p in ps:
        lines = ''.join(p.itertext()).split('/')
        positions[p.get('n')] = [n for n, line in enumerate(lines, 1)
                                 for _ in re.finditer(r'\bcaput\b', line, flags=re.I)]
    print("Textor exact word", {k: v for k, v in positions.items() if v})
    return positions


def latin(views, images, path):
    poems = csvfile('latin', 'verso')
    expect = {k+'t' for k, r in views.items() if k[0] in 'VO' and r['type'] == 'episode'}
    check(set(poems) == expect, 'poems')
    table = {'O': {}, 'V': {}}
    editions, mapped = {}, {}
    for k, r in poems.items():
        scene = r['recto']
        episode = r['episode']
        check(images[k]['vue'] == scene and episode == views[scene]['famille_provisoire'], k)
        positions = [int(i) for i in r['vers_caput'].split()]
        check(sorted(positions) == positions and all(1 <= i <= int(r['vers']) for i in positions), k)
        check(episode not in table[k[0]], episode)
        table[k[0]][episode] = positions
        p = r['tei_p']
        if p:
            check(editions.setdefault(p, positions) == positions, k)
            check(mapped.setdefault(p, episode) == episode, k)
    check(len(set(mapped.values())) == len(mapped), 'TEI mapping')
    check(set(table['O']) <= set(table['V']), 'parallel range')
    if path is not None:
        external = tei_positions(path)
        for p, pos in editions.items():
            check(pos == external[p], 'TEI p'+p)
        print(f"{len(editions)} manually linked TEI paragraphs checked for caput")
    out = {book: dict(poemes=len(rows), avec_caput=sum(bool(v) for v in rows.values()),
                      occurrences=sum(len(v) for v in rows.values()))
           for book, rows in table.items()}
    out['positions_concordantes_sur_episodes_communs'] = sum(
        table['V'][e] == v for e, v in table['O'].items())
    out['paragraphes_rapproches'] = len(editions)
    scenes = csvfile('tripergula', 'image')
    check(set(scenes) == {'V17z', 'M14a', 'O23z', 'R29z'}, 'Tripergula')
    for k, r in scenes.items():
        x, y, u, v = (int(r[t]) for t in ('x1', 'y1', 'x2', 'y2'))
        check(0 <= x < u <= int(images[k]['largeur']) and 0 <= y < v <= int(images[k]['hauteur']), k)
        check(views[images[k]['vue']]['famille_provisoire'] == r['episode'] == 'E14', k)
        check({r['vetements'], r['bain']} == {'gauche', 'droite'}, k)
    out['tripergula_cote_bain'] = {k: r['bain'] for k, r in scenes.items()}
    return out
