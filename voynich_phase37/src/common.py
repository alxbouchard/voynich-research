from pathlib import Path
import hashlib, json, re, unicodedata
ROOT = Path(__file__).resolve().parents[1]


def read(path): return json.loads(path.read_text())
def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n')
def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def freeze():
    for path, expected in read(ROOT / 'FREEZE.json')['files'].items():
        assert sha(ROOT / path) == expected, path


def words(name):
    raw = (ROOT / 'sources' / (name + '.txt')).read_text(encoding='utf-8-sig')
    start = re.search(r'\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG EBOOK[^\n]*', raw, re.I)
    end = re.search(r'\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG EBOOK', raw, re.I)
    assert start and end and start.end() < end.start()
    text = unicodedata.normalize('NFKD', raw[start.end():end.start()].lower())
    text = ''.join(c for c in text if not unicodedata.combining(c))
    return re.findall('[a-z]+', text)


def layout(tokens, mode):
    lines, current = [], []
    for token in tokens:
        full = len(current) == 8 if mode == 'eight_words' else bool(current) and sum(map(len, current)) + len(current) + len(token) > 42
        if full:
            lines.append(current); current = []
        current.append(token)
    if current: lines.append(current)
    return lines


def write_lines(path, lines):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text('\n'.join(' '.join(line) for line in lines) + '\n')


def load_lines(path): return [line.split() for line in path.read_text().splitlines()]
