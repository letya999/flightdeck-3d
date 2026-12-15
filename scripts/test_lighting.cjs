'use strict';
const fs=require('node:fs');
const vm=require('node:vm');
const assert=require('node:assert/strict');
const {test}=require('node:test');
const ctx={};
vm.runInNewContext(fs.readFileSync(require.resolve('../assets/optics.js'),'utf8'),ctx);
const {flightRadiosity:solve,flightExpression:pose}=ctx;
const panels=[[[0,0,0],[0,1,0],Math.PI,[.8,.2,.4],[1,1,1]],
              [[0,1,0],[0,-1,0],Math.PI,[.5,.5,.5],[0,0,0]]];
test('two facing surfaces transfer a known RGB fraction, no double counting',()=>{
  assert.deepEqual(Array.from(solve(panels,1)[1].total),[0,0,0]);
  assert.deepEqual(Array.from(solve(panels,2)[1].total),[.2,.05,.1]);
  const [floor,ceiling]=solve(panels,3);
  assert.ok(Math.abs(floor.total[0]-.88)<1e-10);
  assert.deepEqual(Array.from(ceiling.total),[.2,.05,.1]);
});
test('facing away, opaque black and coincident centres',()=>{
  const [a,b]=panels;
  for(const edit of [[b[0],a[1],b[2],b[3],b[4]],[...b.slice(0,3),[0,0,0],b[4]],[a[0],...b.slice(1)]])
    assert.equal(solve([a,edit],8)[1].total.reduce((x,y)=>x+y),0);
});
test('bounded diffuse exchange and invalid rooms',()=>{
  const room=[panels[0],...Array(7).fill(panels[1])];
  for(const p of solve(room,8))assert.ok(p.total.every(v=>Number.isFinite(v)&&v>=0&&v<3));
  assert.throws(()=>solve(room.concat(panels)),/patches/);
  assert.throws(()=>solve(panels,0),/bounces/);
  assert.throws(()=>solve([[[0,0,0],[0,0,0],1,[2,0,0],[0,0,0]]]),/surface/);
});
test('pose follows named channels independent of order, time and overshoot',()=>{
  const m={name:'head',morphTargetDictionary:{blink:1,brow:0},morphTargetInfluences:[0,0]};
  const set=pose(m,['blink','brow']);
  set([1.2,-.04]);assert.deepEqual(m.morphTargetInfluences,[0,1]);
  set([0,.3]);assert.deepEqual(m.morphTargetInfluences,[.3,0]);
  assert.throws(()=>set([NaN,0]),/Invalid pose/);
  assert.throws(()=>set([0]),/Invalid pose/);
  assert.throws(()=>pose(m,['nod']),/Missing morph/);
});
