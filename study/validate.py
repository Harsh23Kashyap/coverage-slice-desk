"""Independent saved-tree traversal and quantile/rank checks, without runner imports."""
import hashlib,json,math,statistics
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1];P=ROOT/'results'
def check(a,b,tol=1e-9):assert np.allclose(a,b,atol=tol,rtol=1e-10),(np.max(abs(np.asarray(a)-np.asarray(b))),tol)
def parse_original(name):
 folder=ROOT/'sources'/name
 if name=='concrete':
  import xlrd
  s=xlrd.open_workbook(str(folder/'Concrete_Data.xls')).sheet_by_index(0);a=np.array([s.row_values(i) for i in range(1,s.nrows)],float)
 elif name=='energy':
  import openpyxl
  s=openpyxl.load_workbook(folder/'ENB2012_data.xlsx',read_only=True,data_only=True).active;a=np.array([list(row)[:9] for row in list(s.values)[1:] if isinstance(row[0],(int,float))],float)
 else:
  file='airfoil_self_noise.dat' if name=='airfoil' else 'yacht_hydrodynamics.data';a=np.array([[float(v) for v in line.split()] for line in (folder/file).read_text().splitlines() if line.strip()])
 return a[:,:-1],a[:,-1]
def predict(tree,x):
 out=np.empty(len(x));todo=[(0,np.arange(len(x)))];x=x.astype(np.float32).astype(np.float64)
 while todo:
  node,rows=todo.pop()
  if not len(rows):continue
  left=tree['left'][node]
  if left<0:out[rows]=tree['value'][node];continue
  selected=x[rows,tree['feature'][node]]<=tree['threshold'][node];todo.append((left,rows[selected]));todo.append((tree['right'][node],rows[~selected]))
 return out
def main():
 manifest=json.loads((P/'terminal-manifest.json').read_text());assert manifest['state']=='terminal' and manifest['models']==32
 for file,sha in manifest['files'].items():assert hashlib.sha256((P/file).read_bytes()).hexdigest()==sha
 source=json.loads((ROOT/'SOURCE_MANIFEST.json').read_text());data=json.loads((P/'datasets.json').read_text());runs=json.loads((P/'runs.json').read_text());assert len(runs)==32;tree_cells=0;interval_cells=0;records=[]
 for name,d in data.items():
  for file,sha in source[name]['files'].items():assert hashlib.sha256((ROOT/'sources'/name/file).read_bytes()).hexdigest()==sha
  x,y=parse_original(name);assert np.array_equal(x,d['features']) and np.array_equal(y,d['target'])
 for r in runs:
  name=r['dataset'];x=np.array(data[name]['features']);y=np.array(data[name]['target']);seed=r['seed'];parts=[]
  for row in x:
   key=','.join(format(float(v),'.17g') for v in row);number=int(hashlib.sha256((str(seed)+'|'+key).encode()).hexdigest()[:16],16)/18446744073709551616;parts.append(0 if number<.6 else 1 if number<.8 else 2)
  assert parts==r['split'];tr=np.flatnonzero(np.array(parts)==0);ca=np.flatnonzero(np.array(parts)==1);te=np.flatnonzero(np.array(parts)==2);assert ca.tolist()==r['calibration_ids'] and te.tolist()==r['test_ids'];threshold=float(np.median(x[tr,0]));assert threshold==r['group_threshold'];groups=(x[:,0]>threshold).astype(int);assert groups.tolist()==r['all_groups']
  model=json.loads((P/r['model_file']).read_text());assert len(model['trees'])==64;assert model['parameters']['min_samples_leaf']==5;tp=np.array([predict(t,x) for t in model['trees']]);tree_cells+=tp.size;mu=tp.sum(0)/64;floor=max(.05*float(np.std(y[tr])),1e-6);assert floor==r['scale_floor'];sigma=np.sqrt(((tp-mu)**2).sum(0)/64);sigma=np.maximum(sigma,floor);check(mu[ca],r['calibration_mean']);check(mu[te],r['test_mean']);check(sigma[ca],r['calibration_scale']);check(sigma[te],r['test_scale']);res=(y[ca]-mu[ca])/sigma[ca];global_scores=sorted(res.tolist());check(global_scores,r['global_scores']);group_scores={g:sorted(res[groups[ca]==g].tolist()) for g in [0,1]};assert r['fallback']=={str(g):len(group_scores[g])<20 for g in [0,1]}
  for g in [0,1]:check(group_scores[g],r['group_scores'][str(g)])
  abs_scores=sorted(abs(res).tolist());metrics={arm:{'hits':[],'widths':[]} for arm in r['intervals']};qvalues={arm:[] for arm in r['quantiles']};thresholds=np.quantile(y[tr],[.25,.5,.75]);check(thresholds,r['decision_thresholds'])
  for j,i in enumerate(te):
   local=global_scores if len(group_scores[groups[i]])<20 else group_scores[groups[i]];quantiles={}
   for arm in ['raw','global','group']:
    values=[]
    for k in range(1,20):
     q=k/20
     if arm=='raw':z=statistics.NormalDist().inv_cdf(q)
     else:
      scores=global_scores if arm=='global' else local;z=scores[math.ceil(len(scores)*q)-1]
     values.append(mu[i]+sigma[i]*z)
    check(values,r['quantiles'][arm][j]);quantiles[arm]=values;qvalues[arm].append(values)
    probs=[]
    for t in thresholds:
     z=(t-mu[i])/sigma[i]
     if arm=='raw':prob=(1+math.erf(z/math.sqrt(2)))/2
     else:
      scores=global_scores if arm=='global' else local;prob=sum(v<=z for v in scores)/len(scores)
     probs.append(prob)
    check(probs,r['threshold_cdf'][arm][j])
   for arm in r['intervals']:
    bounds=[]
    for k in range(1,10):
     if arm=='conformal':
      rank=math.ceil((len(ca)+1)*(k/10));z=math.inf if rank>len(abs_scores) else abs_scores[rank-1];low,high=mu[i]-sigma[i]*z,mu[i]+sigma[i]*z
     else:low,high=quantiles[arm][9-k],quantiles[arm][9+k]
     bounds.append([low,high])
    check(bounds,r['intervals'][arm][j]);metrics[arm]['hits'].append([low<=y[i]<=high for low,high in bounds]);metrics[arm]['widths'].append([high-low for low,high in bounds]);interval_cells+=9
  outcome={}
  for arm,m in metrics.items():
   hits=np.array(m['hits']);gc=[hits[groups[te]==g].mean(0) for g in [0,1]];assert all((groups[te]==g).any() for g in [0,1]);outcome[arm]={'coverage':hits.mean(0).tolist(),'group_coverage':[v.tolist() for v in gc],'width':np.array(m['widths']).mean(0).tolist(),'worst_group_90_error':float(max(abs(v[-1]-.9) for v in gc))}
  records.append({'dataset':name,'seed':seed,'arms':outcome});print('Validated',name,seed,flush=True)
 report={'state':'pass','original_datasets_reparsed':4,'models':32,'independent_tree_row_predictions':tree_cells,'independent_interval_cells':interval_cells,'threshold_probabilities_checked':True,'scope':'Independent original-data parsing, split checks, saved forest tree traversal, scales, residual CDF/order statistics, conformal ranks and intervals. No independent forest retraining.'}
 (P/'independent-metrics.json').write_text(json.dumps(records,separators=(',',':'))+'\n');(P/'validation.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
