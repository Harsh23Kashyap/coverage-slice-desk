import concurrent.futures,hashlib,json,urllib.request,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
ITEMS={'concrete':(165,'concrete+compressive+strength','C5PK67','Yeh, I. (1998)'),'energy':(242,'energy+efficiency','C51307','Tsanas, A. and Xifara, A. (2012)'),'airfoil':(291,'airfoil+self+noise','C5VW2C','Brooks, T., Pope, D. and Marcolini, M. (1989)'),'yacht':(243,'yacht+hydrodynamics','C5XG7R','Gerritsma, J., Onnink, R. and Versluis, A. (1981)')}
def get(item):
 name,(id,slug,doi,creator)=item;url=f'https://archive.ics.uci.edu/static/public/{id}/{slug.replace("+","%2B")}.zip';folder=ROOT/'sources'/name;folder.mkdir(exist_ok=True);path=folder/'original.zip'
 if not path.exists():urllib.request.urlretrieve(url,path)
 files={}
 with zipfile.ZipFile(path) as z:
  for entry in z.infolist():
   if entry.is_dir():continue
   dest=folder/Path(entry.filename).name;body=z.read(entry);dest.write_bytes(body);files[dest.name]=hashlib.sha256(body).hexdigest()
 return name,{'url':url,'page':f'https://archive.ics.uci.edu/dataset/{id}/{slug}','doi':'https://doi.org/10.24432/'+doi,'creator':creator,'license':'CC BY 4.0','original_zip_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'files':files}
if __name__=='__main__':
 (ROOT/'sources').mkdir(exist_ok=True)
 if not (ROOT/'sources/calibrated-regression.pdf').exists():urllib.request.urlretrieve('https://proceedings.mlr.press/v80/kuleshov18a/kuleshov18a.pdf',ROOT/'sources/calibrated-regression.pdf')
 with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:manifest=dict(pool.map(get,ITEMS.items()))
 manifest['paper']={'url':'https://proceedings.mlr.press/v80/kuleshov18a/kuleshov18a.pdf','sha256':hashlib.sha256((ROOT/'sources/calibrated-regression.pdf').read_bytes()).hexdigest(),'pages':9,'text_lines_read':678,'complete_text_read':True,'plot_traces_digitized':False}
 existing=ROOT/'SOURCE_MANIFEST.json'
 if existing.exists():assert manifest==json.loads(existing.read_text()),'Acquired source bytes differ from frozen manifest'
 else:existing.write_text(json.dumps(manifest,indent=2)+'\n')
 print(json.dumps(manifest,indent=2))
