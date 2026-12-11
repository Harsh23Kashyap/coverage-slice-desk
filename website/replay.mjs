// Standalone saved-distribution replay; no refitting or forest inference.
export function normalCDF(x){
 if(x===Infinity)return 1;if(x===-Infinity)return 0;
 const z=Math.abs(x)/Math.sqrt(2),t=1/(1+.3275911*z),erf=1-(((((1.061405429*t-1.453152027)*t)+1.421413741)*t-.284496736)*t+.254829592)*t*Math.exp(-z*z);
 return .5*(1+(x<0?-erf:erf));
}
export function empiricalCDF(scores,z){let low=0,high=scores.length;while(low<high){const middle=Math.floor((low+high)/2);if(scores[middle]<=z)low=middle+1;else high=middle;}return low/scores.length;}
export function decisionReplay(run,arm,threshold,confidence){
 const accepted=[];let successes=0;
 for(let i=0;i<run.test_ids.length;i++){const z=(threshold-run.test_mean[i])/run.test_scale[i],group=String(run.groups[i]),scores=arm==='group'&&!run.fallback[group]?run.group_scores[group]:run.global_scores,probability=arm==='raw'?normalCDF(z):empiricalCDF(scores,z);if(probability>=confidence){accepted.push({test_position_1based:i+1,original_row_1based:run.test_ids[i]+1,probability,observed_below_ceiling:run.y[i]<=threshold});if(run.y[i]<=threshold)successes++;}}
 return {scope:'Exploratory replay on the same held-out rows; not policy validation',arm,threshold,confidence,accepted_count:accepted.length,observed_frequency:accepted.length?successes/accepted.length:null,accepted};
}
