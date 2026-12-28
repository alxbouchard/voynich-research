"""Optional pixel provenance audit, using local study photographs only.

Compare the main reading stimuli with a reconstruction from the saved coordinates.
No networking, model inference, score computation, image export or new reading.
Requires Pillow. Use without -O. The scientific calculations do not depend on Pillow.
"""
from argparse import ArgumentParser
from collections import Counter
from csv import DictReader
from hashlib import sha256
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance

from readings import HERE, read


def pixels(im):
    rgb = im.convert("RGB")
    return sha256(rgb.tobytes()).hexdigest()


def photo(src, name):
    file = src / name
    sha = SOURCE_HASHES[name]
    if file.is_symlink() or not file.is_file() or sha256(file.read_bytes()).hexdigest() != sha:
        raise SystemExit("Missing or different study image: " + name)
    with Image.open(file) as im:
        im.load()
        return im.copy()


def jpg(img, quality):
    out = BytesIO()
    img.save(out, format="JPEG", quality=quality)
    out.seek(0)
    with Image.open(out) as result:
        return result.convert("RGB")


def coords(row):
    return tuple(int(row[k]) for k in ("x1", "y1", "x2", "y2"))


def wellcome(src):
    for book, prefix, width in (("w7022", "r7g8c74v", 1220), ("w702", "ppzy6cf8", 1200),
                                ("w213", "agyjn2sf", 2090), ("w1825", "yqvrpnep", 1200)):
        for row in read(book + "_body"):
            if row.get("side") == "R":
                continue
            im = photo(src, f'{prefix}-{row["view"]}-{width}.jpg')
            w, h = im.size
            mask = row["mask"]
            if book == "w1825":
                yield book, "top" + mask, jpg(im.crop((274, 0, 933, round(.161*h))), 95)
            dr = ImageDraw.Draw(im)
            if book == "w7022":
                dr.rectangle((0, 0, .25*w, .068*h), fill="#fafaf7")
                dr.rectangle((.75*w, 0, w, .068*h), fill="#fafaf7")
            elif book == "w702":
                dr.rectangle((.31*w, 0, .69*w, .108*h), fill="#fafaf7")
                dr.rectangle((0, h*.912, w, h), fill="#fafaf7")
            else:
                dr.rectangle((0, 0, w, .084*h), fill="#fafaf7")
            yield book, mask, jpg(im, 95)
    for r in read("w702_turns"):
        a, b = (photo(src, f"ppzy6cf8-{r[k]}-1200.jpg") for k in ("first", "next"))
        im = Image.new("RGB", (960, 1000), "#ffffff")
        im.paste(a.crop((180, 785, 1140, 1280)), (0, 0))
        im.paste(b.crop((79, 140, 1039, 628)), (0, 510))
        yield "w702_turns", r["mask"], jpg(ImageEnhance.Contrast(im).enhance(1.3), 96)


def french(src):
    for k, (v, box) in enumerate(((385, (1180, 2580, 2490, 3170)), (386, (37, 337, 1390, 3010)),
                                  (386, (1347, 412, 2402, 802))), 1):
        yield "w626_table", str(k), photo(src, f"s3rkhn4x-{v}-2500.jpg").crop(box)
    for label, v in sorted({(r["mask"], int(r["view"])) for r in read("w626_body_a")}):
        im = photo(src, f's3rkhn4x-{v}-{2500 if v == 386 else 1340}.jpg').convert("RGB")
        w, h = im.size
        draw = ImageDraw.Draw(im)
        for left, right in [(0, .18), (.815, 1)]:
            draw.rectangle((round(w*left), 0, round(w*right), round(h*.11)), fill="#faf8eb")
        if v == 386:
            draw.rectangle((0, 0, round(.525*w), h), fill="#faf8eb")
            draw.rectangle((0, 0, w, round(.216*h)), fill="#faf8eb")
            im.thumbnail((1340, 2100))
        if v == 426:
            draw.rectangle((round(w*.5), round(h*.238), w, h), fill="#faf8eb")
        yield "w626", label, jpg(im, 94)


def italian(src):
    for suffix in "ab":
        key = "pavia_" + suffix
        for label, v in sorted({(r["mask"], r["view"]) for r in read(key)}):
            im = photo(src, f"pa-{v}.jpg")
            w, h = im.size
            yield key, label, jpg(im.crop((0, round(h*.076), w, round(h*.916))), 98)
    for r in read("florence_corners"):
        im = photo(src, f'fi-{r["index"]}.jpg')
        yield "corners", r["mask"], im.crop(coords(r))
    parts = sorted((int(r["label"]), r) for r in read("florence_table") if r["label"])
    for n in range(0, len(parts), 24):
        sheet = Image.new("RGB", (1176, 1236), "#fefdfa")
        pen = ImageDraw.Draw(sheet)
        for j, (label, r) in enumerate(parts[n:n+24]):
            x, y = j % 4 * 294, j // 4 * 206
            sheet.paste(photo(src, f'fi-{r["index"]}.jpg').crop(coords(r)), (x, y))
            pen.rectangle((x+251, y+178, x+291, y+204), fill="white")
            pen.text((x+252, y+178), str(label), font_size=17, fill="black")
        yield "florence", "plate" + str(n//24), jpg(sheet, 97)


def english(src):
    tops = dict(zip("ABCDEFGH", (148, 124, 123, 142, 144, 104, 152, 115)))
    for r in read("trinity_o19_places"):
        for side in (0, 1):
            label = r["mask"]
            n = int(r["recto_view"]) + side
            im = photo(src, f"c9-{n}.jpg")
            if not side:
                dr = ImageDraw.Draw(im)
                dr.rectangle((0, 0, im.width, tops[label]-1), fill="white")
                dr.rectangle((1159 if label == "D" else 1221, 0, im.width, 294), fill="white")
            yield "trinity", label + str(side), jpg(im, 96)
    for size, prefix in (("small", "ox"), ("high", "zoom")):
        for k in "ab":
            for r in read("oxford_" + size + "_" + k):
                im = photo(src, f'{prefix}-{int(r["index"]):04d}.jpg')
                cut = im.crop(coords(r)).resize((540, 210), Image.Resampling.LANCZOS)
                yield "oxford", r["mask"], cut


def main(src):
    with (HERE / "sources.csv").open(encoding="utf-8", newline="") as stream:
        SOURCE_HASHES.update({r["file"]: r["sha256"] for r in DictReader(stream)})
    expected = {(r["series"], r["mask"]): (int(r["width"]), int(r["height"]), r["rgb_sha256"])
                for r in read("mask_hashes")}
    summary = Counter()
    different = []
    for group in (english, italian, french, wellcome):
        for series, mask, im in group(src):
            if (im.width, im.height, pixels(im)) != expected.pop((series, mask)):
                different.append((series, mask))
            summary[series] += 1
    if different or expected:
        raise SystemExit(f"RGB mismatch: {len(different)} (first five: {different[:5]}), missing: {len(expected)}")
    print("Matching RGB arrays:", sum(summary.values()), dict(sorted(summary.items())))


SOURCE_HASHES = {}
if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("source_directory", type=Path)
    main(parser.parse_args().source_directory)
