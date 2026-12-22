"""Run explicitly in .venv-videberta after the smoke test."""
import unittest
from videberta_pilot import *
class ViDeBERTaChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.t=tokenizer()
        cls.y,cls.idx,cls.frames,cls.split,cls.meta=data('smoke')
    def test_leakage(self):
        for col in LABELS+IDENTITY:
            with self.assertRaises(ValueError):check_columns(['balance',col])
        for df in self.frames.values():check_columns(df.columns,self.meta['feature_order'])
    def test_labels(self):
        self.assertTrue(np.array_equal(self.y,pd.read_csv(DATASET).origin_province.eq(HCMC)))
    def test_partitions(self):
        for mode in ('medium','smoke'):
            _,idx,_,split,_=data(mode)
            self.assertEqual(len(set(np.concatenate(idx))),len(split))
            if mode=='smoke':
                for part,ix in zip(PARTS[1:],idx[1:]):
                    g=pd.read_csv(ROOT[mode]/(part+'_probabilities.csv'))
                    for c in ['raw','full']:np.testing.assert_array_equal(g[g.condition==c].row_index,ix)
    def test_tokenization(self):
        self.assertEqual(self.t.all_special_ids,[1,2,3,0,4])
        for v in ['0123456789abcdef'*2,123,0.000053]:self.assertEqual(text(v),str(v))
        for c,df in self.frames.items():
            ix=self.idx[0][:8]
            rows,_=encode(df.iloc[ix],c,self.t)
            ids,off=arrays(c)
            for row,i in zip(rows,ix):
                self.assertEqual(row,ids[off[i]:off[i+1]].tolist())
                self.assertEqual(row.count(self.t.sep_token_id),26)
                self.assertLessEqual(len(row),256)
    def test_mask(self):
        b=next(iter(batches(self.t,arrays('raw'),self.idx[1][:2],self.y)))
        validate_batch(b,self.t)
        b['attention_mask'][0,0]=0
        with self.assertRaises(AssertionError):validate_batch(b,self.t)
    def test_model_and_reproducibility(self):
        m,_=model()
        self.assertEqual(checksum(m),read(D/'model.json')['initial'])
        m.cuda().eval()
        b=next(iter(batches(self.t,arrays('full'),self.idx[1][:2],self.y)))
        with torch.inference_mode():
            z=m(**b).logits
            self.assertEqual(tuple(z.shape),(2,2))
            torch.testing.assert_close(z,m(**b).logits,rtol=0,atol=0)
            p1=z.softmax(1)
            self.assertTrue(torch.isfinite(p1).all() and (p1>=0).all() and (p1<=1).all())
            torch.testing.assert_close(p1.sum(1),torch.ones(2,device='cuda'))
    def test_gradients(self):
        for c in ['raw','full']:
            g=pd.read_csv(ROOT['smoke']/(c+'_steps.csv'))
            self.assertEqual(len(g),8)
            self.assertTrue(np.isfinite(g).all().all())
            self.assertTrue((g[['head_grad','head_delta','backbone_grad','backbone_delta']].iloc[0]>0).all())
    def test_no_merges(self):
        g=pd.read_csv(D/'fields.csv')
        self.assertEqual(len(g),52)
        self.assertTrue((g.source_unique==g.encoded_unique).all() and not g.unknown_tokens.any())
if __name__=='__main__':unittest.main()
