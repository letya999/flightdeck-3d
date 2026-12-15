// Local object factory. Dimensions in stage units. Y up, front +Z, origin at the foot.
function workshop({T,scene,renderer,camera,prod,stage,metrics}){
  const colors=Object.fromEntries(Object.entries(prod.tokens).map(([k,v])=>[k,'#'+v]));
  for(const [key,role] of Object.entries({ink:'ink',key:'accent',ground:'ground'}))stage.style.setProperty('--'+key,colors[role]);
  stage.style.color=colors.ink;
  const dark=new T.Color(colors.ground).getHSL({}).l<.25;
  const ink=dark?'#101c2e':colors.ink, paper=colors.paper,body=colors.body,trim=colors.trim;
  const good=colors.good,gold=colors.gold;
  const material=new T.MeshStandardMaterial({vertexColors:true,roughness:.5,metalness:.09});
  const cache=new Map(),objects=new Map(),paint=new Map();
  const names=["phone","laptop","monitor","tablet","watch","keyboard","camera","router","rack","database","cloud","chip","switch","pod","drive","cluster","mail","file","folder","ticket","carton","cart","calendar","receipt","lock","key","shield","search","bell","clock","flag","check","person","team","counter","gate","crane","conveyor","depot","tower","bars","pie","trend","target","coin","gauge","bulb","pin"];
  const draft=prod.quality==='draft', cinema=prod.quality==='cinema';
  const PI=Math.PI, tau=PI*2;
  const segments=draft?12:cinema?36:22;
  const color=c=>colors[c]||c;
  const round=(w,h,d,r)=>r?new T.RoundedBoxGeometry(w,h,d,cinema?2:1,Math.min(w/2,h/2,d/2,r)):new T.BoxGeometry(w,h,d);
  function build(name,tint){
    const parts=[],A=color(tint);
    function add(key,f,c,x,y,z,rz=0,rx=0,ry=0){
      if(!cache.has(key)){
        const g=f();cache.set(key,g.index?g.toNonIndexed():g);
      }
      const g=cache.get(key).clone();
      g.deleteAttribute('uv');g.clearGroups();
      g.rotateX(rx);g.rotateZ(rz);g.rotateY(ry);g.translate(x,y,z);
      const count=g.attributes.position.count, rgb=new T.Color(color(c)), a=new Float32Array(count*3);
      for(let i=0;i<count;i++)rgb.toArray(a,i*3);
      g.setAttribute('color',new T.BufferAttribute(a,3));parts.push(g);
    }
    const box=(c,x,y,z,w,h,d,r=.035,rz=0,rx=0,ry=0)=>add(['b',w,h,d,r].join(),()=>round(w,h,d,r),c,x,y,z,rz,rx,ry);
    const cyl=(c,x,y,z,r,h,rx=0,rz=0)=>add(['c',r,h].join(),()=>new T.CylinderGeometry(r,r,h,segments),c,x,y,z,rz,rx);
    const dot=(c,x,y,z,r,d=.025)=>cyl(c,x,y,z,r,d,PI/2);
    const ball=(c,x,y,z,r)=>add('s'+r,()=>new T.SphereGeometry(r,segments,12),c,x,y,z);
    const hoop=(c,x,y,z,r,t,arc=tau,angle=0)=>add(['o',r,t,arc].join(),()=>new T.TorusGeometry(r,t,8,segments*2,arc),c,x,y,z,angle);
    const bar=(c,x,y,u,v,z,t=.055,d=.045)=>box(c,(x+u)/2,(y+v)/2,z,Math.hypot(x-u,y-v)+t*.38,t,d,.012,Math.atan2(v-y,u-x));
    const row=(n,fn)=>{for(let i=0;i<n;i++)fn(i)};
    function shape(c,pts,z,d){
      const path=new T.Shape(pts.map(p=>new T.Vector2(...p)));path.closePath();
      add('p'+JSON.stringify(pts)+d,()=>new T.ExtrudeGeometry(path,{depth:d,bevelEnabled:true,bevelSegments:2,bevelSize:.025,bevelThickness:.022}),c,0,0,z);
    }
    function tick(x,y,z,s,c){bar(c,x-.27*s,y,x-.08*s,y-.18*s,z,.087*s);bar(c,x-.08*s,y-.18*s,x+.28*s,y+.23*s,z,.087*s)}
    function dial(x,y,z,r,c){
      dot(body,x,y,z,r,.25);dot(paper,x,y,z+.14,r*.91);hoop(c,x,y,z+.17,r*.92,.04);
      row(12,i=>box(ink,x+.72*r*Math.sin(i*PI/6),y+.72*r*Math.cos(i*PI/6),z+.17,.029,i%3?.061:.104,.02,0,-i*PI/6));
      bar(ink,x,y,x-.4*r,y+.22*r,z+.19);bar(c,x,y,x+.36*r,y+.53*r,z+.19);dot(ink,x,y,z+.23,.052);
    }
    function ui(x,y,z,w,h){
      box(paper,x,y,z,w,h,.028,.013);
      box(A,x-.29*w,y+.29*h,z+.03,w*.22,h*.17,.03,.013);
      row(3,i=>box(i===0?ink:trim,x-.08*w,y+.085*h-i*h*.104,z+.024,w*(.64-i*.083),.033,.019,.008));
      box(A,x,y-h*.298,z+.033,w*.79,h*.134,.032,.014);
    }
    function keys(w,z,y){row(4,i=>row(10,j=>box(i===3&&j===9?A:paper,(j-4.5)*w*.092,y,z+i*.142,w*.078,.045,.112,.019)))}
    function person(x,z,c,s){
      cyl(body,x,.23*s,z,.27*s,.46*s);ball(c,x,.59*s,z,.385*s);cyl(c,x,.425*s,z,.382*s,.32*s);
      ball(gold,x,1.19*s,z,.28*s);cyl(ink,x,1.33*s,z,.289*s,.109*s);
      ball(ink,x,1.395*s,z,.139*s);
    }
    switch(name){
      case 'phone':case 'tablet':{
        const w=name==='phone'?1.18:1.73;
        box(ink,0,1.14,0,w,2.28,.235,.113);
        ui(0,1.14,.122,w-.116,2.11);
        box(ink,0,2.093,.161,.345,.09,.025,.012);
        box(trim,-w/2,1.55,0,.04,.34,.1);box(A,w/2,1.31,0,.039,.26,.1);
        break;
      }
      case 'laptop':case 'monitor':{
        const lap=name==='laptop',y=lap?.868:1.19,z=lap?-.49:0;
        box(ink,0,y,z,2.25,1.43,.18,.084);ui(0,y,z+.093,2.105,1.28);
        if(lap){box(body,0,.078,.09,2.25,.156,1.37,.065);keys(2.15,-.212,.165);box(trim,0,.164,.522,.76,.027,.334)}
        else{box(body,0,.4,-.081,.25,.7,.24);box(trim,0,.056,0,1.18,.112,.71)}
        break;
      }
      case 'watch':box(body,0,1.1,-.14,.76,2.2,.28,.12);dial(0,1.1,.08,.66,A);box(gold,.665,1.21,.05,.09,.15,.15);break;
      case 'keyboard':box(body,0,.1,0,2.41,.2,.91,.08);keys(2.32,-.24,.21);break;
      case 'camera':box(body,0,.65,0,2,1.3,.69,.12);box(ink,.7,.66,.2,.56,1.25,.55,.12);dot(ink,-.12,.65,.42,.535,.6);dot(trim,-.12,.65,.735,.44);dot(ink,-.12,.65,.761,.37);dot(body,-.12,.65,.786,.23);dot(paper,-.21,.77,.81,.063);cyl(A,.65,1.32,0,.144,.1);break;
      case 'router':box(body,0,.21,0,2,.42,1,.09);[-.79,.79].forEach(x=>cyl(ink,x,.98,-.36,.048,1.25));row(6,i=>dot(i<4?good:gold,-.68+i*.19,.21,.51,.045));break;
      case 'rack':row(4,i=>{const y=i*.51+.25;box(i===2?A:body,0,y,0,1.74,.455,1.36,.065);box(ink,-.18,y,.688,1.07,.26,.035);row(6,j=>box(trim,-.61+j*.165,y,.71,.056,.16,.022,0));dot(good,.642,y,.69,.07)});break;
      case 'database':row(4,i=>{cyl(ink,0,.22+i*.43,0,.715,.444);cyl(i===2?A:body,0,.225+i*.43,0,.778,.354);dot(paper,0,.23+i*.43,.778,.043)});cyl(trim,0,1.75,0,.596,.033);break;
      case 'cloud':box(paper,0,.49,0,2.15,.84,.88,.41);ball(paper,-.5,.58,0,.584);ball(paper,.123,.91,0,.737);ball(paper,.753,.53,0,.533);bar(A,.1,.32,.1,1.11,.785,.099);bar(A,.1,1.11,-.18,.83,.785,.099);bar(A,.1,1.11,.38,.83,.785,.099);break;
      case 'chip':box(ink,0,.37,0,1.73,.54,1.73,.09);box(A,0,.68,0,1.12,.11,1.12);row(7,i=>[-1,1].forEach(j=>{box(gold,.21*(i-3),.16,j*.94,.1,.24,.342,.02);box(gold,j*.94,.16,.21*(i-3),.342,.24,.1,.02)}));break;
      case 'switch':box(body,0,.34,0,2.23,.68,1.15,.053);row(6,i=>{box(ink,i*.34-.85,.303,.588,.279,.25,.055);box(i===4?A:good,i*.34-.85,.536,.588,.144,.049,.035)});break;
      case 'pod':box(body,0,.8,0,1.6,1.6,1.6,.135);box(A,0,.825,.801,1.25,1.28,.055);row(4,i=>box(paper,i*.254-.38,.84,.84,.113,.87,.045));break;
      case 'drive':box(body,0,.76,0,1.29,1.52,.41,.057);dot(trim,0,.91,.26,.523);dot(ink,0,.91,.292,.186);bar(gold,.434,.17,.048,.71,.33,.103);dot(A,.44,.17,.342,.093);break;
      case 'cluster':row(3,i=>{const x=(i-1)*.745,h=[1.14,1.96,1.58][i];box(i===1?A:body,x,h/2,0,.68,h,.9);row(3,j=>box(ink,x,h-.19-j*.162,.456,.47,.082,.035));dot(good,x,.2,.47,.038)});break;
      case 'mail':box(A,0,.716,0,2.12,1.425,.18,.084);bar(paper,-.975,1.321,0,.558,.102,.053);bar(paper,0,.558,.975,1.321,.102,.053);bar(paper,-.976,.095,-.303,.766,.1,.031);bar(paper,.976,.095,.303,.766,.1,.031);dot(gold,0,.604,.133,.15,.08);break;
      case 'file':case 'receipt':{
        box(paper,0,1,0,1.44,2,.12,.045);
        row(5,i=>box(i?body:A,-.1+(i%2)*.12,1.68-i*.249,.08,i===0?.84:1.04,.092,.03));
        if(name==='receipt')row(9,i=>box(ink,(i-4)*.11,.241,.084,.03+(i%3)*.017,.25,.03,0));
        else box(A,.46,.25,.067,.28,.22,.034);break;
      }
      case 'folder':box(gold,0,.733,-.18,2.16,1.45,.15);box(gold,-.6,1.47,-.18,.86,.272,.15);box(paper,.053,.86,0,1.78,1.35,.13);box(A,0,.62,.19,2.19,1.23,.124,.056,0,.09);break;
      case 'ticket':box(paper,0,.581,0,2.26,1.15,.146,.073);box(A,-.844,.58,.078,.491,1.12,.038);row(8,i=>box(ink,.571,i*.13+.12,.085,.027,.057,.02,0));row(6,i=>box(body,.685+i*.062,.575,.092,.031,.78,.037,0));tick(-.063,.57,.14,1.12,good);break;
      case 'carton':box(gold,0,.824,0,1.79,1.647,1.59,.05);box(A,0,.82,0,.375,1.66,1.618,.014);box(paper,.547,.547,.81,.49,.55,.03);row(5,i=>box(ink,.39+i*.077,.53,.839,.04,.27,.032,0));break;
      case 'cart':box(A,0,.944,0,1.618,.771,1.03,.081);bar(ink,-.82,.355,.938,.355,.344,.108);bar(ink,-.79,.34,-1.11,1.66,.344,.107);[-.55,.55].forEach(x=>[-.41,.41].forEach(z=>dot(ink,x,.207,z,.208,.14)));row(5,i=>box(paper,-.58+i*.29,.95,.533,.099,.52,.038));break;
      case 'calendar':box(paper,0,.851,0,1.95,1.7,.42);box(A,0,1.458,0,1.965,.513,.448);[-.6,.6].forEach(x=>box(ink,x,1.74,0,.135,.41,.534));row(15,i=>box(i===8?A:trim,(i%5-2)*.341,.92-Math.floor(i/5)*.302,.232,.225,.195,.038));break;
      case 'lock':hoop(ink,0,1.35,0,.451,.1);box(A,0,.631,0,1.54,1.26,.614,.14);dot(ink,0,.76,.32,.17);box(ink,0,.53,.33,.169,.45,.035);break;
      case 'key':hoop(gold,-.614,.64,0,.393,.128);box(gold,.504,.64,0,1.573,.21,.24);box(A,1.15,.461,0,.237,.47,.24);box(gold,.716,.485,0,.18,.329,.24);break;
      case 'shield':shape(good,[[-.91,1.71],[0,2.08],[.91,1.71],[.801,.649],[0,.04],[-.801,.649]],-.19,.36);tick(0,1.19,.227,1.86,paper);break;
      case 'search':hoop(body,-.24,1.18,0,.648,.114);bar(A,.21,.73,.913,.074,0,.184,.245);break;
      case 'bell':cyl(A,0,.395,0,.845,.156);cyl(gold,0,.736,0,.683,.64);ball(gold,0,1.05,0,.689);ball(ink,0,1.764,0,.126);ball(body,0,.194,0,.194);break;
      case 'clock':dial(0,.951,0,.946,A);break;
      case 'flag':cyl(body,-.65,1.043,0,.061,2.086);cyl(ink,-.65,.08,0,.384,.16);shape(A,[[-.62,1.139],[-.62,1.983],[.94,1.983],[.661,1.563],[.94,1.139]],-.05,.099);break;
      case 'check':dot(good,0,.922,0,.919,.312);tick(0,.933,.196,2.05,paper);break;
      case 'person':person(0,0,A,1.21);break;
      case 'team':person(-.65,-.1,body,.91);person(.65,-.1,good,.91);person(0,.334,A,1.15);break;
      case 'counter':box(body,0,.531,0,2.29,1.061,.921);box(paper,0,1.14,0,2.441,.145,1.055);box(A,0,.625,.48,1.1,.31,.09);person(0,-.6,good,1.26);break;
      case 'gate':[-.927,.927].forEach(x=>{box(body,x,1,0,.175,2,.845);box(good,x,1.3,.43,.086,.719,.048)});box(ink,0,2,0,2.08,.23,.923);box(A,0,2,.469,1.2,.088,.046);break;
      case 'crane':box(body,-.7,1.076,0,.224,2.14,.41);box(gold,0,2,0,2.33,.254,.573);box(ink,.65,1.468,0,.04,1,.04);hoop(A,.65,.783,0,.216,.081,PI*1.5,PI/2);box(ink,-.7,.096,0,.72,.19,.811);break;
      case 'conveyor':box(ink,0,.38,0,2.52,.38,.945,.17);row(8,i=>dot(i===5?A:trim,i*.298-1.04,.38,.478,.109));[-.91,.91].forEach(x=>box(body,x,.16,0,.165,.32,.64));break;
      case 'depot':box(paper,0,.75,0,2.04,1.492,1.415);shape(A,[[-1.132,1.46],[0,2.019],[1.132,1.46]],-.815,1.63);box(body,0,.534,.731,1.225,1.067,.091);row(4,i=>box(ink,0,.937-i*.204,.792,1.108,.055,.046));break;
      case 'tower':box(body,0,1.065,0,1.424,2.13,1.159);row(12,i=>box(i===8?A:paper,(i%3-1)*.392,1.806-Math.floor(i/3)*.375,.591,.24,.221,.068));box(ink,0,.24,.61,.508,.48,.088);break;
      case 'bars':row(4,i=>{const h=[.74,1.25,1.01,1.99][i];box(i===3?A:body,(i-1.5)*.547,h/2,0,.476,h,.61,.057)});break;
      case 'pie':hoop(body,0,1,0,.706,.269);hoop(A,0,1,.025,.706,.288,PI*.68);break;
      case 'trend':bar(body,-1,.1,-1,1.95,0);bar(body,-1,.1,1.16,.1,0);bar(A,-.8,.44,-.21,1.16,0,.12);bar(A,-.21,1.16,.239,.84,0,.12);bar(A,.239,.84,.899,1.685,0,.12);dot(gold,.899,1.685,.056,.138);break;
      case 'target':row(5,i=>dot(i%2?paper:A,0,.931,.042*i,.928-i*.18,.081));break;
      case 'coin':row(5,i=>cyl(i===2?A:gold,0,.13+i*.25,0,.852,.216));cyl(paper,0,1.258,0,.582,.04);break;
      case 'gauge':dot(body,0,.94,0,.929,.282);hoop(good,0,.94,.166,.704,.082,PI*.76,.04);hoop(A,0,.94,.166,.704,.082,.629,2.512);bar(paper,0,.94,.301,1.423,.199,.085);dot(trim,0,.94,.253,.105);break;
      case 'bulb':ball(gold,0,1.304,0,.714);cyl(gold,0,.648,0,.342,.423);row(3,i=>cyl(body,0,.09+i*.146,0,.356,.125));dot(paper,-.289,1.553,.62,.12);break;
      case 'pin':shape(A,[[-.561,1.035],[0,.029],[.561,1.035]],-.136,.271);dot(A,0,1.33,0,.663,.312);dot(paper,0,1.33,.174,.301);break;
      default:throw Error('Unknown model '+name);
    }
    const merged=T.mergeGeometries(parts);merged.computeBoundingBox();return merged;
  }
  function geometry(name,tint='accent'){
    const k=name+':'+tint;
    if(!objects.has(k))objects.set(k,build(name,tint));
    return objects.get(k);
  }
  function model(name,tint){
    const m=new T.Mesh(geometry(name,tint),material);
    m.name=name;m.castShadow=m.receiveShadow=true;return m;
  }
  function crowd(name,count,tint){
    const m=new T.InstancedMesh(geometry(name,tint),material,count);
    m.frustumCulled=false;m.castShadow=m.receiveShadow=true;return m;
  }
  function solid(w,h,d,tint='body',r=.04){
    const k=[w,h,d,r].join();
    if(!cache.has(k))cache.set(k,round(w,h,d,r));
    if(!paint.has(tint))paint.set(tint,new T.MeshStandardMaterial({color:color(tint),roughness:.58}));
    const m=new T.Mesh(cache.get(k),paint.get(tint));m.castShadow=m.receiveShadow=true;return m;
  }
  // Decals are drawn once in local coordinates. Reuse the same texture across identical objects.
  const faces=new Map();
  function decal(key,w,h,painter,px=512){
    if(!faces.has(key)){
      const c=document.createElement('canvas');c.width=px;c.height=Math.round(px*h/w);
      const ctx=c.getContext('2d');painter(ctx,c.width,c.height);
      const texture=new T.CanvasTexture(c);texture.colorSpace=T.SRGBColorSpace;
      texture.anisotropy=Math.min(4,renderer.capabilities.getMaxAnisotropy());
      faces.set(key,new T.MeshBasicMaterial({map:texture,toneMapped:false,transparent:true,depthWrite:false}));
    }
    return new T.Mesh(new T.PlaneGeometry(w,h),faces.get(key));
  }
  const pads=new Map();
  function contact(w,d,opacity=.24){
    if(!pads.has(opacity)){
      const canvas=document.createElement('canvas');canvas.width=canvas.height=96;
      const ctx=canvas.getContext('2d'),grad=ctx.createRadialGradient(48,48,1,48,48,48);
      grad.addColorStop(0,'#000');grad.addColorStop(.48,'#0008');grad.addColorStop(1,'#0000');
      ctx.fillStyle=grad;ctx.fillRect(0,0,96,96);
      pads.set(opacity,new T.MeshBasicMaterial({map:new T.CanvasTexture(canvas),transparent:true,opacity,depthWrite:false}));
    }
    const m=new T.Mesh(new T.PlaneGeometry(w,d),pads.get(opacity));
    m.rotation.x=-PI/2;m.position.y=.006;return m;
  }
  function light({floor=true,radius=11,at=[0,0,0],shadow=true}={}){
    const [pos,strength,fill,rim,softness]=prod.rig;
    scene.background=new T.Color(colors.ground);
    const hemi=new T.HemisphereLight('#fff8ef','#dfdbda',fill);
    const key=new T.DirectionalLight(prod.light==='dawn'?'#ffe1af':'#fff7ec',strength);
    const edge=new T.DirectionalLight('#d6edff',rim);
    const target=key.target;edge.target=target;target.position.fromArray(at);
    key.position.fromArray(pos).normalize().multiplyScalar(radius*2.4).add(target.position);
    edge.position.set(-pos[0],5,-6).normalize().multiplyScalar(radius*2).add(target.position);
    scene.add(hemi,key,edge,target);
    if(shadow&&!draft){
      renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFShadowMap;key.castShadow=true;
      const s=key.shadow;s.mapSize.setScalar(cinema?2048:1024);
      Object.assign(s.camera,{left:-radius,right:radius,top:radius,bottom:-radius,near:.1,far:radius*5});
      s.camera.updateProjectionMatrix();s.bias=-.00024;s.normalBias=.022;s.radius=softness;
    }
    let ground;
    if(floor){
      ground=new T.Mesh(new T.PlaneGeometry(240,240),new T.ShadowMaterial({opacity:dark?.5:.215}));
      ground.rotation.x=-PI/2;ground.receiveShadow=true;ground.position.y=at[1];scene.add(ground);
    }
    return {key,hemi,edge,ground,target};
  }
  function path(points,role='trim',width=.033){
    const curve=new T.CatmullRomCurve3(points.map(p=>new T.Vector3(...p)));
    const tube=new T.Mesh(new T.TubeGeometry(curve,Math.max(16,points.length*10),width,8,false),new T.MeshStandardMaterial({color:color(role)}));
    tube.userData.place=(obj,t)=>obj.position.copy(curve.getPointAt(Math.min(1,Math.max(0,t))));
    return tube;
  }
  const setups={"checkout":["phone","cart","gate","receipt"],"request":["laptop","router","rack","database"],"release":["file","chip","gate","flag"],"message":["mail","switch","counter","phone"],"review":["person","file","team","check"],"stock":["carton","conveyor","depot","cart"],"security":["key","gate","lock","shield"],"latency":["watch","switch","drive","clock"],"incident":["bell","search","rack","check"],"budget":["receipt","coin","bars","target"],"team":["team","monitor","calendar","flag"],"telemetry":["chip","database","gauge","trend"],"cloud":["laptop","cloud","cluster","database"],"experiment":["person","tablet","phone","target"],"platform":["switch","pod","pod","drive"],"recovery":["drive","database","cloud","check"]};
  function set(name,layout='row',actors=setups[name]){
    if(!actors||actors.length!==4)throw Error('Provide four models or use a published set');
    const layouts={
      row:[[-4.2,0,0],[-1.4,0,0],[1.4,0,0],[4.2,0,0]],
      fork:[[-3.9,0,0],[0,0,-1.85],[0,0,1.85],[3.9,0,0]],
      tiers:[[-3.9,0,0],[-1.3,.45,0],[1.3,.9,0],[3.9,1.35,0]],
      arc:[[-3.75,0,1.4],[-1.3,0,-.85],[1.3,0,-.85],[3.75,0,1.4]],
      loop:[[-2.45,0,1.6],[-2.45,0,-1.6],[2.45,0,-1.6],[2.45,0,1.6]]
    };
    const coords=layouts[layout];if(!coords)throw Error('Unknown layout '+layout);
    const group=new T.Group();
    const items=actors.map((n,i)=>{
      const actor=model(n),[x,y,z]=coords[i];
      actor.position.set(x,y+.2,z);
      const base=solid(2.53,.2+y,2.12,'paper',.09);
      base.position.set(x,(y+.2)/2,z);
      const pad=contact(3.4,2.95);pad.position.set(x,.008,z);
      group.add(actor,base,pad);return actor;
    });
    const routes=layout==='fork'?[[0,1],[0,2],[1,3],[2,3]]:[[0,1],[1,2],[2,3]];
    if(layout==='loop')routes.push([3,0]);
    const paths=routes.map(([i,j])=>{
      const a=coords[i],b=coords[j];
      const line=path([[a[0],a[1]+.124,a[2]],[(a[0]+b[0])/2,Math.max(a[1],b[1])+.16,(a[2]+b[2])/2],[b[0],b[1]+.124,b[2]]],'body',.055);
      group.add(line);return line;
    });
    return {group,items,paths};
  }
  const protectedActors=new Map();
  function protect(object,label){protectedActors.set(object,label||object.name||'subject');return object}
  // One closed surface follows the pose through its joints. The reference axis stays on the side of the limb.
  function flexTube(radii,side=new T.Vector3(1,0,0),sides=12){
    if(radii.length<2||!Number.isInteger(sides)||sides<3)throw new Error('flexTube needs at least two rings and three sides');
    const sizes=radii.map(radius=>Array.isArray(radius)?radius:[radius,radius]);
    if(sizes.some(size=>size.length!==2||size.some(r=>!Number.isFinite(r)||r<=0)))
      throw new Error('flexTube radii must be positive and finite');
    const count=radii.length,end=count*sides,geometry=new T.BufferGeometry();
    const pos=new T.BufferAttribute(new Float32Array((end+2)*3),3).setUsage(T.DynamicDrawUsage);
    const faces=[];
    for(let j=0;j<sides;j++){
      const k=(j+1)%sides,last=(count-1)*sides;
      faces.push(end,k,j,end+1,last+j,last+k);
      for(let i=0;i<count-1;i++){
        const a=i*sides+j,b=i*sides+k;
        faces.push(a,b,a+sides,b,b+sides,a+sides);
      }
    }
    geometry.setAttribute('position',pos);
    geometry.setIndex(faces);
    const axis=new T.Vector3(),u=new T.Vector3(),v=new T.Vector3(),point=new T.Vector3();
    const angles=Array.from({length:sides},(_,i)=>[Math.cos(i*tau/sides),Math.sin(i*tau/sides)]);
    function pose(centers){
      if(centers.length!==count)throw new Error('flexTube pose needs one center per ring');
      for(let i=0;i<count;i++){
        axis.subVectors(centers[Math.min(i+1,count-1)],centers[Math.max(i-1,0)]);
        if(axis.lengthSq()<1e-10&&i<count-1)axis.subVectors(centers[i+1],centers[i]);
        if(axis.lengthSq()<1e-10)throw new Error('flexTube needs distinct adjacent centers');
        axis.normalize();
        u.copy(side).addScaledVector(axis,-side.dot(axis));
        if(u.lengthSq()<1e-8){
          u.set(Math.abs(axis.y)<.9?0:1,Math.abs(axis.y)<.9?1:0,0);
          u.addScaledVector(axis,-u.dot(axis));
        }
        u.normalize();v.crossVectors(axis,u).normalize();
        const [width,depth]=sizes[i];
        for(let j=0;j<sides;j++){
          const [x,y]=angles[j];
          point.copy(centers[i]).addScaledVector(u,x*width).addScaledVector(v,y*depth);
          pos.setXYZ(i*sides+j,point.x,point.y,point.z);
        }
      }
      pos.setXYZ(end,...centers[0].toArray());
      pos.setXYZ(end+1,...centers[count-1].toArray());
      pos.needsUpdate=true;
      geometry.computeVertexNormals();
      geometry.computeBoundingSphere();
      if(geometry.boundingBox)geometry.computeBoundingBox();
    }
    return {geometry,pose};
  }
  const geometryChecks=[];
  function checkGeometry(id,object,measure,[min,max]){
    if(!id||typeof measure!=='function'||!Number.isFinite(min)||!Number.isFinite(max)||min>max)
      throw new Error('checkGeometry requires an ID, a measurement and a finite ordered range');
    geometryChecks.push({id,object,measure,min,max});
  }
  function geometryReport(){
    let active=0;
    const failures=[];
    for(const {id,object,measure,min,max} of geometryChecks){
      let parent=object;
      while(parent&&parent.visible&&parent!==scene)parent=parent.parent;
      if(parent!==scene)continue;
      const value=measure();
      if(value===null)continue; // Moving contact can be inapplicable during a lifted pose.
      active++;
      if(!Number.isFinite(value)||value<min||value>max)failures.push({id,value:Number.isFinite(value)?value:null,min,max});
    }
    return {registered:geometryChecks.length,active,failures};
  }
  // Declared subject of a beat. QA checks it is actually on screen and clear of the copy.
  const focused=new Map();
  function focus(object,id){focused.set(object,String(id||object.name||'focus'));return object}
  // Text baked into the world. Registered so the readability pass can measure it.
  const labelled=new Map();
  function label(key,text,w,h,opt){
    const o=Object.assign({size:140,weight:800,color:ink,align:'center'},opt||{});
    const mesh=decal(key,w,h,(ctx,W,H)=>{
      ctx.clearRect(0,0,W,H);ctx.fillStyle=o.color;ctx.textAlign=o.align;ctx.textBaseline='middle';
      const lines=String(text).split('\n');let size=o.size;
      const set=()=>ctx.font=o.weight+' '+size+'px '+(o.font||'Flight, Arial, sans-serif');
      set();
      while(size>8&&(lines.some(l=>ctx.measureText(l).width>W*.9)||lines.length*size*1.18>H*.92)){size-=2;set()}
      const step=size*1.18,top=H/2-(lines.length-1)*step/2;
      lines.forEach((l,i)=>ctx.fillText(l,o.align==='left'?W*.04:W/2,top+i*step));
    },o.px||512);
    if(o.flat!==false)mesh.rotation.x=-PI/2;
    labelled.set(mesh,String(text));
    return mesh;
  }
  function boxOf(object){
    let parent=object;
    while(parent&&parent.visible&&parent!==scene)parent=parent.parent;
    if(parent!==scene)return null;
    const clip=new T.Matrix4().multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse);
    const projected=new T.Matrix4(),ext=new T.Box3();
    object.traverseVisible(o=>{
      if(!o.isMesh||o.material.transparent&&o.material.opacity<.05)return;
      if(!o.geometry.boundingBox)o.geometry.computeBoundingBox();
      projected.multiplyMatrices(clip,o.matrixWorld);
      ext.union(o.geometry.boundingBox.clone().applyMatrix4(projected));
    });
    return ext.isEmpty()?null:ext;
  }
  function overlap(a,b){
    return Math.max(0,Math.min(a.right,b.right)-Math.max(a.left,b.left))*
           Math.max(0,Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top));
  }
  // Each declared subject: is it on screen, big enough, and out from behind the copy block?
  function focusReport(){
    const screen=stage.getBoundingClientRect(),out=[];
    const copyNode=stage.querySelector('#copy');
    const copy=copyNode&&copyNode.textContent.trim()?copyNode.getBoundingClientRect():null;
    const seen=new Set();
    for(const [object,id] of focused){
      seen.add(id);
      const ext=boxOf(object);
      if(!ext){out.push({id,on:false,why:'not visible in the scene'});continue}
      const vis={left:Math.max(-1,ext.min.x),right:Math.min(1,ext.max.x),
                 bottom:Math.max(-1,-ext.max.y),top:Math.min(1,-ext.min.y)};
      const w=Math.max(0,vis.right-vis.left),h=Math.max(0,vis.top-vis.bottom);
      const share=w*h/4;
      if(!share||ext.min.z>1||ext.max.z<-1){out.push({id,on:false,why:'outside the frame'});continue}
      const px={left:screen.left+screen.width*(1+vis.left)/2,right:screen.left+screen.width*(1+vis.right)/2,
                top:screen.top+screen.height*(1+vis.bottom)/2,bottom:screen.top+screen.height*(1+vis.top)/2};
      const area=Math.max(1,(px.right-px.left)*(px.bottom-px.top));
      const behind=copy?overlap(px,copy)/area:0;
      out.push({id,on:true,share:Math.round(share*1000)/1000,behind:Math.round(behind*100)/100,
                clipped:ext.min.x<-1.002||ext.max.x>1.002||ext.min.y<-1.002||ext.max.y>1.002});
    }
    for(const node of stage.querySelectorAll('[data-focus]')){
      const id=node.dataset.focus;if(seen.has(id))continue;
      const r=node.getBoundingClientRect();
      const area=r.width*r.height;
      out.push({id,on:area>4,share:Math.round(area/(screen.width*screen.height)*1000)/1000,
                behind:copy?Math.round(overlap(r,copy)/Math.max(1,area)*100)/100:0,clipped:false});
    }
    return out;
  }
  function labelReport(){
    const out=[];
    for(const [mesh,text] of labelled){
      const ext=boxOf(mesh);
      if(!ext)continue;
      const w=Math.min(1,ext.max.x)-Math.max(-1,ext.min.x),h=Math.min(1,ext.max.y)-Math.max(-1,ext.min.y);
      if(w<=0||h<=0)continue;
      out.push({text,width:Math.round(w*1000)/1000,height:Math.round(h*1000)/1000});
    }
    return out;
  }
  function audit(){
    const screen=stage.getBoundingClientRect(),problems=[];
    const text=[];
    for(const node of stage.querySelectorAll('#tag,h1,#sub,[data-chart-text]')){
      if(!node.textContent)continue;
      const range=document.createRange();range.selectNodeContents(node);
      text.push(...range.getClientRects());
    }
    const clip=new T.Matrix4().multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse);
    const projected=new T.Matrix4();
    for(const [actor,label] of protectedActors){
      let parent=actor;
      while(parent&&parent.visible&&parent!==scene)parent=parent.parent;
      if(parent!==scene)continue;
      const ext=new T.Box3();
      actor.traverseVisible(o=>{
        if(!o.isMesh||o.material.transparent&&o.material.opacity<.05) return;
        if(!o.geometry.boundingBox)o.geometry.computeBoundingBox();
        projected.multiplyMatrices(clip,o.matrixWorld);
        ext.union(o.geometry.boundingBox.clone().applyMatrix4(projected));
      });
      if(ext.isEmpty())continue;
      if(ext.min.z< -1||ext.max.z>1||ext.min.x< -1.002||ext.min.y< -1.002||ext.max.x>1.002||ext.max.y>1.002)
        problems.push(label+' outside stage');
      const left=screen.left+screen.width*(1+ext.min.x)/2,right=screen.left+screen.width*(1+ext.max.x)/2;
      const top=screen.top+screen.height*(1-ext.max.y)/2,bottom=screen.top+screen.height*(1-ext.min.y)/2;
      if(text.some(t=>Math.min(t.right,right)-Math.max(t.left,left)>2&&Math.min(t.bottom,bottom)-Math.max(t.top,top)>2))
        problems.push(label+' intersects copy');
    }
    return problems;
  }
  return {traffic:(parent,options)=>flightTraffic(T,parent,options),colors,model,crowd,solid,contact,decal,label,light,path,set,names,setups,metrics,protect,audit,focus,focusReport,labelReport,flexTube,checkGeometry,geometryReport};
}
