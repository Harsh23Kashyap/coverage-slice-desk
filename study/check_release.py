"""Bind every published interval/score/metric to the saved experiment, without retraining."""
import hashlib,json
from pathlib import Path
R=Path(__file__).resolve().parents[1];P=R/'results';S=R/'website'
m=json.loads((P/'terminal-manifest.json').read_text())
for file,sha in m['files'].items():assert hashlib.sha256((P/file).read_bytes()).hexdigest()==sha,file
body=(S/'data.json').read_bytes();assert hashlib.sha256(body).hexdigest()==json.loads((S/'data-manifest.json').read_text())['sha256'];index=json.loads(body);raw=json.loads((P/'runs.json').read_text());datasets=json.loads((P/'datasets.json').read_text());analysis=json.loads((P/'analysis.json').read_text());assert len(index['runs'])==len(raw)==32
for ref in index['runs']:
 body=(S/ref['file']).read_bytes();assert hashlib.sha256(body).hexdigest()==ref['sha256'];v=json.loads(body);r=next(r for r in raw if (r['dataset'],r['seed'])==(v['dataset'],v['seed']));d=datasets[r['dataset']]
 for key in ['dataset','seed','group_threshold','scale_floor','train_target_std','global_scores','group_scores','fallback','test_ids','test_mean','test_scale','decision_thresholds','intervals']:assert v[key]==r[key],key
 assert v['y']==[d['target'][i] for i in r['test_ids']];assert v['x0']==[d['features'][i][0] for i in r['test_ids']];assert v['groups']==[r['all_groups'][i] for i in r['test_ids']]
 assert v['metrics']==next(t for t in analysis['runs'] if (t['dataset'],t['seed'])==(r['dataset'],r['seed']))
assert index['analysis']=={k:v for k,v in analysis.items() if k not in ['runs','all_paired_differences']}
print('All32 website run projections match saved science and all first terminal hashes pass. No retraining.')
