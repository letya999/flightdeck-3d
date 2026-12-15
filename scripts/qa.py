"""Offline browser rehearsal. Needs playwright, Pillow and local Chrome/Chromium."""
from pathlib import Path
import argparse,io,json,os,shutil,sys,math
from PIL import Image, ImageChops, ImageFilter, ImageStat
from playwright.sync_api import sync_playwright
from deck import digest,put

def diff(a,b):
    return round(sum(ImageStat.Stat(ImageChops.difference(a,b)).mean)/3,4)
def summarize(rows):
    gaps=sorted(r[0] for r in rows if r[0]>0)
    if not gaps:return dict(frames=0)
    return dict(frames=len(gaps),fps=round(len(gaps)*1000/sum(gaps),1),
                p95_ms=round(gaps[math.ceil(.95*len(gaps))-1],2),worst_ms=round(gaps[-1],2),
                over_50ms=sum(t>50 for t in gaps),calls=max(r[1] or 0 for r in rows),
                triangles=max(r[2] or 0 for r in rows))
def executable():
    return os.getenv('CHROME') or next((str(p) for p in [
        Path(os.getenv('PROGRAMFILES','C:/Program Files'))/'Google/Chrome/Application/chrome.exe',
        Path('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome')] if p.is_file()),None) or shutil.which('google-chrome') or shutil.which('chromium')
def launch(pw,software=False):
    flags=['--mute-audio']
    if software or os.getenv('FLIGHTDECK_SOFTWARE')=='1':
        flags+=['--enable-unsafe-swiftshader','--use-angle=swiftshader']
    return pw.chromium.launch(headless=True,executable_path=executable(),args=flags)
def wait_frame(p,after=None):
    # Use a native callback rather than string evaluation inside the offline page's CSP.
    p.evaluate("""after=>new Promise((ok,fail)=>{const start=performance.now();
      function ready(){
        if(window.Flight&&(after===null||Flight.state().ambient>after))ok(true);
        else if(performance.now()-start>(after===null?90000:8000))fail('frame timeout');
        else requestAnimationFrame(ready)
      }ready()
    })""",after)

def first_play(page,beats):
    """Play real holds before frame extraction can compile the shaders."""
    page.keyboard.press('a')
    logs=page.evaluate("""()=>new Promise((ok,fail)=>{
      const start=performance.now(),beats=Flight.beats;
      const limit=30000+beats.reduce((n,b)=>n+3*((b.hold||3400)+(b.ms||0)),0);
      const logs=beats.map(()=>({hold:[],flight:[],landed:false}));
      let prev=Flight.state(),last;
      function next(now){
        const s=Flight.state(),moving=prev.x!==prev.goal||s.x!==s.goal;
        if(last!==undefined)logs[s.goal][moving?'flight':'hold'].push(now-last);
        if(s.x===s.goal)logs[s.goal].landed=true;
        if(s.failed||now-start>limit)return fail(s.failed||'autoplay timeout');
        if(!s.auto)return ok(logs);
        prev=s;last=now;requestAnimationFrame(next)
      }requestAnimationFrame(next);
    })""")
    shots=[]
    for beat,log in zip(beats,logs):
        item=dict(id=beat['id'],landed=log['landed'])
        for part in ('hold','flight'):
            gaps=sorted(log[part])
            if gaps:item[part]=dict(count=len(gaps),p95_ms=round(gaps[math.ceil(.95*len(gaps))-1],1),
                worst_ms=round(gaps[-1],1),over_100ms=sum(dt>100 for dt in gaps))
        shots.append(item)
    return shots


def content(pic):
    """Edge density: how much the frame actually carries, and where that mass sits.
    A smooth gradient reads as empty; objects, type and texture read as content."""
    edges=pic.convert('L').resize((240,135)).filter(ImageFilter.FIND_EDGES)
    px=list(edges.get_flattened_data() if hasattr(edges,'get_flattened_data') else edges.getdata())
    on=[(i%240,i//240) for i,v in enumerate(px) if v>14]
    if not on:return 0.,.5,.5
    return len(on)/len(px),sum(a for a,_ in on)/len(on)/240,sum(b for _,b in on)/len(on)/135

def inspect(path,out,width=960,live=False,software=False,limits=None,first_pass=False):
    rows=[];flights=[];alerts=[];contrast={}
    shots_shape=[];seen_text={}
    url=path.resolve().as_uri()
    errors=[]; external=[];frames={};samples=[];checks=[]
    def verify(value,label):
        (checks if value else errors).append(label)
    def open_page(browser,**opts):
        page=browser.new_page(viewport=dict(width=width,height=width*9//16),offline=True,**opts)
        page.on('pageerror',lambda e:errors.append(str(e)[:400]))
        page.on('console',lambda m: errors.append(m.text[:500]) if m.type=='error' else None)
        page.on('request',lambda req:external.append(req.url[:180]) if not req.url.startswith(('data:','blob:',url)) else None)
        page.add_init_script("document.addEventListener('securitypolicyviolation',e=>console.error('CSP '+e.blockedURI))")
        return page
    def ready(p,link):
        p.goto(link)
        wait_frame(p)
        p.evaluate('document.fonts.ready.then(()=>true)')
    with sync_playwright() as pw:
        b=launch(pw,software)
        p=open_page(b,reduced_motion='no-preference')
        ready(p,url)
        backend=p.evaluate("""()=>{const gl=document.querySelector('#view').getContext('webgl2');
           if(!gl)return 'unavailable';
           const ext=gl.getExtension('WEBGL_debug_renderer_info');return gl.getParameter(ext?ext.UNMASKED_RENDERER_WEBGL:gl.RENDERER)}""")
        startup=round(p.evaluate('performance.now()'),1)
        beats=p.evaluate("Flight.beats")
        if first_pass:
            shots=first_play(p,beats)
            b.close()
            ok=not errors and not external and len(shots)==len(beats) and all(s['landed'] for s in shots)
            data=dict(sha256=digest(path.read_bytes()),ok=ok,width=width,backend=backend,startup_ms=startup,
                      shots=shots,errors=errors,external=external)
            put(out/'first-pass.json',json.dumps(data,ensure_ascii=False,indent=2).encode())
            print('Autoplay',len(shots),'stops',out/'first-pass.json','OK' if ok else 'FAIL')
            for s in shots:
                if any(s.get(part,{}).get('over_100ms') for part in ('hold','flight')):print(s)
            return ok
        paths=p.evaluate('Flight.cameraAudit?.() ?? []')
        verify(not paths,'finite interpolated camera, valid lens and no axis reversal '+str(paths))
        last=len(beats)-1
        audit_ink=p.evaluate("JSON.parse(document.querySelector('#score').textContent).production?.readability===true")
        want_focus=p.evaluate("JSON.parse(document.querySelector('#score').textContent).production?.focus===true")
        focus_min=p.evaluate("JSON.parse(document.querySelector('#score').textContent).production?.focus_min ?? 0.012")
        ambient=p.evaluate("!!JSON.parse(document.querySelector('#score').textContent).production?.ambient")
        verify(p.evaluate('Flight.state().living')==ambient,'ambient opt-in respected')
        if ambient:
            wait_frame(p,.11)
            verify(p.evaluate('Flight.state().x===0'),'ambient leaves cue unchanged')
            p.keyboard.press('l')
            t=p.evaluate('Flight.state().ambient')
            p.wait_for_timeout(120)
            verify(p.evaluate('Flight.state().ambient')==t,'ambient pauses on L')
            p.keyboard.press('l')
            wait_frame(p,t)
            p.keyboard.press('n')
            t=p.evaluate('Flight.state().ambient')
            p.wait_for_timeout(125)
            verify(p.evaluate('Flight.state().ambient')==t,'ambient pauses for notes')
            p.keyboard.press('Escape')
        def settle(goal):
            p.evaluate("""goal=>new Promise((ok,fail)=>{const start=performance.now();
              function tick(){if(Flight.state().x===goal)ok(true);else if(performance.now()-start>Math.max(...Flight.beats.map(b=>b.ms))+8000)fail('arrival timeout');else requestAnimationFrame(tick)}
              tick() })""",goal)
        def capture(x,save=True,seconds=0):
            s=p.evaluate("""async ([x,t])=>{
              Flight.seek(x,t);
              await new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(()=>resolve())));
              const st=Flight.state(), a=document.querySelector('#stage').getBoundingClientRect();
              st.overflow=[...document.querySelectorAll('#copy,#tag,h1,#sub,[data-safe]')].filter(el=>{
                const r=el.getBoundingClientRect();
                return r.width && r.height && (r.x<a.x-1||r.y<a.y-1||r.right>a.right+1||r.bottom>a.bottom+1||el.scrollWidth>el.clientWidth+2)
              }).map(el=>el.id||el.tagName);
              const labels=[...document.querySelectorAll('[data-chart-text]')];
              const clashes=[];
              const bounds=labels.map(el=>el.getBoundingClientRect());
              const overlaps=(r,q)=>Math.min(r.right,q.right)-Math.max(r.left,q.left)>2 &&
                  Math.min(r.bottom,q.bottom)-Math.max(r.top,q.top)>2;
              const copy=document.querySelector('#copy').getBoundingClientRect();
              for(let i=0;i<labels.length;i++){
                const r=bounds[i];
                if(r.left<a.left-1||r.right>a.right+1||r.top<a.top-1||r.bottom>a.bottom+1||
                   bounds.slice(i+1).some(q=>overlaps(r,q))||overlaps(r,copy))clashes.push(labels[i].textContent);
              }
              st.clashes=clashes;
              st.actors=Number.isInteger(x)?Flight.audit():[];
              st.geometry=Flight.geometryAudit?.()??{registered:0,active:0,failures:[]};
              st.subjects=Number.isInteger(x)?(Flight.focus?Flight.focus():[]):[];
              st.texts=Flight.labels?Flight.labels().map(l=>l.text):[];
              st.ink=getComputedStyle(document.querySelector('h1')).color;
              return st;
            }""",[x,seconds])
            pic=Image.open(io.BytesIO(p.screenshot())).convert('RGB')
            if audit_ink and x%1==0 and (save or seconds>0):
                from legibility import measure,failures
                key=beats[int(x)]['id']+'@'+str(seconds)
                if key not in contrast:
                    areas=contrast[key]=measure(p,pic)
                    bad=failures(areas)
                    for required in ['tag','sub']:
                        if beats[int(x)].get(required,'').strip() and not any(a['name']==required for a in areas):
                            bad.append('missing '+required)
                    verify(not bad,key+' contrast '+str(bad))
            if save:
                name='%03d-%02d.jpg'%(int(x)+1,round((x%1)*100))
                share,cx,cy=content(pic)
                masked=beats[min(len(beats)-1,int(x)+1)].get('edit','fly') in ('dip','flare','iris','shutter','wipe')
                shots_shape.append((name,round(share,4),round(cx,3),round(cy,3),x%1==0,
                                    bool(masked and abs(x%1-.5)<1e-6)))
                if want_focus and x%1==0:
                    declared=str(beats[int(x)].get('focus','')).strip()
                    found=next((f for f in s.get('subjects',[]) if f['id']==declared),None)
                    if found is None:
                        verify(False,name+' focus %r is not registered with kit.focus()'%declared)
                    elif not found.get('on'):
                        verify(False,name+' focus %r %s'%(declared,found.get('why','is not visible')))
                    else:
                        verify(found['share']>=focus_min,
                               name+' focus %r covers %.1f%% of the frame, below %.1f%%'%(declared,found['share']*100,focus_min*100))
                        verify(found['behind']<=.55,
                               name+' focus %r sits %d%% behind the copy block'%(declared,found['behind']*100))
                        if found.get('clipped'):alerts.append(name+' focus %r is clipped by the frame edge'%declared)
                buf=io.BytesIO();pic.save(buf,'JPEG',quality=91);data=buf.getvalue()
                put(out/name,data);frames[name]=digest(data)
                drawn=beats[min(len(beats)-1,int(x))].get('renderer','webgl') in ('webgl','canvas','mixed')
                verify(not s['failed'] and (s.get('calls',0)>0 or not drawn),name+' WebGL draws')
                verify(not s['overflow'],name+' overflow '+str(s['overflow']))
                if s['geometry']['active']:
                    verify(not s['geometry']['failures'],name+' geometry '+str(s['geometry']['failures']))
                if x%1==0:
                    verify(not s['actors'],name+' focus '+str(s['actors']))
                    verify(not s['clashes'],name+' chart labels '+str(s['clashes']))
                    verify(max(ImageStat.Stat(pic).stddev)>5,name+' visual signal')
                samples.append(dict(file=name,**s))
                if x%1==0:seen_text[beats[int(x)]['id']]=sorted(set(s.get('texts',[])))
            return pic
        first=capture(0)
        holds=[first]
        for i in range(1,last+1):
            for t in (.25,.50,.75):capture(i-1+t)
            holds.append(capture(i))
        if ambient and samples[0]['geometry']['registered']:
            for i,beat in enumerate(beats):
                result=p.evaluate('''([index,hold])=>{
                  const errors=[];
                  let checks=0;
                  for(let t=.125;t<=hold+.001;t+=.125){
                    Flight.seek(index,t);
                    const report=Flight.geometryAudit();
                    checks+=report.active;
                    if(report.failures.length)errors.push({t,failures:report.failures.slice(0,8)});
                    if(errors.length>=8)break;
                  }
                  return {checks,errors};
                }''',[i,beat.get('hold',3400)/1000])
                if result['checks']:
                    verify(not result['errors'],beat['id']+' held geometry, '+str(result['checks'])+' measurements '+str(result['errors']))
        if ambient:
            probe=capture(0,False,1.7)
            verify(diff(first,capture(0,False))<.18,'ambient rewind pixel match')
            verify(diff(probe,capture(0,False,1.7))<.18,'ambient time is reproducible')
            changes=[diff(pic,capture(i,False,1.7)) for i,pic in enumerate(holds)]
            if p.evaluate("!!JSON.parse(document.querySelector('#score').textContent).series"):
                for scene in dict.fromkeys(b['scene'] for b in beats):
                    peak=max(x for b,x in zip(beats,changes) if b['scene']==scene)
                    if peak<.005:alerts.append('No appreciable idle movement in '+scene+'. Verify the hold is intentional.')
            verify(max(changes)>0.02,'visible ambient motion with camera held '+str(changes))
            verify(not p.evaluate('Flight.state().living'),'seek freezes world')
        # Revisit each graded location from outside its shot to catch stale shadow or focus state.
        graded={}
        for i,beat in enumerate(beats):
            if samples[i*4].get('film'):graded[beat.get('scene',i)]=i
        for scene,i in reversed(list(graded.items())):
            other=0 if i==last else last
            capture(other,False)
            verify(diff(holds[i],capture(i,False))<.18,'HDR revisit '+str(scene))
        verify(diff(first,capture(0,False))<.18,'rewind pixel match')
        if last:
            probe=capture(.5,False);capture(last,False)
            verify(diff(probe,capture(.5,False))<.18,'midpoint seek pixel match')
            if any(b.get('renderer','webgl') in ('webgl','canvas','mixed') for b in beats):
                verify(any(s['camera']!=samples[0]['camera'] for s in samples),'camera travels')
            p.evaluate('Flight.go(0)')
            end=last if live else 1
            for key,order in [('ArrowRight',range(1,end+1)),('ArrowLeft',range(end-1,-1,-1))]:
                for i in order:
                    p.evaluate('Flight.measure(true)')
                    p.keyboard.press(key)
                    settle(i)
                    batch=p.evaluate('Flight.measure(false)')
                    rows.extend(batch)
                    flights.append(dict(goal=i,direction=key,**summarize(batch)))
                    landed=Image.open(io.BytesIO(p.screenshot())).convert('RGB')
                    verify(diff(holds[i],landed)<.2,'live '+key+' '+str(i)+' matches seek')
            p.keyboard.press('ArrowRight')
            p.keyboard.press('ArrowLeft')
            settle(0)
            verify(p.evaluate('Flight.state().goal===0'),'interrupt returns to origin')
            p.evaluate('Flight.go(1)')
            p.keyboard.press('r')
            settle(1)
            verify(p.evaluate('Flight.state().goal===1'),'replay')
        for key in ['n','s','o','?']:
            p.keyboard.press(key);verify(p.locator('#panel').is_visible(),'panel '+key);p.keyboard.press('Escape')
        p.keyboard.press('a');verify(p.evaluate('Flight.state().auto'),'auto on')
        p.keyboard.press('a');verify(not p.evaluate('Flight.state().auto'),'auto off')
        p.keyboard.press('m');verify(p.evaluate('Flight.state().sound'),'sound toggle');p.keyboard.press('m')
        p.close()
        m=open_page(b,reduced_motion='reduce',has_touch=True)
        m.set_viewport_size(dict(width=812,height=375))
        ready(m,url+'#'+beats[-1]['id'])
        verify(m.evaluate('Flight.state().x')==last,'deep link')
        verify(not m.evaluate('Flight.state().living'),'reduced motion holds still')
        m.keyboard.press('Home');m.touchscreen.tap(530,155)
        verify(m.evaluate('Flight.state().x')==min(1,last),'touch reduced motion')
        m.keyboard.press('End');m.keyboard.press('ArrowRight')
        verify(m.evaluate('Flight.state().x')==last,'end clamp')
        m.close()
        f=open_page(b);f.add_init_script("HTMLCanvasElement.prototype.getContext=()=>null")
        ready(f,url);f.keyboard.press('End')
        verify(f.locator('#fallback').is_visible() and beats[-1]['notes'] in f.locator('#fallback').text_content(),'no GPU fallback')
        b.close()
    verify(not external,'local file only')
    perf=summarize(rows)
    perf.update(startup_ms=startup,bytes=path.stat().st_size,textures=max(s.get('textures',0) for s in samples),
                geometries=max(s.get('geometries',0) for s in samples))
    for k in ['calls','triangles']:perf[k]=max(perf.get(k,0),max(s.get(k,0) for s in samples))
    if live and last:
        verify(len(flights)==2*last and all(f['frames'] for f in flights),'measured every flight')
        if any(f['frames']<4 for f in flights):alerts.append('Some flights have fewer than four samples')
        for f in flights:
            if f.get('worst_ms',0)>100 or f.get('p95_ms',0)>50:
                alerts.append(f"{f['direction']} to {beats[f['goal']]['id']} · p95 {f['p95_ms']} ms · peak {f['worst_ms']} ms")
        if perf.get('p95_ms',0)>33.4:alerts.append('P95 over 33.4 ms. Profile the slowest shot on the delivery GPU')
    for key,limit in (limits or {}).items():
        if key not in perf or not isinstance(limit,(int,float)) or not math.isfinite(limit) or limit<=0:raise ValueError('bad limit '+key)
        verify(perf[key]<=limit,key+' '+str(perf[key])+' <= '+str(limit))
    print('Performance',perf,backend,alerts)
    holds=[r for r in shots_shape if r[4]];run=1
    for a,b in zip(holds,holds[1:]):
        if abs(a[1]-b[1])<=max(.02,a[1]*.15) and abs(a[2]-b[2])<=.04 and abs(a[3]-b[3])<=.04:run+=1
        else:run=1
        if run==4:alerts.append('four stops in a row share one composition, ending at '+b[0])
        if run>=5:verify(False,'five stops in a row share one composition (%s): vary the layout'%b[0])
    if holds:
        level=sorted(r[1] for r in holds)[len(holds)//2]
        floor,thin=max(.02,.30*level),.50*level
        for name,share,_,_,hold,exempt in shots_shape:
            if exempt:continue
            if share<floor:
                verify(False,'%s is empty: %.1f%% against %.1f%% at the stops'%(name,share*100,level*100))
            elif share<thin:
                alerts.append('%s is thin: %.1f%% against %.1f%% at the stops'%(name,share*100,level*100))
    report=dict(text=seen_text,composition=[dict(file=f,content=c,x=x0,y=y0,hold=h) for f,c,x0,y0,h,_ in shots_shape],contrast=contrast,beats=beats,performance=perf,flights=flights,limits=limits or {},warnings=alerts,ok=not errors,sha256=digest(path.read_bytes()),count=len(beats),live=live,checks=checks,errors=errors,
                external=external,frames=frames,samples=samples,width=width,backend=backend)
    put(out/'report.json',json.dumps(report,ensure_ascii=False,indent=2).encode())
    print(len(checks),'checks passed,',len(errors),'errors,',len(frames),'frames',out,report['sha256'])
    if errors:print(*errors[:10],sep='\n')
    return not errors
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('html',type=Path);ap.add_argument('out',type=Path)
    ap.add_argument('--width',type=int,default=960)
    ap.add_argument('--live',action='store_true',help='play every flight in both directions')
    ap.add_argument('--software',action='store_true')
    ap.add_argument('--first-pass',action='store_true',help='measure uninterrupted autoplay before any seeking, write first-pass.json only')
    ap.add_argument('--limits',type=Path,help='JSON of maxima for p95_ms, calls, triangles, bytes, startup_ms')
    a=ap.parse_args()
    if a.first_pass and (a.live or a.limits):ap.error('--first-pass is a separate autoplay run, use --live and --limits for rehearsal')
    sys.exit(0 if inspect(a.html,a.out,a.width,a.live,a.software,json.loads(a.limits.read_text('utf8')) if a.limits else None,a.first_pass) else 1)
