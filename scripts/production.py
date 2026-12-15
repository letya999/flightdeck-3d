"""Resolve reusable camera poses, story evidence, numerical copy and drawing contracts."""
import csv,io,json,math,re
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

LIB=json.loads((Path(__file__).resolve().parents[1]/'assets/library.json').read_text('utf8'))
ROLES='ground ink body accent good gold paper trim base'.split()
CHARTS={'bars','line','slope','funnel','split','waterfall','dot','ring','histogram'}
EDITS={'fly','cut','dip','iris','wipe','shutter','flare','dissolve','sweep'}
def need(ok,text):
    if not ok:raise ValueError(text)
def finite(x):return type(x) in (int,float) and math.isfinite(x)
def vec(v,n):return isinstance(v,list) and len(v)==n and all(map(finite,v))
def string(v):return isinstance(v,str) and v.strip()
def pose(shot):
    need(isinstance(shot,dict) and shot.get('view') in LIB['views'],'shot.view not in library')
    need(not set(shot)-{'view','at','az','el','distance','lens','roll','shift','fit','margin'},'unknown shot property')
    az,el,d,f,r=LIB['views'][shot['view']]
    az,el,d,f,r=[shot.get(k,v) for k,v in zip(('az','el','distance','lens','roll'),(az,el,d,f,r))]
    if 'fit' in shot:
        r=shot['fit'];margin=shot.get('margin',1.18)
        need(finite(r) and r>0 and finite(margin) and margin>=1,'fit needs a positive radius and margin >= 1')
        d=r/math.sin(math.radians(f/2))*margin
    target=shot.get('at',[0,1,0]);shift=shot.get('shift',[0,0])
    need(vec(target,3) and vec(shift,2) and all(map(finite,[az,el,d,f,r])) and 0<d<1500 and abs(el)<90 and 5<=f<=115,'invalid camera pose')
    a=math.radians(az);e=math.radians(el);sa,ca,se,ce=math.sin(a),math.cos(a),math.sin(e),math.cos(e)
    u,v=shift
    x,y,z=[c+offset for c,offset in zip(target,[u*ca-v*se*sa,v*ce,-u*sa-v*se*ca])]
    return [x+d*sa*ce,y+d*se,z+d*ca*ce,x,y,z,f,r]

def metric(m,file_text):
    need(isinstance(m,dict) and all(string(m.get(k)) for k in ('name','definition','period','source','unit')),'metric needs name, definition, period, source, unit')
    if 'csv' in m:
        need('values' not in m and 'labels' not in m,'choose csv or inline')
        rows=list(csv.DictReader(io.StringIO(file_text(m.pop('csv')))))
        m['labels']=[r['label'] for r in rows]
        m['values']=[float(r['value']) for r in rows]
    labels=m.get('labels');vals=m.get('values')
    need(isinstance(vals,list) and 1<=len(vals)<=1000 and all(finite(x) and abs(x)<=1e14 for x in vals),'bad values')
    need(isinstance(labels,list) and len(labels)==len(vals) and all(string(k) for k in labels) and len(set(labels))==len(labels),'labels must match and be distinct')
    n=m.setdefault('digits',0)
    need(type(n)==int and 0<=n<=4,'digits 0..4')
    if m['unit']=='%':need(all(0<=v<=100 for v in vals),'percentage levels must be 0..100')
    if 'threshold' in m:need(finite(m['threshold']),'metric threshold must be numeric')
    return m

def fmt(m,op,ru):
    vals=[Decimal(str(v)) for v in m['values']]
    a,b=vals[0],vals[-1];unit=m['unit'];places=m['digits']
    if op=='relative':
        need(a>0,'relative change needs positive baseline')
        n=100*(b-a)/a;unit='%';places=max(1,places)
    elif op=='delta':
        n=b-a
        if unit=='%':unit='п. п.' if ru else 'pp'
    elif op=='threshold' and 'threshold' in m:n=Decimal(str(m['threshold']))
    elif op=='first':n=a
    elif op=='last':n=b
    elif op=='sum':
        need(unit!='%','do not sum rates');n=sum(vals)
    elif re.fullmatch(r'v[0-9]+',op) and int(op[1:])<len(vals):n=vals[int(op[1:])]
    else:raise ValueError('unknown metric expression '+op)
    n=n.quantize(Decimal(1).scaleb(-places),rounding=ROUND_HALF_UP)
    value=f'{abs(n):,.{places}f}'
    if ru:value=value.replace(',','\u202f').replace('.',',')
    return ('−' if n<0 else '+' if n>0 and op in ('relative','delta') else '')+value+('' if unit=='%' else '\u00a0')+unit

def chart(c,metrics):
    need(isinstance(c,dict) and c.get('kind') in CHARTS and c.get('metric') in metrics,'chart kind or metric invalid')
    PLACE={'right':[860,175,700,560],'left':[40,175,700,560],'bottom-right':[860,400,700,420],
           'bottom':[200,470,1200,380],'full':[150,150,1300,620],'top-right':[860,90,700,420]}
    if 'place' in c:
        need(c['place'] in PLACE and 'box' not in c,'place must be one of %s, and not combined with box'%', '.join(sorted(PLACE)))
        c['box']=list(PLACE[c.pop('place')])
    box=c.setdefault('box',[720,175,790,560])
    need(vec(box,4) and min(box)>=0 and box[0]+box[2]<=1600 and box[1]+box[3]<=900 and box[2]>=470 and box[3]>=300,'invalid chart box')
    kind=c['kind'];m=metrics[c['metric']];v=m['values']
    if kind in ('bars','split','ring','funnel'):need(min(v)>=0 and max(v)>0,'non-negative data required')
    if kind=='ring':need(len(v)==1 and m['unit']=='%','ring requires one percentage')
    if kind=='split':need(2<=len(v)<=6 and (m['unit']!='%' or abs(sum(v)-100)<.001),'split needs parts of a whole')
    if kind=='slope':need(len(v)==2,'slope requires two values')
    if kind=='funnel':need(all(x>=y for x,y in zip(v,v[1:])),'funnel must decrease')
    if kind=='line':need(len(v)>1,'line needs two or more observations')
    if kind not in ('line','histogram'):need(len(v)<=9,'use fewer categories or a line')
    if kind=='histogram':need(len(v)>=4,'a histogram needs enough bins to show a shape')
    if kind in ('dot','bars','funnel'):need(len(v)*44+130<=box[3],'increase box height or reduce categories')
    if 'limit' in c:need(finite(c['limit']) and c['limit']>=max(v) and c['limit']>0 and kind in ('line','bars','dot','slope'),'axis limit would mislead')
    if 'threshold' in m and kind in ('bars','dot'):
        need(c.get('threshold',m['threshold'])==m['threshold'],'conflicting thresholds')
        c['threshold']=m['threshold']
    if 'threshold' in c:need(finite(c['threshold']) and kind in ('bars','dot') and min(0,min(v))<=c['threshold']<=c.get('limit',max(v)),'threshold outside chart')
    if 'highlight' in c:
        hl=c['highlight']
        need((type(hl)==int and 0<=hl<len(v)) or (isinstance(hl,str) and hl in m['labels']),'highlight names no row')
    if 'reveal' in c:need(type(c['reveal'])==int and 0<c['reveal']<=len(v) and kind in ('bars','line','dot','funnel'),'bad reveal')
def prepare(deck,file_text):
    prod=deck.get('production')
    need(prod is not None or not any('shot' in b or 'chart' in b for b in deck['beats']) and not deck.get('metrics'),'add production object to use kit')
    if prod is None:return
    need(isinstance(prod,dict),'invalid production')
    need(isinstance(prod.get('ambient',False),bool),'ambient must be boolean')
    need(isinstance(prod.get('preload',False),bool),'preload must be boolean')
    need(isinstance(prod.get('readability',False),bool),'readability must be boolean')
    for key,default,items in [('palette','linen',LIB['palettes']),('light','softbox',LIB['lights']),('quality','balanced',['draft','balanced','cinema'])]:
        need(prod.setdefault(key,default) in items,'unknown '+key)
    colors=prod.get('colors',{})
    need(isinstance(colors,dict) and all(k in ROLES and isinstance(v,str) and re.fullmatch('[0-9A-Fa-f]{6}',v) for k,v in colors.items()),'use six hex digits and known palette roles')
    prod['tokens']=dict(zip(ROLES,LIB['palettes'][prod['palette']]))|colors
    prod['rig']=LIB['lights'][prod['light']]
    metrics=deck.setdefault('metrics',{})
    need(isinstance(metrics,dict),'metrics must be a map')
    for k,v in metrics.items():
        need(re.fullmatch('[a-z][a-z0-9-]*',k),'bad metric ID')
        metric(v,file_text)
    for i,b in enumerate(deck['beats']):
        if 'shot' in b:
            need('cam' not in b,'choose shot or cam');b['cam']=pose(b['shot'])
        if 'via' in b:b['via']=[pose(v) if isinstance(v,dict) else v for v in b['via']]
        need(b.get('ease','smooth') in ('smooth','quint','in','out','linear','sine'),'unknown ease')
        need(b.get('move','rail') in ('rail','orbit','dolly','crane','truck','bow','rush'),'unknown move')
        if b.get('move','rail')!='rail':
            need(i>0 and b.get('edit','fly')=='fly' and not b.get('via'),'motion needs uncut incoming segment without via')
        used=set()
        if 'chart' in b:
            chart(b['chart'],metrics);used.add(b['chart']['metric'])
        def insert(hit):
            k,op=hit.groups()
            need(k in metrics,'no such metric '+k);used.add(k)
            return fmt(metrics[k],op,deck['lang'].startswith('ru'))
        for key in ('title','sub','tag','notes','because','result','action','focus'):
            if isinstance(b.get(key),str):
                b[key]=re.sub(r'\{\{([a-z0-9-]+)\.(\w+)\}\}',insert,b[key])
                need('{{' not in b[key], 'unresolved value')
        if used:
            refs=[' · '.join(metrics[k][a] for a in ('name','period','definition','source')) for k in sorted(used)]
            b['source']='\n'.join(([b['source']] if b.get('source') else [])+refs)
        if 'story' in deck:
            need(all(string(b.get(k)) for k in ['because','result']),'each story beat needs because and result')
    if 'story' in deck:
        need(isinstance(deck['story'],dict) and all(string(deck['story'].get(k)) for k in ('question','mechanism','tradeoff','decision')),'story needs question, mechanism, tradeoff, decision')
