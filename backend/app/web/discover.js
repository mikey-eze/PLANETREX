'use strict';
const presets={field:[40,10,5,10,0,30,0,5],equal:Array(8).fill(25),shape:[100,0,0,0,0,0,0,0],rover:[35,0,0,5,0,25,0,35]};
const labels=['Terrain shape','Mapped geology','Cold months','Low precipitation','Low Earth wind','Bare or sparse cover','Cave records','Gentle slopes'];
const methods=[
 'Terrain uses 100 × (1 − mean distance) across two grids and two elevation products. It is a similarity index, not a probability.',
 'Geology gives 100 for an explicit sedimentary mention for Jezero or basalt for Hadley, 0 for no mention. Unknown maps are missing. A mention does not establish abundance.',
 'Thermal uses the share of months with mean Earth skin temperature at or below freezing.',
 'Water uses the percentage of other measured sites with higher estimated precipitation. Ties receive half credit.',
 'Wind uses the same percentile for lower Earth wind speed at 10 m. This is an Earth field preference. Dust is unscored and the Moon lacks atmospheric wind.',
 'Surface uses the share of classified samples mapped as bare or sparse. This is a habitat proxy, not evidence of biological absence.',
 'Caves give 100 for a catalogued record within 12 km and 0 for no local record. Inventory gaps are possible.',
 'Engineering uses the lower share of terrain at or below 5° slope across both grids. It cannot establish safe access or bearing strength.'
];
function lower(rows,key,x){
 if(x==null)return null;
 const values=rows.map(r=>r[key]).filter(Number.isFinite);
 return values.length<2?null:100*(values.filter(v=>v>x).length+(values.filter(v=>v===x).length-1)/2)/(values.length-1);
}
function rank(rows,target,weights,floor){
 const sum=weights.reduce((a,b)=>a+b,0);
 if(!sum)return [];
 const out=[];
 for(const r of rows){
  const g=r.geology[target], terrain=r.terrain[target];
  const parts=[terrain,g==='mentioned'?100:g==='no explicit mention'?0:null,
   r.cold==null?null:100*r.cold/12,lower(rows,'rain',r.rain),lower(rows,'wind',r.wind),
   r.surface?.bare_sparse??null,r.caves==null?null:r.caves>0?100:0,r.gentle];
  if(terrain<floor||parts.some((p,i)=>weights[i]>0&&!Number.isFinite(p)))continue;
  const fit=weights.reduce((v,w,i)=>w?v+w*parts[i]:v,0)/sum;
  out.push({r,parts,fit});
 }
 return out.sort((a,b)=>b.fit-a.fit||b.parts[0]-a.parts[0]||a.r.id.localeCompare(b.r.id));
}
if(typeof module!=='undefined')module.exports={rank,presets};
else{
 const $=id=>document.getElementById(id);
 let rows=[],limit=10,weights,scan;
 function add(parent,tag,text){
  const el=document.createElement(tag);el.textContent=text;parent.append(el);return el;
 }
 const fmt=x=>Number.isFinite(x)?x.toFixed(1)+'%':'Unknown';
 const coord=(x,pos,neg)=>Math.abs(x)+'° '+(x<0?neg:pos);
 function drawScan(){
  $('list').replaceChildren();$('more').hidden=true;
  if(!scan){$('count').textContent='Terrain shortlist unavailable. Reload to retry.';return}
  const floor=$('floor').valueAsNumber,gentle=$('gentle').valueAsNumber;
  if(![floor,gentle].every(n=>Number.isInteger(n)&&n>=0&&n<=100)){
   $('count').textContent='Choose whole percentages from 0 to 100.';return;
  }
  const all=scan.targets[$('target').value];
  const index=r=>$('order').value==='min'?Math.min(...r.scores):r.scores.reduce((a,b)=>a+b,0)/4;
  const hits=all.filter(r=>Math.min(...r.scores)>=floor&&r.gentle>=gentle).sort((a,b)=>index(b)-index(a));
  $('count').textContent=hits.length+' of '+all.length+' verified windows meet your filters. '+scan.screened.toLocaleString('en-US')+' of '+scan.attempted.toLocaleString('en-US')+' windows passed first-stage coverage.';
  $('more').hidden=hits.length<=limit;
  hits.slice(0,limit).forEach((r,i)=>{
   const card=add($('list'),'details','');card.open=i===0;
   const head=add(card,'summary','');
   const label=add(head,'span',coord(r.lat,'N','S')+' · '+coord(r.lon,'E','W'));
   add(label,'small','Gentle area '+fmt(r.gentle)+' · Coverage '+fmt(r.coverage));
   add(head,'b',fmt(index(r))+($('order').value==='min'?' minimum':' mean'));
   ['Copernicus · 100 m','Skadi · 100 m','Copernicus · 200 m','Skadi · 200 m'].forEach((name,j)=>{
    const line=add(card,'div','');line.className='row';
    add(line,'span',name);add(line,'b',fmt(r.scores[j]));
   });
   const link=add(card,'a','Open map ↗');
   link.href='https://www.openstreetmap.org/?mlat='+r.lat+'&mlon='+r.lon+'#map=11/'+r.lat+'/'+r.lon;
   link.target='_blank';link.rel='noopener';
  });
 }
 function draw(){
  const expanded=$('mode').value==='scan';
  $('scanSettings').hidden=$('scanHelp').hidden=!expanded;
  $('preferences').hidden=$('explain').hidden=expanded;
  if(expanded)return drawScan();
  const sum=weights.reduce((a,b)=>a+b,0);
  weights.forEach((w,i)=>$('o'+i).value=fmt(sum?100*w/sum:0));
  const floor=$('floor').valueAsNumber,target=$('target').value;
  const valid=Number.isFinite(floor)&&$('floor').validity.valid;
  const matches=valid?rank(rows,target,weights,floor):[];
  $('count').textContent=!valid?'Choose a minimum from 0 to 100.':!sum?'Give at least one criterion some weight.':
   matches.length+' of '+rows.length+' eligible sites meet your terrain minimum and have all selected measurements.';
  $('more').hidden=matches.length<=limit;
  $('list').replaceChildren();
  matches.slice(0,limit).forEach(({r,parts,fit},i)=>{
   const card=add($('list'),'details','');card.open=i===0;
   const head=add(card,'summary','');
   const name=add(head,'span',coord(r.lat,'N','S')+' · '+coord(r.lon,'E','W'));
   add(name,'small','Terrain '+fmt(parts[0])+' · Bare/sparse '+fmt(parts[5]));
   add(head,'b',fmt(fit)+' fit');
   if(r.flags.length)add(card,'p','Map review · '+r.flags.join(', ')).className='tag';
   if(r.surface)add(card,'small','Water '+fmt(r.surface.water)+' · Snow/ice '+fmt(r.surface.snow_ice)+' · Built '+fmt(r.surface.built)+' · Vegetation '+fmt(r.surface.vegetation));
   const notes=['',r.geology[target],r.cold==null?'':r.cold+'/12',r.rain==null?'':r.rain+' mm',r.wind==null?'':r.wind+' m/s','',r.caves+' recorded','≤5°'];
   parts.forEach((p,j)=>{
    const line=add(card,'div','');line.className='row';
    const label=add(line,'span',labels[j]);add(label,'small',notes[j]);
    add(line,weights[j]?'b':'small',fmt(p)+(weights[j]?'':' · off'));
   });
   const link=add(card,'a','Map ↗');link.href='https://www.openstreetmap.org/?mlat='+r.lat+'&mlon='+r.lon+'#map=11/'+r.lat+'/'+r.lon;
   link.target='_blank';link.rel='noopener';
   const api=add(card,'a','Evidence ↗');api.style.marginLeft='1em';api.href='/science/v3/site?'+new URLSearchParams({target,earth_id:r.id});api.target='_blank';api.rel='noopener';
  });
 }
 function reset(){
  weights=[...presets[$('preset').value]];
  weights.forEach((w,i)=>$('w'+i).value=w);
  limit=10;draw();
 }
 methods.forEach((m,i)=>{
  add($('method'),'li',m);
  const label=add($('weights'),'label',labels[i]);label.htmlFor='w'+i;
  add(label,'output','').id='o'+i;
  const s=add($('weights'),'input','');s.type='range';s.id='w'+i;s.min=0;s.max=100;
  s.oninput=()=>{weights[i]=+s.value;$('preset').value='custom';limit=10;draw()};
 });
 $('target').value=new URLSearchParams(location.search).get('target')==='hadley'?'hadley':'jezero';
 $('mode').onchange=$('gentle').oninput=$('order').onchange=$('target').onchange=$('floor').oninput=()=>{limit=10;draw()};
 $('preset').onchange=reset;
 $('reset').onclick=()=>{$('gentle').value=0;$('order').value='min';$('preset').value='equal';$('floor').value=40;reset()};
 $('more').onclick=()=>{limit+=10;draw()};
 weights=[...presets.equal];
 if(new URLSearchParams(location.search).get('mode')==='scan')$('mode').value='scan';
 fetch('terrain_search.json').then(r=>r.json()).then(data=>{scan=data;if($('mode').value==='scan')draw()}).catch(()=>{if($('mode').value==='scan')draw()});
 fetch('discovery.json').then(r=>{if(!r.ok)throw Error();return r.json()}).then(data=>{rows=data;reset()}).catch(()=>{$('count').textContent='Could not load the discovery catalogue. Reload to retry.'});
}
