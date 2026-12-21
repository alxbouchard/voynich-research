"""No historical responses. Exercise the matching, two-way comparator and blocks."""
from collections import defaultdict, Counter
from fractions import Fraction
from itertools import product
from random import Random
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parent))
import books
import calibration as ca
import compare as c
import layout as l


class DesignTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.s,cls.ll,cls.t=l.from_csv()
        cls.frame=books.Frame(cls.s,cls.ll,cls.t)

    def test_banks(self):
        keys={books.seed(split,a,i)+extra for split,n in books.COUNT.items() for a in books.ARMS
              for i in range(n) for extra in (0,400000000,800000000)}
        self.assertEqual(len(keys),3*1250*14)
        self.assertNotIn(91352617,keys)
        self.assertEqual(len(books.NEGATIVE),10)

    def test_empty_and_obvious(self):
        for second,call in [('c',False),('b',True)]:
            letters={ed:['c' if a.j==0 else second for a in self.s] for ed in l.ED}
            d=self.frame.spec
            models=c.train_both(d,letters)
            flips=c.presentation(self.ll,11)
            out=c.evaluate(self.s,d,models,letters,flips)
            self.assertEqual(c.verdict(out,750)['called'],call)
            for cell in out[0].values():
                self.assertEqual(cell['w'] if call else cell['same'],cell['n'])
            for joint in out[1].values():
                self.assertEqual(joint['ext'],1 if call else 2048)
            self.assertEqual(c.evaluate(self.s,d,models,letters,
                                         {k:1-v for k,v in flips.items()}),out)

    def test_transfer_and_permutation(self):
        slots=self.s
        # Deterministic, opposite preferences should reverse both ways on transfer.
        letters={ed:['a' if ((s.j==0) == (s.q=='T')) else 'b' for s in slots] for ed in l.ED}
        d=self.frame.spec
        models=c.train_both(d,letters)
        flips=c.presentation(self.ll,42)
        out=c.evaluate(slots,d,models,letters,flips)
        self.assertFalse(c.verdict(out,550)['called'])
        self.assertTrue(all(k['loss']==k['n'] for k in out[0].values()))
        swapped={s.sheet for s in slots}
        out=c.evaluate(slots,d,models,letters,flips,swapped)
        self.assertTrue(c.verdict(out,750)['called'])

    def test_exact_sums(self):
        for x,y in [([1,2,3],[-1,-2,4]),([0,0,0],[-1,0,2]),([-1,-3,2],[1,0,2,4])]:
            a,b=[dict(blocks=dict(enumerate(z)),n=sum(map(abs,z))+3,net=sum(z)) for z in (x,y)]
            scores=[]
            for signs in product((-1,1),repeat=len(x+y)):
                scores.append(sum(Fraction(m*z,a['n'] if i<len(x) else b['n'])
                                  for i,(m,z) in enumerate(zip(signs,x+y))))
            self.assertEqual(c.exact_blocks(a,b),(sum(k>=scores[-1] for k in scores),len(scores)))

    def test_refits(self):
        train={i:'abcaefghijklop'[i%14] for x in self.t.values() for i in x}
        for q in c.ORDER:
            v=c.fit_one(self.frame.spec[1][q],train,details=True)
            for key,order in v['ranks'].items():
                parts=[self.s[i] for i in self.t[q] if self.s[i].sheet!=key and
                       ('hand'+self.s[i].hand)!=key]
                counts=Counter((s.loc,s.j==0) for s in parts)
                votes=[[Fraction(1,2) for _ in range(26)] for _ in range(2)]
                for i in self.t[q]:
                    a=self.s[i]
                    if a in parts:
                        votes[int(a.j>0)][ord(train[i])-97]+=Fraction(1,counts[a.loc,a.j==0])
                ratios=[u/v for u,v in zip(*votes)]
                self.assertEqual(tuple(sorted(set(ratios)).index(t) for t in ratios),order)

    def test_loss(self):
        # Explicit comma / missing even field strings versus the indexed selection.
        from reader.corpus import Line
        from plan import inventaire as iv
        for seed in [2, 97, 709, 3003, 4128]:
            masks=books.losses(Random(seed),self.frame.lengths)
            by_ed=[]
            for ed in l.ED:
                keep=set()
                for name,n in self.frame.lengths.items():
                    pos,lost=masks[ed][name]
                    line=Line(ed,0,name,'M1','B','2','B','+',False,
                              tuple('?' if i in lost else 'a' for i in range(n)),
                              tuple(',' if d==pos else '.' for d in range(n-1)))
                    keep.update((p.loc,p.j) for p in iv.candidates(line))
                by_ed.append(keep)
            common=by_ed[0]&by_ed[1]
            sel=[i for i,a in enumerate(self.s) if (a.loc,a.j) in common
                 and masks['ZL'][a.loc][0]==masks['IT'][a.loc][0]]
            self.assertEqual(sel,books.reselect(self.s,masks))
            selected=[self.s[i] for i in sel]
            ll,tt=l.roster(selected)
            self.assertNotEqual(ll,self.ll)
            used,classes=l.heldout(selected,ll)
            self.assertTrue(all(selected[t].loc not in used and selected[t].x not in classes
                                for q in tt.values() for t in q))
            ref=[iv.Join('L' if not a.j else 'M',a.loc,a.j,a.sheet,a.hand,a.currier,a.section,str(a.x))
                 for a in selected]
            edges={a.loc:('.',)*(a.n-1) for a in selected}
            for tag,v in ll.items():
                self.assertEqual(iv.allocate(ref,'L',edges,match_right=tag=='right'),
                                 [(ref[i],ref[k]) for i,k in v])

    def test_decision_limits(self):
        def stub(k):
            cell=dict(n=1000,net=2*k-1000,min_eval=1,min_refit=1)
            j=dict(score=Fraction(k,1000),ext=1,total=20)
            return {0:cell},{0:j}
        fixed=stub(550)
        self.assertTrue(c.verdict(fixed,550)['called'])
        self.assertFalse(c.verdict(fixed,575)['called'])
        fixed[0][0]['min_refit']=0
        self.assertFalse(c.verdict(fixed,550)['called'])
        self.assertFalse(c.verdict(None,550)['called'])
        work={a:[stub(575)]*9+[stub(500)]*241 for a in books.ARMS}
        self.assertEqual(ca.choose_cut(work)['selected'],600)
        work={a:[stub(750)]*9+[stub(500)]*241 for a in books.ARMS}
        self.assertFalse(ca.choose_cut(work)['qualified'])

    def test_allocation_and_mask(self):
        self.assertEqual(l.digest(l.HERE/'shape/slots.csv'),
                         '4dc58a1df9ecfcd576c0568be6883ffc37999a138d569306acc53b52d15b573b')
        for q,ix in self.t.items():
            self.assertEqual(len(ix),{'M':259,'T':577}[q])
            self.assertEqual({self.s[i].q for i in ix},{q})
        all_lines,all_x=l.heldout(self.s,self.ll)
        for v in self.t.values():
            self.assertFalse(any(self.s[i].x in all_x or self.s[i].loc in all_lines for i in v))


if __name__ == '__main__':
    unittest.main()
