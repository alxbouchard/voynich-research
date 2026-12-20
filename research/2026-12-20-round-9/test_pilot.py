"""Unit and adversarial tests on manufactured strings only."""
import hashlib
import itertools
import json
import random
import runpy
import unittest
from fractions import Fraction as F
from pathlib import Path

HERE=Path(__file__).resolve().parent
G,S,M,A,K,I=(runpy.run_path(str(HERE/(name+'.py'))) for name in
             ('generate','score','metrics','audit','keeper','source_index'))


class Tests(unittest.TestCase):
    def setUp(self):
        _,self.layout,self.panels=G['inputs']('development')
        self.seed=G['DEV_SEED']
        pars=[tuple('v%d_%d'%(i,k) for k in range(120)) for i in range(200)]
        self.chosen=G['select'](pars,self.layout,random.Random(43))

    def test_readers(self):
        import inspect
        self.assertEqual(inspect.getsource(G['read_paragraphs']),inspect.getsource(I['read_paragraphs']))
        data=('*** START OF THE PROJECT GUTENBERG EBOOK TEST ***\n\n'
              +('Alpha beta '*13)+'end.\n\n'+('Alpha beta '*13)+'end.\n\n'
              +'*** END OF THE PROJECT GUTENBERG EBOOK TEST ***\n')
        self.assertEqual(len(G['read_paragraphs'](data.encode())),1)

    def test_interior(self):
        for _,n,words in self.chosen.values():
            other=G['interior_reversed'](words,n)
            self.assertNotEqual(other,words)
            self.assertEqual(G['endpoints'](words,n),G['endpoints'](other,n))
            self.assertEqual(G['endpoints'](words,n)[0],words[1:4])
            pos=len(words)-len(words)//n
            self.assertEqual(G['endpoints'](words,n)[1],words[pos+1:pos+4])

    def test_fold_isolation_and_bits(self):
        # Every paragraph here has its own word identities. Any query word in
        # training proves a leak. Also use distinct per-sheet words.
        paired=[(s,j) for s,arr in self.layout.items() for j,(n,l) in enumerate(arr) if n==2]
        for omit in [False,True]:
            data={p:((p[0],str(p),str(p)),(p[0],str(p),str(p))) for p in self.chosen}
            folds,truth=G['masked_folds'](data,self.layout,self.seed,'88','source','clean',omit)
            pred=[]; pos=0
            for f in folds:
                train_words={z for row in f['train'] for w in row for z in w}
                test_words={z for row in f['queries'] for w in row for z in w}
                self.assertTrue(train_words.isdisjoint(test_words))
                held=truth['sheets'][pos]
                pos+=len(f['queries'])
                self.assertEqual(len(f['train']),sum(n for k,v in self.layout.items()
                                   if k!=held and not (omit and k.startswith('T')) for n,l in v))
                pred+=A['audit_fold'](f,'count')['literal']
            self.assertEqual(pred,truth['bits'])
            self.assertEqual(len(pred),sum(not omit or not s.startswith('T') for s,j in paired))

    def test_mask_all_recall(self):
        rows=[[[0,1,2],[0,1,2]],[[3,4,5],[3,4,5]]]*7
        q=[[0,1,2],[3,4,5],[0,1,2],[3,4,5]]
        m=S['features'](rows)
        self.assertEqual(S['choose'](m,q,'literal'),0)
        for kind in ['joint','adjusted']:
            self.assertEqual(S['choose'](m,q,kind),-1)
            self.assertEqual(S['choose'](m,[[10]*3,[20]*3,[30]*3,[40]*3],kind),-1)

    def test_symmetry_and_independent_scorer(self):
        r=random.Random(191)
        for _ in range(70):
            make=lambda:[r.randrange(24) for _ in range(3)]
            train=[[make(),make()] for i in range(60)]
            q=[make() for i in range(4)]
            model=S['features'](train)
            for kind,alt in [('joint','count'),('adjusted','weighted')]:
                got=S['choose'](model,q,kind)
                self.assertEqual(got,A['audit_fold']({'train':train,'queries':[q]},alt)['choice'][0])
                self.assertEqual(got,S['choose'](model,[q[1],q[0],q[3],q[2]],kind))
                self.assertEqual({1:0,0:1,-1:-1}[got],S['choose'](model,[q[0],q[1],q[3],q[2]],kind))

    def test_programmed(self):
        variants=dict(G['conditions'](self.chosen,self.layout,self.panels,self.seed,'101'))
        source=variants['source']
        self.assertEqual(set(variants),set(G['ARMS']))
        for s,j in G['paired_positions'](self.layout):
            self.assertEqual(sorted(source[s,j,i][1] for i in [0,1]),
                             sorted(variants['exchange'][s,j,i][1] for i in [0,1]))
        for version in G['VERSIONS']:
            data=G['variant'](variants['planted'],self.seed,'101',version)
            folds,k=G['masked_folds'](data,self.layout,self.seed,'101','planted',version)
            pr=S['section'](folds,'joint',42)
            self.assertGreaterEqual(M['evaluate'](pr['choice'],k)['score'],F(19,20))
            self.assertEqual(set(pr['literal']),{-1})

    def test_tails_and_all_ties(self):
        layout=list(M['COUNTS'].elements())
        key={'bits':[0]*42,'sheets':layout}
        self.assertEqual(M['evaluate']([-1]*42,key)['tail'],1)
        self.assertEqual(M['evaluate']([0]*42,key)['tail'],F(1,1<<42))
        r=random.Random(22)
        for k in range(1,10):
            places=r.sample(range(42),k)
            pred=[-1]*42
            for i in places:
                pred[i]=r.getrandbits(1)
            alt=A['measure'](pred,key['bits'],layout)
            got=M['evaluate'](pred,key)
            weights=[F(1,layout.count(layout[j])) for j in places]
            observed=sum(w*(1-pred[j]) for w,j in zip(weights,places))
            hits=sum(sum(v*w for v,w in zip(p,weights))>=observed
                     for p in itertools.product([0,1],repeat=k))
            self.assertEqual(got['tail'],F(hits,1<<k))
            self.assertEqual(got['tail'],F(*alt['tail']))
            self.assertEqual(got['score'],F(alt['score_num'],A['DEN']))

    def test_bounds(self):
        for k in [0,1,4,40,64,70,71,80]:
            x,y=M['cp'](k,80),A['intervals'](k)
            self.assertAlmostEqual(x['lo1'],y['lower_95'])
            self.assertAlmostEqual(x['hi1'],y['upper_95'])
        self.assertLess(M['cp'](70,80)['lo1'],.8)
        self.assertGreater(M['cp'](71,80)['lo1'],.8)
        self.assertLess(M['cp'](0,80)['hi1'],.05)
        self.assertGreater(M['cp'](1,80)['hi1'],.05)

    def test_schema(self):
        with self.assertRaises(ValueError):
            S['score']({'full':[],'without':[],'truth':{}},'joint')
        with self.assertRaises(ValueError):
            M['evaluate']([0]*42,{'sheets':['X']*42,'bits':[0]*42})
        seed=bytes(32)
        self.assertEqual(len({K['pseudonym'](seed,i) for i in range(960)}),960)
        with self.assertRaises(SystemExit):
            K['obj'](b'{"test":1,"test":2}')


if __name__=='__main__':
    unittest.main()
