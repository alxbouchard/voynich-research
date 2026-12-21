"""Fit all four tables using only training rows after successful validation."""
from pathlib import Path
from string import ascii_lowercase as ABC
from collections import Counter
from hashlib import sha256
import sys
import re

sys.path.insert(0, str(Path(__file__).resolve().parent))
import layout as l
import compare as c
import audit_banks

LOCK={
    'shape/slots.csv':'4dc58a1df9ecfcd576c0568be6883ffc37999a138d569306acc53b52d15b573b',
    'compare.py':'02e75e340c59b268f2c3e05735c10784d238be81a4d662e85f0fedef03e6ca3d',
    'layout.py':'03e1d5d353e08a9a7543e64521595f23963d8270e8f3588fdaf8fb3ad4f1bdd9',
    'calibration.py':'52e62f223a5c5f2207eb008c5410ccb33263a5fd25bae805e77e1e23e79e9640',
    'books.py':'789f7d8c29612c52750b829c589ed12d1421003fea8f4a20b08e93b817861cdb'
}
FILES={'ZL':('ZL3b-n.txt','bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc'),
       'IT':('IT2a-n.txt','7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5')}
CUTOFF=675
HISTORY_SEED=91352617


def check(folder):
    l.check_plan()
    for path,expected in LOCK.items():
        l.require(l.digest(l.HERE/path)==expected,'program or frame changed '+path)
    audit=audit_banks.run(folder)
    l.require(audit['passed'] and audit['threshold']==CUTOFF,'bank failed')
    l.require(l.digest(folder/'cut.json')==
              'c1f8acd98561bbaef831efc01b10fccf36b0a0bbbbd6b89b9a91a6e23b5c3ef5','changed grid')
    l.require(l.digest(folder/'fresh.csv')==
              '4fa796fdace9aa78772fe732d4d3bfd9f28045311bdccfb22ceec60eda9f5440','changed bank')
    return audit


def read_only(folder,slots,allowed,forbidden):
    """Read just the allowed fields. Hash the complete file, select by address before field parsing."""
    by_loc={}
    for i in sorted(allowed):
        a=slots[i]
        l.require(a.loc not in forbidden,'test row in training')
        by_loc.setdefault(a.loc,[]).append((a.j,i,a.n))
    out={}
    for ed,(file,h) in FILES.items():
        raw=(folder/file).read_bytes()
        l.require(sha256(raw).hexdigest()==h and raw.isascii(),'ASCII source '+ed)
        result={}
        for line in raw.splitlines():
            if not line.startswith(b'<f'):
                continue
            header,_,body=line.partition(b'>')
            loc=header.split(b',')[0][1:].decode('ascii')
            if loc not in by_loc:
                continue
            l.require(header[-4:] in (b',+P0',b',@P0',b',*P0') and b'<%>' not in body,'wrong type')
            ws=re.sub(rb'<[!$@][^>]*>',b'',body.strip()).split(b'.')
            for j,i,n in by_loc[loc]:
                l.require(len(ws)==n and re.fullmatch(b'[a-z]+',ws[j+1]) and i not in result,'field')
                result[i]=chr(ws[j+1][0])
        l.require(set(result)==set(allowed),'missing training or test sites')
        out[ed]=result
    return out


def learn(data,banks,out):
    audit=check(banks)
    slots,lists,train=l.from_csv()
    lines,forms=l.heldout(slots,lists)
    allowed=set(train['T']) | set(train['M'])
    l.require(not any(slots[i].x in forms for i in allowed),'held-out X')
    z=read_only(data,slots,allowed,lines)
    d=c.design(slots,lists,train)
    weights=c.train_both(d,z,details=True)
    out.mkdir(exist_ok=False)
    l.save_json(out/'weights.json',weights)
    rows=[]
    for ed in l.ED:
        for q in l.QQ:
            keys=weights[ed][q]
            votes=keys['votes_including_half']
            for j,letter in enumerate(ABC):
                rows.append(dict(edition=ed,source=q,target=c.OTHER[q],letter=letter,
                                 denominator=keys['scale'],start=votes[0][j]-keys['scale']//2,
                                 interior=votes[1][j]-keys['scale']//2,
                                 rank=keys['ranks']['full'][j]))
    l.save_csv(out/'table.csv',rows)
    # Raw rows never include a whole Y token.
    ix=sorted(allowed)
    rows=[dict(site=i,loc=slots[i].loc,anchor=slots[i].j+1,role='I' if slots[i].j else 'L',
               sheet=slots[i].sheet,hand=slots[i].hand,x=slots[i].x,ZL=z['ZL'][i],IT=z['IT'][i])
          for i in ix]
    l.save_csv(out/'training.csv',rows)
    receipt=dict(calibration=audit,excluded_lines=len(lines),excluded_x=len(forms),n=len(ix),
                 fit_rows=len(set(slots[i].loc for i in ix)),
                 data={ed:h for ed,(_,h) in FILES.items()},comparison_seed=HISTORY_SEED,
                 files={name:l.digest(out/name) for name in ('training.csv','table.csv','weights.json')})
    l.save_json(out/'fit.json',receipt)
    print('Four tables from',len(allowed),'positions. Excluded',len(lines),'lines and',len(forms),'anchor classes.')


if __name__=='__main__':
    if len(sys.argv)!=4:
        raise SystemExit('python3 -I -B learn.py DATA BANKS NEW_FOLDER')
    learn(*(Path(a) for a in sys.argv[1:]))
