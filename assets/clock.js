'use strict';
// A cue owns the interval ending at it. Reversing crosses the very same interval.
const Score = (() => {
  const clamp = x => Math.max(0,Math.min(1,x));
  const mix = (a,b,t) => a+(b-a)*t;
  const gate = (x,start=0,end=1) => clamp((x-start)/(end-start));
  const smooth = t => t*t*(3-2*t);
  function track(x, keys) {
    if (x<=keys[0][0]) return keys[0][1];
    for (let i=1;i<keys.length;i++) {
      const [a,u]=keys[i-1], [b,v]=keys[i];
      if (x<=b) return mix(u,v,smooth(gate(x,a,b)));
    }
    return keys[keys.length-1][1];
  }
  function rail(points,t) {
    if (points.length===2) return points[0].map((v,i)=>mix(v,points[1][i],t));
    const x=t*(points.length-1), k=Math.min(Math.floor(x),points.length-2);
    const b=points[k],c=points[k+1],a=points[k-1]||b,d=points[k+2]||c,u=x-k;
    return b.map((v,i)=>v+0.5*u*((c[i]-a[i])+u*((2*a[i]-5*v+4*c[i]-d[i])+u*(3*(v-c[i])+d[i]-a[i]))));
  }
  function ease(t,kind) {
    switch(kind){
      case 'linear':return t;
      case 'quint':return t*t*t*(t*(6*t-15)+10);
      case 'sine':return .5-.5*Math.cos(Math.PI*t);
      case 'in':return t*t;
      case 'out':return 1-(1-t)*(1-t);
      default:return smooth(t);
    }
  }
  function travel(a,b,t){
    const m=b.move;
    if(!m||m==='rail')return rail([a.cam,...(b.via||[]),b.cam],t);
    const v=rail([a.cam,b.cam],t);
    if(t===0||t===1)return v;
    const polar=c=>{
      const x=c[0]-c[3],y=c[1]-c[4],z=c[2]-c[5];
      return [Math.atan2(x,z),Math.atan2(y,Math.hypot(x,z)),Math.hypot(x,y,z)];
    };
    const [a0,e0,r0]=polar(a.cam),[a1,e1,r1]=polar(b.cam);
    const az=a0+t*Math.atan2(Math.sin(a1-a0),Math.cos(a1-a0));
    const hump=16*t*t*(1-t)*(1-t);
    const el=m==='crane'?mix(mix(e0,e1,t),1.15,hump*.65):mix(e0,e1,t);
    let r=m==='rush'?Math.exp(mix(Math.log(r0),Math.log(r1),t)):mix(r0,r1,t);
    if(m==='bow')r*=1+.28*hump;
    if(m==='dolly'){
      const radians=Math.PI/360;
      const span=mix(r0*Math.tan(a.cam[6]*radians),r1*Math.tan(b.cam[6]*radians),t);
      r*=1-.23*hump;
      v[6]=Math.atan(span/r)/radians;
    }
    const side=m==='truck'?r*.22*hump:0;
    v[0]=v[3]+Math.sin(az)*r*Math.cos(el)+side*Math.cos(az);
    v[1]=v[4]+r*Math.sin(el);
    v[2]=v[5]+Math.cos(az)*r*Math.cos(el)-side*Math.sin(az);
    return v;
  }
  function sample(beats,cursor) {
    const x=Math.max(0,Math.min(cursor,beats.length-1));
    const end=Math.ceil(x),start=Math.max(0,end-1), a=beats[start], b=beats[end];
    const u=end===0?1:x-start, t=ease(gate(u,...(b.window||[0,1])),b.ease);
    const edit=b.edit||'fly', cut=edit!=='fly';
    const index=u<0.5?start:end;
    const camera=cut?beats[index].cam:travel(a,b,t);
    const alpha=start===end?1:u<0.5?1-smooth(gate(u,0,.28)):smooth(gate(u,.6,1));
    return {x:cut?index:x,raw:x,u,start,end,index,beat:beats[index],camera,alpha,
      edit,blend:['dissolve','sweep'].includes(edit)?smooth(gate(u,.11,.89)):null,
      fade:cut&&edit!=='cut'&&!['dissolve','sweep'].includes(edit)?smooth(gate(1-Math.abs(2*u-1),.13,.94)):0};
  }
  function advance(beats,x,goal,dt) {
    while (dt>0 && x!==goal) {
      const dir=Math.sign(goal-x), edge=dir>0?Math.floor(x)+1:Math.ceil(x)-1;
      const duration=beats[dir>0?edge:edge+1].ms, cost=duration*Math.abs(edge-x);
      if(dt<cost) return x+dir*dt/duration;
      x=edge; dt-=cost;
    }
    return x;
  }
  // Check the path between valid endpoints, including overshoot from spline control points.
  function cameraAudit(beats){
    const errors=[];
    for(let i=0;i<beats.length;i++){
      const b=beats[i],steps=i && (b.edit||'fly')==='fly'?Math.max(120,24*(1+(b.via||[]).length)):1;
      let last=null;
      for(let j=1;j<=steps;j++){
        const c=sample(beats,i-1+j/steps).camera;
        const v=[c[3]-c[0],c[4]-c[1],c[5]-c[2]],r=Math.hypot(...v);
        const axis=v.map(n=>n/r);
        if(!c.every(Number.isFinite)||r<1e-5||c[6]<5||c[6]>115||
           (last&&axis.reduce((sum,n,k)=>sum+n*last[k],0)<.5)){
          errors.push(b.id+' at '+Math.round(100*j/steps)+'%');break
        }
        last=axis
      }
    }
    return errors
  }
  return {clamp,mix,gate,smooth,track,rail,sample,advance,travel,ease,cameraAudit};
})();
if(typeof module!=='undefined') module.exports=Score;
