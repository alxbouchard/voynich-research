"""Nearest-neighbour geometric display of a manuscript ring; not a new reading."""
from PIL import Image
import numpy as np
from study import ROOT, save, sha


def render():
    assert not (ROOT / 'FREEZE.json').exists(), 'Images already frozen'
    source = ROOT / 'sources/1006187.jpg'
    image = Image.open(source)
    assert image.size == (3028, 3769)
    assert sha(source) == '2bf46dbeaaaab4a97075f46f503582da0eef2b352eb92277d7a3b6db1a3a0b8c'
    overview = image.copy()
    overview.thumbnail((1600, 1700))
    overview.save(ROOT / 'evidence/overview.png')
    pixels = np.asarray(image)
    width, height = 6100, 240
    angles = np.deg2rad(-144 + 360 * np.arange(width) / width)
    radii = np.arange(1060, 1060 - height, -1)
    x = np.rint(1740 + radii[:, None] * np.cos(angles)[None, :]).astype(int)
    y = np.rint(1460 + radii[:, None] * np.sin(angles)[None, :]).astype(int)
    strip = Image.fromarray(pixels[y, x])
    strip.save(ROOT / 'evidence/ring.png')
    for i in range(4):
        strip.crop((i * width // 4, 0, (i + 1) * width // 4, height)).save(ROOT / ('evidence/quarter' + str(i + 1) + '.png'))
    save(ROOT / 'evidence/GEOMETRY.json', {
        'source': 'sources/1006187.jpg', 'source_sha256': sha(source), 'center_xy': [1740, 1460],
        'radii_inclusive': [1060, 821], 'start_angle_degrees': -144, 'width': width, 'height': height,
        'method': 'nearest-neighbour inverse polar sampling; numpy.rint',
        'limits': 'Exploratory visual aid; quarter boundaries are angles, not transcription cycle boundaries. Non-independent AI operator already saw transcripts. No semantic or glyph adjudication.'})


if __name__ == '__main__':
    render()
