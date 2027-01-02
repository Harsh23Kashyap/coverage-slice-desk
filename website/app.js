import {normalCDF,empiricalCDF,decisionReplay} from './replay.mjs';
const $=id=>document.getElementById(id),names={raw:'Raw Gaussian proxy',global:'Global residual CDF',group:'Group residual CDF',conformal:'Normalized conformal'},colors={raw:'#a45a16',global:'#22569e',group:'#7654a1',conformal:'#303d46'};
let index,run,request=0,review,decision;
const phoneChart=matchMedia("(max-width: 600px)");
const pct=v=>(100*v).toFixed(1)+'%',fmt=v=>Number(v).toPrecision(4);
function svgNode(name,attrs={},text=''){const n=document.createElementNS('http://www.w3.org/2000/svg',name);for(const[k,v]of Object.entries(attrs))n.setAttribute(k,v);n.textContent=text;return n;}
function draw(){
 const k=Number($('level').value)-1,nominal=(k+1)/10,chart=$('chart');
 $('level-output').textContent=pct(nominal);
 $('level').setAttribute('aria-valuetext',pct(nominal)+' nominal coverage');
 chart.replaceChildren();
 const compact=phoneChart.matches;
 const f=compact ? {w:420,h:272,left:68,right:382,top:24,bottom:228,font:18} :
  {w:900,h:340,left:60,right:850,top:35,bottom:280,font:16};
 chart.setAttribute('viewBox',`0 0 ${f.w} ${f.h}`);
 const x=p=>f.left+p*(f.right-f.left),y=p=>f.bottom-p*(f.bottom-f.top);
 for(const a of (compact?[0,.5,1]:[0,.2,.4,.6,.8,1])){
  const tick=compact?Math.round(a*100)+'%':pct(a);
  chart.append(svgNode('line',{x1:f.left,x2:f.right,y1:y(a),y2:y(a),stroke:'#d2d9dc'}),
   svgNode('text',{x:f.left-9,y:y(a)+6,'text-anchor':'end','font-size':f.font,fill:'#526371'},tick),
   svgNode('text',{x:x(a),y:compact?250:313,'text-anchor':'middle','font-size':f.font,fill:'#526371'},tick));
 }
 chart.append(svgNode('line',{x1:x(0),x2:x(1),y1:y(0),y2:y(1),stroke:'#7f8c93','stroke-dasharray':'5 5'}));
 $('scores').replaceChildren();for(const arm of Object.keys(names)){const m=run.metrics.arms[arm];chart.append(svgNode('polyline',{points:m.coverage.map((v,i)=>`${x((i+1)/10)},${y(v)}`).join(' '),fill:'none',stroke:colors[arm],'stroke-width':3}));const tr=document.createElement('tr');tr.innerHTML=`<th scope="row"><span class="dot" style="background:${colors[arm]}"></span>${names[arm]}</th><td>${pct(m.coverage[k])}</td><td>${pct(m.group_coverage[0][k])}</td><td>${pct(m.group_coverage[1][k])}</td><td>${fmt(m.width[k])}</td>`;$('scores').append(tr);}
 const meta=index.datasets[run.dataset];$('group-note').textContent=`Groups use ${meta.feature}: lower ≤ ${fmt(run.group_threshold)}, higher > ${fmt(run.group_threshold)}. These thresholds use training features only.`;
 $('samples').textContent=`Test groups: ${run.metrics.test_group_n[0]} lower / ${run.metrics.test_group_n[1]} higher. Calibration groups: ${run.calibration_group_n['0']} lower / ${run.calibration_group_n['1']} higher. Fallback to global: lower ${run.fallback['0']?'yes':'no'}, higher ${run.fallback['1']?'yes':'no'}. Widths use this dataset’s target units.`;
 renderCase();renderDecision();
}
function renderCase(){
 const pos=Number($('row').value),k=Number($('level').value)-1;review=null;
 if(!Number.isInteger(pos)||pos<1||pos>run.test_ids.length){$('row-error').textContent=`Enter a whole test position from 1 to ${run.test_ids.length}.`;$('case-output').replaceChildren();$('intervals').replaceChildren();$('export').disabled=true;return;}
 $('row-error').textContent='';$('export').disabled=false;const i=pos-1,target=run.y[i],bounds=Object.fromEntries(Object.keys(names).map(arm=>[arm,run.intervals[arm][i][k]]));review={scope:'Saved interval review; exploratory threshold replay is not a validated policy',paper:index.paper,execution_commit:index.execution_commit,dataset:run.dataset,split:run.seed,test_position_1based:pos,original_row_1based:run.test_ids[i]+1,observed_target:target,feature_group:run.groups[i],feature_value:run.x0[i],group_threshold:run.group_threshold,nominal_coverage:(k+1)/10,intervals:bounds,calibration_group_n:run.calibration_group_n,fallback:run.fallback,source:index.datasets[run.dataset].source};
 const facts=document.createElement('div');facts.className='case-facts';facts.innerHTML=`<div><span>Observed target</span><strong>${fmt(target)}</strong></div><div><span>Source row</span><strong>${run.test_ids[i]+1}</strong></div><div><span>Feature group</span><strong>${run.groups[i]?'Higher':'Lower'}</strong></div>`;$('case-output').replaceChildren(facts);
 const values=[target,...Object.values(bounds).flat()];
 const lo=Math.min(...values),hi=Math.max(...values),pad=Math.max((hi-lo)*.1,.001);
 const compact=phoneChart.matches, left=compact?20:200, right=compact?400:850;
 const x=v=>left+(v-lo+pad)/(hi-lo+2*pad)*(right-left);
 const svg=$('intervals');
 svg.replaceChildren();
 svg.setAttribute('viewBox',compact?'0 0 420 270':'0 0 900 270');
 svg.append(svgNode('line',{x1:x(target),x2:x(target),y1:compact?35:15,y2:245,stroke:'#202e3b','stroke-width':2,'stroke-dasharray':'4 4'}));
 Object.keys(names).forEach((arm,j)=>{
  const [a,b]=bounds[arm],y=compact?55+j*62:40+j*60;
  svg.append(svgNode('text',{x:compact?12:5,y:compact?y-15:y+5,'font-size':compact?18:16,fill:'#202e3b'},names[arm]),
   svgNode('line',{x1:x(a),x2:x(b),y1:y,y2:y,stroke:colors[arm],'stroke-width':8,'stroke-linecap':'round'}));
  if(!compact) svg.append(svgNode('text',{x:x(a),y:y+24,'font-size':14,fill:'#526371'},fmt(a)),
   svgNode('text',{x:x(b),y:y+24,'font-size':14,'text-anchor':'end',fill:'#526371'},fmt(b)));
 });
 const table=document.createElement('table');table.innerHTML='<caption>Exact case comparison (display rounded; export retains recorded precision)</caption><thead><tr><th>Treatment</th><th>Lower</th><th>Upper</th><th>Contains outcome</th></tr></thead><tbody>'+Object.entries(bounds).map(([arm,[a,b]])=>`<tr><th scope="row">${names[arm]}</th><td>${fmt(a)}</td><td>${fmt(b)}</td><td>${a<=target&&target<=b?'Yes':'No'}</td></tr>`).join('')+'</tbody>';$('case-output').append(table);
}
function renderDecision(){
 decision=null;const t=Number($('threshold').value),confidence=Number($('confidence').value)/100;$('confidence-output').textContent=pct(confidence);$('confidence').setAttribute('aria-valuetext',pct(confidence)+' probability cutoff');
 if($('threshold').value.trim()===''||!Number.isFinite(t)){$('decision-output').textContent='Enter a finite numeric target ceiling.';return;}
 decision=decisionReplay(run,$('policy').value,t,confidence);const box=document.createElement('div');box.className='decision-stats';box.innerHTML=`<div><strong>${decision.accepted_count} / ${run.test_ids.length}</strong><span>Cases meeting probability cutoff</span></div><div><strong>${decision.observed_frequency===null?'Undefined':pct(decision.observed_frequency)}</strong><span>${decision.accepted_count?'Observed fraction below ceiling':'No accepted cases'}</span></div>`;$('decision-output').replaceChildren(box);
}
$('next').onclick=()=>{if(!run)return;let start=Number($('row').value);if(!Number.isInteger(start)||start<1||start>run.test_ids.length)start=0;const k=Number($('level').value)-1;for(let n=0;n<run.test_ids.length;n++){const i=(start+n)%run.test_ids.length,[a,b]=run.intervals.global[i][k];if(!(a<=run.y[i]&&run.y[i]<=b)){$('row').value=i+1;renderCase();return;}}$('row-error').textContent='No global interval misses at this level in the selected split.';};
$('export').onclick=()=>{if(!review)return;const body={...review,exploratory_threshold_replay:decision},url=URL.createObjectURL(new Blob([JSON.stringify(body,null,2)+'\n'],{type:'application/json'})),a=document.createElement('a');a.href=url;a.download=`coverage-review-${run.dataset}-${run.seed}-${review.original_row_1based}.json`;a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);};
async function load(){const ticket=++request;$('loaded').hidden=true;$('loading').hidden=false;$('failure').hidden=true;run=null;review=null;decision=null;try{if(!index){const response=await fetch('data.json',{cache:'no-store'});if(!response.ok)throw Error('Index HTTP '+response.status);index=await response.json();if(index.runs.length!==32)throw Error('Incomplete index');}const ref=index.runs.find(r=>r.dataset===$('dataset').value&&r.seed===Number($('seed').value)),response=await fetch(ref.file,{cache:'no-store'});if(!response.ok)throw Error('Run HTTP '+response.status);const body=await response.arrayBuffer(),hash=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',body)),b=>b.toString(16).padStart(2,'0')).join('');if(hash!==ref.sha256)throw Error('Saved run digest mismatch');const value=JSON.parse(new TextDecoder().decode(body));if(ticket!==request)return;run=value;$('row').max=run.test_ids.length;$('row').value=1;$('threshold').value=run.decision_thresholds[1];draw();$('loaded').hidden=false;}catch(error){if(ticket!==request)return;$('failure').hidden=false;console.error(error);}finally{if(ticket===request)$('loading').hidden=true;}}
for(const id of ['dataset','seed'])$(id).addEventListener('change',load);$('level').addEventListener('input',()=>run&&draw());$('row').addEventListener('change',()=>run&&renderCase());for(const id of ['policy','threshold','confidence'])$(id).addEventListener('input',()=>run&&renderDecision());$('retry').onclick=load;phoneChart.addEventListener('change',()=>run&&draw());load();
