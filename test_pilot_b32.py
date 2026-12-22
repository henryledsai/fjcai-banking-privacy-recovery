import unittest
from pilot_b32 import *
from paired_b32 import paired
def fixture(k):
    y=np.repeat(np.arange(k),[2+i for i in range(k)])
    z=pd.DataFrame(np.eye(k)[y],columns=[f'p{i}' for i in range(k)])
    z.insert(0,'label',y);z.insert(0,'row_index',np.arange(len(y)))
    return z
class Checks(unittest.TestCase):
    def test_inputs(self):
        cfg=read(R/'locked_protocol.json')
        self.assertEqual(cfg['hashes'],integrity())
        self.assertEqual(cfg['features'],schemas())
        for t,br in D:
            self.assertNotIn(t,schemas()[t+'_'+br])
    def test_balance(self):
        for seed in SEEDS:
            d,tr,va=inputs(seed)
            self.assertFalse(set(tr)&set(va))
            names,m,ys=labels(d,tr,va)
            self.assertEqual(m,d.loc[tr,'balance'].median())
            self.assertEqual(int(ys['balance'].loc[tr].sum()),24000)
            self.assertEqual([len(names[t]) for t in T],[4,10,2])
            self.assertEqual(names['occupation'],sorted(names['occupation']))
    def test_identity(self):
        for k in [2,4,10]:
            f=fixture(k)
            result=paired(f,f,k,reps=12)
            for item in result.values():self.assertEqual(set(item.values()),{0.})
    def test_direction(self):
        f=fixture(2);r=f.copy()
        r[['p0','p1']]=r[['p1','p0']].to_numpy()
        self.assertEqual(set(paired(r,f,2,8)['roc_auc'].values()),{1.})
    def test_refuse(self):
        f=fixture(4)
        a=f.copy();a.loc[0,'row_index']=a.loc[1,'row_index']
        b=f.copy();b.loc[0,'label']=1
        c=f.copy();c.loc[0,'p0']=.9
        for bad in [a,b,c,f.iloc[::-1],f.iloc[2:],f.rename(columns={'p1':'x'})]:
            with self.assertRaises(ValueError):paired(f,bad,4,2)
    def test_macro_all_classes_and_ties(self):
        f=fixture(4);u=f.copy();u.iloc[:,2:]=.25
        metrics,cm,per=measure(u.label.to_numpy(),u.iloc[:,2:].to_numpy())
        self.assertEqual(cm[:,0].sum(),len(u))
        self.assertAlmostEqual(metrics['macro_f1'],(4/(2+len(u)))/4)
        self.assertEqual(len(per),4)
        z=paired(u,f,4,12)
        self.assertAlmostEqual(z['macro_f1']['delta'],1-metrics['macro_f1'])
        self.assertEqual(z['auc_ovr_macro']['delta'],.5)
    def test_resample_consistency(self):
        f=fixture(4);q=f.copy()
        q.iloc[::3,2:]=.25
        a=paired(f,q,4,10);b=paired(q,f,4,10)
        for key in a:
            self.assertAlmostEqual(a[key]['upper'],-b[key]['lower'])
            self.assertAlmostEqual(a[key]['delta'],-b[key]['delta'])
    def test_prior(self):
        y=np.tile(np.arange(10),4)
        self.assertEqual(list(baselines(y,y,42,'occupation')),list(baselines(y,y,42,'occupation')))
    def test_threshold(self):
        p=np.array([.1,.2,.7,.8]);y=np.array([0,0,1,1])
        self.assertEqual(ev.choose_threshold(y,p),.5)
        self.assertEqual(measure(y,np.c_[1-p,p],.5)[0]['roc_auc'],1.)
if __name__=='__main__':unittest.main()
