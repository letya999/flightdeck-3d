// Analytical overlays stay in screen space. Domains are independent of reveal progress.
function drawCharts(deck,layer,C){
  const ns='http://www.w3.org/2000/svg',ru=deck.lang.startsWith('ru');
  const cache=new Map();
  function make(c){
    const {kind,metric,box:[x,y,w,h]}=c;
    const m=deck.metrics[metric],v=m.values,L=m.labels,n=v.length;
    const number=new Intl.NumberFormat(ru?'ru-RU':'en-US',{minimumFractionDigits:m.digits,maximumFractionDigits:m.digits});
    const fmt=d=>number.format(d)+(m.unit==='%'?'':' ')+m.unit;
    const svg=document.createElementNS(ns,'svg');
    svg.setAttribute('width',w);svg.setAttribute('height',h);
    svg.setAttribute('role','img');svg.setAttribute('aria-label',m.name+' · '+v.slice(0,c.reveal||n).map((d,i)=>L[i]+' '+fmt(d)).join(', '));
    Object.assign(svg.style,{left:x+'px',top:y+'px',color:C.ink});
    let seriesIndex=-1;
    function node(tag,attrs){
      const el=document.createElementNS(ns,tag);
      for(const [k,val] of Object.entries(attrs))el.setAttribute(k,val);
      if(seriesIndex>=0)el.dataset.series=seriesIndex;
      svg.append(el);return el;
    }
    const line=(x1,y1,x2,y2,stroke=C.trim,width=2)=>node('line',{x1,y1,x2,y2,stroke,'stroke-width':width});
    const rect=(x,y,width,height,fill)=>node('rect',{x,y,width,height,fill,rx:Math.min(4,width/2)});
    const circle=(cx,cy,r,fill)=>node('circle',{cx,cy,r,fill});
    function text(value,x,y,size=24,anchor='start',fill=C.ink,weight=600){
      const t=node('text',{x,y,fill,'font-family':'Flight, Arial','font-size':size,'text-anchor':anchor,'font-weight':weight,'data-chart-text':''});
      t.textContent=value;return t;
    }
    const lo=Math.min(...v,0),hi=c.limit||Math.max(...v,0),span=hi-lo||1;
    const H=h-145, Y=90, base=h-56;
    const mark=c.highlight===undefined?n-1:(typeof c.highlight==='string'?L.indexOf(c.highlight):c.highlight);
    const k=i=>i===mark?C.accent:C.body;
    const seen=i=>i<(c.reveal||n);
    text(m.name,0,31,30,'start',C.ink,800);line(0,54,w,54);
    text(m.period+'   ·   '+m.source,0,h-6,18);
    if(kind==='histogram'){
      const base2=h-56,top=90,plot=base2-top;
      const hi2=c.limit||Math.max(...v);
      const step=(w-40)/n;
      v.forEach((d,i)=>{
        if(!seen(i))return;
        seriesIndex=i;
        const height=plot*(d/(hi2||1));
        rect(20+i*step,base2-height,Math.max(2,step-3),height,k(i));
      });
      seriesIndex=-1;
      line(20,base2,w-20,base2,C.trim,2);
      const every=Math.max(1,Math.ceil(n/8));
      L.forEach((lab,i)=>{if(i%every===0)text(lab,20+i*step+step/2,h-22,21,'middle',C.body,600)});
      text(fmt(Math.max(...v)),w,top-8,24,'end',C.ink,800);
    }else if(kind==='bars'||kind==='dot'||kind==='funnel'){
      const row=(h-117)/n,start=Math.round(w*.29),end=w-139;
      const at=d=>start+(end-start)*(d-lo)/span;
      if(kind!=='funnel')line(at(0),66,at(0),h-51,C.trim,2);
      v.forEach((d,i)=>{
        if(!seen(i))return;
        seriesIndex=i;
        const y=67+row*(i+.5);
        text(L[i],0,y+8,23);
        if(kind==='dot'){line(start,y,end,y,C.trim,2);circle(at(d),y,10,k(i))}
        else{
          const b=Math.min(38,row*.56),width=Math.abs(at(d)-at(0));
          rect(kind==='funnel'?(start+end-width)/2:at(0),y-b/2,width,b,k(i));
        }
        text(fmt(d),w,y+8,24,'end',C.ink,800);
      });
      seriesIndex=-1;
      if(c.threshold!=null){
        const u=at(c.threshold);
        line(u,62,u,h-49,C.ink,2).setAttribute('stroke-dasharray','7 6');
        text((ru?'Лимит ':'Limit ')+fmt(c.threshold),w,31,21,'end',C.ink,800);
      }
    }else if(kind==='ring'){
      const r=Math.min(w*.205,(h-160)*.44),cx=w*.5,cy=h*.5+9;
      for(const [color,d] of [[C.base,100],[C.accent,v[0]]]){
        const len=2*Math.PI*r;
        node('circle',{cx,cy,r,fill:'none',stroke:color,'stroke-width':23,'stroke-dasharray':(len*d/100)+' '+len,transform:'rotate(-90 '+cx+' '+cy+')'});
      }
      text(fmt(v[0]),cx,cy+10,Math.min(56,r*.46),'middle',C.ink,800);
      text(L[0],cx,cy+45,19,'middle');
    }else if(kind==='split'){
      const total=v.reduce((a,b)=>a+b,0),colors=[C.accent,C.body,C.good,C.gold,C.trim,C.base];let left=0;
      v.forEach((d,i)=>{
        const width=w*d/total;rect(left,82,width,h*.17,colors[i]);left+=width;
        const row=130+h*.17+(h*.76-155)*i/n;
        rect(0,row-17,20,20,colors[i]);text(L[i],37,row);text(fmt(d),w,row,24,'end',C.ink,800);
      });
    }else if(kind==='waterfall'){
      const sums=[0];v.forEach(d=>sums.push(sums.at(-1)+d));
      const a=Math.min(...sums),b=Math.max(...sums),pos=d=>base-39-(H-54)*(d-a)/(b-a||1),step=w/(n+1);
      line(0,pos(0),w,pos(0));
      [...v,sums[n]].forEach((d,i)=>{
        const l=i===n?0:sums[i],u=pos(l),e=pos(l+d),x=step*(i+.5);
        rect(x-.32*step,Math.min(u,e),step*.64,Math.abs(u-e),i===n?C.ink:d<0?C.accent:C.good);
        if(i<n)line(x+.32*step,e,x+.68*step,e);
        text(number.format(d),x,Math.min(u,e)-11,22,'middle',C.ink,800);
        text(i===n?(ru?'Итог':'Total'):L[i],x,base,18,'middle');
      });
      text(m.unit,w,30,21,'end');
    }else{
      const X=i=>81+(w-166)*i/(n-1),P=d=>base-43-(H-50)*(d-lo)/span;
      line(0,P(0),w,P(0));const pts=v.map((d,i)=>X(i)+','+P(d)).slice(0,c.reveal||n);
      node('polyline',{points:pts.join(' '),fill:'none',stroke:C.body,'stroke-width':6,'stroke-linejoin':'round'});
      v.forEach((d,i)=>{
        if(!seen(i))return;
        if(n<=16||i===0||i===n-1)circle(X(i),P(d),9,k(i));
        if(n<=6||i===0||i===n-1){
          text(fmt(d),X(i),P(d)-21,23,'middle',C.ink,800);
          text(L[i],X(i),base+2,20,'middle');
        }
      });
    }
    return svg;
  }
  let prior;
  return frame=>{
    const a=deck.beats[frame.start].chart,b=deck.beats[frame.end].chart;
    const shared=frame.edit==='fly'&&a&&b&&a.kind===b.kind&&['bars','dot','funnel'].includes(a.kind)
      &&a.metric===b.metric&&a.limit===b.limit&&a.threshold===b.threshold&&a.box.join()===b.box.join();
    const count=shared?deck.metrics[a.metric].values.length:0;
    const from=a?.reveal||count,to=b?.reveal||count;
    const c=shared?(from>to?a:b):frame.beat.chart;
    if(c!==prior){
      if(c&&!cache.has(c))cache.set(c,make(c));
      if(c)layer.replaceChildren(cache.get(c));else layer.replaceChildren();
      prior=c;
    }
    if(c){
      const t=Score.smooth(Score.gate(frame.u,.19,.83));
      for(const el of layer.querySelectorAll('[data-series]')){
        const i=+el.dataset.series;
        el.style.opacity=shared?Score.mix(+(i<from),+(i<to),t):1;
      }
    }
    layer.style.opacity=shared?1:frame.alpha;
    layer.style.transform='translateY('+(shared?0:(1-frame.alpha)*18)+'px)';
  };
}
