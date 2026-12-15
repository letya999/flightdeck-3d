'use strict';
const assert=require('node:assert/strict');
const {test}=require('node:test');
const {track,advance,sample,rail,travel,ease}=require('../assets/clock.js');
const beats=require('../assets/starter/deck.json').beats;
test('every integer reconstructs its exact camera and caption',()=>{
  beats.forEach(({cam},i)=>{
    const f=sample(beats,i);
    f.camera.forEach((v,j)=>assert.ok(Math.abs(v-cam[j])<1e-8));
    assert.equal(f.alpha,1);
    assert.equal(f.index,i);
  });
});
test('reversal, long frame and variable durations',()=>{
  const bs=[{ms:0},{ms:200},{ms:800}];
  assert.equal(advance(bs,0,2,400),1.25);
  assert.equal(advance(bs,1.25,0,200),1);
  assert.equal(advance(bs,1.25,0,8000),0);
  assert.equal(advance(bs,.25,2,0),.25);
  assert.equal(advance(bs,1.7,1,10000),1);
});
test('absolute samples are history independent',()=>{
  const probe=sample(beats,1.53);
  for(let i=0;i<120;i++)sample(beats,2-i/60);
  assert.deepEqual(sample(beats,1.53),probe);
  assert.equal(sample(beats,99).index,2);
  assert.equal(sample(beats,-1).index,0);
});
test('cubic path goes through authored midpoint and suppresses caption in flight',()=>{
  assert.deepEqual(rail([[0],[12],[4]],.5),[12]);
  assert.equal(sample(beats,1.5).alpha,0);
  assert.deepEqual(sample(beats,1.5).camera,beats[2].via[0]);
});
test('window reserves stage time',()=>{
  const b=[beats[0],{...beats[1],window:[.3,.8]}];
  assert.deepEqual(sample(b,.2).camera,b[0].cam);
  assert.equal(sample(b,.9).camera[6],b[1].cam[6]);
});
test('cut and dip switch together',()=>{
  for(const edit of ['cut','dip']){
    const bs=[beats[0],{...beats[1],edit}];
    assert.equal(sample(bs,.49).x,0);
    assert.equal(sample(bs,.5).x,1);
    assert.equal(sample(bs,.5).fade,edit==='dip'?1:0);
  }
});
test('all flights preserve endpoints and avoid crossing the focal point',()=>{
  for(const move of ['orbit','truck','crane','rush','dolly','bow']){
    const a={cam:[0,0,5,0,0,0,37,0]},b={move,cam:[0,0,-5,0,0,0,37,0]};
    assert.deepEqual(travel(a,b,0),a.cam);assert.deepEqual(travel(a,b,1),b.cam);
    for(let i=1;i<100;i++)assert.ok(Math.hypot(...travel(a,b,i/100).slice(0,3))>3);
  }
});
test('all easing curves are monotone',()=>{
  for(const k of ['linear','quint','smooth','in','out','sine']){
    assert.equal(ease(0,k),0);assert.equal(ease(1,k),1);
    for(let i=0;i<100;i++)assert.ok(ease(i/100,k)<=ease((i+1)/100,k));
  }
});
test('masked edits swap under complete cover',()=>{
  for(const edit of ['iris','shutter','flare','wipe']){
    const score=[beats[0],{...beats[1],edit}];
    assert.equal(sample(score,.49).fade,1);assert.equal(sample(score,.51).fade,1);
    assert.equal(sample(score,1).fade,0);
  }
});
test('tracks clamp, ease and hold',()=>{
  const k=[[.2,0],[.6,4],[.9,4]];
  assert.equal(track(-1,k),0);assert.ok(Math.abs(track(.4,k)-2)<1e-9);assert.equal(track(2,k),4);
});

test('dissolves and sweeps blend exposures without a veil and reverse symmetrically',()=>{
  for(const edit of ['sweep','dissolve']){
    const seq=[beats[0],{...beats[1],edit}];
    let last=0;
    for(let i=1;i<100;i++){
      const t=i/100,f=sample(seq,t);
      assert.equal(f.fade,0);
      assert.ok(f.blend>=last && f.blend<=1);
      assert.ok(Math.abs(f.blend+sample(seq,1-t).blend-1)<1e-8);
      last=f.blend;
    }
    assert.equal(last,1);
  }
});

test('camera audit catches an axis collapse and respects intentional cuts',()=>{
  const {cameraAudit}=require('../assets/clock.js');
  const a={id:'entry',cam:[0,0,5,0,0,0,42,0]},b={id:'exit',cam:[0,0,-5,0,0,0,42,0]};
  assert.equal(cameraAudit([a,b]).length,1);
  assert.deepEqual(cameraAudit([a,{...b,move:'orbit'}]),[]);
  assert.deepEqual(cameraAudit([a,{...b,edit:'cut'}]),[]);
  assert.equal(cameraAudit([a,{...a,via:[[0,0,5,0,0,0,117,0]]}]).length,1)
});
test('both lanes retain separation and direction across their wrap',()=>{
  const {flightLane:x}=require('../assets/traffic.js');
  for(const side of [-1,1])for(const time of [0,.002,2.9,47.5,1059]){
    const lane=Array.from({length:19},(_,i)=>x(52,19,side,i,time));
    lane.forEach((v,i)=>{
      assert.ok(Math.abs(v)<=26);
      const step=x(52,19,side,i,time+.01)-v;
      assert.ok(((step+78)%52-26)*side>0);
    });
    lane.sort((a,b)=>a-b);lane.push(lane[0]+52);
    for(let i=1;i<lane.length;i++)assert.ok(lane[i]-lane[i-1]>1.2)
  }
});
