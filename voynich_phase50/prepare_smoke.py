"""Technical fixture only: no natural language, no Voynich text."""
import csv, hashlib, json, random
from pathlib import Path
ROOT = Path(__file__).resolve().parent
DATA = ROOT / 'smoke_data'
DATA.mkdir(exist_ok=True)
words = ['samala', 'tanik', 'palat', 'natak', 'kilana', 'satima', 'makil', 'panisa',
         'talina', 'sakim', 'namil', 'patika', 'lapis', 'tasak', 'malina', 'kipat']
alphabet = sorted(set(''.join(words)))
rng = random.Random(50001)
symbols = list('ABCDEFGHI')
assert len(symbols) == len(alphabet)
rng.shuffle(symbols)
key = dict(zip(alphabet, symbols))
sequence = words + words[5:] + words[:5]
def saved(form, ipa=None, lang='kno'):
    return f'{lang};{form};{{{ipa or form}}}'
(DATA / 'vocab.words').write_text('\n'.join(saved(w) for w in words) + '\n')
for variant in ['base', 'rotated_labels', 'changed_unused_ipa']:
    rows = []
    for j, word in enumerate(sequence):
        encoded = ''.join(key[c] for c in word)
        target = words[(words.index(word) + 5) % len(words)] if variant == 'rotated_labels' else word
        placeholder = ('i' if variant == 'changed_unused_ipa' else 'a') * len(encoded)
        rows.append([j // 2, j % 2, saved(encoded, placeholder, 'unk'), '', saved(target), saved(target)])
    with (DATA / f'{variant}.tsv').open('w', newline='') as f:
        w = csv.writer(f, delimiter='\t', lineterminator='\n')
        w.writerow(['sentence_idx', 'word_idx', 'lost_token', 'lost_lemma', 'known_tokens', 'known_lemmas'])
        w.writerows(rows)
(DATA / 'TRUTH_NOT_TRAINING_INPUT.json').write_text(json.dumps({'key': key, 'words': words, 'sequence': sequence}, indent=2) + '\n')
protocol = {
    'claim': 'Technical CPU execution and annotation-invariance check only; NOT_TRANSLATION',
    'natural_language': False, 'voynich_input': False,
    'variants': ['base', 'rotated_labels', 'changed_unused_ipa'],
    'training_steps': 5, 'seed': 50001, 'criterion': 'all trained model tensors bitwise identical across variants',
    'not_tested': ['linguistic decipherment quality', 'TACL2021 A@10 reproduction', 'manuscript translation'],
    'files': {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(DATA.iterdir())}
}
(ROOT / 'SMOKE_PROTOCOL.json').write_text(json.dumps(protocol, indent=2) + '\n')
print(json.dumps({'words': len(words), 'training_words': len(sequence), 'sentences': len(sequence)//2, 'alphabet': len(alphabet)}))
