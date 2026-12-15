"""Compile a trusted, local Flightdeck project. Only the builder uses Python."""
import argparse,base64,hashlib,html,json,math,os,re,shutil,struct,sys,tempfile
from pathlib import Path
from production import prepare, EDITS

ROOT=Path(__file__).resolve().parents[1]
A=ROOT/'assets'
V=A/'vendor'
MIME={'.png':'image/png','.jpg':'image/jpeg','.jpeg':'image/jpeg','.webp':'image/webp',
      '.glb':'model/gltf-binary','.mp3':'audio/mpeg','.wav':'audio/wav','.ogg':'audio/ogg','.woff2':'font/woff2'}
ID=r'[a-z][a-z0-9-]{0,62}'
def check(ok,message):
    if not ok: raise ValueError(message)
def read(p):
    return p.read_text(encoding='utf-8-sig')
def load(p):
    return json.loads(read(p))
def digest(data):
    return hashlib.sha256(data).hexdigest()
def put(path,data):
    path.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as t:
        temp=Path(t.name)
        t.write(data)
    try: os.replace(temp,path)
    finally: temp.unlink(missing_ok=True)
def local(d,rel):
    check(isinstance(rel,str) and rel and not re.search(r'(^/|\\|:|(^|/)\.\.(/|$))',rel),'unsafe path '+str(rel))
    p=(d/rel).resolve()
    check(p.is_relative_to(d.resolve()) and p.is_file(),'missing or outside project '+rel)
    return p
def fields(obj,names,where):
    check(isinstance(obj,dict),where+' must be an object')
    for k in names.split():
        check(isinstance(obj.get(k),str) and obj[k].strip(),where+' needs '+k)
def number(v):
    return type(v) in (int,float) and math.isfinite(v)
def vector(v,n):
    return isinstance(v,list) and len(v)==n and all(map(number,v))
def camera(v,where):
    check(vector(v,8) and 5<=v[6]<=115 and math.dist(v[:3],v[3:6])>1e-5,where+' invalid camera [x,y,z, tx,ty,tz, fov,roll]')
def uri(data,mime):
    return 'data:'+mime+';base64,'+base64.b64encode(data).decode()
def asset(d,item):
    fields(item,'file rights','asset')
    p=local(d,item['file']);ext=p.suffix.lower()
    check(ext in MIME,'unsupported asset '+p.name)
    data=p.read_bytes()
    check(data,'empty asset '+p.name)
    if ext=='.glb':
        magic,ver,size,n,kind=struct.unpack('<4sIII4s',data[:20])
        check(magic==b'glTF' and ver==2 and size==len(data) and kind==b'JSON','expected GLB v2')
        doc=json.loads(data[20:20+n])
        check(not any('uri' in u for k in ('images','buffers') for u in doc.get(k,[])),'GLB must use embedded bufferViews')
        check(not set(doc.get('extensionsRequired',[])) & {'KHR_draco_mesh_compression','EXT_meshopt_compression','KHR_texture_basisu'},'export uncompressed GLB with PNG/JPEG')
    return uri(data,MIME[ext])
def compile_deck(d,variant=None,partial=False):
    deck=load(local(d,'deck.json')) if variant is None else variant; fields(deck,'title lang','deck')
    check(re.fullmatch(r'[a-z]{2,3}(-[A-Za-z]{2,4})?',deck['lang']),'invalid lang')
    assets=deck.get('assets',{})
    check(isinstance(assets,dict) and all(re.fullmatch(ID,k) for k in assets),'invalid asset names')
    media={k:asset(d,v) for k,v in assets.items()}
    beats=deck.get('beats')
    check(isinstance(beats,list) and beats,'beats must be a nonempty list')
    prepare(deck,lambda rel:read(local(d,rel)))
    seen=set()
    for i,b in enumerate(beats):
        w='beat '+str(i+1)
        fields(b,'id scene title notes source action focus',w)
        w+=' '+b['id']
        check(re.fullmatch(ID,b['id']) and b['id'] not in seen,w+' invalid or duplicate id')
        seen.add(b['id'])
        check(b['title'].count('*')%2==0,w+' unmatched emphasis')
        check(all(isinstance(b.get(k,''),str) for k in ('tag','sub')),w+' invalid copy')
        check(b.get('anchor','left') in ['left','center','right','top','bottom','diagram','corner','callouts','none'],w+' invalid anchor')
        check(b.get('renderer','webgl') in ['webgl','canvas','svg','dom','mixed'],w+' invalid renderer')
        check(b.get('edit','fly') in EDITS,w+' invalid edit')
        camera(b.get('cam'),w)
        check(isinstance(b.get('via',[]),list),w+' invalid via')
        for v in b.get('via',[]): camera(v,w)
        check(not b.get('via') or (i>0 and b.get('edit','fly')=='fly'),w+' via needs a flight')
        win=b.get('window',[0,1])
        check(vector(win,2) and 0<=win[0]<win[1]<=1,w+' window must increase within 0..1')
        for k,a,z,default in [('ms',1,120000,None),('hold',100,600000,3400),('hz',30,4000,220)]:
            v=b.get(k,default);check(number(v) and a<=v<=z,w+' invalid '+k)
        if 'audio' in b:check(media.get(b['audio'],'').startswith('data:audio/'),w+' unknown audio')
    show=read(local(d,'show.js'));style=read(local(d,'style.css'))
    if deck.get('series'):
        from series import validate
        plan=validate(d,deck)
        modules=[]
        for s in plan['stages']:
            if partial and not (d/s['file']).is_file():continue
            modules.append(json.dumps(s['id'])+': (\n'+read(local(d,s['file']))+'\n)')
        show=read(A/'sequence.js')+'\nconst locationFactories={'+',\n'.join(modules)+'};\n'+show
    check('createShow' in show and not re.search(r'</?script\b|<!--',show,re.I),'invalid show.js or unsafe script delimiter')
    check(not re.search(r'</style|@import|url\s*\(',style,re.I),'use assets, no CSS URLs or imports')
    check(not re.search(r'\b(?:fetch|import|require)\s*\(|^\s*import\s|https?://(?!www.w3.org/)',show,re.M),'author local show.js without imports or remote calls')
    fonts=''
    for family,name,weight,face in [('Flight','Manrope600',600,'normal'),('Flight','Manrope800',800,'normal'),('Fillet','Literata600i',600,'italic')]:
        fonts+="@font-face{font-family:%s;font-style:%s;font-weight:%d;src:url(%s) format('woff2')}\n"%(family,face,weight,uri((V/(name+'.woff2')).read_bytes(),'font/woff2'))
    notices = [read(ROOT/'LICENSE')]
    notices.extend(read(f) for f in sorted(V.glob('*.txt')))
    notices.extend(k+' — '+v['rights'] for k,v in assets.items())
    legal = '\n'.join(notices)
    data=json.dumps(dict(deck,assets=media),allow_nan=False,ensure_ascii=False,sort_keys=True,separators=(',',':')).replace('<',r'\u003c')
    kit='\n'.join(read(A/f) for f in ['workshop.js','traffic.js','charts.js','optics.js','scene2d.js']) if 'production' in deck else ''
    mapping=dict(KIT=kit,TITLE=html.escape(deck['title']),LANG=deck['lang'],FONTS=fonts,JSON=data,STYLE=style,
                 LICENSES=legal.replace('<',r'\u003c'),THREE=read(V/'three.js'),SHOW=show,CLOCK=read(A/'clock.js'),PLAYER=read(A/'player.js'))
    return re.sub(r'@([A-Z]+)@',lambda m:mapping[m[1]],read(A/'stage.html')).encode()
def approve(d,data):
    plan=load(local(d,'direction.json'))
    fields(plan,'audience question takeaway reference pivot palette continuity choice prototype','direction')
    check(len(plan['directions'])>=3,'compare three style frames')
    for variant in plan['directions']:
        fields(variant,'frame observation','direction variant')
        check(local(d,variant['frame']).stat().st_size>0,'empty frame')
    check(len({digest(local(d,v['frame']).read_bytes()) for v in plan['directions']})>=3,'need three distinct frames')
    qa=load(local(d,'qa/report.json'));review=load(local(d,'review.json'))
    check(qa['sha256']==review['sha256']==digest(data),'stale QA or visual review, rebuild and review this version')
    beats=load(d/'deck.json')['beats']
    check(qa['ok'] is True and qa['count']==len(beats),'technical QA incomplete')
    if (d/'qa/first-pass.json').exists():
        first=load(local(d,'qa/first-pass.json'))
        shots=first.get('shots',[])
        check(first.get('sha256')==qa['sha256'] and first.get('ok') is True and
              [shot['id'] for shot in shots]==[b['id'] for b in beats] and all(shot.get('landed') is True for shot in shots),
              'stale or incomplete autoplay, rerun qa.py --first-pass')
    expected={'%03d-%02d.jpg'%(i//4+1,(i%4)*25) for i in range(4*qa['count']-3)}
    check(qa.get('live') is True and not qa['errors'] and not qa['external'] and set(qa['frames'])==expected,
          'run qa.py --live for the entire deck before release')
    if 'production' in load(d/'deck.json'):
        check('performance' in qa and len(qa['flights'])==2*(qa['count']-1),'missing performance pass')
        prod=load(d/'deck.json')['production']
        if prod.get('readability'):
            for b in load(d/'deck.json')['beats']:
                for t in (['0','1.7'] if prod.get('ambient') else ['0']):
                    areas=qa.get('contrast',{}).get(b['id']+'@'+t,[])
                    check(all(any(a['name']==key for a in areas) for key in ('tag','sub') if b.get(key,'').strip()),'missing visible copy '+b['id'])
                    check(any(a['name']=='title' for a in areas) and all(number(a['p05']) and a['p05']>=(3 if a['name']=='title' else 4.5) for a in areas),'missing or failed contrast '+b['id'])
        if (d/'limits.json').exists():
            check(qa['limits']==load(local(d,'limits.json')),'changed performance budget')
    for name,h in qa['frames'].items():
        check(digest(local(d,'qa/'+name).read_bytes())==h,'changed QA frame '+name)
    fields(review,'reviewer decision observation revision','review')
    check(review['decision']=='pass' and not review['blockers'],'visual blockers open')
    check(isinstance(review['evidence'],list) and len(set(review['evidence']))>=min(2,len(expected)) and all(k in qa['frames'] for k in review['evidence']),'cite QA frames')
    if load(d/'deck.json').get('series'):
        from series import approve_series
        approve_series(d,qa)
    return review['reviewer']
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command',choices=['new','check','build','release'])
    parser.add_argument('project',type=Path)
    parser.add_argument('-o','--output',type=Path)
    examples=sorted(p.name for p in (A/'examples').iterdir() if p.is_dir()) if (A/'examples').is_dir() else []
    parser.add_argument('--example',choices=examples or None,help='start from a working example: '+(', '.join(examples) or 'none installed'))
    args=parser.parse_args(); d=args.project.resolve()
    if args.command=='new':
        check(not d.exists(),'choose a new directory')
        if args.example:
            check((A/'examples'/args.example/'deck.json').is_file(),
                  'optional example is unavailable in this skill checkout')
        shutil.copytree(A/'starter',d)
        if args.example:
            shutil.copytree(A/'examples'/args.example,d,dirs_exist_ok=True,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
        try:
            from scaffold import scaffold
            title=load(d/'deck.json').get('title',d.name) if (d/'deck.json').is_file() else d.name
            lang=load(d/'deck.json').get('lang','en') if (d/'deck.json').is_file() else 'en'
            scaffold(d,title,lang=lang)
        except (OSError,ValueError,KeyError):pass
        print(d);return
    check(not args.example,'--example is for new projects')
    data=compile_deck(d)
    if args.command=='release':print('Review:',approve(d,data))
    if args.command!='check':
        path=args.output or d/'dist'/'index.html'
        check(path.suffix.lower()=='.html','use .html')
        put(path,data);print(path.resolve())
    print(len(data),'bytes | sha256',digest(data))
if __name__=='__main__':
    try:main()
    except (OSError,ValueError,KeyError,TypeError,struct.error,OverflowError) as e:sys.exit('flightdeck: '+str(e))
