// Flat scene kit. Everything is SVG in the 1600x900 overlay, so it composes with
// WebGL beats or replaces them entirely. Builders return handles; the author animates
// them from the frame function, which stays pure in x.
function flightScene2d(art,C){
  const NS='http://www.w3.org/2000/svg';
  const root=document.createElementNS(NS,'svg');
  root.setAttribute('viewBox','0 0 1600 900');
  Object.assign(root.style,{position:'absolute',inset:'0',width:'100%',height:'100%'});
  art.append(root);
  const body=C.body,accent=C.accent,good=C.good,gold=C.gold,paper=C.paper,trim=C.trim,base=C.base;
  // Palettes differ in polarity: on a dark ground the palette's "ink" is light.
  // Pick the text colour from the luminance of whatever it sits on.
  const lum=hex=>{
    const v=i=>{const c=parseInt(hex.slice(i,i+2),16)/255;return c<=.04045?c/12.92:((c+.055)/1.055)**2.4};
    return .2126*v(1)+.7152*v(3)+.0722*v(5);
  };
  const DARKEST=lum(C.ink)<lum(C.ground)?C.ink:C.ground;
  const LIGHTEST=lum(C.paper)>lum(C.ink)?C.paper:C.ink;
  const inkOn=fill=>lum(fill||C.ground)>.42?DARKEST:LIGHTEST;
  const ink=inkOn(C.ground);
  const surface=lum(C.paper)>.42?C.paper:C.base;
  const el=(tag,attrs,parent=root)=>{
    const n=document.createElementNS(NS,tag);
    for(const k in attrs||{})if(attrs[k]!==undefined)n.setAttribute(k,attrs[k]);
    parent.append(n);return n;
  };
  const group=(parent=root,attrs)=>el('g',attrs,parent);
  const text=(s,x,y,o={},parent=root)=>{
    const n=el('text',{x,y,fill:o.fill||ink,'font-family':'Flight, Arial','font-size':o.size||26,
      'font-weight':o.weight||700,'text-anchor':o.anchor||'start','dominant-baseline':o.baseline},parent);
    n.textContent=s;
    if(o.read!==false&&(o.size||26)>=18)n.setAttribute('data-read','');
    return n;
  };
  const line=(x1,y1,x2,y2,o={},parent=root)=>el('line',{x1,y1,x2,y2,stroke:o.stroke||trim,
    'stroke-width':o.width||3,'stroke-dasharray':o.dash,'stroke-linecap':o.cap||'round'},parent);
  const box=(x,y,w,h,o={},parent=root)=>el('rect',{x,y,width:w,height:h,rx:o.r===undefined?12:o.r,
    fill:o.fill||surface,stroke:o.stroke,'stroke-width':o.width||3,opacity:o.opacity},parent);
  const mixHex=(a,b,t)=>{
    const p=h=>[1,3,5].map(i=>parseInt(h.slice(i,i+2),16));
    const [r1,g1,b1]=p(a),[r2,g2,b2]=p(b);
    const v=n=>Math.round(n).toString(16).padStart(2,'0');
    return '#'+v(r1+(r2-r1)*t)+v(g1+(g2-g1)*t)+v(b1+(b2-b1)*t);
  };
  const fmt=(v,digits=2)=>(Math.abs(v)<1e-9?0:v).toFixed(digits).replace('.',',').replace('-','\u2212');

  // --- axis ------------------------------------------------------------
  function axis({x,y,w,h,from=0,to=1,ticks=5,orient='x',label,format=v=>fmt(v,1)}){
    const g=group();
    const horizontal=orient==='x';
    horizontal?line(x,y,x+w,y,{stroke:trim},g):line(x,y,x,y+h,{stroke:trim},g);
    for(let i=0;i<ticks;i++){
      const t=i/(ticks-1),v=from+(to-from)*t;
      if(horizontal){
        const px=x+w*t;line(px,y-8,px,y+8,{stroke:trim,width:2},g);
        text(format(v),px,y+38,{size:21,weight:600,fill:body,anchor:'middle'},g);
      }else{
        const py=y+h*(1-t);line(x-8,py,x+8,py,{stroke:trim,width:2},g);
        text(format(v),x-16,py+7,{size:21,weight:600,fill:body,anchor:'end'},g);
      }
    }
    if(label)text(label,horizontal?x+w:x,horizontal?y+74:y-22,
      {size:22,weight:800,fill:body,anchor:horizontal?'end':'start'},g);
    const at=v=>horizontal?x+w*(v-from)/(to-from):y+h*(1-(v-from)/(to-from));
    return {node:g,at};
  }

  // --- curve over a function or samples --------------------------------
  function curve({x,y,w,h,fn,points,from=0,to=1,low=0,high=1,stroke,width=5,samples=96}){
    const g=group();
    const pts=points||Array.from({length:samples},(_,i)=>{
      const t=from+(to-from)*i/(samples-1);return [t,fn(t)];
    });
    const px=v=>x+w*(v-from)/(to-from),py=v=>y+h*(1-(v-low)/(high-low));
    const path=el('path',{fill:'none',stroke:stroke||accent,'stroke-width':width,
      'stroke-linejoin':'round','stroke-linecap':'round'},g);
    const draw=list=>path.setAttribute('d',list.map((p,i)=>(i?'L':'M')+px(p[0])+' '+py(p[1])).join(' '));
    draw(pts);
    return {node:g,path,draw,px,py,
      reveal:t=>{const n=Math.max(2,Math.round(pts.length*t));draw(pts.slice(0,n));}};
  }

  // --- matrix and heatmap ----------------------------------------------
  function matrix({x,y,cell=64,values,rows,cols,gap=4,digits=2,heat=false,scale,title}){
    const g=group();
    const data=values||Array.from({length:rows.length},()=>cols.map(()=>0));
    const R=data.length,K=data[0].length;
    if(title)text(title,x,y-(cols?64:26),{size:26,weight:800},g);
    const cells=[];
    const flat=data.flat();
    const lo=scale?scale[0]:Math.min(...flat),hi=scale?scale[1]:Math.max(...flat);
    for(let r=0;r<R;r++){
      if(rows&&rows[r]!==undefined)text(rows[r],x-18,y+r*(cell+gap)+cell*.64,
        {size:22,weight:600,fill:body,anchor:'end'},g);
      cells.push(data[r].map((v,k)=>{
        const cx=x+k*(cell+gap),cy=y+r*(cell+gap);
        const t=hi>lo?(v-lo)/(hi-lo):0;
        const skin=heat?mixHex(surface,accent,t*.92):surface;
        const rect=el('rect',{x:cx,y:cy,width:cell,height:cell,rx:7,
          fill:skin,stroke:heat?'none':trim,'stroke-width':2},g);
        const t2=heat
          ?(cell>=54?text(fmt(v,digits),cx+cell/2,cy+cell*.62,
             {size:Math.min(20,cell*.3),weight:700,anchor:'middle',fill:inkOn(skin),read:false},g):null)
          :text(fmt(v,digits),cx+cell/2,cy+cell*.64,
             {size:Math.min(22,cell*.34),weight:700,anchor:'middle',fill:inkOn(skin),read:false},g);
        return {rect,label:t2,value:v,r,k};
      }));
    }
    if(cols){
      const wide=Math.max(...cols.map(c=>String(c).length))*12.5>cell;
      cols.forEach((c,k)=>{
        const cx=x+k*(cell+gap)+cell/2;
        const n=text(c,cx,y-14,{size:wide?19:22,weight:600,fill:body,
          anchor:wide?'start':'middle'},g);
        if(wide)n.setAttribute('transform','rotate(-34 '+cx+' '+(y-14)+')');
      });
    }
    const frame=el('rect',{x:x-6,y:y-6,width:K*(cell+gap)-gap+12,height:R*(cell+gap)-gap+12,
      rx:10,fill:'none',stroke:accent,'stroke-width':4,opacity:0},g);
    return {node:g,cells,frame,
      highlight(r,k,on=1){
        cells.flat().forEach(c=>c.rect.setAttribute('stroke-width',2));
        if(r===null)return frame.setAttribute('opacity',0);
        if(k===null){ // whole row
          frame.setAttribute('opacity',on);
          frame.setAttribute('x',x-6);frame.setAttribute('width',K*(cell+gap)-gap+12);
          frame.setAttribute('y',y+r*(cell+gap)-6);frame.setAttribute('height',cell+12);
        }else{
          frame.setAttribute('opacity',on);
          frame.setAttribute('x',x+k*(cell+gap)-6);frame.setAttribute('width',cell+12);
          frame.setAttribute('y',y+r*(cell+gap)-6);frame.setAttribute('height',cell+12);
        }
      }};
  }
  const heatmap=o=>matrix(Object.assign({heat:true,cell:58},o));

  // --- point cloud: position carries meaning ---------------------------
  function cloud({x,y,w,h,points,r=9,label}){
    const g=group();
    const xs=points.map(p=>p[0]),ys=points.map(p=>p[1]);
    const x0=Math.min(...xs),x1=Math.max(...xs),y0=Math.min(...ys),y1=Math.max(...ys);
    const px=v=>x+w*(v-x0)/((x1-x0)||1),py=v=>y+h*(1-(v-y0)/((y1-y0)||1));
    const dots=points.map((p,i)=>{
      const node=el('circle',{cx:px(p[0]),cy:py(p[1]),r,fill:p[3]||body,opacity:.92},g);
      const tag=p[2]?text(p[2],px(p[0])+r+8,py(p[1])+7,{size:21,weight:600,fill:ink},g):null;
      return {node,tag,point:p};
    });
    if(label)text(label,x,y-18,{size:24,weight:800,fill:body},g);
    return {node:g,dots,px,py};
  }

  // --- nodes and edges --------------------------------------------------
  function nodes(items,{w=300,h=96,r=12}={}){
    const g=group();
    const made=items.map(it=>{
      const node=group(g);
      const width=it.w||w,height=it.h||h;
      const skin=it.fill||surface;
      const rect=box(it.x-width/2,it.y-height/2,width,height,
        {fill:skin,stroke:it.stroke||body,r},node);
      const lines=String(it.label).split('\n');
      // Type never leaves its box: shrink to the widest line.
      const room=width-28;
      let size=it.size||26;
      for(const l of lines)size=Math.min(size,Math.max(15,room/(l.length*0.54)));
      const step=size*1.22;
      lines.forEach((l,i)=>text(l,it.x,it.y+size*0.34+(i-(lines.length-1)/2)*step,
        {size:Math.round(size),weight:i?600:800,anchor:'middle',fill:it.ink||inkOn(skin)},node));
      return {node,rect,x:it.x,y:it.y,w:width,h:height,id:it.id};
    });
    const index=Object.fromEntries(made.filter(n=>n.id).map(n=>[n.id,n]));
    return {node:g,items:made,index};
  }
  // Orthogonal routing with rounded elbows: an edge leaves a side, turns at right
  // angles, and never crosses a box that is not its endpoint.
  function corner(pts,r=8){
    const at=(a,b,k)=>{const dx=b[0]-a[0],dy=b[1]-a[1],L=Math.hypot(dx,dy)||1;
      return [a[0]+dx/L*Math.min(k,L/2),a[1]+dy/L*Math.min(k,L/2)];};
    let d='M'+pts[0][0]+' '+pts[0][1];
    for(let i=1;i<pts.length-1;i++){
      const p=pts[i],a=at(p,pts[i-1],r),b=at(p,pts[i+1],r);
      d+=' L'+a[0]+' '+a[1]+' Q'+p[0]+' '+p[1]+' '+b[0]+' '+b[1];
    }
    const last=pts[pts.length-1];
    return d+' L'+last[0]+' '+last[1];
  }
  function routeBetween(a,b,lane=0){
    const dx=b.x-a.x,dy=b.y-a.y;
    if(Math.abs(dx)>=Math.abs(dy)){
      const s=Math.sign(dx)||1,sx=a.x+s*a.w/2,ex=b.x-s*b.w/2,mid=(sx+ex)/2+lane;
      const pts=Math.abs(a.y-b.y)<1?[[sx,a.y],[ex,b.y]]:[[sx,a.y],[mid,a.y],[mid,b.y],[ex,b.y]];
      return {pts,end:[ex,b.y],head:s>0?'right':'left',mid:[(sx+ex)/2,Math.abs(a.y-b.y)<1?a.y:(a.y+b.y)/2]};
    }
    const s=Math.sign(dy)||1,sy=a.y+s*a.h/2,ey=b.y-s*b.h/2,mid=(sy+ey)/2+lane;
    const pts=Math.abs(a.x-b.x)<1?[[a.x,sy],[b.x,ey]]:[[a.x,sy],[a.x,mid],[b.x,mid],[b.x,ey]];
    return {pts,end:[b.x,ey],head:s>0?'down':'up',mid:[Math.abs(a.x-b.x)<1?a.x:(a.x+b.x)/2,(sy+ey)/2]};
  }
  function edges(links,{stroke,width=5,arrow=true}={}){
    const g=group();
    const made=links.map((l,i)=>{
      const r=routeBetween(l.from,l.to,l.lane||0);
      const colour=l.stroke||stroke||trim;
      const path=el('path',{d:corner(r.pts),fill:'none',stroke:colour,
        'stroke-width':l.width||width,'stroke-linecap':'round','stroke-linejoin':'round',
        'stroke-dasharray':l.dash},g);
      let head=null;
      if(arrow!==false){
        const [x,y]=r.end,k=11;
        const tip={right:[[x-k,y-k],[x,y],[x-k,y+k]],left:[[x+k,y-k],[x,y],[x+k,y+k]],
                   down:[[x-k,y-k],[x,y],[x+k,y-k]],up:[[x-k,y+k],[x,y],[x+k,y+k]]}[r.head];
        head=el('path',{d:'M'+tip.map(p=>p.join(' ')).join(' L'),fill:'none',stroke:colour,
          'stroke-width':l.width||width,'stroke-linecap':'round','stroke-linejoin':'round'},g);
      }
      if(l.label){
        const chars=String(l.label).length;
        el('rect',{x:r.mid[0]-chars*7-10,y:r.mid[1]-19,width:chars*14+20,height:30,rx:6,
          fill:C.ground,opacity:.96},g);
        text(l.label,r.mid[0],r.mid[1]+2,{size:20,weight:800,fill:inkOn(C.ground),anchor:'middle'},g);
      }
      return {path,head,route:r};
    });
    return {node:g,links:made};
  }

  // --- swimlanes and timeline -------------------------------------------
  function swimlanes(names,{x=120,y=170,w=1340,h=150,gap=14}={}){
    const g=group();
    const lanes=names.map((n,i)=>{
      const ly=y+i*(h+gap);
      box(x,ly,w,h,{fill:base,opacity:.35,r:14},g);
      text(n,x+22,ly+40,{size:24,weight:800,fill:body},g);
      return {y:ly,mid:ly+h/2,x,w,h};
    });
    return {node:g,lanes};
  }
  function timeline({x=200,y=520,w=1200,from=0,to=60,ticks=5,format=v=>String(Math.round(v)),events=[]}){
    const g=group();
    const a=axis({x,y,w,h:0,from,to,ticks,orient:'x',format});
    g.append(a.node);
    const marks=events.map(e=>{
      const px=a.at(e.at),m=group(g,{opacity:e.opacity===undefined?1:e.opacity});
      el('circle',{cx:px,cy:y,r:11,fill:e.fill||accent},m);
      line(px,y-16,px,y-(e.rise||90),{stroke:e.fill||accent,width:3},m);
      text(e.label,px,y-(e.rise||90)-16,{size:23,weight:700,anchor:'middle',fill:e.fill||ink},m);
      return {node:m,at:px};
    });
    const span=el('rect',{x,y:y-28,height:56,rx:8,width:0,fill:accent,opacity:.9},g);
    g.insertBefore(span,g.firstChild);
    return {node:g,at:a.at,marks,span,
      cover(fromV,toV){span.setAttribute('x',a.at(fromV));span.setAttribute('width',Math.max(0,a.at(toV)-a.at(fromV)));}};
  }

  // --- interface ---------------------------------------------------------
  function uiFrame({x,y,w,h,title='',dark=false}){
    const g=group();
    const skin=dark?(lum(C.ground)<.42?C.base:C.ink):surface;
    box(x,y,w,h,{fill:skin,stroke:trim,r:16},g);
    el('path',{d:'M'+x+' '+(y+54)+' h'+w,stroke:trim,'stroke-width':2},g);
    [0,1,2].forEach(i=>el('circle',{cx:x+30+i*24,cy:y+27,r:7,fill:trim},g));
    if(title)text(title,x+118,y+35,{size:21,weight:600,fill:inkOn(skin)},g);
    const screen={x,y:y+54,w,h:h-54};
    return {node:g,screen,
      add:(tag,attrs)=>el(tag,attrs,g),
      row(i,{label,value,state}={}){
        const ry=screen.y+22+i*62;
        box(screen.x+18,ry,screen.w-36,52,{fill:skin,r:10,stroke:trim,width:2},g);
        if(label)text(label,screen.x+40,ry+34,{size:23,weight:600,fill:inkOn(skin)},g);
        if(value)text(value,screen.x+screen.w-40,ry+34,{size:23,weight:800,anchor:'end',
          fill:state==='good'?good:state==='bad'?accent:inkOn(skin)},g);
        return {y:ry+26};
      }};
  }
  function cursor(x=800,y=500){
    const g=group();
    el('path',{d:'M0 0 L0 26 L7 20 L12 31 L17 29 L12 18 L21 17 Z',fill:ink,stroke:paper,
      'stroke-width':2,'stroke-linejoin':'round'},g);
    const ring=el('circle',{cx:10,cy:14,r:4,fill:'none',stroke:accent,'stroke-width':4,opacity:0},g);
    const move=(nx,ny)=>g.setAttribute('transform','translate('+nx+' '+ny+')');
    move(x,y);
    return {node:g,move,click(t){ring.setAttribute('opacity',Math.max(0,1-t));ring.setAttribute('r',4+26*t);}};
  }
  function toast(message,{x=1180,y=120,w=360}={}){
    const g=group(root,{opacity:0});
    box(x,y,w,96,{fill:DARKEST,r:14,stroke:'none'},g);
    el('circle',{cx:x+38,cy:y+48,r:13,fill:good},g);
    String(message).split('\n').forEach((l,i)=>text(l,x+68,y+42+i*28,
      {size:22,weight:i?600:800,fill:inkOn(DARKEST)},g));
    return {node:g,show:t=>{g.setAttribute('opacity',t);
      g.setAttribute('transform','translate(0 '+(1-t)*-18+')');}};
  }

  // --- formula, callout, plate -------------------------------------------
  function formula(mathml,{x=0,y=0,w=700,h=160,size=42}={}){
    const g=group();
    const fo=el('foreignObject',{x,y,width:w,height:h},g);
    const div=document.createElement('div');
    div.setAttribute('data-read','');
    Object.assign(div.style,{font:'600 '+size+'px Flight, Arial',color:ink,lineHeight:1.25});
    div.innerHTML=mathml;
    fo.append(div);
    return {node:g,el:div};
  }
  function callout(message,x,y,{to,fill,size=24,anchor='start'}={}){
    const g=group();
    if(to)line(x,y+8,to[0],to[1],{stroke:fill||body,width:3,dash:'8 8'},g);
    String(message).split('\n').forEach((l,i)=>text(l,x,y+i*30,
      {size,weight:i?600:800,fill:fill||ink,anchor},g));
    return {node:g};
  }
  return {root,el,group,text,line,box,axis,inkOn,lum,surface,corner,routeBetween,curve,matrix,heatmap,cloud,nodes,edges,
          swimlanes,timeline,uiFrame,cursor,toast,formula,callout,mix:mixHex,fmt,colors:C};
}
