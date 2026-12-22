"""Small regression tests on the frozen software. No network or original editions."""
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import audit
import fetch_controls
from inventory import readcsv, HERE
import measure
import printed
import replay
import sparse_cases
import stimuli


class Controls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rd = stimuli.learner()

    def test_gates(self):
        self.assertEqual(measure.verdict(27,24,4),(0,0,0))
        self.assertEqual(measure.verdict(28,23,4),(1,0,0))
        self.assertEqual(measure.verdict(28,24,3),(1,1,0))
        self.assertEqual(measure.verdict(28,24,4),(1,1,1))
        self.assertEqual((audit.boundary(1000,True),audit.boundary(1000,False)),(822,38))
        self.assertLess(measure.limits(821,1000)[0],.8)
        self.assertGreaterEqual(measure.limits(822,1000)[0],.8)
        self.assertGreater(measure.limits(39,1000)[1],.05)
        self.assertLessEqual(measure.limits(38,1000)[1],.05)
        self.assertAlmostEqual(measure.cdf(12,40,.5),.008294501687487355)

    def test_calibration_terms(self):
        audit.verify_table()
        self.assertEqual(self.rd.cue,{k:v*16 for k,v in audit.WEIGHTS.items()})
        self.assertEqual(set(self.rd.pairs.values()),{0})
        self.assertEqual(set(self.rd.tokens.values()),{0})

    def test_blind_and_positive(self):
        for f in stimuli.FAMILIES:
            frame=stimuli.scene(2,f,Random(123))
            a=stimuli.card(f,frame,0,1)
            b=stimuli.card(f,frame,1,1)
            self.assertEqual(a,b[2:]+b[:2])
            self.assertEqual(a==b,f in stimuli.NEGATIVE)
            if f in {'reference','mechanical','unfamiliar'}:
                self.assertTrue(stimuli.is_same_inventory(a[0],b[0]))
            if f in {'template','copy','picture'}:
                with self.assertRaises(ValueError):
                    stimuli.writer(f,frame,0)
            if f in {'reference','mechanical','direct'}:
                self.assertEqual([self.rd.predict(q)[0] for q in a],[0,0,1,1])
            if f=='unfamiliar':
                self.assertEqual(self.rd.predict(a[0]),self.rd.predict(b[0]))

    def test_twin(self):
        ref=list(stimuli.book('reserve','reference',31))
        fake=list(stimuli.book('reserve','twin',31))
        self.assertEqual([a[:2] for a,_,_,_ in ref],[b[:2] for b,_,_,_ in fake])
        self.assertNotEqual([y for _,y,_,_ in ref],[z for _,z,_,_ in fake])

    def test_candidates(self):
        self.assertEqual(self.rd.predict((0,1,2)),(-1,'missing'))
        self.assertEqual(self.rd.predict((1,0,3,2)),(0,'rank'))
        self.assertEqual(self.rd.predict((0,1,3,2)),(1,'rank'))
        w=stimuli.word('former')
        self.assertEqual(self.rd.predict((0,1,w,2,w,3)),(-1,'conflict'))
        self.assertEqual(self.rd.predict((0,1,2,w,3)),(1,'cue'))
        self.assertEqual(printed.intervals('669-676|666-676'),((666,676),))
        with self.assertRaises(ValueError):
            printed.marked('A B March June',(((0,2),),((1,3),)),(3,6))

    def test_sparse(self):
        cases=sparse_cases.expand()
        self.assertEqual(sparse_cases.sparse(cases),[
            {**r,'tokens':int(r['tokens'])} for r in readcsv(HERE/'results/positions.csv')])
        for tier,num,key,tag,line,x,y in cases:
            hit=self.rd.predict(x)
            self.assertEqual(hit[0],audit.decode(x))
            for swap in (stimuli.swap_options,stimuli.swap_subjects):
                self.assertEqual(self.rd.predict(swap(x))[0],1-hit[0])
        with TemporaryDirectory() as folder:
            sparse_cases.replay(Path(folder))

    def test_inventory(self):
        replay.check_tables()
        with TemporaryDirectory() as d:
            path=Path(d)
            for unsafe in ('../test','/file','file','a//b','b/../a'):
                (path/'MANIFEST.sha256').write_text('0'*64+'  '+unsafe+'\n')
                with self.assertRaises(ValueError):
                    replay.manifest_check(path)

    def test_acquisition_stops_early(self):
        with TemporaryDirectory() as d, patch.object(fetch_controls,'build_opener') as ctor:
            path=Path(d)
            refusal=path/'3003.txt'
            refusal.write_bytes(b'unexpected edition')
            with self.assertRaises(ValueError):
                fetch_controls.fetch(path)
            ctor.return_value.open.assert_not_called()
            self.assertEqual(refusal.read_bytes(),b'unexpected edition')
            with self.assertRaises(ValueError):
                fetch_controls.fetch(HERE/'controls')
        with self.assertRaises(ValueError):
            fetch_controls.NoRedirect().redirect_request(None,None,302,None,None,'https://example.org/')


if __name__=='__main__':
    unittest.main()
