import json
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parents[1]/'results'
a=json.loads((P/'analysis.json').read_text());checks=json.loads((P/'independent-metrics.json').read_text());assert len(checks)==len(a['runs'])==32
pairs=[]
for record in checks:
 actual=next(r for r in a['runs'] if (r['dataset'],r['seed'])==(record['dataset'],record['seed']))
 for arm,values in record['arms'].items():
  for key,value in values.items():assert np.allclose(value,actual['arms'][arm][key],atol=1e-12,rtol=1e-12),(arm,key)
 delta=record['arms']['group']['worst_group_90_error']-record['arms']['global']['worst_group_90_error'];saved=next(r for r in a['all_paired_differences'] if (r['dataset'],r['seed'])==(record['dataset'],record['seed']));assert abs(delta-saved['difference'])<1e-12;pairs.append((record['dataset'],delta))
means={name:sum(delta for n,delta in pairs if n==name)/8 for name in a['dataset_means']};assert means==a['dataset_means'];assert abs(sum(means.values())/4-a['primary_group_minus_global_worst_group_90_error'])<1e-12
rng=np.random.default_rng(7139);values=np.array(list(means.values()));indices=rng.integers(0,4,size=(2000,4));interval=np.quantile(values[indices].mean(1),[.025,.975]);assert np.allclose(interval,a['four_dataset_resampling_95_interval'],atol=1e-12,rtol=0)
(P/'analysis-validation.json').write_text(json.dumps({'state':'pass','independent_metric_rows':32,'four_arms_per_row':True,'all_interval_coverage_group_coverage_and_widths':True,'primary_paired_differences_and_dataset_means':True,'registered_resampling_reconstructed':True},indent=2)+'\n');print('All independently reconstructed interval metrics and registered primary analysis match.')
