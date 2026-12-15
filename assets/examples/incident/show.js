// A postmortem drawn entirely in SVG. No WebGL geometry: every beat declares renderer "svg".
// The frame function stays pure, so seek lands on the right state from anywhere.
function createShow({art,stage,track,mix,gate,smooth}){
  const NS='http://www.w3.org/2000/svg';
  const INK='#18223a',BODY='#3652ae',BAD='#8f2630',GOOD='#126b60',TRIM='#7891ae',PAPER='#f8f9fc';
  const svg=document.createElementNS(NS,'svg');
  svg.setAttribute('viewBox','0 0 1600 900');
  Object.assign(svg.style,{position:'absolute',inset:0,width:'100%',height:'100%'});
  art.append(svg);
  const node=(tag,attrs,parent=svg)=>{
    const el=document.createElementNS(NS,tag);
    for(const [k,v] of Object.entries(attrs||{}))el.setAttribute(k,v);
    parent.append(el);return el;
  };
  const text=(t,x,y,{size=28,fill=INK,weight=800,anchor='start',read=false}={},parent=svg)=>{
    const el=node('text',{x,y,fill,'font-family':'Flight, Arial','font-size':size,
      'font-weight':weight,'text-anchor':anchor},parent);
    el.textContent=t;if(read)el.setAttribute('data-read','');return el;
  };

  // ---------- scene 1: the timeline ----------
  const line=node('g',{'data-focus':'timeline'});
  const X0=560,X1=1500,Y=470;
  node('line',{x1:X0,y1:Y,x2:X1,y2:Y,stroke:TRIM,'stroke-width':4},line);
  const minutes=[0,15,30,45,60];
  minutes.forEach(m=>{
    const x=X0+(X1-X0)*m/60;
    node('line',{x1:x,y1:Y-14,x2:x,y2:Y+14,stroke:TRIM,'stroke-width':3},line);
    const t=12+m;
    text(String(9+Math.floor(t/60)).padStart(2,'0')+':'+String(t%60).padStart(2,'0'),
         x,Y+52,{size:22,weight:600,fill:TRIM,anchor:'middle'},line);
  });
  const outage=node('rect',{x:X0,y:Y-34,height:68,rx:8,fill:BAD,opacity:.9,width:0},line);
  const outageLabel=text('47 минут недоступности',X0+18,Y+8,{size:30,fill:PAPER,read:true},line);
  outageLabel.setAttribute('opacity',0);
  const marks=[
    {at:2,label:'жалоба оператора',colour:INK},
    {at:11,label:'алерт по ошибкам',colour:BODY}
  ].map(m=>{
    const x=X0+(X1-X0)*m.at/60,g=node('g',{opacity:0},line);
    node('circle',{cx:x,cy:Y,r:11,fill:m.colour},g);
    node('line',{x1:x,y1:Y-16,x2:x,y2:Y-96,stroke:m.colour,'stroke-width':3},g);
    text(m.label,x,Y-112,{size:24,weight:600,fill:m.colour,anchor:'middle',read:true},g);
    return g;
  });

  // ---------- scene 2: the fault tree ----------
  const tree=node('g',{'data-focus':'tree',opacity:0});
  const BRANCH=[
    {x:700,label:'Отчёты заняли\nполовину пула',fix:'мера сокращает'},
    {x:1050,label:'Клиент ретраил\nбез потолка',fix:'мера сокращает'},
    {x:1400,label:'Один пул на\nпанель и отчёты',fix:'мера исключает'}
  ];
  const TOP=250,MID=430,FOOT=690;
  node('rect',{x:960,y:FOOT-54,width:430,height:92,rx:12,fill:BAD,opacity:.92},tree);
  text('Панель недоступна',1175,FOOT,{size:32,fill:PAPER,anchor:'middle',read:true},tree);
  const branches=BRANCH.map(b=>{
    const g=node('g',{},tree);
    const link=node('path',{d:'M'+b.x+' '+(TOP+96)+' C '+b.x+' '+MID+', 1175 '+MID+', 1175 '+(FOOT-58),
      fill:'none',stroke:TRIM,'stroke-width':5},g);
    const box=node('rect',{x:b.x-165,y:TOP,width:330,height:96,rx:12,fill:PAPER,stroke:BODY,'stroke-width':3},g);
    b.label.split('\n').forEach((l,i)=>text(l,b.x,TOP+42+i*34,{size:26,weight:600,anchor:'middle',read:i===0},g));
    const verdict=text(b.fix,b.x,TOP+150,{size:22,weight:800,fill:GOOD,anchor:'middle',opacity:0},g);
    const cut=node('line',{x1:b.x-40,y1:MID-40,x2:b.x+40,y2:MID+40,stroke:GOOD,'stroke-width':8,
      'stroke-linecap':'round',opacity:0},g);
    return {g,link,box,verdict,cut,fix:b.fix};
  });

  return ({x,beat})=>{
    const onTree=beat.scene==='tree';
    line.setAttribute('opacity',onTree?0:1);
    tree.setAttribute('opacity',onTree?1:0);

    // beat 0 -> 1: the outage bar grows, then the two marks arrive
    const span=smooth(track(x,[[0,1],[3,1]]));
    outage.setAttribute('width',(X1-X0)*47/60*span);
    outageLabel.setAttribute('opacity',1);
    marks.forEach((m,i)=>m.setAttribute('opacity',smooth(gate(x,.42+i*.18,.86+i*.18))));

    // beat 2 -> 3: branches appear, then one is cut and the others are labelled as mitigation
    branches.forEach((b,i)=>{
      const in_=smooth(gate(x,1.24+i*.12,1.68+i*.12));
      b.g.setAttribute('opacity',in_);
      b.box.setAttribute('transform','translate(0,'+(1-in_)*-26+')');
      const settle=smooth(gate(x,2.42+i*.12,2.86+i*.12));
      const excludes=b.fix.indexOf('исключ')>=0;
      b.verdict.setAttribute('opacity',settle);
      b.verdict.setAttribute('fill',excludes?GOOD:BODY);
      b.cut.setAttribute('opacity',excludes?settle:0);
      b.link.setAttribute('stroke',excludes?mix(0x78,0x12,settle)>0?TRIM:TRIM:TRIM);
      b.link.setAttribute('stroke-dasharray',excludes&&settle>.5?'14 14':'none');
      b.link.setAttribute('opacity',excludes?1-.55*settle:1);
    });
  };
}
