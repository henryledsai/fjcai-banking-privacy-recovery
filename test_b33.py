import unittest
from audit_b33 import *
from paired_b32 import paired
class TestOfficial(unittest.TestCase):
    def compare(self,k):
        rng=np.random.default_rng(15)
        y=np.arange(k*22)%k
        zs=[rng.integers(1,5,(len(y),k)).astype(float) for _ in range(2)]
        for a in zs:a/=a.sum(1)[:,None]
        frames=[pd.DataFrame(dict(row_index=np.arange(len(y)),label=y,**{f'p{i}':v for i,v in enumerate(z.T)})) for z in zs]
        old=paired(*frames,k,120,43)
        f=[scorer(y,z) for z in zs];g=[reference(y,z) for z in zs]
        dist=[]
        for w in draws(y,43,120):
            self.assertTrue(np.all(np.bincount(y,w)==22))
            for i in range(2):near(f[i](w),g[i](w.astype(int)))
            dist.append(np.subtract(f[1](w),f[0](w)))
        for i,a in enumerate(old.values()):near([a['lower'],a['upper']],np.quantile(np.array(dist)[:,i],[.025,.975]))
    def test_binary(self):self.compare(2)
    def test_four(self):self.compare(4)
    def test_ten(self):self.compare(10)
    def test_constant(self):
        near(scorer(np.array([0,1]),np.full((2,2),.5))(np.ones(2)),[.5])
    def test_invalid(self):
        for x in [np.nan,np.inf,-.01,1.2,.6]:
            with self.assertRaises(AssertionError):validate([0,1],np.array([[.5,x],[.2,.8]]))
    def test_pair_keys(self):
        pairs=list(pairdefs())
        self.assertEqual(len(set(pairs)),36)
        for family,n in B['families'].items():self.assertEqual(sum(r[0]==family for r in pairs),n)
    def test_threshold(self):
        m,cm,_=measure(np.array([0,1]),np.array([[.6,.4],[.5,.5]]),.5)
        self.assertEqual(cm.trace(),2)
    def test_lock(self):
        with guard():
            with (O/'process.lock').open('a+b') as h, self.assertRaises(OSError):msvcrt.locking(h.fileno(),msvcrt.LK_NBLCK,1)
    def test_baseline(self):
        cfg=verify()
        a=table('baseline_comparison.csv')
        assert len(a)==144 and not a.duplicated(K+['baseline']).any()
        for s in SEEDS:
            d,tr,te,y=testdata(s,cfg)
            for i,t in enumerate(T):
                prior=np.bincount(y[t].loc[tr])/48000
                k=len(prior);actual=y[t].loc[te].values
                random=np.random.default_rng([s,i]).choice(k,16000,p=prior)
                for typ,pred in [('majority',np.full(16000,prior.argmax())),('train_prior',np.full(16000,prior.argmax() if k>2 else 1)),('random_train_prior',random)]:
                    val=sm.roc_auc_score(actual,pred) if k==2 else sm.f1_score(actual,pred,average='macro')
                    part=a[(a.target==t)&(a.seed==s)&(a.baseline==typ)]
                    near(part.reference,val);near(part.delta,part.score-val)
if __name__=='__main__':unittest.main()

