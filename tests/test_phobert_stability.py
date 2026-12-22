import unittest
import pandas as pd
from phobert_stability_audit import verify_steps


class StepChecks(unittest.TestCase):
    def setUp(self):
        self.steps = pd.DataFrame(dict(batch=[8,16],accumulation=8,lr=2e-5,update=1,
            overflow=0,nonfinite_parameters=None,scaled_norm=2048.,grad_norm_before_clip=2.,
            norm_after_clip=.999999,scale_before=1024.,scale_after=1024.,
            loss_mean=.7,loss_min=.6,loss_max=.8))

    def test_valid(self):
        verify_steps(self.steps,16)

    def test_reject_bad_step(self):
        for k,v in dict(update=0,overflow=1,grad_norm_before_clip=float("inf"),
                        loss_mean=float("nan"),norm_after_clip=2.,accumulation=7,
                        scaled_norm=2.,scale_after=512.,batch=7).items():
            with self.subTest(field=k), self.assertRaises(AssertionError):
                bad=self.steps.copy()
                bad.loc[0,k]=v
                verify_steps(bad,16)
