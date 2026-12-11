import hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];P=ROOT/'results';S=ROOT/'website'
for file in ['validation.json','analysis-validation.json']:assert json.loads((P/file).read_text())['state']=='pass'
a=json.loads((P/'analysis.json').read_text());datasets=json.loads((P/'datasets.json').read_text());runs=json.loads((P/'runs.json').read_text());items=[]
for r in runs:
 d=datasets[r['dataset']];keep={k:r[k] for k in ['dataset','seed','group_threshold','scale_floor','train_target_std','global_scores','group_scores','fallback','test_ids','test_mean','test_scale','decision_thresholds','intervals']};keep.update(y=[d['target'][i] for i in r['test_ids']],x0=[d['features'][i][0] for i in r['test_ids']],groups=[r['all_groups'][i] for i in r['test_ids']],calibration_group_n={str(g):len(r['group_scores'][str(g)]) for g in [0,1]},metrics=next(v for v in a['runs'] if v['dataset']==r['dataset'] and v['seed']==r['seed']));items.append(keep)
out={'scope':'Saved held-out outcomes; threshold choices are exploratory replay','paper':'https://proceedings.mlr.press/v80/kuleshov18a.html','execution_commit':'6f272bb','analysis':{k:v for k,v in a.items() if k not in ['runs','all_paired_differences']},'datasets':{name:{'feature':d['feature_names'][0],'source':json.loads((ROOT/'SOURCE_MANIFEST.json').read_text())[name]} for name,d in datasets.items()},'runs':[]}
(S/'runs').mkdir(exist_ok=True)
for item in items:
 name=f"runs/{item['dataset']}-{item['seed']}.json";content=(json.dumps(item,separators=(',',':'))+'\n').encode();(S/name).write_bytes(content);out['runs'].append({'dataset':item['dataset'],'seed':item['seed'],'file':name,'sha256':hashlib.sha256(content).hexdigest()})
body=(json.dumps(out,separators=(',',':'))+'\n').encode();(S/'data.json').write_bytes(body);(S/'data-manifest.json').write_text(json.dumps({'sha256':hashlib.sha256(body).hexdigest(),'models':32,'scope':'Saved-result projection, not live forest inference'},indent=2)+'\n');print(len(body),'bytes')
