// A proactive agent, in DOM and SVG. The interface is schematic on purpose:
// never invent the look of a system the audience already uses.
function createShow({d2,track,gate,smooth,mix}){
  const C=d2.colors,INK=d2.inkOn(C.ground),BODY=C.body,ACC=C.accent,GOOD=C.good,PAPER=C.paper,TRIM=C.trim;

  // --- scene: the panel ---------------------------------------------
  const ui=d2.group();
  const panel=d2.uiFrame({x:560,y:150,w:900,h:560,title:'Обращения · очередь',dark:true});
  ui.append(panel.node);
  ui.setAttribute('data-focus','panel');
  const ROWS=[['№ 4471 · жалоба','в работе'],['№ 4472 · справка','ожидает'],
              ['№ 4473 · повтор','просрочено'],['№ 4474 · запись','ожидает']];
  const rows=ROWS.map((r,i)=>panel.row(i,{label:r[0],value:r[1],state:i===2?'bad':null}));
  const ask=d2.box(596,636,620,56,{fill:BODY,opacity:.45,r:12,stroke:'none'},ui);
  const asked=d2.text('',618,672,{size:22,weight:600,fill:INK},ui);
  const send=d2.box(1246,636,172,56,{fill:ACC,r:12,stroke:'none'},ui);
  d2.text('Спросить',1332,672,{size:22,weight:800,fill:d2.inkOn(C.accent),anchor:'middle'},ui);
  const cursor=d2.cursor(700,860);ui.append(cursor.node);
  const reply=d2.group(ui,{opacity:0});
  const REP=d2.surface;
  d2.box(596,470,820,150,{fill:REP,r:14,stroke:'none'},reply);
  d2.text('№ 4473 просрочено на 2 дня.',620,516,{size:26,weight:800,fill:d2.inkOn(REP)},reply);
  d2.text('Причина: исполнитель в отпуске, замена не назначена.',620,556,{size:23,weight:600,fill:d2.inkOn(REP)},reply);
  d2.text('через 58 минут после события',620,596,{size:20,weight:600,fill:d2.inkOn(REP)},reply);
  const alert=d2.toast('Нашёл просрочку № 4473\nразбор готов',{x:1000,y:150,w:430});
  ui.append(alert.node);
  const badge=d2.text('',1392,232,{size:21,weight:800,fill:GOOD,anchor:'end'},ui);

  // --- scene: the loop ----------------------------------------------
  const loop=d2.group();
  const N=d2.nodes([
    {id:'see',label:'Наблюдение\nчто изменилось',x:760,y:230,w:300,h:104},
    {id:'plan',label:'План\nчто с этим делать',x:1180,y:230,w:300,h:104},
    {id:'act',label:'Действие\nвыполнить',x:1180,y:520,w:300,h:104},
    {id:'tell',label:'Уведомление\nсказать человеку',x:760,y:520,w:300,h:104}
  ],{r:14});
  loop.append(N.node);
  const E=d2.edges([
    {from:N.index.see,to:N.index.plan},{from:N.index.plan,to:N.index.act},
    {from:N.index.act,to:N.index.tell},{from:N.index.tell,to:N.index.see,label:'СНОВА'}
  ],{stroke:TRIM});
  loop.append(E.node);
  const token=d2.el('circle',{cx:760,cy:230,r:13,fill:ACC,opacity:0},loop);
  const PATH=[[760,230],[1180,230],[1180,520],[760,520],[760,230]];
  const fork=d2.group(loop,{opacity:0});
  const safe=d2.nodes([{id:'ok',label:'Обратимое\nчерновик, метка, разбор',x:1230,y:762,w:380,h:100,stroke:GOOD}],{r:14});
  const risky=d2.nodes([{id:'no',label:'Необратимое\nотправка, оплата, удаление',x:760,y:762,w:400,h:100,stroke:ACC}],{r:14});
  fork.append(safe.node,risky.node);
  fork.append(d2.edges([{from:N.index.act,to:safe.items[0],label:'САМ',stroke:GOOD},
                        {from:N.index.act,to:risky.items[0],label:'СПРОСИТЬ',stroke:ACC}],{stroke:TRIM}).node);
  const gateMark=d2.el('rect',{x:548,y:704,width:424,height:116,rx:16,fill:'none',stroke:ACC,
    'stroke-width':5,'stroke-dasharray':'10 8',opacity:0},fork);
  loop.setAttribute('data-focus','loop');

  const at=t=>{
    const seg=Math.min(3.999,t*4),i=Math.floor(seg),f=seg-i;
    return [mix(PATH[i][0],PATH[i+1][0],f),mix(PATH[i][1],PATH[i+1][1],f)];
  };

  return ({x,beat})=>{
    const onLoop=beat.scene==='loop';
    ui.setAttribute('opacity',onLoop?0:1);
    loop.setAttribute('opacity',onLoop?1:0);

    // beat 0: a person asks, and waits
    const typed=smooth(gate(x,.05,.45));
    asked.textContent=typed>.1?'Почему 4473 висит?'.slice(0,Math.round(typed*19)):'';
    const reach=smooth(gate(x,.42,.72));
    cursor.move(mix(700,1332,reach),mix(860,664,reach));
    cursor.click(Math.max(0,Math.min(1,(x-.72)*7)));
    reply.setAttribute('opacity',smooth(gate(x,.78,1))*(1-smooth(gate(x,1.05,1.3))));

    // beat 1: the system notices first; the cursor never moves
    const fired=smooth(gate(x,1.12,1.5));
    if(fired>.01){
      asked.textContent='';
      cursor.move(700,860);cursor.click(0);
      badge.textContent=fired>.5?'триггер: просрочка':'';
    }else badge.textContent='';
    alert.show(smooth(gate(x,1.45,1.85)));
    ask.setAttribute('opacity',mix(.45,.12,fired));
    send.setAttribute('opacity',1-.72*fired);

    // beat 2: one request travels the loop
    const run=smooth(gate(x,1.55,2.45));
    token.setAttribute('opacity',run>.01&&run<.99?1:run>=.99?1:0);
    const p=at(run);
    token.setAttribute('cx',p[0]);token.setAttribute('cy',p[1]);
    N.items.forEach((n,i)=>{
      const live=Math.max(0,1-Math.abs(run*4-i)*1.6);
      n.rect.setAttribute('stroke',live>.4?ACC:BODY);
      n.rect.setAttribute('stroke-width',3+2*live);
    });

    // beat 3: the boundary opens under the acting step
    const split=smooth(gate(x,2.42,2.86));
    fork.setAttribute('opacity',split);
    gateMark.setAttribute('opacity',split*smooth(gate(x,2.7,2.95)));
  };
}
