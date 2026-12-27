"""Synthetic controls check the scoring code, not the historical interpretation."""
from copy import deepcopy
from fractions import Fraction
import unittest
from evaluer import distance_scores, evaluate, jsonfile, verdict, tirer


class Checks(unittest.TestCase):
    def setUp(self):
        self.d = tirer()
        self.r = jsonfile('lectures.json')
        self.f = jsonfile('fiches.json')

    def test_locked(self):
        self.assertEqual(self.d,jsonfile('tirage.json'))
        self.assertEqual([m['site'] for m in self.d.values()],[7,10,6,1,5,4,8,2,9,3])
        self.assertEqual(''.join(t['attendu'] for t in self.d.values()),'XXBCXCDXXC')
        self.assertEqual(''.join(t['piege'] for t in self.d.values()),'DDCBDDAADA')

    def test_simple(self):
        obs=[3,2]
        options=dict(A=[1,0],B=[3,2],C=[3,2],D=[6,2])
        use,tie,credit=distance_scores(obs,options)
        self.assertEqual((use,tie),([0,1],['B','C']))
        self.assertEqual(credit['C'],Fraction(1,2))
        self.assertEqual(sum(credit.values()),1)

    def test_relative_distance(self):
        # Equal absolute error in the first dimension, unequal relative error.
        self.assertEqual(distance_scores([3,0],dict(A=[2,0],B=[4,0],C=[0,0],D=[7,0]))[1],['B'])

    def test_missing_not_zero(self):
        opts=dict(A=[1,0],B=[None,1],C=[1,2],D=[0,3])
        self.assertEqual(distance_scores([0,0],opts)[:2],([1],['A']))
        self.assertEqual(distance_scores([0,None],opts)[2]['B'],Fraction(1,4))

    def test_joint(self):
        self.assertTrue(verdict(4,5,0,Fraction(7,4),0))
        for args in [(3,5,0,1,0),(4,5,0,4,0),(5,4,0,1,0),(5,5,1,1,0),(5,5,0,1,1)]:
            self.assertFalse(verdict(*args))

    def test_incomplete(self):
        broken=deepcopy(self.r)
        del broken['L01']['azur']['choix']
        with self.assertRaises(ValueError):
            evaluate(self.d,broken,self.f)

    def test_synthetic_positive_then_inversion(self):
        sample=deepcopy(self.r)
        for k,m in self.d.items():
            for obs in sample[k].values():
                obs['choix']=m['attendu']
        a=evaluate(self.d,sample,self.f)[1]
        self.assertTrue(a['validation_sur_plans'])
        self.assertFalse(a['application_au_voynich'])
        sample['L08']['ocre']['choix']=self.d['L08']['piege']
        self.assertFalse(evaluate(self.d,sample,self.f)[1]['validation_sur_plans'])

    def test_abstention_only(self):
        abstain=deepcopy(self.r)
        for pair in abstain.values():
            for obs in pair.values():
                obs['choix']='X'
        a=evaluate(self.d,abstain,self.f)[1]
        self.assertEqual(a['lecteurs']['azur']['abstentions_absents'],5)
        self.assertFalse(a['validation_sur_plans'])

    def test_recorded(self):
        _,a=evaluate(self.d,self.r,self.f)
        self.assertEqual(a,jsonfile('resultats.json'))
        self.assertEqual(a['reference_fraction'],'7/4')
        self.assertEqual(a['accords'],9)
        self.assertEqual(a['montages_choisis_par_les_deux'],1)
        for who,count in [('azur',3),('ocre',2)]:
            s=a['lecteurs'][who]
            self.assertEqual((s['correct_presents'],s['abstentions_absents'],s['montages']),
                             (count,4,1))
        self.assertFalse(a['validation_sur_plans'])


if __name__=='__main__':
    unittest.main()
