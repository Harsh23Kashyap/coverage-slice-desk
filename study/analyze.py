"""Registered four-dataset analysis; refuse to overwrite first aggregate."""
import json,hashlib
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1];P=ROOT/'results'
def main():
 if (P/'analysis.json').exists():raise SystemExit('Refusing to replace first analysis')
 m=json.loads((P/'terminal-manifest.json').read_text());assert m['state']=='terminal' and m['models']==32
 for file,sha in m['files'].items():assert hashlib.sha256((P/file).read_bytes()).hexdigest()==sha
 runs=json.loads((P/'runs.json').read_text());datasets=json.loads((P/'datasets.json').read_text());rows=[];paired=[]
 for r in runs:
  y=np.array(datasets[r['dataset']]['target'])[r['test_ids']];g=np.array(r['all_groups'])[r['test_ids']];byarm={}
  for arm in ['raw','global','group','conformal']:
   a=np.array(r['intervals'][arm]);coverage=(y[:,None]>=a[:,:,0])&(y[:,None]<=a[:,:,1]);groups=[coverage[g==k].mean(0) if (g==k).any() else None for k in [0,1]];assert all(v is not None for v in groups),'Empty group: primary incomplete'
   byarm[arm]={'coverage':coverage.mean(0).tolist(),'group_coverage':[v.tolist() for v in groups],'width':(a[:,:,1]-a[:,:,0]).mean(0).tolist(),'normalized_width':((a[:,:,1]-a[:,:,0]).mean(0)/r['train_target_std']).tolist(),'worst_group_90_error':float(max(abs(v[-1]-.9) for v in groups))}
   if arm!='conformal':
    observed=(y[:,None]<=np.array(r['quantiles'][arm])).mean(0);byarm[arm]['quantile_frequency']=observed.tolist();byarm[arm]['mean_squared_quantile_error']=float(np.mean((observed-np.arange(1,20)/20)**2))
  delta=byarm['group']['worst_group_90_error']-byarm['global']['worst_group_90_error'];paired.append({'dataset':r['dataset'],'seed':r['seed'],'difference':delta});rows.append({'dataset':r['dataset'],'seed':r['seed'],'test_n':len(y),'test_group_n':[int((g==k).sum()) for k in [0,1]],'arms':byarm})
 means={name:float(np.mean([r['difference'] for r in paired if r['dataset']==name])) for name in datasets};v=np.array(list(means.values()));rng=np.random.default_rng(7139);b=np.array([rng.choice(v,len(v),replace=True).mean() for _ in range(2000)])
 report={'scope':'Four fixed released datasets; forest-spread proxy; step residual ECDF; not original paper reproduction or guarantee','primary_group_minus_global_worst_group_90_error':float(v.mean()),'dataset_means':means,'all_paired_differences':paired,'four_dataset_resampling_95_interval':np.quantile(b,[.025,.975]).tolist(),'interval_scope':'Resampling these four dataset means only; not a new-task/training-seed guarantee','runs':rows};(P/'analysis.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k!='runs'},indent=2))
if __name__=='__main__':main()
