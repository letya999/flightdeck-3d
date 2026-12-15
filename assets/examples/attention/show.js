// Attention, drawn with the flat scene kit. No WebGL: every beat declares renderer "svg".
function createShow({d2,track,gate,smooth,mix}){
  const T=['кот','сидит','на','тёплом','подокон','нике'];
  const C=d2.colors;
  const EMB=[[.62,-.31,.44,-.08],[-.21,.55,-.12,.37],[.05,-.44,.61,.18],
             [.48,.27,-.35,.52],[-.57,.12,.29,-.46],[-.33,-.18,.52,.24]];
  const SCORE=[[3.1,-9,-9,-9,-9,-9],[1.4,2.8,-9,-9,-9,-9],[0.3,1.1,2.4,-9,-9,-9],
               [1.6,0.9,0.5,2.9,-9,-9],[2.4,1.0,0.6,1.7,3.0,-9],[3.1,1.2,0.4,1.8,2.7,2.2]];
  const show=SCORE.map(r=>r.map(v=>v<-5?0:v));
  const soft=(row,t=1)=>{const e=row.map(v=>Math.exp(v/t));const s=e.reduce((a,b)=>a+b,0);return e.map(v=>v/s)};
  const W=soft(SCORE[5]);

  // scene: input ---------------------------------------------------------
  const input=d2.group();
  const chips=d2.nodes(T.map((t,i)=>({label:t,x:560+i*168,y:235,w:150,h:68,id:'t'+i})),{r:10});
  input.append(chips.node);
  const vectors=d2.matrix({x:505,y:330,cell:60,values:EMB,rows:T,
    cols:['d₁','d₂','d₃','d₄'],title:'Матрица токенов 6 × d'});
  input.append(vectors.node);
  input.setAttribute('data-focus','tokens');

  // scene: space ---------------------------------------------------------
  const space=d2.group();
  const cloud=d2.cloud({x:620,y:190,w:820,h:520,label:'Проекция эмбеддингов на плоскость',
    points:[[.62,.44,'кот',C.accent],[.68,.39,'кошка',C.accent],[.57,.52,'котёнок',C.accent],
            [-.52,.30,'подоконник',C.body],[-.46,.22,'окно',C.body],[-.58,.37,'карниз',C.body],
            [.05,-.42,'сидит',C.good],[.12,-.36,'лежит',C.good],[-.04,-.49,'дремлет',C.good]]});
  space.append(cloud.node);
  space.setAttribute('data-focus','cloud');

  // scene: scores --------------------------------------------------------
  const scores=d2.group();
  const grid=d2.heatmap({x:700,y:212,cell:80,values:show,rows:T,cols:T,digits:1,scale:[0,3.2],
    title:'q · k / √d — оценки, ещё не веса'});
  scores.append(grid.node);
  const masked=grid.cells.flat().filter(c=>c.k>c.r);
  const mathy=d2.formula(
    '<math display="block"><mrow><mi>A</mi><mo>=</mo><mi>softmax</mi>'+
    '<mo>(</mo><mfrac><mrow><mi>Q</mi><msup><mi>K</mi><mi>T</mi></msup></mrow>'+
    '<msqrt><mi>d</mi></msqrt></mfrac><mo>)</mo><mi>V</mi></mrow></math>',
    {x:700,y:760,w:620,h:110,size:38});
  scores.append(mathy.node);
  scores.setAttribute('data-focus','scores');

  // scene: weights -------------------------------------------------------
  const weights=d2.group();
  const bars=d2.group(weights);
  const BX=560,BY=620,BW=760;
  T.forEach((t,i)=>{
    const x=BX+i*(BW/6);
    const rect=d2.el('rect',{x,y:BY,width:BW/6-16,height:0,rx:8,
      fill:i===0?C.accent:C.body},bars);
    d2.text(t,x+(BW/6-16)/2,BY+36,{size:22,weight:600,fill:C.body,anchor:'middle'},bars);
    const value=d2.text('',x+(BW/6-16)/2,BY-14,{size:24,weight:800,anchor:'middle'},bars);
    rect.dataset.i=i;rect.__value=value;
  });
  const curves=d2.group(weights);
  curves.append(d2.axis({x:BX+40,y:550,w:BW-80,h:0,from:1,to:6,ticks:6,
    format:v=>T[Math.round(v)-1]||''}).node);
  const hot=d2.curve({x:BX+40,y:250,w:BW-80,h:300,points:[],from:0,to:5,low:0,high:.75,
    stroke:C.accent,width:6});
  const cold=d2.curve({x:BX+40,y:250,w:BW-80,h:300,points:[],from:0,to:5,low:0,high:.75,
    stroke:C.body,width:6});
  curves.append(hot.node,cold.node);
  const legend=d2.group(curves);
  d2.text('T = 0,5 — резче',BX+40,220,{size:24,weight:800,fill:'#8d2a0e'},legend);
  d2.text('T = 1,5 — ровнее',BX+320,220,{size:24,weight:800,fill:C.body},legend);
  weights.setAttribute('data-focus','weights');
  curves.setAttribute('opacity',0);

  const scenes={input,space,scores,weights};

  return ({x,beat})=>{
    for(const key in scenes)scenes[key].setAttribute('opacity',beat.scene===key?1:0);

    // vectors arrive under the chips
    vectors.node.setAttribute('opacity',1);

    // scores fill in, the last row is framed, then the future is cut away
    const fill=smooth(gate(x,1.42,1.88));
    grid.cells.flat().forEach(c=>c.rect.setAttribute('opacity',c.k<=c.r?fill:1));
    grid.highlight(5,null,smooth(gate(x,1.9,2.0))*(1-smooth(gate(x,3.1,3.45))));
    const cut=smooth(gate(x,2.42,2.92));
    masked.forEach(c=>{
      c.rect.setAttribute('opacity',1-.86*cut);
      c.rect.setAttribute('fill',cut>.5?C.base:C.paper);
      if(c.label)c.label.setAttribute('opacity',1-cut);
    });
    mathy.node.setAttribute('opacity',smooth(gate(x,1.7,1.98)));

    // the framed row becomes a distribution, then temperature reshapes it
    const grow=smooth(gate(x,3.32,3.88));
    bars.childNodes.forEach(n=>{
      if(n.tagName!=='rect')return;
      const i=+n.dataset.i,h=W[i]*520*grow;
      n.setAttribute('height',h);n.setAttribute('y',BY-h);
      n.__value.setAttribute('y',BY-h-14);
      n.__value.textContent=grow>.35?Math.round(W[i]*100)+' %':'';
    });
    const heat=smooth(gate(x,4.28,4.84));
    bars.setAttribute('opacity',1-heat);
    curves.setAttribute('opacity',heat);
    if(heat>.01){
      const a=soft(SCORE[5],mix(1,.5,heat)),b=soft(SCORE[5],mix(1,1.5,heat));
      hot.draw(a.map((v,i)=>[i,v]));
      cold.draw(b.map((v,i)=>[i,v]));
    }
  };
}
