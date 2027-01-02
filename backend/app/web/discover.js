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
 'Engineering uses the lower share of terrain at or below 5° slope across the available grids and products. It cannot establish safe access or bearing strength.'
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
function regionalRows(scan,evidence,target){
 return scan.targets[target].map(r=>{
  const id=r.lat+','+r.lon, data=evidence[id];
  if(!data)throw Error('Missing coordinate '+id);
  const mean=r.scores.reduce((a,b)=>a+b,0)/r.scores.length;
  return {...r,...data,id,terrain:{[target]:mean},flags:[]};
 });
}
function csv(matches,target,weights){
 const header=['target','lat','lon','fit_pct',...labels.map(l=>l+' score'),...labels.map(l=>l+' weight'),
  'annual_precip_mm','wind_ms','cold_months','cave_records','nearest_record_km','classified_pct',
  'GLO90_100','Skadi_100','GLO90_200','Skadi_200'];
 return [header,...matches.map(({r,fit,parts})=>[target,r.lat,r.lon,fit.toFixed(4),...parts,...weights,
  r.rain,r.wind,r.cold,r.caves,r.nearest,r.classified,...r.scores])].map(row=>row.join(',')).join('\r\n');
}
if(typeof module!=='undefined')module.exports={rank,presets,regionalRows,csv};
else{
 const $=id=>document.getElementById(id);
 let rows,limit=10,weights,scan,evidence,failed=new Set();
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
  const regional=$('mode').value==='regional';
  $('regionalNote').hidden=$('regionalControls').hidden=!regional;
  if(expanded&&scan)return drawScan();
  const needs=expanded?['scan']:regional?['scan','regional']:['weighted'];
  if(expanded||(regional?(!scan||!evidence):!rows)){
   $('count').textContent=needs.some(k=>failed.has(k))?'Catalogue unavailable. Reload to retry.':'Loading candidates…';
   $('list').replaceChildren();$('more').hidden=true;$('download').disabled=true;return;
  }
  const sum=weights.reduce((a,b)=>a+b,0);
  weights.forEach((w,i)=>$('o'+i).value=fmt(sum?100*w/sum:0));
  const floor=$('floor').valueAsNumber,target=$('target').value;
  const bare=regional?$('bare').valueAsNumber:0;
  const valid=Number.isFinite(floor)&&$('floor').validity.valid&&Number.isInteger(bare)&&bare>=0&&bare<=100;
  let pool=rows;
  if(regional){
   try{pool=regionalRows(scan,evidence,target)}
   catch{
    $('count').textContent='Shortlist and evidence versions differ. Reload to retry.';
    $('download').disabled=true;$('list').replaceChildren();$('more').hidden=true;return;
   }
  }
  const matches=valid?rank(pool,target,weights,floor).filter(({r})=>!bare||r.surface?.bare_sparse>=bare):[];
  if(regional){
   $('caveNote').textContent=pool.every(r=>r.caves===0)?'No cave records within 12 km. The cave criterion scores zero for every site. Set its weight to zero to omit it.':'';
   $('download').disabled=!matches.length;
   $('download').onclick=()=>{
    const url=URL.createObjectURL(new Blob([csv(matches,target,weights)],{type:'text/csv'}));
    const a=document.createElement('a');a.href=url;a.download='planetrex-'+target+'.csv';a.click();
    setTimeout(()=>URL.revokeObjectURL(url),1000);
   };
  }
  $('count').textContent=!valid?'Choose a minimum from 0 to 100.':!sum?'Give at least one criterion some weight.':
   matches.length+' of '+pool.length+' sites meet your filters and have all selected measurements.';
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
   if(regional){
    add(card,'small','Terrain range '+fmt(Math.min(...r.scores))+' to '+fmt(Math.max(...r.scores))+' · WorldCover classified '+fmt(r.classified));
    add(card,'small','Nearest catalogued cave record · '+r.nearest+' km');
   }
   const notes=['',r.geology[target],r.cold==null?'':r.cold+'/12',r.rain==null?'':r.rain+' mm',r.wind==null?'':r.wind+' m/s','',r.caves+' recorded','≤5°'];
   parts.forEach((p,j)=>{
    const line=add(card,'div','');line.className='row';
    const label=add(line,'span',labels[j]);add(label,'small',notes[j]);
    add(line,weights[j]?'b':'small',fmt(p)+(weights[j]?'':' · off'));
   });
   const link=add(card,'a','Map ↗');link.href='https://www.openstreetmap.org/?mlat='+r.lat+'&mlon='+r.lon+'#map=11/'+r.lat+'/'+r.lon;
   link.target='_blank';link.rel='noopener';
   if(regional){
    const links={'Geology':'https://macrostrat.org/api/v2/geologic_units/map?lat='+r.lat+'&lng='+r.lon+'&response=long',
     'Climate':'https://power.larc.nasa.gov/api/temporal/monthly/point?parameters=TS,ALLSKY_SFC_SW_DWN,WS10M,AOD_55,PRECTOTCORR,SNODP&community=RE&longitude='+r.lon+'&latitude='+r.lat+'&start=2025&end=2025&format=JSON'};
    for(const [title,url] of Object.entries(links)){
     const a=add(card,'a',title+' ↗');a.style.marginLeft='1em';a.href=url;a.target='_blank';a.rel='noopener';
    }
    return;
   }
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
 $('bare').oninput=$('mode').onchange=$('gentle').oninput=$('order').onchange=$('target').onchange=$('floor').oninput=()=>{limit=10;draw()};
 $('toRegional').onclick=()=>{$('mode').value='regional';limit=10;draw()};
 $('preset').onchange=reset;
 $('reset').onclick=()=>{$('bare').value=0;$('gentle').value=0;$('order').value='min';$('preset').value='equal';$('floor').value=40;reset()};
 $('more').onclick=()=>{limit+=10;draw()};
 const mode=new URLSearchParams(location.search).get('mode');
 if(['scan','regional'].includes(mode))$('mode').value=mode;
 reset();
 function load(key,file,assign){
  fetch(file).then(r=>{if(!r.ok)throw Error();return r.json()}).then(assign)
   .catch(()=>failed.add(key)).finally(draw);
 }
 load('scan','terrain_search.json',data=>{scan=data});
 load('regional','regional.json',data=>{evidence=data});
 load('weighted','discovery.json',data=>{rows=data});
}
