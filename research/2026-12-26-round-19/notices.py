"""Optional comparison of image identifiers against local library metadata."""
import argparse
import json
from hashlib import sha256
from pathlib import Path
import re

from controles import check
from pieces import csvfile

MANIFESTS = {'O': 'ott.json', 'R': 'ross.json', 'W': 'Wien.json',
             'H': 'Hero.json', 'T': 'tac.json'}


def run(folder):
    records = csvfile('metadonnees', 'fichier')
    images = csvfile('images', 'image')

    def load(name):
        check(re.fullmatch(r'[A-Za-z0-9]+\.(json|html)', name), 'metadata name')
        data = (folder / name).read_bytes()
        check(sha256(data).hexdigest() == records[name]['sha256'], 'version ' + name)
        return data

    services = {}
    for book, filename in MANIFESTS.items():
        d = json.loads(load(filename))
        c = d['items'] if book == 'W' else d['sequences'][0]['canvases']
        for j, canvas in enumerate(c, 1):
            if book == 'W':
                svc = canvas['items'][0]['items'][0]['body']['service'][0]['id']
            else:
                resource = canvas['images'][0]['resource']
                if 'service' not in resource:
                    continue
                svc = resource['service']['@id']
            services[book, svc] = (j, canvas['label'])

    morgan = {f'M{i:02d}': load(f'M{i:02d}.html') for i in range(1, 38)}
    for key, r in images.items():
        b = key[0]
        url = r['facsimile']
        if b == 'M':
            check(url.split('/')[-1].encode() in morgan[r['vue']], key)
            check(r['notice'] == records[r['vue'] + '.html']['lien'], key)
        elif b == 'V':
            div = int(r['notice'].rsplit('=', 1)[1])
            check(f"_{div:04d}_f{r['cote']}.jp2" in url, key)
        else:
            number, label = services[b, url.split('/full/')[0]]
            if b in 'ORH':
                check(label.lstrip('0') == r['cote'], key)
            if b in 'OR':
                check(int(r['notice'].rsplit('/', 1)[1]) == number, key)
            else:
                check(number == int(r['vue'][1:]), key)
    print(len(images), 'references checked against five manifests,',
          '37 Morgan pages or the Valencia division and folio in the filename.')


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('directory', type=Path)
    run(cli.parse_args().directory)
