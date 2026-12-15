"""Known-answer checks of finite equations; no manuscript data loaded."""
from equations import solve, decode
from data import ROOT, save


def run():
    base = [{'plain': 'ab', 'cipher': 'QRS'}, {'plain': 'ba', 'cipher': 'RSQ'}, {'plain': 'aa', 'cipher': 'QQ'}]
    checks = []
    for reverse, suffix in [(False, ''), (True, ''), (False, 'Z'), (True, 'Z')]:
        encoded = [{'plain': p['plain'], 'cipher': (p['cipher'] + suffix)[::-1] if reverse else p['cipher'] + suffix} for p in base]
        out = solve(encoded)
        truth = {'direction': -1 if reverse else 1, 'suffix': suffix, 'code': {'a': 'Q', 'b': 'RS'}}
        assert out['status'] == 'unique_on_covered_letters', out
        assert out['models'] == [truth], out
        assert all(decode(p['cipher'], truth)['text'] == p['plain'] for p in encoded)
        checks.append({'name': 'known_rule_' + str(reverse) + '_' + suffix, 'passed': True})
    for name, fixture in [
        ('injectivity', [{'plain': 'ab', 'cipher': 'QQ'}]),
        ('repeated_letter', [{'plain': 'aba', 'cipher': 'QRS'}]),
        ('repeated_cipher', [{'plain': 'abcde', 'cipher': 'QRSTQ'}]),
        ('prefix_collision', base + [{'plain': 'ac', 'cipher': 'QQS'}, {'plain': 'cc', 'cipher': 'QSQS'}]),
    ]:
        out = solve(fixture)
        assert out['status'] == 'inconsistent', (name, out)
        checks.append({'name': name, 'passed': True})
    assert solve([{'plain': 'ab', 'cipher': 'QR'}])['status'] == 'ambiguous'
    checks.append({'name': 'multiple_models', 'passed': True})
    assert solve(base, node_limit=0)['status'] == 'resource_limit'
    checks.append({'name': 'resource_limit_is_not_inconsistency', 'passed': True})
    out = decode('QX', {'direction': 1, 'suffix': '', 'code': {'a': 'Q'}})
    assert out['text'] == 'a?' and out['errors'] == [[0, 'unknown_code', 1]]
    checks.append({'name': 'unknown_value_not_completed', 'passed': True})
    return {'checks': checks, 'passed': all(c['passed'] for c in checks), 'scope': 'software checks, not historical calibration'}


if __name__ == '__main__':
    save(ROOT / 'development' / 'checks.json', run())
