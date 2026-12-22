import unittest
from b3_common import *
class Controls(unittest.TestCase):
    def test_schema(self):
        self.assertEqual(conf()['fields'],b.load('feature_schema.csv').field.tolist())
        for name in T:
            x=frame(name)
            for col in ['age','gender','full_name']:
                self.assertNotIn(col,x)
                pd.testing.assert_frame_equal(x.iloc[:32],pd.read_pickle(R/f'{name}_{col}_check.pkl').reset_index(drop=True),check_exact=True)
    def test_split(self):
        for seed in (42,43,44):
            parts=b.indices(b.load('split_indices.csv'),seed)
            self.assertEqual(len(np.unique(np.concatenate(parts))),80000)
    def test_design(self):
        self.assertEqual(len(set(expected())),96)
        self.assertEqual(len(set(tag(k[-1],k[-2]) for k in expected())),4)
        self.assertEqual([conf()['models'][f]['lr']['max_iter'] for f in A],[1000,1000,1000,5000])
    def test_bootstrap(self):
        y=np.array([0,1]*16)
        z=b.ev.paired_auc_interval(y,y,y,42,200)
        self.assertEqual(set(z.values()),{0})

