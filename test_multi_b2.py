"""Read-only B2 checks. With --audit, also write audit.json once."""
import unittest, sys, itertools
import numpy as np
import pandas as pd
from sklearn.metrics import accuracy_score, balanced_accuracy_score, precision_score, recall_score, f1_score
import multi_b2 as b

class Official(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.lock=b.verify_lock()
        cls.d,_,_=b.p.load_data(b.p.DATASET)
        cls.s=b.load('split_indices.csv')
        cls.v=b.load('validation_probabilities.csv.gz')
        cls.t=b.load('test_probabilities.csv.gz')
        cls.m=b.load('metrics_24.csv')
        cls.h=b.load('validation_thresholds.csv')
        cls.y=b.labels(cls.d)
    def test_labels(self):
        data=pd.DataFrame(dict(age=[49,50,51],gender=['male','female','male']))
        result=b.labels(data)
        np.testing.assert_array_equal(result['age_ge50'],[0,1,1])
        np.testing.assert_array_equal(result['gender_female'],[0,1,0])
        self.assertEqual(sorted(y.sum() for y in self.y.values()),[35339,39992])
    def test_integrity(self):
        run=b.read(b.R/'run.json')
        b.check(run['hashes'])
        self.assertEqual(run['locked_sha256'],b.sha(b.R/'locked.json'))
        start=b.read(b.R/'test_started.json')
        self.assertLess(self.lock['locked_utc'],start['utc'])
        self.assertEqual(start['locked_sha256'],run['locked_sha256'])
        self.assertEqual(b.sha(b.S),b.sha(b.R/'split_indices.csv'))
        schema=b.load('feature_schema.csv').field.tolist()
        self.assertEqual(schema,b.pilot.fields)
        self.assertFalse(set(schema)&{'full_name','age','gender','id','exit','origin_province','row_index'})
        fc=b.load('feature_checks.csv')
        self.assertEqual(len(fc),6)
        self.assertTrue(fc[['b11_exact','gender_flip','age_flip']].all().all())
        self.assertTrue((self.h[['auc_diff','threshold_diff']]==0).all().all())
    def test_alignment(self):
        keys=set(itertools.product(self.y,['LR','HGB'],['raw','full'],[42,43,44]))
        for frame,n in [(self.v,384000),(self.t,384000),(self.h,24),(self.m,24)]:
            self.assertEqual(len(frame),n)
            self.assertEqual(set(frame.groupby(b.K).groups),keys)
            self.assertFalse(frame.isna().any().any())
        thresholds=self.h.set_index(b.K)
        for i,table in [(1,self.v),(2,self.t)]:
            for k,z in table.groupby(b.K):
                ix=b.indices(self.s,k[-1])[i]
                np.testing.assert_array_equal(z.row_index,ix)
                np.testing.assert_array_equal(z.label,self.y[k[0]][ix])
                prob=z.probability.values
                b.valid(prob)
                th=thresholds.loc[k,'threshold']
                self.assertTrue(z.threshold.eq(th).all())
                if i==1:
                    self.assertEqual(b.ev.choose_threshold(z.label.values,prob),th)
                    self.assertAlmostEqual(b.ev.roc_auc_score(z.label,prob),thresholds.loc[k,'validation_auc'],14)
    def test_metrics(self):
        m=self.m.set_index(b.K)
        for k,z in self.t.groupby(b.K):
            y,p=z.label.values,z.probability.values
            th=z.threshold.iloc[0]
            values=b.metrics(y,p,th)
            for col,val in values.items():
                self.assertAlmostEqual(m.loc[k,col],val,13)
            for col,fn in [('accuracy',accuracy_score),('balanced_accuracy',balanced_accuracy_score),
                           ('precision',precision_score),('recall',recall_score),('f1',f1_score)]:
                self.assertAlmostEqual(m.loc[k,col],fn(y,p>=th),13)
        pd.testing.assert_frame_equal(self.m[b.K+['tn','fp','fn','tp']],b.load('confusion_matrices.csv'))
    def test_bootstrap(self):
        ci=b.load('paired_intervals_12.csv')
        self.assertEqual(len(ci),12)
        self.assertFalse(ci.duplicated(b.P).any())
        pd.testing.assert_frame_equal(ci,b.intervals(self.t),atol=1e-13,rtol=0)
        summary=b.load('summary.csv').set_index(['target','model'])
        for key,g in ci.groupby(['target','model']):
            for col in ['raw','full','delta_auc']:
                self.assertAlmostEqual(summary.loc[key,col+'_mean'],g[col].mean(),13)
                self.assertAlmostEqual(summary.loc[key,col+'_std'],g[col].std(ddof=1),13)
    def test_baselines(self):
        z=b.load('baselines.csv')
        self.assertEqual(len(z),18)
        for v in z.itertuples():
            tr,_,te=b.indices(self.s,v.seed)
            y=self.y[v.target]
            prior=y[tr].mean()
            self.assertEqual(v.constant,dict(train_rate=prior,majority=float(prior>=.5),always_positive=1.)[v.baseline])
            self.assertEqual(v.roc_auc,.5)
            self.assertAlmostEqual(v.ap,y[te].mean(),14)

if __name__=='__main__':
    result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Official))
    if not result.wasSuccessful(): sys.exit(1)
    if '--audit' in sys.argv:
        b.dump('audit.json',dict(status='passed',utc=b.now(),tests=result.testsRun,
            test_names=sorted(x for x in dir(Official) if x.startswith('test_')),
            code_sha256=b.sha(__file__),run_sha256=b.sha(b.R/'run.json'),
            counts=dict(validation=len(Official.v),test=len(Official.t),thresholds=len(Official.h),
                        metrics=len(Official.m),paired_intervals=len(b.load('paired_intervals_12.csv'))),
            metrics_and_intervals_recomputed=True,validation_exact_b11=True,matched_row_order_and_labels=True,
            missing_probabilities=0,invalid_probabilities=0,duplicate_keys=0,
            geographic_hashes_unchanged=True,feature_checks_passed=6,
            limits='Checks cover direct leakage in project code, not unknown synthetic data generation.'))
