"""Post-result descriptive audit of the two upstream LSI files; not a score test."""
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
UP = ROOT / 'sources/upstream'
original = (UP / 'input/LSI_ivtff_0d_original.txt').read_bytes()
modified = (UP / 'input/LSI_ivtff_0d.txt').read_bytes()
orig = original.decode('latin1').splitlines()
mod = modified.decode('latin1').splitlines()


def records(lines):
    rows = []
    for line in lines:
        m = re.match(r'\s*(<f[^>]+>)(.*)', line)
        if m:
            rows.append((m.group(1), m.group(2).strip()))
    counts = Counter(k for k, v in rows)
    assert all(n == 1 for n in counts.values()), 'Duplicate tags need explicit handling'
    return dict(rows)


before, after = records(orig), records(mod)
missing = sorted(set(before) - set(after))
changed = [{'tag': k, 'original_tail': before[k], 'modified_tail': after[k]}
           for k in before.keys() & after.keys() if before[k] != after[k]]
readings = [(k, v) for k, v in after.items() if k.startswith('<f2v.1,')]
joined = ' '.join(re.sub(r'\s+', ' ', re.sub(r'[^a-zA-Z\s\.]', ' ', re.sub(r'<[^>]+>', ' ', v))).strip().lower()
                  for k, v in readings)
with (UP / 'input/voynich_full_transcription.csv').open() as fh:
    rows = list(csv.DictReader(fh))
row = next(r for r in rows if r['folio'] == '2v')
result = {
    'scope': 'Post-score descriptive provenance check; no official external LSI edition compared.',
    'inspection_encoding': 'Latin-1 reversible byte mapping; not an asserted editorial encoding',
    'original_sha256': hashlib.sha256(original).hexdigest(),
    'modified_sha256': hashlib.sha256(modified).hexdigest(),
    'original_lines': len(orig), 'modified_lines': len(mod),
    'modified_first_line_occurrences_in_original_1_based': [i+1 for i, s in enumerate(orig) if s == mod[0]],
    'missing_tags': missing, 'added_tags': sorted(set(after) - set(before)),
    'changed_retained_tails': sorted(changed, key=lambda x: x['tag']),
    'f2v_1_readings': readings, 'f2v_1_cleaned_concat': joined,
    'f2v_csv_prefix_matches_all_readings': row['text'].startswith(joined),
    'f2v_1_concat_character_count': len(joined),
}
path = ROOT / 'results/PROVENANCE_AUDIT.json'
path.write_text(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True)+'\n')
print(json.dumps({k: v for k,v in result.items() if k not in ['missing_tags','f2v_1_readings','f2v_1_cleaned_concat']},indent=2))
