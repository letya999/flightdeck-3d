'use strict';
(async function(){
  const $=s=>document.querySelector(s);
  const deck=JSON.parse($('#score').textContent), {beats,assets}=deck;
  const ru=deck.lang.startsWith('ru'), tr=(a,b)=>ru?a:b;
  const T=THREE, stage=$('#stage'), canvas=$('#view'), copy=$('#copy'), panel=$('#panel');
  const last=beats.length-1, motion=matchMedia('(prefers-reduced-motion: reduce)');
  const clampIndex=i=>Math.min(last,Math.max(0,Math.trunc(i)||0));
  const hash=()=>Math.max(0,beats.findIndex(b=>b.id===location.hash.slice(1)));
  let x=hash(),goal=x,draw,renderer,scene,camera,failed='',frame,prev=-1,auto=false,sound=false;
  let timing=null;
  let request=0,stamp=0,hold=0,ac,clip,kit,chart;
  const prod=deck.production;
  let ambient=0, frozen=false, lastPaint=0;
  let holdIndex=x, holdSeconds=0;
  const living=()=>!!prod?.ambient&&!motion.matches&&!frozen&&!failed;
  let primed=0;
  const prep=$('#prep');
  if(prod?.preload){
    prep.hidden=false;
    prep.querySelector('strong').textContent=deck.title;
    prep.querySelector('span').textContent=tr('Подготовка показа','Preparing presentation');
    stage.inert=true;$('#dock').inert=true;
  }
  const quality=new URLSearchParams(location.search).get('quality');
  if(prod&&['draft','balanced','cinema'].includes(quality))prod.quality=quality;
  function fail(reason,error) {
    plate=null;$('#mix').hidden=true;failed=reason; if(error) console.error(error);
    $('#fallback').hidden=false; canvas.hidden=true; prev=-1;
  }
  function resize(){
    const scale=Math.min(innerWidth/1600,innerHeight/900);
    stage.style.setProperty('--scale',scale);
    if(renderer){
      const cap=prod?({draft:.72,balanced:1.2,cinema:1.7})[prod.quality]:1.5;
      const ratio=Math.min(cap,scale*devicePixelRatio);
      renderer.setSize(Math.round(1600*ratio),Math.round(900*ratio),false);
    }
    if(frame) paint();
  }
  function setText(i) {
    if(i===prev)return;
    prev=i;
    const b=beats[i];
    copy.dataset.anchor=b.anchor||'left';stage.dataset.scene=b.scene;stage.dataset.beat=b.id;
    stage.dataset.renderer=b.renderer||'webgl';
    $('#tag').textContent=b.tag||''; $('#sub').textContent=b.sub||'';
    const title=$('h1'); title.replaceChildren();
    b.title.split('*').forEach((s,j)=>{
      const el=document.createElement(j%2?'em':'span');el.textContent=s;title.append(el);
    });
    $('#status').textContent=String(i+1).padStart(2,'0')+'  /  '+String(last+1).padStart(2,'0');
    if(failed){
      const warning=document.createElement('small'),strong=document.createElement('strong');
      warning.textContent=failed;strong.textContent=b.title.replaceAll('*','');
      $('#fallback').replaceChildren(warning,'\n\n',strong,'\n\n',b.sub||'','\n',b.notes);
    }
  }
  let plate=null;
  function timedSample(sample){
    sample.ambient=ambient;
    sample.holdSeconds=sample.index===holdIndex?holdSeconds:0;
    return sample;
  }
  function resetHold(index,seconds=0){
    holdIndex=Number.isInteger(index)?index:-1;
    holdSeconds=seconds;
  }
  function renderAt(frame){
    const c=frame.camera;
    camera.position.fromArray(c);
    camera.lookAt(c[3],c[4],c[5]); camera.rotateZ(c[7]*Math.PI/180);
    camera.fov=c[6];camera.updateProjectionMatrix();camera.updateMatrixWorld();

    if(kit)kit.shot=null;
    draw(frame);

    renderer.info.reset();
    if(kit?.shot?.mirror)kit.shot.mirror.render();
    if(kit?.shot && kit.film)kit.film(kit.shot);
    else renderer.render(scene,camera);
  }
  function paint(){
    frame=timedSample(Score.sample(beats,x));
    const {index,alpha,fade}=frame;
    setText(index);
    copy.style.opacity=alpha; copy.style.marginTop=(1-alpha)*18+'px';
    const mask=$('#veil').style;
    mask.opacity=failed||!fade?0:['dip','flare'].includes(frame.edit)?fade:1;
    mask.background=frame.edit==='flare'?'#fff8e9':'var(--ground)';
    mask.clipPath=frame.edit==='iris'?'circle('+fade*72+'% at 50% 50%)':
      frame.edit==='shutter'?'inset('+(1-fade)*50+'% 0)':
      frame.edit==='wipe'?'inset(0 '+(frame.u<=.5?100*(1-fade):0)+'% 0 '+(frame.u<=.5?0:100*(1-fade))+'%)':'none';
    if(failed)return;
    try {
      const layer=$('#mix'), dissolve=frame.blend!==null && frame.u>0 && frame.u<1;
      layer.hidden=!dissolve;
      $('#art').style.opacity=dissolve?alpha:'';
      if(dissolve){
        // Keep one clean exposure of the outgoing location. Only the incoming world runs live.
        const key=frame.start+'-'+canvas.width+'-'+canvas.height;
        if(plate!==key){
          renderAt(timedSample(Score.sample(beats,frame.start)));
          if(layer.width!==canvas.width)layer.width=canvas.width;
          if(layer.height!==canvas.height)layer.height=canvas.height;
          layer.getContext('2d',{alpha:false}).drawImage(canvas,0,0);
          plate=key;
        }
        const sweep=frame.edit==='sweep';
        const edge=140*frame.blend-40;
        layer.style.opacity=sweep?1:1-frame.blend;
        layer.style.maskImage=sweep?'linear-gradient(100deg, transparent '+edge+'%, black '+(edge+40)+'%)':'none';
        renderAt(timedSample(Score.sample(beats,frame.end)));
      }else{
        plate=null;renderAt(frame);
      }
      chart?.(frame);
    } catch(e) {fail(tr('Ошибка сцены','Scene error'),e);setText(index)}
  }
  const buttons={};
  function label(key,s,icon){
    const b=document.createElement('button'); b.type='button';b.textContent=icon;b.title=s+'  '+key;b.ariaLabel=s;
    b.onclick=()=>{action(key);b.blur()};$('#dock').append(b);buttons[key]=b;
  }
  function activate(k,v){buttons[k].setAttribute('aria-pressed',String(v))}
  const menu=[['ArrowLeft',tr('Назад','Back'),'←'],['ArrowRight',tr('Дальше','Next'),'→'],
    ['r',tr('Повтор','Replay'),'↻'],['a',tr('Автопоказ','Autoplay'),'▶'],['m',tr('Звук','Sound'),'♫'],
    ['n',tr('Заметки','Notes'),'N'],['s',tr('Источники','Sources'),'S'],['o',tr('Сцены','Overview'),'☷'],
    ['f',tr('Во весь экран','Fullscreen'),'⛶'],['?',tr('Подсказка','Help'),'?']];
  if(prod?.ambient)menu.push(['l',tr('Остановить или оживить окружение','Pause or resume ambient motion'),'≈']);
  menu.forEach(row=>label(...row));
  function pauseWorld(value){
    frozen=value;
    if(prod?.ambient)activate('l',frozen);
    stamp=0;schedule();
  }
  function playSound(i){
    if(clip){clip.pause();clip=null}
    if(!sound)return;
    const b=beats[i];
    if(b.audio){clip=new Audio(assets[b.audio]);clip.play().catch(e=>console.warn(e));return}
    if(!b.hz||!ac)return;
    const t=ac.currentTime;
    for(const [factor,level] of [[1,.067],[1.5,.023],[2.005,.016]]){
      const osc=ac.createOscillator(),amp=ac.createGain();
      osc.frequency.value=b.hz*factor;
      amp.gain.setValueAtTime(0,t);amp.gain.linearRampToValueAtTime(level,t+.04);
      amp.gain.exponentialRampToValueAtTime(.0001,t+1.8);
      osc.connect(amp).connect(ac.destination);osc.start(t);osc.stop(t+2);
    }
  }
  function stopAuto(){auto=false;hold=0;activate('a',false)}
  function schedule(){
    if(!request&&!document.hidden&&!panel.open&&(auto||x!==goal||living()))request=requestAnimationFrame(tick);
  }
  function commit(){
    const id='#'+beats[goal].id;
    if(location.hash!==id) history.replaceState(null,'',id);
    paint();schedule();
  }
  function tick(now){
    request=0;
    if(document.hidden||panel.open)return;
    const elapsed=stamp?Math.max(0,now-stamp):0;stamp=now;
    // A stalled browser must not skip the explanation. Keep unfiltered timings for QA.
    const dt=Math.min(elapsed,50);
    const travelling=x!==goal;
    if(living()){
      ambient+=dt/1000;
      if(!travelling&&holdIndex===x)holdSeconds+=dt/1000;
    }
    if(travelling){
      x=motion.matches?goal:Score.advance(beats,x,goal,dt);
      if(x===goal)resetHold(x);
      paint();hold=0;
      if(timing&&elapsed>0)timing.push([elapsed,renderer?.info.render.calls,renderer?.info.render.triangles]);
    }else if(living()&&now-lastPaint>=32){lastPaint=now;paint()}
    if(auto&&!travelling){
      hold+=dt;
      if(hold>=(beats[goal].hold||3400)){
        if(goal===last)stopAuto();else move(goal+1);
      }
    }
    schedule();
  }
  function move(i,jump=false){
    goal=clampIndex(i);hold=0;stamp=performance.now();
    if(jump||motion.matches||failed){x=goal;resetHold(x)}
    playSound(goal);commit();
  }
  function openPanel(k){
    if(panel.open){panel.close();return}
    const b=beats[frame.index],body=$('#body');body.replaceChildren();
    $('dialog h2').textContent=menu.find(row=>row[0]===k)[1];
    if(k==='o'){
      beats.forEach((beat,i)=>{
        const item=document.createElement('button');
        item.textContent=(i+1)+' · '+beat.title.replaceAll('*','').replaceAll('\n',' ');
        item.onclick=()=>{panel.close();move(i,true)};body.append(item,document.createElement('br'));
      });
    }else body.textContent=k==='n'?b.notes:k==='s'?b.source:menu.map(([key,l])=>key+'   '+l).join('\n')+'\nHome / End   '+tr('Начало и конец','Start and end');
    panel.showModal();
  }
  function action(k){
    if(!window.Flight)return;
    if(k==='l'){pauseWorld(!frozen);return}
    if(k!=='a'&&k!=='m'&&k!=='f') stopAuto();
    if('nso?'.split('').includes(k))openPanel(k);
    else if(k==='a'){
      if(auto)stopAuto();
      else {auto=true;activate('a',true);stamp=performance.now();if(goal===last)move(0,true);schedule()}
    }else if(k==='m'){
      sound=!sound;activate('m',sound);
      if(sound&&window.AudioContext){ac??=new AudioContext();ac.resume()}
      else if(ac){ac.close();ac=null}
      playSound(goal);
    }else if(k==='f'){
      if(document.fullscreenElement)document.exitFullscreen();else stage.parentNode.requestFullscreen?.().catch(()=>{});
    }else if(k==='Home'||k==='End')move(k==='Home'?0:last,true);
    else if(k==='r'){x=Math.max(0,goal-1);resetHold(x);move(goal)}
    else move(goal+(['ArrowLeft','ArrowUp','PageUp','Backspace'].includes(k)?-1:1));
  }
  const keys=[...Object.keys(buttons),'Home','End','PageUp','PageDown','ArrowUp','ArrowDown','Backspace',' '];
  addEventListener('keydown',e=>{
    if(document.querySelector('dialog[open]')||e.altKey||e.ctrlKey||e.metaKey)return;
    if(e.target.tagName==='BUTTON'&&e.key===' ')return;
    const k=/^Key[ARMNSOFL]$/.test(e.code)?e.code.slice(3).toLowerCase():e.key.length===1?e.key.toLowerCase():e.key;
    if(keys.includes(k)){e.preventDefault();if(!e.repeat)action(k)}
  });
  $('#close').onclick=()=>panel.close();
  panel.onclose=()=>{stamp=0;schedule()};
  let startX=null, hide;
  stage.onpointerdown=e=>{if(e.isPrimary&&e.button===0)startX=e.clientX};
  stage.onpointercancel=()=>{startX=null};
  stage.onpointerup=e=>{
    if(startX===null||!e.isPrimary||e.button!==0||failed&&getSelection().toString())return;
    const delta=e.clientX-startX;startX=null;
    action(delta>38?'ArrowLeft':'ArrowRight');
  };
  function wake(){ $('#dock').dataset.up='yes';clearTimeout(hide);hide=setTimeout(()=>$('#dock').dataset.up='no',1800) }
  addEventListener('pointermove',wake);addEventListener('touchstart',wake,{passive:true});
  addEventListener('resize',resize); addEventListener('hashchange',()=>{if(window.Flight){stopAuto();move(hash(),true)}else x=goal=hash()});
  motion.addEventListener('change',()=>{stamp=0;schedule()});
  document.addEventListener('visibilitychange',()=>{stamp=0;schedule()});
  function place(el,point) {
    const v=point.clone().project(camera);
    el.hidden=v.z< -1||v.z>1;
    el.style.left=(1+v.x)*800+'px';el.style.top=(1-v.y)*450+'px';
  }
  async function glb(key){
    const bytes=Uint8Array.from(atob(assets[key].split(',')[1]),c=>c.charCodeAt(0));
    return new Promise((resolve,reject)=>new T.GLTFLoader().parse(bytes.buffer,'',resolve,reject));
  }
  function studio(blur=.035){
    const env=new T.RoomEnvironment(),pmrem=new T.PMREMGenerator(renderer);
    scene.environment=pmrem.fromScene(env,blur).texture;
    pmrem.dispose();env.dispose();
  }
  function random(seed){let s=seed>>>0;return ()=>((s=Math.imul(1664525,s)+1013904223>>>0)/4294967296)}
  resize();
  if(!prep.hidden)await new Promise(requestAnimationFrame);
  await Promise.all([document.fonts.load('800 94px Flight'),document.fonts.load('600 30px Flight'),document.fonts.load('italic 600 90px Fillet')]);
  const gl=canvas.getContext('webgl2',{antialias:true,alpha:false});
  if(!gl) fail(tr('WebGL 2 недоступен · текстовый режим','WebGL 2 unavailable · text mode'));
  else try {
    renderer=new T.WebGLRenderer({canvas,context:gl,antialias:true});
    renderer.info.autoReset=false;
    renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=1;
    scene=new T.Scene();camera=new T.PerspectiveCamera(42,16/9,.025,2000);
    resize();
    canvas.addEventListener('webglcontextlost',e=>{e.preventDefault();fail(tr('Потерян WebGL · перезагрузите страницу','WebGL lost · reload'));paint()});
    canvas.addEventListener('webglcontextrestored',()=>location.reload());
    if(prod){
      kit=workshop({T,scene,renderer,camera,prod,stage,metrics:deck.metrics});
      if(prod.quality!=='draft' && renderer.extensions.has('EXT_color_buffer_float'))
        kit.film=flightOptics(T,renderer,scene,camera,prod.quality);
      chart=drawCharts(deck,$('#data'),kit.colors);
    }
    const d2=kit?flightScene2d($('#art'),kit.colors):null;
    draw=await createShow({kit,d2,T,scene,camera,renderer,stage,art:$('#art'),place,assets,glb,studio,beats,random,...Score});
    if(typeof draw!=='function')throw Error('createShow must return draw(frame)');
    if(prod?.preload){
      // First use can compile an expensive shader. Do it under the loading screen
      // and restore the actual deep link before exposing controls or playing audio.
      const seen=new Set();
      const starts=[];
      beats.forEach((b,i)=>{if(!seen.has(b.scene)){seen.add(b.scene);starts.push(i)}});
      const meter=prep.querySelector('progress');
      meter.max=starts.length;
      for(const start of starts){
        prep.querySelector('span').textContent=tr('Подготовка сцен','Preparing scenes')+'   '+(primed+1)+' / '+starts.length;
        await new Promise(requestAnimationFrame);
        if(failed)break;
        renderAt({...Score.sample(beats,start),ambient:0,holdSeconds:0});
        meter.value=++primed;
      }
      // The first sweep also initializes a masked canvas in the browser compositor.
      const sweep=beats.findIndex(b=>b.edit==='sweep');
      if(!failed&&sweep>0){
        const opening=x;
        x=sweep-.5;paint();x=opening;
      }
      await new Promise(requestAnimationFrame);
    }
  }catch(e){fail(tr('Ошибка инициализации','Initialization failed'),e)}
  paint();
  prep.hidden=true;stage.inert=false;$('#dock').inert=false;
  window.Flight={
    cameraAudit(){return Score.cameraAudit(beats)},
    audit(){return kit?.audit()||[]},
    geometryAudit(){return kit?.geometryReport()||{registered:0,active:0,failures:[]}},
    focus(){return kit?.focusReport()||[]},
    labels(){return kit?.labelReport()||[]},
    measure(on){const rows=timing;timing=on?[]:null;return rows},
    beats, seek(v,seconds=0){
      if(!Number.isFinite(v)||!Number.isFinite(seconds)||seconds<0)throw Error('Invalid cue or time');
      if(prod?.ambient){ambient=seconds;pauseWorld(true)}
      plate=null;stopAuto();if(clip)clip.pause();x=Math.max(0,Math.min(v,last));goal=x;
      resetHold(x,prod?.ambient?seconds:0);paint()},
    resume(){pauseWorld(false)},
    go(i){stopAuto();move(i,true)},
    state(){return {x,goal,auto,sound,failed,ambient,holdSeconds:frame.index===holdIndex?holdSeconds:0,primed,living:living(),index:frame.index,camera:frame.camera,
      calls:renderer?.info.render.calls, triangles:renderer?.info.render.triangles, version:T.REVISION,
      textures:renderer?.info.memory.textures,geometries:renderer?.info.memory.geometries,
      width:canvas.width,height:canvas.height,quality:prod?.quality,film:!!(kit?.shot && kit.film),models:kit?.names}}
  };
  schedule();
  if(new URLSearchParams(location.search).has('auto'))action('a');
})();
