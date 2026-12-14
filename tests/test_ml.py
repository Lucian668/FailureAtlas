import unittest
from itertools import product
from failureatlas import ml


class MLTest(unittest.TestCase):
    def test_exact_small_dimension(self):
        for d in range(6):
            patterns=list(product((0,1),repeat=d))
            correct=sum(1 if sum(x)<sum(y)+1 else .5 if sum(x)==sum(y)+1 else 0 for x in patterns for y in patterns)
            self.assertAlmostEqual(ml.dimension(d)['accuracy'],correct/len(patterns)**2)

    def test_distance_limits_and_mass(self):
        self.assertEqual(ml.dimension(0)['accuracy'],1)
        self.assertEqual(ml.dimension(0)['cv'],None)
        a=[ml.dimension(d)['accuracy'] for d in range(257)]
        self.assertTrue(all(x>=y for x,y in zip(a,a[1:])))
        self.assertTrue(.5<a[-1]<.54)
        self.assertAlmostEqual(sum(ml.dimension(256)['pmf']),1)

    def test_shift_risk_and_tie(self):
        self.assertEqual(ml.shift(.95,.1)['testAccuracy'],.1)
        self.assertEqual(ml.shift(.75,.1)['selected'],'signal')
        self.assertEqual(ml.shift(.75,.1)['testAccuracy'],.75)

    def test_calibration_proper_scores(self):
        for a in (.25,1,2,4):
            perfect=ml.calibration(a,a)
            self.assertAlmostEqual(perfect['accuracy'],.75)
            self.assertAlmostEqual(perfect['gap'],0)
            for t in (.25,1,2,4):
                r=ml.calibration(a,t)
                self.assertAlmostEqual(r['accuracy'],perfect['accuracy'])
                self.assertGreaterEqual(r['brier']+1e-14,perfect['brier'])
                self.assertGreaterEqual(r['nll']+1e-14,perfect['nll'])

    def test_extreme_log_loss(self):
        # High-precision reference for a/T=16, checked independently.
        self.assertAlmostEqual(ml.calibration(4,.25)["nll"],3.725238913135367,places=12)

    def test_invalid_inputs(self):
        for d in (-1,257,2.5,True):
            with self.assertRaises(ValueError): ml.dimension(d)
        with self.assertRaises(ValueError): ml.shift(float('nan'),.5)
        with self.assertRaises(ValueError): ml.calibration(1,0)
