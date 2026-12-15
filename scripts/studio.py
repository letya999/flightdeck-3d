"""Run the production pipeline: status, fast frames, look studies, rehearsal and board."""
from pathlib import Path
import argparse,html,json,sys,tempfile
from deck import check,compile_deck,load,local,put
from contracts import ROOT
from scaffold import scaffold,slugify


def looks(d,index,width,software):
    from qa import launch,sync_playwright
    data=load(local(d,'deck.json'));beats=data['beats']
    check(0<=index<len(beats),'zero-based beat out of range')
    check('production' in data,'looks requires production')
    choices=data.pop('looks',None) or [
        dict(palette='linen',light='softbox',view='hero'),
        dict(palette='blueprint',light='raking',view='isometric'),
        dict(palette='forest',light='gallery',view='front')]
    check(len(choices)==3,'looks needs A B C')
    with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
        browser=launch(pw,software)
        p=browser.new_page(offline=True,viewport={'width':width,'height':width*9//16})
        errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
        p.on('console',lambda m:errors.append(m.text[:240]) if m.type=='error' else None)
        for name,look in zip('ABC',choices):
            v=json.loads(json.dumps(data))
            v['production'].update({k:look[k] for k in ('palette','light','colors') if k in look})
            b=v['beats'][index];b.pop('cam',None);b['shot']=look.get('shot') or {'view':look['view']}
            f=Path(tmp)/(name+'.html');put(f,compile_deck(d,v,partial=True))
            p.goto(f.as_uri()+'#'+b['id'])
            state=p.evaluate("""()=>new Promise((ok,fail)=>{const start=performance.now();function next(){
               if(window.Flight){Flight.seek(Flight.state().x);ok(Flight.state())}else if(performance.now()-start>90000)fail('timeout');else requestAnimationFrame(next)}
               next()})""")
            check(not errors and not state['failed'] and state['calls']>0,'look failed '+str(errors))
            put(d/'looks'/(name+'.jpg'),p.screenshot(type='jpeg',quality=92))
        browser.close()
    put(d/'looks/settings.json',json.dumps(choices,indent=2).encode())
    print('Compare',d/'looks')

def board(d,folder):
    qa=load(folder/'report.json');data=load(d/'deck.json');out=[]
    if 'beats' in qa:data['beats']=qa['beats']
    esc=lambda v:html.escape(str(v))
    out.append('<!doctype html><html lang="en"><meta charset="utf-8"><title>'+esc(data['title'])+'</title><style>body{font:16px/1.45 system-ui;background:#151719;color:#f5f3ef;margin:5vw}h1{font-size:3em;line-height:1.04;letter-spacing:-.04em}section{border-top:1px solid #474d52;padding:1em 0}small{color:#ffbc79;font-size:14px}img{width:24.5%;margin-right:.5%;vertical-align:top}img:hover{outline:2px solid white}summary{cursor:pointer}code{overflow-wrap:anywhere}p{max-width:85ch}a{color:#b6dadc}</style>')
    out.append('<h1>'+esc(data['title'])+'</h1><p>'+esc(qa['backend'])+' · '+str(qa['width'])+' px</p><p><code>'+esc(qa['performance'])+'</code></p>')
    for text in qa['errors']+qa['warnings']:out.append('<p><small>'+esc(text)+'</small></p>')
    for k,v in data.get('story',{}).items():out.append('<p><b>'+esc(k)+'</b> · '+esc(v)+'</p>')
    for i,b in enumerate(data['beats']):
        perf=next((f for f in qa['flights'] if f['goal']==i and f['direction']=='ArrowRight'),{})
        out.append('<section><small>'+str(i+1)+' / '+esc(b['scene'])+' · '+esc(b['id'])+' · '+str(b['ms'])+' ms · '+esc(b.get('move',b.get('edit','fly')))+' · P95 '+str(perf.get('p95_ms','—'))+' ms</small>')
        out.append('<h2>'+esc(b['title'].replace('*',''))+'</h2>')
        for t in (0,25,50,75):
            name='%03d-%02d.jpg'%(i+1,t)
            if name in qa['frames']:out.append('<a href="'+name+'"><img src="'+name+'" alt="'+name+'"></a>')
        out.append('<p>'+esc(b['action'])+' · '+esc(b['focus'])+'</p>')
        if b.get('because'):out.append('<p>'+esc(b['because'])+' → '+esc(b['result'])+'</p>')
        out.append('<details><summary>Notes / source</summary><p>'+esc(b['notes'])+'</p><p>'+esc(b.get('source',''))+'</p></details></section>')
    put(folder/'board.html',''.join(out).encode('utf8'))

def rehearse(d,width,software):
    from qa import inspect
    f=d/'dist/index.html';put(f,compile_deck(d))
    limits=load(local(d,'limits.json')) if (d/'limits.json').exists() else None
    ok=inspect(f,d/'qa',width,True,software,limits)
    board(d,d/'qa')
    print('Review',d/'qa/board.html')
    return ok


MARK={'done':'[x]','open':'[>]','waiting':'[ ]','skipped':'[-]'}
def status(d,every=False):
    from pipeline import survey
    rows=survey(d,every)
    print('Flightdeck',d)
    for r in rows:
        print(' %s %-14s %-22s %s'%(MARK[r['state']],r['id'],r['title'],r['artifacts']))
        if r['state']=='open':
            for p in r['problems'][:12]:print('        - '+p)
            if len(r['problems'])>12:print('        - ... %d more'%(len(r['problems'])-12))
    now=next((r for r in rows if r['state']=='open'),None)
    if not now:
        print('\nEvery gate passes. Release with: python scripts/deck.py release "%s" -o "%s"'%(d,d/'dist/talk.html'));return True
    print('\n== Current stage: %s / %s =='%(now['id'],now['title']))
    guide=ROOT/'workflows'/now['workflow']
    if guide.is_file():print(guide.read_text('utf-8-sig').strip())
    else:print('(workflow file missing: workflows/%s)'%now['workflow'])
    return False

def shot(d,cues,width,software,out=None):
    """Screenshot zero-based beat positions, with fractions for transitions."""
    from qa import launch,sync_playwright,wait_frame
    folder=out or d/'qa/shots'
    f=d/'dist/index.html';put(f,compile_deck(d))
    with sync_playwright() as pw:
        browser=launch(pw,software)
        p=browser.new_page(offline=True,viewport={'width':width,'height':width*9//16})
        errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
        p.goto(f.resolve().as_uri())
        wait_frame(p)
        names=[]
        for cue in cues:
            p.evaluate('c=>Flight.seek(c,0)',cue)
            p.evaluate("new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))")
            name='cue-%s.jpg'%('%g'%cue).replace('.','_')
            put(folder/name,p.screenshot(type='jpeg',quality=90));names.append(name)
        browser.close()
    check(not errors,'page errors: '+str(errors[:2]))
    print('\n'.join(str(folder/n) for n in names))

def frame(d,width):
    """What each beat's camera covers, how high it sits, and where the copy block eats the frame."""
    from contracts import registry
    from production import prepare
    from deck import read
    import math
    data=load(local(d,'deck.json'))
    prepare(data,lambda rel:read(local(d,rel)))
    share=registry('camera')['framing']['copy_share_of_width']
    print('%-16s %8s %8s %6s %-9s %s'%('beat','width','height','elev','renderer','notes'))
    for b in data['beats']:
        cam=b.get('cam')
        if not cam:continue
        eye=cam[:3];aim=cam[3:6];fov=cam[6]
        dist=math.dist(eye,aim)
        if dist<1e-6:continue
        half_h=dist*math.tan(math.radians(fov/2));half_w=half_h*16/9
        el=math.degrees(math.asin(max(-1,min(1,(eye[1]-aim[1])/dist))))
        anchor=b.get('anchor','left');renderer=b.get('renderer','webgl')
        notes=[]
        if renderer in ('webgl','canvas','mixed') and el<15:
            notes.append('elevation %.0f deg: text on horizontal faces will not read'%el)
        if anchor in ('left','right'):
            notes.append('%s %.1f units of the %.1f wide view are under the copy'%(anchor,2*half_w*share,2*half_w))
        elif anchor in ('diagram','corner','callouts','none'):
            notes.append('%s layout: the picture owns the frame'%anchor)
        print('%-16s %8.1f %8.1f %6.0f %-9s %s'%(b['id'],half_w*2,half_h*2,el,renderer,'; '.join(notes)))


def frames_of(d):
    folder=d/'qa'
    return sorted(p.name for p in folder.glob('*.jpg')) if folder.is_dir() else []

def calibrate(d=None):
    """Print the calibration pairs for an art reviewer, in a fixed but unlabelled order."""
    import random
    pairs=sorted(p for p in (ROOT/'gallery/golden').iterdir()
                 if (p/'frame.jpg').is_file() and (p/'twin-bad/frame.jpg').is_file())
    check(len(pairs)>=4,'the gallery needs four calibration pairs')
    rng=random.Random(7);key={}
    print('Show these four pairs to the reviewer without the folder names.')
    print('Ask which frame is stronger and why, in one sentence each.\n')
    for i,p in enumerate(pairs[:4],1):
        good,bad=p/'frame.jpg',p/'twin-bad/frame.jpg'
        flip=rng.random()<.5
        a,b=(bad,good) if flip else (good,bad)
        key[i]='B' if flip else 'A'
        print(' pair %d  A: %s\n          B: %s'%(i,a,b))
    print('\nKey (keep away from the reviewer): '+', '.join('%d=%s'%(k,v) for k,v in key.items()))
    print('Record the outcome in the review as calibrated {passed, pairs, missed}.')

def review(d,kind):
    """Scaffold a review file: the build under review, its frames, and an empty findings list."""
    from pipeline import build_sha
    name={'art':'review/art.json','subject':'review/subject.json','slice':'review/slice.json'}[kind]
    path=d/name
    check(not path.exists(),str(path)+' already exists; edit it instead of overwriting a record')
    form=dict(kind='art' if kind in ('art','slice') else 'subject',
              reviewer='', independent=False, sha256=build_sha(d) or '',
              calibrated=({'passed':False,'pairs':4,'missed':0} if kind!='subject' else {}),
              frames=frames_of(d), findings=[])
    put(path,json.dumps(form,ensure_ascii=False,indent=2).encode())
    print(path)
    print('Fill reviewer, independent and findings. Each finding: '
          '{frame, severity, category, observation, repair, stage}.')
    print('Role brief: '+str(ROOT/'agents'/({'subject':'subject-critic.md'}.get(kind,'art-critic.md'))))

BUDGET=3
def repair(d,advance=False):
    """Route open findings back to the stage they came from and keep the iteration budget."""
    from pipeline import j
    state=j(d,'production.json') or {}
    rounds=state.get('rounds',{}) if isinstance(state,dict) else {}
    found=[]
    for name in ('review/slice.json','review/art.json','review/subject.json'):
        doc=j(d,name)
        if not isinstance(doc,dict) or '__broken__' in doc:continue
        for i,f in enumerate(doc.get('findings',[])):
            if f.get('severity') in ('blocker','major') and not f.get('resolved'):
                found.append((name+'#'+str(i),f))
    if not found:
        print('No open blocker or major findings.');return True
    order={'brief':0,'knowledge':1,'story':2,'art':3,'storyboard':4,'assets':5,'production':6,'qa':7}
    found.sort(key=lambda kv:order.get(kv[1].get('stage','production'),9))
    stuck=[]
    print('Open findings, repaired in the stage they come from:\n')
    for key,f in found:
        n=rounds.get(key,0)+(1 if advance else 0)
        if advance:rounds[key]=n
        flag=' <- budget spent, escalate to the user' if n>=BUDGET else ''
        print(' [%s] %s round %d/%d%s'%(f.get('stage','production'),f['severity'],n,BUDGET,flag))
        print('     %s'%f['observation'])
        print('     repair: %s  (%s)'%(f['repair'],f.get('frame','')))
        if n>=BUDGET:stuck.append(f)
    if advance:
        put(d/'production.json',json.dumps(dict(state,rounds=rounds),ensure_ascii=False,indent=2).encode())
    if stuck:
        print('\n%d finding(s) have spent the budget. Stop repairing and put the choice to the user'
              ' with a concrete question.'%len(stuck))
    return False


def doctor():
    """What this machine can actually verify, and what it cannot."""
    import importlib,platform
    ok=True
    print('Flightdeck',ROOT)
    print(' python           %s'%platform.python_version(),'(3.10+ needed)' if sys.version_info<(3,10) else '')
    if sys.version_info<(3,10):ok=False
    for mod,what in (('playwright','browser QA, style frames, screenshots'),('PIL','frame measurement and contrast')):
        try:
            importlib.import_module(mod);print(' %-16s present   %s'%(mod,what))
        except ImportError:
            ok=False;print(' %-16s MISSING   %s'%(mod,what))
    if ok:
        from playwright.sync_api import Error
        from qa import executable,launch,sync_playwright
        try:
            with sync_playwright() as pw:
                browser = launch(pw)
                print(' browser          %s (%s)'%(browser.version,executable() or 'Playwright Chromium'))
                browser.close()
        except Error as exc:
            ok = False
            print(' browser          UNAVAILABLE   %s'%str(exc).splitlines()[0])
    print(' examples         %s'%', '.join(sorted(p.name for p in (ROOT/'assets/examples').iterdir() if p.is_dir())))
    print(' gallery          %d golden, %d anti-patterns'%(
        len([p for p in (ROOT/'gallery/golden').iterdir() if p.is_dir()]),
        len([p for p in (ROOT/'gallery/anti-patterns').iterdir() if p.is_dir()])))
    if ok:
        print('\nBrowser QA dependencies are present. Run a rehearsal to check rendering.')
    else:
        print('\nAuthoring, validating and building still work with the standard library alone.')
        print('For browser QA: python -m pip install -r requirements-qa.txt')
        print('Then install Chromium: python -m playwright install chromium')
    return ok

def start(title,genre,depth,lang,where=None):
    """Create a presentation folder with its full artifact layout and a filled brief skeleton."""
    from contracts import registry
    check(genre in registry('genres'),'unknown genre; see library/genres.json')
    check(depth in registry('depth'),'unknown depth; see library/depth.json')
    slug=slugify(title)
    root=Path(where or 'presentations')/slug
    check(not root.exists(),'%s already exists'%root)
    scaffold(root,title,genre,depth,lang)
    print(root.resolve())
    print('Next: python scripts/studio.py status "%s"'%root)
    return root

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('task',choices=['doctor','start','status','shot','frame','looks','rehearse','board','calibrate','review','repair'])
    ap.add_argument('project',type=Path,nargs='?',default=Path('.'))
    ap.add_argument('--width',type=int,default=1280)
    ap.add_argument('--index',type=int,default=0)
    ap.add_argument('--software',action='store_true')
    ap.add_argument('--cue',type=float,nargs='+',default=[0],help='zero-based beat positions, e.g. 1.5 for a mid-transition frame')
    ap.add_argument('--all',action='store_true',help='evaluate every gate, not only up to the first open one')
    ap.add_argument('--kind',choices=['art','subject','slice'],default='art')
    ap.add_argument('--advance',action='store_true',help='record one repair round against the budget')
    ap.add_argument('--title');ap.add_argument('--genre');ap.add_argument('--depth');ap.add_argument('--lang',default='en')
    ap.add_argument('--into',help='parent folder for a new presentation (default: presentations/)')
    a=ap.parse_args()
    if a.task=='doctor':raise SystemExit(0 if doctor() else 1)
    elif a.task=='start':start(a.title or str(a.project),a.genre,a.depth,a.lang,a.into)
    elif a.task=='status':raise SystemExit(0 if status(a.project,a.all) else 1)
    elif a.task=='shot':shot(a.project,a.cue,a.width,a.software)
    elif a.task=='frame':frame(a.project,a.width)
    elif a.task=='calibrate':calibrate()
    elif a.task=='review':review(a.project,a.kind)
    elif a.task=='repair':raise SystemExit(0 if repair(a.project,a.advance) else 1)
    elif a.task=='looks':looks(a.project,a.index,a.width,a.software)
    elif a.task=='board':board(a.project,a.project/'qa')
    elif not rehearse(a.project,a.width,a.software):raise SystemExit(1)
