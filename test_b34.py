import unittest
from b34_audit import *
class Checks(unittest.TestCase):
    def test_grid(self):
        self.assertEqual(len(set(keys())),144)
        self.assertEqual(len({(f,p,t,tag(c,s)) for f,p,t,s,c in keys()}),96)
        self.assertEqual(len({k[:-1] for k in keys()}),72)
    def test_inputs(self):
        x=verify();check(x['smoke']);check(x['inputs'])
        self.assertEqual(len(x['smoke']),12)
        for t in Y:
            self.assertNotIn(t,schema[t])
            if t=='balance':
                self.assertNotIn('balance_income_ratio',schema[t]);self.assertIn('monthly_ir',schema[t])
    def test_metrics(self):
        rng=np.random.default_rng(42)
        for k in [2,4,10]:
            y=np.arange(16000)%k
            z=rng.random((16000,k));z/=z.sum(1)[:,None]
            m,cm,pc=metrics(y,z,.5 if k==2 else None)
            self.assertEqual(len(pc),k)
            self.assertEqual(cm.sum(),16000)
            self.assertEqual(m['collapse'],0)
    def test_collapse(self):
        z=np.tile([.1,.7,.1,.1],(16000,1))
        m,_,_=metrics(np.arange(16000)%4,z,None)
        self.assertEqual(m['collapse'],1)
        self.assertEqual(m['missing_predictions'],3)
    def test_bootstrap(self):
        rng=np.random.default_rng(44)
        for k in [2,4,10]:
            y=np.arange(320)%k
            z=rng.integers(1,8,(len(y),k)).astype(float);z/=z.sum(1)[:,None]
            a=scorer(y,z);b=reference(y,z)
            for w in draws(y,42,20):near(a(w),b(w.astype(int)))
    def test_versions(self):
        for f in A:
            self.assertEqual(lr(f,43)[-1].max_iter,5000 if f=='mdeberta' else 1000)
if __name__=='__main__':unittest.main()
