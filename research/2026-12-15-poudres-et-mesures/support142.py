from pathlib import Path
import csv, random, hashlib, sys
BASE=Path(__file__).resolve().parent
SRC=BASE.parent/'2026-12-15-fin-des-recettes'
sys.path.insert(0,str(SRC))
from recettes141 import words,setting,checked
checked(SRC/'recettes141.py','0b5338dead713816e7cd1e4ff9d47267f1159a982d5f7b78ff10867330a104ca')
OUT=BASE/'resultats'


def write(name,rows):
    OUT.mkdir(exist_ok=True)
    with (OUT/(name+'.csv')).open('w',encoding='utf8',newline='') as f:
        for i,row in enumerate(rows):
            if i==0:
                writer=csv.DictWriter(f,list(row),lineterminator='\n')
                writer.writeheader()
            writer.writerow(row)


def read(path):
    with path.open(encoding='utf8',newline='') as f:return list(csv.DictReader(f))


def stream(lines):
    return ''.join(q or '|' for line in lines for q in line)


def words_list(lines):
    return [q for line in lines for q in line]


def load():
    book,source=setting()
    for x in ('IT','ZL'):
        for i,p in enumerate(book,1):
            sheet,hand=source[x][p[-1]][2:]
            meta=dict(edition=x,paragraph=i,start=p[0].split(',')[0],end=p[-1].split(',')[0],
                      sheet=sheet,hand=hand,first_row=source[x][p[0]][1],last_row=source[x][p[-1]][1])
            yield meta,words(p,x,'strict',source),words(p,x,'join',source)
