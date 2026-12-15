"""Compare real rendered ink to the same frozen background. Only text layers are measured."""
import io
from PIL import Image,ImageChops

def linear(v):
    x=v/255
    return x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4

LUT=[linear(i) for i in range(256)]
def light(rgb):
    r,g,b=rgb
    return .2126*LUT[r]+.7152*LUT[g]+.0722*LUT[b]
def ratio(a,b):
    x,y=light(a),light(b)
    return (max(x,y)+.05)/(min(x,y)+.05)

def score(ink,back,mask,box):
    # Exclude antialiased outlines. A blank mask cannot certify text.
    a,b,m=[im.crop(box) for im in (ink,back,mask)]
    weights=m.tobytes()
    peak=max(weights,default=0)
    if peak<96:return None
    threshold=min(234,max(96,round(peak*.92)))
    fg,bg=a.tobytes(),b.tobytes()
    samples=sorted(ratio(fg[3*i:3*i+3],bg[3*i:3*i+3]) for i,k in enumerate(weights) if k>=threshold)
    return round(samples[len(samples)//20],2) if samples else None

SELECTOR='#tag,h1>span,h1>em,#sub,#status,[data-chart-text],[data-read]'
def measure(page,ink):
    areas=page.evaluate("""selector=>[...document.querySelectorAll(selector)].flatMap(el=>{
      if(!el.textContent.trim())return [];
      let opacity=1;
      for(let p=el;p;p=p.parentElement)opacity*=Number(getComputedStyle(p).opacity);
      if(opacity<.01 || getComputedStyle(el).visibility==='hidden')return [];
      const name=el.closest('h1')?'title':el.id||el.textContent.trim().slice(0,42);
      return [...el.getClientRects()].filter(r=>r.width>0&&r.height>0).map(r=>({
        name,box:[Math.floor(r.left),Math.floor(r.top),Math.ceil(r.right),Math.ceil(r.bottom)],
        limit:el.closest('h1')?3:4.5
      }));
    })""",SELECTOR)
    def plate(col):
        page.evaluate("""([s,c])=>{
          let style=document.querySelector('#fd-qa-ink');
          if(!style){style=document.createElement('style');style.id='fd-qa-ink';document.head.append(style)}
          style.textContent=s+'{-webkit-text-fill-color:'+c+'!important;fill:'+c+'!important}';
        }""",[SELECTOR,col])
        return Image.open(io.BytesIO(page.screenshot())).convert('RGB')
    try:
        back=plate('transparent')
        mask=ImageChops.difference(plate('white'),plate('black')).convert('L')
    finally:
        page.evaluate("document.querySelector('#fd-qa-ink')?.remove()")
    for area in areas:
        area['p05']=score(ink,back,mask,area['box'])
    return areas

def failures(areas,reading=True):
    bad=[a['name'] for a in areas if a['p05'] is None or a['p05']<a['limit']]
    if reading and not areas:bad.append('no readable text at all')
    if reading and not any(a['name']=='title' for a in areas) and len(areas)<2:
        bad.append('no rendered headline and no callouts')
    return bad

