"""Fresh controlled encodings, with answers stored separately from solver inputs."""
import random, string
from common import ROOT, read, save, words, layout, write_lines, freeze
ALPHABET = string.ascii_lowercase


def permutation(rng, deranged=False):
    while True:
        values = list(ALPHABET); rng.shuffle(values)
        if not deranged or all(a != b for a, b in zip(ALPHABET, values)):
            return dict(zip(ALPHABET, values))


def main():
    freeze()
    assert not (ROOT / 'data/CASES.json').exists()
    protocol = read(ROOT / 'PROTOCOL.json')
    sources = {name: words(name) for name in protocol['authors']}
    ranges, cases = [], []
    for ai, name in enumerate(protocol['authors']):
        assert len(sources[name]) >= 69400
        for block, start in enumerate([36000,54000]):
            pieces = {stage: sources[name][start+offset:start+offset+size]
                      for stage, offset, size in [('fit',0,8000),('witness',8200,3000),('transfer',11400,4000)]}
            ranges.append({'author':name,'block':block,'source_word_count':len(sources[name]),
                           'intervals':{stage:[start+offset,start+offset+size] for stage, offset, size in [('fit',0,8000),('witness',8200,3000),('transfer',11400,4000)]}})
            for li, mode in enumerate(protocol['layouts']):
                condition = ai*4 + block*2 + li
                for fi, family in enumerate(protocol['families']):
                    case = f'c{condition:02d}_{family}'
                    seed = 370000 + 100*condition + fi
                    rng = random.Random(seed)
                    base = permutation(rng)
                    special = permutation(rng, True)
                    changed = permutation(rng)
                    while any(changed[c] == special[c] for c in ALPHABET): changed = permutation(rng)
                    if family == 'identity': special = dict(zip(ALPHABET, ALPHABET))
                    marker = base['x']
                    if family == 'nonce':
                        vocab = sorted({''.join(rng.choices(ALPHABET,k=rng.randint(3,8))) for _ in range(450)})[:400]
                        assert len(vocab) == 400
                        clear_pieces = {stage: rng.choices(vocab,k=len(tokens)) for stage,tokens in pieces.items()}
                    else: clear_pieces = pieces
                    truth = {'case':case,'family':family,'author':name,'block':block,'layout':mode,'seed':seed,
                             'base_key':base,'fit_special':special,'changed_special':changed,'marker':marker,
                             'target':'Normalize only first characters at line starts to the base cipher alphabet; no plaintext supplied to solver.'}
                    for stage,tokens in clear_pieces.items():
                        lines = layout(tokens,mode)
                        cipher=[]
                        active = changed if family == 'changed_key' and stage != 'fit' else special
                        for line in lines:
                            encoded=[''.join(base[c] for c in w) for w in line]
                            if family == 'prefix': encoded[0] = marker + encoded[0]
                            elif family == 'random_initial': encoded[0] = rng.choice(ALPHABET) + encoded[0][1:]
                            elif family == 'mixed_key':
                                selected = changed if rng.random() < 0.25 else special
                                encoded[0] = selected[encoded[0][0]] + encoded[0][1:]
                            else: encoded[0] = active[encoded[0][0]] + encoded[0][1:]
                            cipher.append(encoded)
                        write_lines(ROOT/'data/cases'/case/(stage+'.txt'),cipher)
                        write_lines(ROOT/'data/answers'/case/(stage+'.txt'),lines)
                    save(ROOT/'data/answers'/case/'truth.json',truth)
                    cases.append({k:truth[k] for k in ['case','family','author','block','layout','seed']})
    assert len(cases)==84
    save(ROOT/'data/CASES.json',cases)
    save(ROOT/'data/SOURCE_RANGES.json',ranges)
    print('Generated84 cases; six fresh literary triples, twelve nonce streams, seven families.')


if __name__=='__main__': main()
