from pathlib import Path
import json
from model import assignments,expand,fit,regular,subsequence,tokens,units,visible
ROOT=Path(__file__).resolve().parents[1]


def main():
    assert units('qͥã')==['qͥ','ã']
    assert visible('qͥ')=='qi' and visible('ꝑ')=='p'
    assert assignments('qͥ','qui')==[(('qͥ','qui'),)]
    assert assignments('qͥ','que')==[]
    assert assignments('ab','ac')==[]
    assert assignments('ã','a')==[(('ã','a'),)]
    toy={'rules':{'ꝑ':{'per':{'groups':['g1','g2']},'par':{'groups':['g1','g2']}},
                  'qͥ':{'qui':{'groups':['g1','g2']}}},'words':{}}
    assert expand('ꝑ',toy)['candidates']==['par','per']
    assert expand('ꝑ',toy)['accepted'] is None
    assert expand('qͥ',toy)['accepted']=='qui'
    assert expand('qͥz',toy)['accepted']=='quiz' # No dictionary or meaning is invented.
    assert expand('ꝯ',toy)['status']=='unmapped'
    assert expand('ordinarium',toy)['accepted']=='ordinarium'
    assert expand('ꝑ'*13,toy)['status']=='overflow'
    assert tokens('VĨRO, JÆ!')==['uĩro','iae']
    assert tokens('VĨRO, JÆ!',True)==['uiro','iae']
    try:fit([{'split':'test'}])
    except AssertionError:pass
    else:raise AssertionError('held-out guard failed')
    out={'passed':True,'scope':'Mechanical constraints and test-split guard only, not unknown-key recovery or semantics.'}
    (ROOT/'development/CHECKS.json').write_text(json.dumps(out,indent=2)+'\n')
    print(out)


if __name__=='__main__':main()
