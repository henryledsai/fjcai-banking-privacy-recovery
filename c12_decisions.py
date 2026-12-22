from c12_data import *
z=rd(Z/'test_probabilities.csv.gz')
rows=[]
for k,g in z[z.fit_condition.isin(['raw','full'])].groupby(key):
 t,l,s=k;pair={}
 for c,b in g.groupby('fit_condition'):
  r=m[(m.task==t)&(m.model==l)&(m.seed==s)&(m.condition==c)].iloc[0]
  pair[c]=(b.row_index.to_numpy(),b.label.to_numpy(),b.probability.to_numpy()>=r.threshold,r)
 ids,y,raw,r=pair['raw'];idx,yy,full,f=pair['full']
 assert np.array_equal(ids,idx) and np.array_equal(y,yy)
 changed=int((raw!=full).sum())
 better=int(((raw!=y)&(full==y)).sum());worse=int(((raw==y)&(full!=y)).sum())
 assert better+worse==changed and worse-better==f.fp+f.fn-r.fp-r.fn
 rows.append(dict(zip(key,k),decision_changes=changed,corrected=better,new_errors=worse,net_errors=worse-better))
save(D/'decision_changes.csv',rows)
print(pd.DataFrame(rows).to_string(index=False))

