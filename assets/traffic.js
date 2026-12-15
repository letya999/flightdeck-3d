// A two-lane street in local X, ground at Y=0. Per-lane speed keeps headway constant.
function flightLane(span,count,side,i,t){
  const pitch=span/count;
  const v=side>0?2.52:3.14;
  const offset=(i+.16*Math.sin(i*2.37)+.29*side)*pitch;
  const x=offset+side*v*t+span/2;
  return x-span*Math.floor(x/span)-span/2;
}
function flightTraffic(T,parent,{span=52,count=19}={}){
  if(!Number.isInteger(count)||count<1||!Number.isFinite(span)||span/count<1.8)
    throw Error('Traffic needs at least 1.8 units per vehicle per lane');
  const root=new T.Group();root.name='traffic';parent.add(root);
  const paints=[0xf0d598,0x44adbe,0xeb6852,0xe3ecf6,0x86aaba,0xedb352,0x8b91af];
  const trim=0x152337,glass=0x153751,wheelR=.079;
  const paint=new T.MeshStandardMaterial({vertexColors:true,metalness:.22,roughness:.31,side:T.DoubleSide});
  const lamps=new T.MeshBasicMaterial({vertexColors:true,toneMapped:false});
  const parts=[];
  function piece(geo,c,x=0,y=0,z=0){
    const g=geo.index?geo.toNonIndexed():geo;g.deleteAttribute('uv');g.clearGroups();
    g.translate(x,y,z);
    const n=g.attributes.position.count,a=new Float32Array(3*n),color=new T.Color(c);
    for(let i=0;i<n;i++)color.toArray(a,3*i);
    g.setAttribute('color',new T.BufferAttribute(a,3));parts.push(g);
  }
  const box=(c,x,y,z,a,b,d)=>piece(new T.BoxGeometry(a,b,d),c,x,y,z);
  function finish(){return T.mergeGeometries(parts.splice(0))}
  // Sections at the bumpers, belt line and roof taper across both axes.
  function shell(rows,c){
    const verts=[];
    const face=(a,b,c,d)=>verts.push(...a,...b,...c,...a,...c,...d);
    let last;
    for(const [x,lo,hi,w,t] of rows){
      const now=[[x,lo,-w],[x,lo,w],[x,hi,t],[x,hi,-t]];
      if(last)for(let i=0;i<4;i++){
        const j=(i+1)%4;face(last[i],last[j],now[j],now[i]);
      }else face(...now);
      last=now;
    }
    face(...last.reverse());
    const geom=new T.BufferGeometry();
    geom.setAttribute('position',new T.BufferAttribute(new Float32Array(verts),3));
    geom.computeVertexNormals();piece(geom,c)
  }
  function body(kind,color){
    const van=kind===2,wagon=kind===1,top=van?.381:wagon?.317:.292;
    const rear=van?-.422:wagon?-.374:-.294,back=van?-.413:wagon?-.33:-.159,front=van?.194:.091;
    shell([[-.449,.092,.176,.141,.143],[-.388,.069,.201,.172,.161],
           [.265,.069,.188,.174,.165],[.414,.079,.169,.157,.152],[.449,.098,.141,.132,.133]],color);
    shell([[rear,.181,.198,.154,.151],[back,.181,top,.157,.131],
           [front,.18,top,.157,.131],[.319,.18,.19,.157,.151]],glass);
    box(color,(back+front)/2,top+.004,0,front-back+.026,.018,.267);
    if(van)box(color,-.236,.272,0,.376,.205,.319);
    for(const sign of [-1,1]){
      box(trim,-.003,.079,sign*.165,.696,.023,.015);
      box(color,-.032,(top+.18)/2,sign*.144,.024,top-.18,.031);
      box(color,.174,.206,sign*.181,.054,.028,.047);
      box(0x9bafc0,-.081,.17,sign*.169,.052,.011,.009);
      if(wagon)box(trim,-.117,top+.024,sign*.101,.39,.014,.014);
    }
    box(trim,.449,.113,0,.008,.039,.146);
    box(trim,-.45,.103,0,.006,.022,.191);
    box(0xe8dfa8,-.451,.129,0,.006,.029,.075);
    return finish()
  }
  const models=paints.map((c,i)=>body([0,1,0,2,1,0,0][i],c));
  for(const sign of [-1,1]){
    box(0xfff4cf,.436,.15,.115*sign,.032,.035,.073);
    box(0xff270d,-.446,.156,.114*sign,.019,.048,.069);
  }
  const lights=finish();
  for(const sign of [-1,1]){
    const disc=(r,h,c,z)=>piece(new T.CylinderGeometry(r,r,h,12).rotateX(Math.PI/2),c,0,0,z*sign);
    disc(wheelR,.052,0x0a1018,.158);disc(.048,.008,0xc7c8b7,.186);
    disc(.028,.009,0x394456,.19);
    box(0xb6bdc4,0,0,sign*.196,.076,.012,.004)
  }
  const axle=finish(),total=count*2;
  function instances(geo,material,n,name){
    const m=new T.InstancedMesh(geo,material,n);m.name=name;
    m.frustumCulled=false;root.add(m);return m
  }
  const cars=Array.from({length:total},(_,n)=>({side:n<count?1:-1,i:n%count,model:(n*3+Math.floor(n/7))%models.length}));
  const bodies=models.map((geo,i)=>{
    const list=cars.filter(c=>c.model===i);
    list.forEach((c,j)=>c.slot=j);
    return list.length?instances(geo,paint,list.length,'coachwork-'+i):null
  });
  const luminous=instances(lights,lamps,total,'lamps');
  const wheels=instances(axle,paint,2*total,'rolling-axles');
  const c=document.createElement('canvas');c.width=256;c.height=80;
  const ctx=c.getContext('2d');
  function pool(x,y,a,b,color){
    ctx.save();ctx.translate(x,y);ctx.scale(a,b);
    const grad=ctx.createRadialGradient(0,0,0,0,0,1);
    grad.addColorStop(0,color);grad.addColorStop(1,'transparent');
    ctx.fillStyle=grad;ctx.fillRect(-1,-1,2,2);ctx.restore()
  }
  pool(96,40,62,29,'rgba(1,3,10,.97)');
  for(const y of [29,51]){
    pool(171,y,80,24,'rgba(255,235,184,.38)');
    pool(40,y,34,13,'rgba(255,37,11,.4)')
  }
  const map=new T.CanvasTexture(c);map.colorSpace=T.SRGBColorSpace;
  const pools=instances(new T.PlaneGeometry(2.32,.68).rotateX(-Math.PI/2).translate(.29,.004,0),
    new T.MeshBasicMaterial({map,transparent:true,depthWrite:false}),total,'road-light');
  const tmp=new T.Object3D(),wheel=new T.Object3D(),matrix=new T.Matrix4();
  function update(t){
    cars.forEach(({side,i,slot,model},n)=>{
      const x=flightLane(span,count,side,i,t);
      tmp.position.set(x,0,side*.34);tmp.rotation.y=side>0?0:Math.PI;tmp.updateMatrix();
      bodies[model].setMatrixAt(slot,tmp.matrix);
      luminous.setMatrixAt(n,tmp.matrix);pools.setMatrixAt(n,tmp.matrix);
      wheel.rotation.z=-side*x/wheelR;
      for(let j=0;j<2;j++){
        wheel.position.set(j?.273:-.28,wheelR,0);wheel.updateMatrix();
        wheels.setMatrixAt(2*n+j,matrix.multiplyMatrices(tmp.matrix,wheel.matrix))
      }
    });
    for(const mesh of root.children)mesh.instanceMatrix.needsUpdate=true
  }
  update(0);return {root,update}
}
if(typeof module!=='undefined')module.exports={flightLane};

