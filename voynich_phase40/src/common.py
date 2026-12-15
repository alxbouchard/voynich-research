from pathlib import Path
import json,hashlib,re,unicodedata
ROOT=Path(__file__).resolve().parents[1]
ABC='abcdefghijklmnopqrstuvwxyz'
GLYPHS='0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ'
ANCHORS='alfa bravo charlie delta echo foxtrot golf hotel india juliett kilo lima mike november oscar papa quebec romeo sierra tango uniform victor whiskey xray yankee zulu'.split()
WITNESS='the quick brown fox jumps over the lazy dog'.split()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text())
def save(p,v):
    p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
def write(p,s):
    p.parent.mkdir(parents=True,exist_ok=True);p.write_text(s+'\n')
def norm(s):
    s=s.lower().replace('œ','oe').replace('æ','ae')
    s=''.join(c for c in unicodedata.normalize('NFKD',s) if not unicodedata.combining(c))
    return ' '.join(re.findall('[a-z]+',s))
def frozen(runtime=False):
    for n,h in read(ROOT/'FREEZE.json')['files'].items():
        if runtime and not(n.startswith('src/') or n=='PROTOCOL.json'):continue
        assert sha(ROOT/n)==h,n
def fresh(p):
    assert not p.exists(),f'Refusing to overwrite {p}';p.mkdir(parents=True)
