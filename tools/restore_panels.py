"""Rebuild image evidence from recorded geometry. The caller checks all file hashes."""
import hashlib
import io
import json
import zlib
from pathlib import Path

from PIL import Image


def data_hash(data):
    """Hash the decompressed PNG scanlines, including filter bytes."""
    offset = 8
    stream = bytearray()
    while offset < len(data):
        length = int.from_bytes(data[offset:offset+4], 'big')
        if data[offset+4:offset+8] == b'IDAT':
            stream.extend(data[offset+8:offset+8+length])
        offset += length + 12
    return hashlib.sha256(zlib.decompress(stream)).hexdigest()


def archival_png(im, label):
    """Reverse only recorded, lossless DEFLATE differences between two tested builds."""
    stream = io.BytesIO()
    im.save(stream, format='PNG')
    before = stream.getvalue()
    records = Path(__file__).resolve().parents[1] / 'reproduction/png_encodings.json'
    digest = hashlib.sha256(before).hexdigest()
    delta = json.loads(records.read_bytes()).get(digest)
    if not delta:
        return before
    if delta['name'] != label or data_hash(before) != delta['uncompressed_sha256']:
        raise ValueError(label)
    out = bytearray(before)
    for index, byte in delta['prefix_bytes']:
        out[index] = byte
    out[-delta['bytes_replaced']:] = bytes.fromhex(delta['original_suffix'])
    if (hashlib.sha256(out).hexdigest() != delta['archive_sha256'] or
            data_hash(out) != delta['uncompressed_sha256']):
        raise ValueError('PNG stream mismatch ' + label)
    with Image.open(io.BytesIO(out)) as image:
        if (image.size, image.mode, image.tobytes()) != (im.size, im.mode, im.tobytes()):
            raise ValueError('PNG pixel mismatch ' + label)
    print('     alternate lossless PNG encoding', label, digest)
    return out


def make_panels(phase, folder):
    evidence = folder / 'evidence'
    evidence.mkdir(exist_ok=True)

    def read(p):
        return json.loads((folder / p).read_bytes())

    def source(p):
        location = (folder / p).resolve()
        if folder.resolve() not in location.parents:
            raise ValueError(p)
        return Image.open(location)

    def write(im, label):
        if Path(label).name != label:
            raise ValueError(label)
        with (evidence / label).open('xb') as stream:
            stream.write(archival_png(im, label))

    def thumbnail(im, label, size=(1800, 1500)):
        overview = im.copy()
        overview.thumbnail(size)
        write(overview, label)

    if phase == 40:
        for item in read('ANCHORS.json')['anchors']:
            spec = item['image']
            with source(spec['source']) as im:
                tile = im.crop(spec['bbox_xyxy']).rotate(spec['display_rotation_degrees'])
                write(tile, Path(spec['crop']).name)
        return
    name = 'CROP_GEOMETRY' if phase == 46 else 'GEOMETRY'
    cfg = read('evidence/' + name + '.json')
    if phase == 41:
        import numpy as np
        with source(cfg['source']) as im:
            thumbnail(im, 'overview.png', (1600, 1700))
            width, height = cfg['width'], cfg['height']
            angle = np.deg2rad(cfg['start_angle_degrees'] + 360 * np.arange(width) / width)
            top, low = cfg['radii_inclusive']
            radius = np.arange(top, low - 1, -1)[:, None]
            x, y = cfg['center_xy']
            cols = np.rint(x + radius * np.cos(angle)).astype(int)
            rows = np.rint(y + radius * np.sin(angle)).astype(int)
            band = Image.fromarray(np.asarray(im)[rows, cols])
            write(band, 'ring.png')
            for i in range(4):
                part = band.crop((i * width // 4, 0, (i+1) * width // 4, height))
                write(part, f'quarter{i+1}.png')
    elif phase == 42:
        with source(cfg['source']) as im:
            for label, box in cfg['native_pixel_crops'].items():
                write(im.crop(box), label)
    elif phase == 44:
        for group, src in cfg['sources'].items():
            with source(src) as im:
                for label, box in cfg['boxes'].items():
                    write(im.crop(box), group + '_' + label + '.png')
                thumbnail(im, 'overview_' + Path(src).name + '.png')
        with source(cfg['yale']['source']) as im:
            write(im.crop(cfg['yale']['box']), cfg['yale']['card'])
            thumbnail(im, 'yale_overview.png')
    elif phase in (45, 46):
        for p in sorted((folder / 'sources/images').glob('*.jpg')):
            with source(p.relative_to(folder)) as im:
                thumbnail(im, p.stem + '_overview.png')
                for tile in cfg['crops']:
                    if tile['source'] == p.relative_to(folder).as_posix():
                        write(im.crop(tile['box']), Path(tile['card']).name)
    else:
        raise ValueError(f'Unknown image phase {phase}')
