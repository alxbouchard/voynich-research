import json
from study import repetition_gcd, anchor_fits, count_options, counts

def run():
    vals=list(range(26)); syms=[chr(65+n%7) for n in vals]
    g,_=repetition_gcd(vals,syms)
    assert g==7 and {'m':7,'a':1,'b':0} in anchor_fits(vals,g)['modular']
    # Force the same symbol to correspond to adjacent, unequal residues.
    bad=syms[:];bad[-1]=bad[-2]
    assert repetition_gcd(vals,bad)[0]==1
    assert not anchor_fits(vals,1)['modular']
    assert repetition_gcd(vals,[None]*26)[0]==0
    assert anchor_fits(vals,0)['integer']==[{'a':'1','b':'0'}]
    assert anchor_fits([4*n for n in vals],0)['integer']==[{'a':'1/4','b':'0'}]
    assert count_options('ab,cd.ef,gh','words')==[2,3,4]
    assert count_options('chckhsh','eva_codes')==[7]
    assert count_options('chckhsh','bench_units')==[3]
    assert count_options('c.h','bench_units')==[2]
    assert count_options('qot[ch:ee]y','bench_units')==[5,6]
    assert counts([2,3,4],'paragraph_before',[True,False,True])==[0,2,0]
    return {'passed':True,'known_period':7,'deliberate_contradiction_rejected':True,
            'unknowns_unconstrained':True,'independent_spaces_retained':True,
            'scope':'Arithmetic and parsing controls; not historical decipherment.'}

if __name__=='__main__': print(json.dumps(run(),indent=2))
