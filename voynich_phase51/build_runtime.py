"""Copy pinned upstream sources and apply explicit runtime compatibility edits."""
from pathlib import Path
import hashlib, json, shutil

ROOT = Path(__file__).resolve().parent
changes = []

def replace(relative, old, new, reason, expected=1):
    p = ROOT / 'runtime' / relative
    before = p.read_text()
    assert before.count(old) == expected, (relative, before.count(old))
    after = before.replace(old, new)
    p.write_text(after)
    changes.append(dict(path=relative, old=old, new=new, reason=reason,
                        before_sha256=hashlib.sha256(before.encode()).hexdigest(),
                        after_sha256=hashlib.sha256(after.encode()).hexdigest()))

for name in ['xib', 'dev_misc']:
    shutil.copytree(ROOT / 'upstream' / name, ROOT / 'runtime' / name, dirs_exist_ok=True)

replace('xib/xib/training/manager.py',
        'from cltk.phonology.old_english.orthophonology import ' + chr(92) + '\n    OldEnglishOrthophonology as oe\n', '',
        'Remove unused optional Old English import; no call to oe exists.')
replace('xib/xib/aligned_corpus/data_loader.py', 'yield batch.cuda()', 'yield batch',
        'CPU runner: do not move the aligned batch to CUDA.')
replace('xib/xib/aligned_corpus/corpus.py',
        "df.groupby('sentence_idx', sort=True)['word_idx', 'aligned_word']",
        "df.groupby('sentence_idx', sort=True)[['word_idx', 'aligned_word']]",
        'Pandas 2 uses a list for selecting multiple columns.')
replace('xib/xib/main.py', 'random_seed=True, commit_id=True)',
        'random_seed=True, commit_id=False)',
        'Sources are authenticated by the blob manifest; temporary runtime is not a git checkout.')
(ROOT / 'COMPATIBILITY.json').write_text(json.dumps(changes, indent=2) + '\n')
print(json.dumps({'runtime_created': True, 'edits': len(changes)}))
