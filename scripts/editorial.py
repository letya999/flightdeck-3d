"""Read the story before building it. Compare the same decisions with verified shots."""
import json,base64
from pathlib import Path
from copy import deepcopy
from html import escape as esc
from deck import check,fields,load,local,read,put,digest
from production import prepare

def acts(deck,plan):
    guide=plan['editorial']
    fields(guide,'subject','editorial')
    blocks=guide.get('acts')
    check(isinstance(blocks,list) and blocks,'empty story')
    ids=[b['id'] for b in deck['beats']]
    for a in blocks:
        fields(a,'start question answer proof','act')
        check(a['start'] in ids and a['proof'] in ids,'unknown act start or proof')
    marks=[ids.index(a['start']) for a in blocks]+[len(ids)]
    groups=list(zip(marks,marks[1:],blocks))
    check(marks[0]==0 and all(i<=ids.index(a['proof'])<j for i,j,a in groups),'order acts from first beat and give each its own evidence')
    for b in deck['beats']:
        check(b['action'].strip().casefold()!=b['result'].strip().casefold(),'state the outcome at '+b['id'])
    return groups

def resolve(d,deck):
    v=deepcopy(deck)
    prepare(v,lambda rel:read(local(d,rel)))
    return v

def signature(d,deck,plan):
    v=resolve(d,deck)
    return digest(json.dumps([v['story'],v['beats'],v.get('metrics'),plan['thesis'],plan['audience'],plan['style'],plan['stages'],plan['editorial']],sort_keys=True).encode())

def approve(d,deck,plan):
    v=load(local(d,'edit-review.json'))
    fields(v,'reviewer reading proof transition revision limitation','edit-review')
    check(v.get('cut')==signature(d,deck,plan),'read the revised draft again')
    check(v.get('decision')=='pass' and v.get('blockers')==[],'unresolved editorial review')

def generate(d,deck,plan,qa=None,notes=None):
    review=dict(cut=signature(d,deck,plan),reviewer='',reading='',proof='',transition='',revision='',limitation='',decision='revise',blockers=['read the draft'])
    put(d/'edit-pending.json',json.dumps(review,indent=2).encode())
    deck=resolve(d,deck)
    rows=deck['beats'];joins={s['ids'][0]:s for s in plan['stages']}
    ru=deck['lang'].startswith('ru')
    def tr(x,y):return x if ru else y
    def image(i,phase=0):
        name='%03d-%02d.jpg'%(i+1,phase)
        data=local(d,'qa/'+name).read_bytes()
        check(digest(data)==qa['frames'][name],'stale frame '+name)
        return '<img loading="lazy" alt="'+name+'" src="data:image/jpeg;base64,'+base64.b64encode(data).decode()+'">'
    template=read(Path(__file__).parent.parent/'assets/director.html')
    out=['<h1>'+esc(deck['title'])+'</h1><p>'+esc(deck['story']['question'])+'</p><details><summary>'+tr('Замысел и визуальные правила','Intent and visual rules')+'</summary>']
    for v in [plan['audience'],plan['thesis'],plan['editorial']['subject'],*plan['style'].values()]:out.append('<p>'+esc(v)+'</p>')
    out.append('</details><nav>')
    modes=[('cut','Тезисы','Headlines'),('voice','Речь','Narration'),('plan','Замысел','Direction')]
    if qa:modes+=[('light','Все кадры','Contact sheet'),('frames','Стыки и проверка','Continuity')]
    for mode,label,en in modes:out.append('<button data-id="'+mode+'">'+tr(label,en)+'</button>')
    out.append('</nav>')
    for start,end,act in acts(deck,plan):
        proof=next(i for i in range(start,end) if rows[i]['id']==act['proof'])
        out.append('<section><small>%02d — %02d</small><h2>'%(start+1,end)+esc(act['question'])+'</h2><p class="response">'+esc(act['answer'])+'　<a href="#b'+str(proof)+'">'+tr('Проверить','Evidence')+' ↗ %02d</a></p><div class="flow">'%(proof+1))
        for i in range(start,end):
            b=rows[i];sid=b['id'];stage=joins.get(sid)
            out.append('<article id="b'+str(i)+'">')
            if qa:
                trip='<div class="strip">'+''.join(image(i-1,k) for k in (25,50,75))+'</div>' if i else ''
                areas=sum([qa.get('contrast',{}).get(sid+'@'+t,[]) for t in ('0','1.7')],[])
                value=min((a['p05'] for a in areas if a['p05'] is not None),default=None)
                note=tr('Контраст текста','Text contrast')+'　'+str(value)+' ∶ 1  ·  P05' if value else ''
                out.append('<figure>'+image(i)+trip+'<figcaption>'+note+'</figcaption></figure>')
            out.append('<div><small>%02d　'%(i+1)+esc(b.get('tag',b['scene']))+'</small>')
            if stage:out.append('<div class="join">'+esc(stage['join'])+'</div>')
            out.append('<div class="public"><h3>'+esc(b['title'].replace('*',''))+'</h3><p>'+esc(b.get('sub',''))+'</p></div><p class="spoken">'+esc(b['notes'])+'</p>')
            out.append('<div class="direction"><p>'+esc(b['result'])+'</p><aside>'+esc(b['action'])+' '+esc(b['framing'])+'</aside>')
            out.append('<p class="small">'+esc(b.get('edit','fly') if i else '—')+'　'+str(b['ms'] if i else 0)+' ms　·　'+tr('чтение ','hold ')+str(b.get('hold',3400))+' ms</p>')
            if notes and sid in notes:out.append('<p>'+esc(notes[sid].get('observation',''))+'</p>')
            out.append('<details><summary>'+tr('Проверка тезиса','Claim check')+'</summary><p>'+esc(b['source'])+'</p></details></div></div></article>')
        out.append('</div></section>')
    put(d/('direction.html' if qa else 'draft.html'),template.replace('@MODE@','light' if qa else 'cut').replace('@CONTENT@',''.join(out)).encode())

