// Horizontal reflector, with geometry above the surface. The flipped camera stays right-handed.
function flightMirror(T,renderer,scene,camera,receiver,height=0){
  const size=new T.Vector2(),plane=new T.Matrix4().makeScale(1,-1,1);
  plane.setPosition(0,2*height,0);
  const flip=new T.Matrix4().makeScale(1,-1,1),view=new T.PerspectiveCamera();
  view.matrixAutoUpdate=false;
  const rt=new T.WebGLRenderTarget(1,1,{generateMipmaps:true,minFilter:T.LinearMipmapLinearFilter});
  return {map:rt.texture,size,render(){
    renderer.getDrawingBufferSize(size);
    rt.setSize(Math.max(1,Math.round(size.x*.5)),Math.max(1,Math.round(size.y*.5)));
    view.matrix.multiplyMatrices(plane,camera.matrixWorld).multiply(flip);
    view.projectionMatrix.copy(camera.projectionMatrix);
    view.projectionMatrixInverse.copy(camera.projectionMatrixInverse);
    view.near=camera.near;view.far=camera.far;
    const previous=renderer.getRenderTarget(),visible=receiver.visible;
    receiver.visible=false;
    try{renderer.setRenderTarget(rt);renderer.render(scene,view)}
    finally{receiver.visible=visible;renderer.setRenderTarget(previous)}
  }}
}

// Approximate diffuse exchange between finite discs. Areas use squared world units.
// Each pass gathers the previous pass only. Limit incoming form factors to conserve energy.
function flightRadiosity(patches,bounces=3){
  if(!Number.isInteger(bounces)||bounces<1||bounces>8||!patches.length||patches.length>8)
    throw Error('Expected 1–8 patches and 1–8 bounces');
  const dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2];
  const vec=v=>Array.isArray(v)&&v.length===3&&v.every(Number.isFinite);
  const P=patches.map(([p,n,area,rho,flux])=>{
    if(!vec(p)||!vec(n)||!vec(rho)||!vec(flux)||!Number.isFinite(area)||area<=0||dot(n,n)<1e-8||
       rho.some(x=>x<0||x>1)||flux.some(x=>x<0))throw Error('Invalid bounce surface');
    return {p,n:n.map(x=>x/Math.sqrt(dot(n,n))),area,rho,flux,total:[0,0,0]}
  });
  const F=P.map(a=>{
    const f=P.map(b=>{
      const d=b.p.map((x,k)=>x-a.p[k]),r=dot(d,d);
      return r<1e-8?0:Math.max(0,dot(a.n,d))*Math.max(0,-dot(b.n,d))*b.area/(r*(Math.PI*r+b.area));
    });
    const sum=Math.max(1,f.reduce((s,x)=>s+x,0));
    return f.map(x=>x/sum)
  });
  let exit=P.map(a=>a.flux.map((v,k)=>v*a.rho[k]));
  for(let i=0;i<bounces;i++){
    for(let j=0;j<P.length;j++)for(let k=0;k<3;k++)P[j].total[k]+=exit[j][k];
    exit=P.map((p,j)=>p.rho.map((r,k)=>r*F[j].reduce((sum,f,h)=>sum+f*exit[h][k],0)))
  }
  return P
}

// Register after creating all meshes. Shared materials receive the current room only.
function flightBounce(T,scene,rooms,bounces=3){
  const table=new Map(Object.entries(rooms).map(([id,p])=>[id,flightRadiosity(p,bounces)]));
  const slots=Array.from({length:8},()=>new T.Vector4());
  const u={fdCount:{value:0},fdDisc:{value:slots},fdAxis:{value:slots.map(()=>new T.Vector3())},fdExit:{value:slots.map(()=>new T.Vector3())}};
  const done=new Set();
  scene.traverse(o=>{
    for(const m of Array.isArray(o.material)?o.material:[o.material]){
      if(!m?.isMeshStandardMaterial||done.has(m))continue;
      done.add(m);
      const original=m.onBeforeCompile,cacheKey=m.customProgramCacheKey();
      m.customProgramCacheKey=()=>cacheKey+':radiosity';
      m.onBeforeCompile=(s,r)=>{
        original.call(m,s,r);Object.assign(s.uniforms,u);
        s.fragmentShader=`uniform int fdCount;uniform vec4 fdDisc[8];uniform vec3 fdAxis[8],fdExit[8];
`+s.fragmentShader.replace('#include <aomap_fragment>',`
          if(fdCount>0){
            vec3 worldN=inverseTransformDirection(normal,viewMatrix);
            vec3 worldP=cameraPosition-(vec4(vViewPosition,0.)*viewMatrix).xyz;
            vec3 incoming=vec3(0.);float weight=0.;
            for(int i=0;i<8;i++){
              if(i>=fdCount)break;
              vec3 d=fdDisc[i].xyz-worldP;
              float dist2=max(.0001,dot(d,d)),area=fdDisc[i].w;
              float f=max(dot(d,worldN),0.)*max(dot(-d,fdAxis[i]),0.)*area/(dist2*(PI*dist2+area));
              incoming+=f*fdExit[i];weight+=f;
            }
            reflectedLight.indirectDiffuse+=material.diffuseColor*RECIPROCAL_PI*incoming/max(weight,1.);
          }
          #include <aomap_fragment>`)
      }
    }
  });
  return (id,level=1)=>{
    const patch=table.get(id)||[];
    u.fdCount.value=patch.length;
    patch.forEach(({p,n,area,total},i)=>{
      slots[i].set(...p,area);
      u.fdAxis.value[i].fromArray(n);u.fdExit.value[i].fromArray(total).multiplyScalar(level)
    })
  }
}

// Fail early on a rig mismatch. A missing channel is an authoring error.
function flightExpression(mesh,names){
  const indices=names.map(name=>{
    const i=mesh.morphTargetDictionary?.[name];
    if(!Number.isInteger(i)||!Number.isFinite(mesh.morphTargetInfluences?.[i]))
      throw Error('Missing morph '+name+' on '+mesh.name);
    return i
  });
  return values=>{
    if(values.length!==names.length||!values.every(Number.isFinite))throw Error('Invalid pose for '+mesh.name);
    indices.forEach((i,j)=>mesh.morphTargetInfluences[i]=Math.max(0,Math.min(1,values[j])))
  }
}

// A single HDR buffer per deck. Views opt in for one frame, including reverse seeks.
function flightOptics(T,r,scene,camera,quality){
  const size=new T.Vector2(),point=new T.Vector3(),vp=new T.Matrix4();
  const hi=quality==='cinema';
  let target;
  const u={};
  for(const k of ['colorMap','zMap','lightMap','invVP','sunVP','eye','toLight','tint','near','far','plane','aperture','scatter','reach','glare','grain','gain','px'])u[k]={value:null};
  const triples=Type=>Array.from({length:3},()=>new Type());
  u.spots={value:0};u.source={value:triples(T.Vector4)};u.axis={value:triples(T.Vector4)};u.wash={value:triples(T.Color)};
  const screen=new T.OrthographicCamera(-1,1,1,-1,0,1);
  const quad=new T.Mesh(new T.PlaneGeometry(2,2),new T.ShaderMaterial({
    uniforms:u,depthTest:false,depthWrite:false,
    vertexShader:`varying vec2 st; void main(){st=uv;gl_Position=vec4(position.xy,0.,1.);}`,
    fragmentShader:`
    #include <packing>
    varying vec2 st;
    uniform sampler2D colorMap,zMap,lightMap;
    uniform mat4 invVP,sunVP;
    uniform vec3 eye,toLight,tint;
    uniform float near,far,plane,aperture,scatter,reach,glare,grain,gain;
    uniform vec2 px;
    uniform int spots;
    uniform vec4 source[3],axis[3];
    uniform vec3 wash[3];
    float noise(vec2 p){return fract(41.793*fract(dot(p,vec2(.0531,.0827))));}
    vec3 blur(vec2 uv,float level){
      vec2 o=px*exp2(level)*.52;
      return (textureLod(colorMap,uv+o,level).rgb+textureLod(colorMap,uv-o,level).rgb+
        textureLod(colorMap,uv+vec2(-o.x,o.y),level).rgb+textureLod(colorMap,uv+vec2(o.x,-o.y),level).rgb)*.25;
    }
    void main(){
      float d=texture2D(zMap,st).x;
      float z=-perspectiveDepthToViewZ(d,near,far);
      float coc=min(14.,aperture*abs(1.-plane/z))/(px.y*900.);
      vec3 rgb=textureLod(colorMap,st,0.).rgb;
      if(coc>.25)rgb=mix(rgb,blur(st,max(0.,log2(coc))),smoothstep(.25,1.3,coc));
      float n=noise(gl_FragCoord.xy);
      if(scatter>0.){
        vec4 hit=invVP*vec4(st*2.-1.,d*2.-1.,1.);
        vec3 ray=hit.xyz/hit.w-eye;
        float len=min(reach,length(ray));
        vec3 dir=normalize(ray);
        vec3 q=(sunVP*vec4(eye,1.)).xyz;
        vec3 v=(sunVP*vec4(dir*len,0.)).xyz;
        float lit=0.;
        const int N=${hi?44:26};
        for(int i=0;i<N;i++){
          vec3 a=q+v*((float(i)+n)/float(N));
          if(all(greaterThan(a,vec3(0.))) && all(lessThan(a,vec3(1.)))){
            float wall=unpackRGBAToDepth(texture2D(lightMap,a.xy));
            lit+=step(a.z,wall);
          }
        }
        float lum=scatter*len*lit/float(N);
        rgb=rgb*exp(-.27*lum)+tint*lum*(.22+1.8*pow(max(0.,dot(dir,toLight)),8.));
      }
      if(spots>0){
        vec4 end=invVP*vec4(st*2.-1.,d*2.-1.,1.);
        vec3 ray=end.xyz/end.w-eye;
        float span=min(length(ray),reach);
        vec3 stride=normalize(ray)*span/24.;
        vec3 p=eye+n*stride;
        vec3 air=vec3(0.);
        for(int i=0;i<24;i++){
          for(int j=0;j<3;j++){
            if(j>=spots)break;
            vec3 a=p-source[j].xyz;
            float radius=length(a);
            float spread=dot(a,axis[j].xyz)/max(.0001,radius);
            air+=wash[j]*smoothstep(axis[j].w,1.,spread)*max(0.,1.-radius/source[j].w)/(1.+.13*radius*radius);
          }
          p+=stride;
        }
        rgb+=span/24.*air;
      }
      if(glare>0.){
        vec3 light=blur(st,3.)*.32+blur(st,4.7)*.44+blur(st,6.)*.24;
        rgb+=max(vec3(0.),light-.32)*glare;
      }
      vec2 off=st-.5;
      gl_FragColor=vec4(rgb*gain*(1.-.62*dot(off,off)),1.);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
      gl_FragColor.rgb+=(n-.5)*grain;
    }`
  }));
  quad.frustumCulled=false;
  const dir=new T.Vector3(),origin=new T.Vector3();
  return ({key,beams=[],focus,aperture=0,haze=0,reach=14,bloom=.12,grain=.023,exposure=1})=>{
    if(beams.length>3||beams.some(b=>!b.isSpotLight||b.angle<=0))throw Error('Use up to three spot beams');
    if(haze && (!key?.isDirectionalLight||!key.castShadow||!r.shadowMap.enabled||r.shadowMap.type===T.VSMShadowMap))
      throw Error('Haze needs a shadow-casting directional key and packed depth shadows');
    if(!target)target=new T.WebGLRenderTarget(1,1,{type:T.HalfFloatType,samples:Math.min(2,r.capabilities.maxSamples),
      minFilter:T.LinearMipmapLinearFilter,generateMipmaps:true,depthTexture:new T.DepthTexture(1,1)});
    r.getDrawingBufferSize(size);target.setSize(size.x,size.y);
    r.setRenderTarget(target);
    try{r.render(scene,camera)}finally{r.setRenderTarget(null)}
    u.px.value=size.set(1/size.x,1/size.y);
    u.colorMap.value=target.texture;u.zMap.value=target.depthTexture;
    u.invVP.value=vp.multiplyMatrices(camera.matrixWorld,camera.projectionMatrixInverse);
    u.eye.value=camera.position;u.near.value=camera.near;u.far.value=camera.far;
    u.plane.value=focus?-point.fromArray(focus).applyMatrix4(camera.matrixWorldInverse).z:0;
    u.aperture.value=focus?aperture:0;u.scatter.value=haze;u.reach.value=reach;
    u.gain.value=exposure;u.grain.value=grain;u.glare.value=bloom;
    if(haze){
      u.lightMap.value=key.shadow.map.texture;u.sunVP.value=key.shadow.matrix;
      u.toLight.value=key.getWorldPosition(dir).sub(key.target.getWorldPosition(origin)).normalize();
      u.tint.value=key.color;
    }else{
      u.sunVP.value=vp;u.tint.value=u.toLight.value=dir;u.lightMap.value=null;
    }
    u.spots.value=beams.length;
    beams.forEach((lamp,i)=>{
      lamp.getWorldPosition(origin);lamp.target.getWorldPosition(point).sub(origin).normalize();
      u.source.value[i].copy(origin).setW(lamp.distance||reach);
      u.axis.value[i].copy(point).setW(Math.cos(lamp.angle));
      u.wash.value[i].copy(lamp.color).multiplyScalar(lamp.intensity*.00172)
    });
    r.render(quad,screen);
  }
}

// Make colocated albedo (sRGB) and physical channels (linear) in one pass.
function flightSurface(T,width,height,sample,{repeat=[1,1],bumpScale=.012,...options}={}){
  const rgb=new Uint8Array(width*height*4),data=new Uint8Array(rgb.length);
  const byte=x=>Math.round(255*Math.min(1,Math.max(0,x)));
  for(let y=0;y<height;y++)for(let x=0;x<width;x++){
    const i=4*(y*width+x),[r,g,b,h,rough]=sample(x/width,y/height,x,y);
    rgb[i]=byte(r);rgb[i+1]=byte(g);rgb[i+2]=byte(b);rgb[i+3]=255;
    data[i]=byte(h);data[i+1]=byte(rough);data[i+3]=255;
  }
  const [map,packed]=[rgb,data].map(a=>{
    const t=new T.DataTexture(a,width,height);t.generateMipmaps=true;
    t.wrapS=t.wrapT=T.RepeatWrapping;t.repeat.set(...repeat);
    t.magFilter=T.LinearFilter;t.minFilter=T.LinearMipmapLinearFilter;t.anisotropy=4;
    t.needsUpdate=true;return t
  });
  map.colorSpace=T.SRGBColorSpace;
  return new T.MeshStandardMaterial({map,bumpMap:packed,bumpScale,roughnessMap:packed,roughness:1,...options})
}
