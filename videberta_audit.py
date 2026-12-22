from videberta_pilot import *
from sklearn.metrics import confusion_matrix,roc_auc_score,precision_score,recall_score,f1_score,average_precision_score,precision_recall_curve,auc
def csv(f):return pd.read_csv(f,float_precision='round_trip')
def audit(mode):
    d=ROOT[mode]
    if mode=='sanity' and (d/'diagnostic_replay').exists():d=d/'diagnostic_replay'
    cfg=read(d/'run.json')
    assert cfg['status']=='pending_audit' and cfg['source']==sha(Path('videberta_pilot.py'))
    assert cfg['protocol']==sha(Path('VIDEBERTA_PILOT_PROTOCOL.md')) and cfg['data_code']==sha(Path('videberta_data.py'))
    y,idx,_,s,_=data('prepare' if mode=='sanity' else mode)
    split=csv(d/'split_indices.csv')
    if mode=='sanity':
        assert np.array_equal(split.row_index,read(Path('runs/phobert_official_seed42/sanity.json'))['rows'])
        assert split.row_index.isin(idx[0]).all() and y[split.row_index].sum()==8
    else:pd.testing.assert_frame_equal(split,s)
    hist=csv(d/'training_history.csv')
    assert list(hist.condition)==['raw','full']
    for r in hist.itertuples():
        g=csv(d/(r.condition+'_steps.csv'))
        tr=csv(d/(r.condition+'_trace.csv'))
        assert np.isfinite(g.to_numpy()).all() and np.isfinite(tr.select_dtypes('number')).all().all()
        assert np.array_equal(g.step,np.arange(1,r.updates+1)) and np.array_equal(g.clipped,g.norm>1)
        assert (g[['head_grad','backbone_grad','backbone_delta','head_delta']].iloc[0]>0).all()
        np.testing.assert_allclose([g.loss.mean(),g.norm.mean(),g.clipped.mean()],[r.train_loss,r.grad_mean,r.clip_rate],atol=1e-12,rtol=0)
        if mode=='sanity':
            train=csv(d/(r.condition+'_train.csv'))
            assert np.array_equal(train.row_index,split.row_index) and np.array_equal(train.label,y[train.row_index])
            assert train.probability.between(0,1).all() and r.updates<=120
            assert abs(log_loss(train.label,train.probability)-r.final_loss)<1e-5
            assert accuracy_score(train.label,train.probability>=.5)==r.accuracy_half
            passed=(tr.accuracy_half>=.9)&(tr.loss<=.7*r.initial_loss)
            assert not passed.iloc[:-1].any() and (passed.iloc[-1] or r.updates==120)
        else:assert r.updates==len(idx[0])//16
    if mode!='sanity':
        locks=read(d/'locked.json')
        assert (d/'locked.json').stat().st_mtime_ns<(d/'test_probabilities.csv').stat().st_mtime_ns
        table=csv(d/'metrics.csv')
        assert len(table)==4
        for part,ix in zip(PARTS[1:],idx[1:]):
            saved=csv(d/(part+'_probabilities.csv'))
            assert len(saved)==len(ix)*2 and saved.seed.eq(42).all()
            yy=y[ix];pair=[]
            for c in ['raw','full']:
                g=saved[saved.condition==c]
                assert np.array_equal(g.row_index,ix) and np.array_equal(g.label,yy)
                assert g.probability.between(0,1).all()
                prob=g.probability.to_numpy()
                assert np.array_equal(prob,prob.astype('float32'))
                pair.append(prob)
                t=locks['thresholds'][c]
                assert g.threshold.eq(t).all()
                if part=='validation':
                    assert choose_threshold(yy,prob)==t
                    assert sha(d/(c+'.pt'))==locks['weights'][c]
                r=table.query('part==@part and condition==@c').iloc[0]
                pred=prob>=t
                pr,rec,_=precision_recall_curve(yy,prob)
                tn,fp,fn,tp=confusion_matrix(yy,pred).ravel()
                for k,v in dict(threshold=t,accuracy=accuracy_score(yy,pred),balanced_accuracy=balanced_accuracy_score(yy,pred),precision=precision_score(yy,pred,zero_division=0),recall=recall_score(yy,pred),f1=f1_score(yy,pred),roc_auc=roc_auc_score(yy,prob),ap=average_precision_score(yy,prob),pr_auc=auc(rec,pr),brier=brier_score_loss(yy,prob),logloss=log_loss(yy,prob),tn=tn,fp=fp,fn=fn,tp=tp).items():assert abs(r[k]-v)<1e-12,(k,v,r[k])
        ci=read(d/'paired.json')
        for k,v in paired_auc_interval(yy,*pair,42,200).items():assert abs(ci[k]-v)<1e-12
    if mode=='sanity':
        assert cfg['criteria_met']==bool(((hist.accuracy_half>=.9)&(hist.final_loss<=.7*hist.initial_loss)).all())
    ok=cfg.get('criteria_met',True)
    cfg.update(audit='passed' if ok else 'failed_sanity',status='complete' if ok else 'blocked',evidence_verified=True,audit_code=sha(Path(__file__)))
    save(d/'run.json',cfg)
    if mode=='sanity' and d!=ROOT[mode]:
        parent=ROOT[mode]
        first=read(parent/'run.json')
        if first['status']=='running':
            (parent/'initial_run.json').write_bytes((parent/'run.json').read_bytes())
            first.update(status='initial_assertion_failed',audit='failed_sanity',diagnostics='diagnostic_replay/run.json')
            save(parent/'run.json',first)
    print(mode,cfg['audit'])
if __name__=='__main__':
    assert __debug__
    audit(sys.argv[1])
