const assert=require('node:assert/strict');
const {rank,presets,regionalRows,csv}=require('../app/web/discover.js');
const scan=require('../app/web/terrain_search.json');
const data=require('../app/web/regional.json');
assert.equal(Object.keys(data).length,175);
for(const target of ['jezero','hadley']){
 const rows=regionalRows(scan,data,target);
 assert.equal(rows.length,target==='jezero'?95:93);
 assert.throws(()=>regionalRows(scan,{},target),/Missing coordinate/);
 const all=rank(rows,target,presets.equal,40);
 assert.ok(all.length>0);
 for(const {r,parts,fit} of all){
  assert.ok(parts.every(v=>Number.isFinite(v)&&v>=0&&v<=100));
  assert.ok(Math.abs(parts.reduce((a,b)=>a+b)/8-fit)<1e-8);
  assert.equal(r.terrain[target],r.scores.reduce((a,b)=>a+b)/4);
 }
 const missing=rows.map(r=>({...r,rain:null}));
 assert.equal(rank(missing,target,presets.equal,0).length,0);
 assert.equal(rank(missing,target,presets.shape,0).length,rows.length);
 const lines=csv(all,target,presets.equal).split('\r\n');
 assert.equal(lines.length,all.length+1);
 assert.ok(lines.every(l=>l.split(',').length===lines[0].split(',').length));
 console.log(target, all.length,all[0].r.id,all[0].fit,all[0].parts);
 const exposed=rank(rows,target,presets.field,40).filter(x=>x.r.surface.bare_sparse>=50);
 if(exposed.length)console.log('field',exposed.length,exposed[0].r.id,exposed[0].fit,exposed[0].parts);
}
