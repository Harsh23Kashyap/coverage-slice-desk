"""Frozen, single execution of four-dataset subgroup residual recalibration."""
import os
os.environ.setdefault('OMP_NUM_THREADS','1');os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
import hashlib,json,math,subprocess,sys
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.special import ndtri,ndtr
from sklearn.ensemble import RandomForestRegressor
import sklearn
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'results'
NAMES=['concrete','energy','airfoil','yacht'];LEVELS=np.arange(1,20)/20;COVERAGES=np.arange(1,10)/10
FEATURES={'concrete':['Cement','Slag','Fly ash','Water','Superplasticizer','Coarse aggregate','Fine aggregate','Age'],'energy':['Relative compactness','Surface area','Wall area','Roof area','Overall height','Orientation','Glazing area','Glazing distribution'],'airfoil':['Frequency','Attack angle','Chord length','Free-stream velocity','Displacement thickness'],'yacht':['Buoyancy position','Prismatic coefficient','Length-displacement','Beam-draught','Length-beam','Froude number']}
def dump(path,body):path.write_text(json.dumps(body,separators=(',',':'),allow_nan=False)+'\n')
def load(name):
 folder=ROOT/'sources'/name
 if name=='concrete':a=pd.read_excel(folder/'Concrete_Data.xls').to_numpy(float)
 elif name=='energy':a=pd.read_excel(folder/'ENB2012_data.xlsx').dropna(how='all').to_numpy(float)[:,:9]
 elif name=='airfoil':a=np.loadtxt(folder/'airfoil_self_noise.dat')
 else:a=np.loadtxt(folder/'yacht_hydrodynamics.data')
 assert len(a)==dict(concrete=1030,energy=768,airfoil=1503,yacht=308)[name] and np.isfinite(a).all()
 return a[:,:-1],a[:,-1]
def split(x,seed):
 keys=[','.join(format(v,'.17g') for v in row) for row in x];u=np.array([int.from_bytes(hashlib.sha256(f'{seed}|{key}'.encode()).digest()[:8],'big')/2**64 for key in keys]);return np.where(u<.6,0,np.where(u<.8,1,2))
def empirical_quantiles(scores):return np.asarray(scores)[np.clip(np.ceil(len(scores)*LEVELS).astype(int)-1,0,len(scores)-1)]
def main():
 if (OUT/'execution-start.json').exists():raise SystemExit('Refusing to replace first execution')
 manifest=json.loads((ROOT/'SOURCE_MANIFEST.json').read_text())
 for name in NAMES:
  for file,sha in manifest[name]['files'].items():assert hashlib.sha256((ROOT/'sources'/name/file).read_bytes()).hexdigest()==sha
 dump(OUT/'execution-start.json',{'commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),'numpy':np.__version__,'sklearn':sklearn.__version__,'python':sys.version,'models':32,'state':'started'})
 (OUT/'models').mkdir(exist_ok=True);runs=[];datasets={}
 for name in NAMES:
  x,y=load(name);datasets[name]={'features':x.tolist(),'target':y.tolist(),'feature_names':FEATURES[name]}
  for seed in range(8):
   ids=split(x,seed);tr=np.flatnonzero(ids==0);ca=np.flatnonzero(ids==1);te=np.flatnonzero(ids==2);assert min(len(tr),len(ca),len(te))>=10
   threshold=float(np.median(x[tr,0]));groups=(x[:,0]>threshold).astype(int);scale_floor=max(.05*float(np.std(y[tr])),1e-6)
   model=RandomForestRegressor(n_estimators=64,min_samples_leaf=5,max_features=1.0,bootstrap=True,random_state=seed,n_jobs=1).fit(x[tr],y[tr]);treepred=np.array([t.predict(x) for t in model.estimators_]);mu=treepred.mean(0);sigma=np.maximum(treepred.std(0),scale_floor);residual=(y[ca]-mu[ca])/sigma[ca];scores=np.sort(residual);group_scores={str(g):np.sort(residual[groups[ca]==g]).tolist() for g in [0,1]};fallback={str(g):len(group_scores[str(g)])<20 for g in [0,1]}
   qs={arm:[] for arm in ['raw','global','group']};intervals={arm:[] for arm in ['raw','global','group','conformal']};abs_scores=np.sort(abs(residual));ranks=np.ceil((len(ca)+1)*COVERAGES).astype(int);assert np.all(ranks<=len(ca)),'Infinite interval handling required before serialization; stop, do not cap'
   conf=abs_scores[ranks-1]
   for i in te:
    sq={'raw':ndtri(LEVELS),'global':empirical_quantiles(scores),'group':empirical_quantiles(scores if fallback[str(groups[i])] else group_scores[str(groups[i])])}
    for arm,z in sq.items():
     q=mu[i]+sigma[i]*z;qs[arm].append(q.tolist());intervals[arm].append([[float(q[9-k]),float(q[9+k])] for k in range(1,10)])
    intervals['conformal'].append([[float(mu[i]-sigma[i]*z),float(mu[i]+sigma[i]*z)] for z in conf])
   trees=[]
   for t in model.estimators_:
    tree=t.tree_;trees.append({'left':tree.children_left.tolist(),'right':tree.children_right.tolist(),'feature':tree.feature.tolist(),'threshold':tree.threshold.tolist(),'value':tree.value[:,0,0].tolist()})
   file=f'models/{name}-{seed}.json';dump(OUT/file,{'trees':trees,'parameters':model.get_params()});run={'dataset':name,'seed':seed,'model_file':file,'split':ids.tolist(),'group_threshold':threshold,'all_groups':groups.tolist(),'scale_floor':scale_floor,'train_target_std':float(np.std(y[tr])),'calibration_ids':ca.tolist(),'test_ids':te.tolist(),'calibration_mean':mu[ca].tolist(),'calibration_scale':sigma[ca].tolist(),'test_mean':mu[te].tolist(),'test_scale':sigma[te].tolist(),'global_scores':scores.tolist(),'group_scores':group_scores,'fallback':fallback,'quantiles':qs,'intervals':intervals,'threshold_cdf':{}}
   for arm in ['raw','global','group']:run['threshold_cdf'][arm]=[]
   # Fixed training target quartiles are demonstration thresholds, not a test-optimized policy.
   run['decision_thresholds']=np.quantile(y[tr],[.25,.5,.75]).tolist()
   for i in te:
    z=(np.array(run['decision_thresholds'])-mu[i])/sigma[i]
    run['threshold_cdf']['raw'].append(ndtr(z).tolist());run['threshold_cdf']['global'].append((np.searchsorted(scores,z,side='right')/len(scores)).tolist());g=np.array(scores if fallback[str(groups[i])] else group_scores[str(groups[i])]);run['threshold_cdf']['group'].append((np.searchsorted(g,z,side='right')/len(g)).tolist())
   runs.append(run);dump(OUT/'runs.json',runs);print('Finished',name,seed,flush=True)
 dump(OUT/'datasets.json',datasets)
 files={str(p.relative_to(OUT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(OUT.rglob('*')) if p.is_file() and p.name!='terminal-manifest.json'};dump(OUT/'terminal-manifest.json',{'state':'terminal','models':len(runs),'files':files});print('Terminal 32 models',flush=True)
if __name__=='__main__':main()
