const assert=require('node:assert/strict');
const {rank,presets}=require('../app/web/discover.js');
const rows=require('../app/web/discovery.json');
assert.equal(rows.length,157);
for(const target of ['jezero','hadley']){
 const ranked=rank(rows,target,presets.equal,40);
 assert.equal(ranked[0].r.id,target==='jezero'?'earth_+15_+050':'earth_+45_+090');
 assert.equal(rank(rows,target,presets.shape,0).length,157);
 assert.equal(rank(rows,target,Array(8).fill(0),0).length,0);
 for(const x of ranked){
  assert.ok(x.parts.every(p=>p>=0&&p<=100&&Number.isFinite(p)));
  assert.ok(x.parts[0]>=40);
  assert.ok(Math.abs(x.fit-x.parts.reduce((a,b)=>a+b,0)/8)<1e-8);
 }
 const bare=rank(rows,target,[0,0,0,0,0,1,0,0],0);
 assert.equal(bare.length,129);
 assert.equal(bare[0].fit,99.99);
 console.log(target,ranked[0],ranked[1].fit);
}
