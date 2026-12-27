"""Recadrages et caviardage documentaire hors ligne. Aucune génération de traits."""
import csv
import hashlib
import sys
from pathlib import Path

from PIL import Image, ImageDraw

# Chaque tuple contient une source, un cadre (droite et bas exclus), puis
# les rectangles des inscriptions (bornes incluses), en pixels de l'original.
# vignettes distinctes pour la même installation, aucun raccord fabriqué.
PANELS = [
    [('ga142.jpg', (50, 299, 144, 384), [])],
    [('ga146.jpg', (9, 525, 141, 678), [])],
    [('theb71.jpg', (793, 1202, 1508, 1710), [])],
    [('eg3.jpg', (0, 39, 1130, 1690), [
        (853,1562,873,1592),(852,1420,875,1455),(852,1327,875,1355),
        (617,1118,641,1147),(247,1119,272,1147),(247,1247,273,1279),
        (759,746,780,774),(975,651,1000,680),(975,427,1000,454),
        (238,909,281,939),(239,679,281,704),(383,909,423,939),
        (604,679,647,702),(604,465,647,494),(752,558,794,587),
        (373,329,410,357),(606,383,644,413)])],
    [('bareges1.jpg', (618, 276, 1794, 844), [
        (618,288,673,396),(634,414,654,438),(633,600,652,628),(660,705,675,721),
        (641,766,661,785),(663,757,675,770),(733,705,748,722),(737,398,751,416),
        (819,400,848,427),(832,680,870,705),(836,752,859,770),(1054,337,1082,365),
        (1124,337,1139,352),(1054,464,1092,495),(1060,747,1098,773),(1360,393,1396,418),
        (1655,405,1688,435),(1246,623,1278,664),(1690,625,1722,666)])],
    [('ga125.jpg',(199,312,419,563),[
        (354,312,369,316),(354,328,370,340),(362,360,378,371),(353,402,361,415),
        (314,404,326,418),(281,401,291,412),(245,402,254,416),(236,332,245,343),
        (278,460,294,473),(349,492,364,503),(349,515,364,528),(347,538,364,550)]),
     ('ga125.jpg',(485,69,752,268),[])],
    [('ga9.jpg',(18,81,275,270),[
        (65,109,80,121),(101,110,118,123),(60,152,76,164),(95,151,110,163),
        (28,190,45,204),(66,211,81,221),(33,222,49,234),(105,222,123,233),(127,150,145,163),
        (152,205,197,215),(167,242,175,251),(76,255,92,268),(114,245,128,255),
        (114,265,129,269),(201,146,214,159),(228,178,235,191),(229,90,237,103),
        (252,149,273,159),(217,262,226,270)]),
     ('ga9.jpg',(376,18,519,125),[])],
    [('ga69.jpg',(31,9,441,138),[(84,70,101,84),(302,70,320,84)]),
     ('ga70.jpg',(12,12,314,309),[])],
    [('ga16.jpg',(40,72,278,205),[
        (78,92,88,104),(101,86,109,96),(103,117,109,128),(136,124,146,136),
        (174,116,181,128),(219,103,228,115),(244,156,254,167),(206,160,214,170),
        (153,186,166,197)]),
     ('ga16.jpg',(455,25,612,124),[])],
    [('ga1.jpg',(37,454,303,625),[])]
]


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def make(scans, out):
    with Path(__file__).with_name('sources.csv').open(encoding='utf-8') as f:
        hashes = {r['fichier']:r['sha256'] for r in csv.DictReader(f)}
    out.mkdir(exist_ok=True, parents=True)
    for i, panels in enumerate(PANELS, 1):
        result = Image.new('L', (1500, 1260), 255)
        # Deux vignettes sont placées côte à côte, sauf les deux plans
        # horizontaux de Chassenon, où le général est au-dessus du détail.
        boxes = [(50, 50, 1400, 1160)] if len(panels)==1 else (
            [(45,40,1410,405),(45,494,1410,725)] if i==8 else
            [(35,35,695,1190),(770,35,695,1190)])
        for (name, rect, masks), (x,y,w,h) in zip(panels,boxes, strict=True):
            path = scans / name
            if digest(path) != hashes[name]:
                raise ValueError(f"Source modifiée, vérifier manuellement {name}")
            with Image.open(path) as original:
                if rect[2]>original.width or rect[3]>original.height:
                    raise ValueError(rect)
                layer = original.convert('L')
            draw = ImageDraw.Draw(layer)
            for mask in masks:
                draw.rectangle(mask, fill=255)
            tile = layer.crop(rect)
            gain = min(w/tile.width, h/tile.height)
            tile = tile.resize((round(gain*tile.width), round(gain*tile.height)),
                               Image.Resampling.LANCZOS)
            result.paste(tile, (x+(w-tile.width)//2,y+(h-tile.height)//2))
        result.save(out / f'{i:02}.png')


if __name__ == '__main__':
    if len(sys.argv)!=3:
        raise SystemExit("cartes.py DOSSIER_SOURCES SORTIE")
    make(Path(sys.argv[1]),Path(sys.argv[2]))
