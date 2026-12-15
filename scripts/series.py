"""Plan, preview and review a presentation with authored locations."""
from pathlib import Path
from deck import check,read,local,load,put,digest,fields,ID,compile_deck
from html import escape as esc
import argparse,re,json

def save(f,x):
    put(f,json.dumps(x,ensure_ascii=False,indent=2).encode())

def validate(d,deck):
    plan=load(local(d,'plan.json'))
    fields(plan,'audience thesis reference prototype','plan')
    fields(plan['style'],'palette materials type motion motif','style')
    check(deck.get('story') and deck.get('production') and deck.get('series') is True,'series needs series=true, story and production')
    seen=set();n=0;prior=None
    for s in plan['stages']:
        fields(s,'id name place purpose props motion join from to file','location')
        key=s['id']
        check(re.fullmatch(ID,key) and key not in seen and s['file']=='scenes/'+key+'.js','invalid location or module '+key)
        check(prior is None or prior==s['from'],'broken handoff into '+key)
        prior=s['to'];seen.add(key)
        check(isinstance(s.get('ids'),list) and s['ids'],'empty location '+key)
        for j,id_ in enumerate(s['ids']):
            check(n<len(deck['beats']),'too many planned beats')
            b=deck['beats'][n]
            fields(b,'id scene title notes because action result framing focus source',str(n+1))
            check((b['scene'],b['id'])==(key,id_),'plan/score mismatch at '+str(n+1))
            check(b['because']==(s['from'] if not j else deck['beats'][n-1]['result']),'broken causal link at '+id_)
            n+=1
        check(b['result']==s['to'],'wrong exit for '+key)
    check(n==len(deck['beats']) and len({b['id'] for b in deck['beats']})==n,'incomplete or duplicate storyboard')
    check(plan['prototype'] in seen,'missing prototype')
    if 'editorial' in plan:
        import editorial
        editorial.acts(deck,plan)
        check(deck['production'].get('readability') is True,'enable production.readability for editorial review')
    return plan

def fingerprint(d,stage):
    return digest(local(d,stage['file']).read_bytes())

def board(d,deck,plan):
    qa=load(d/'qa/report.json') if (d/'qa/report.json').exists() else None
    fresh=qa and qa.get('ok') and all((d/s['file']).is_file() for s in plan['stages']) and qa['sha256']==digest(compile_deck(d))
    notes=load(d/'checks.json') if fresh and (d/'checks.json').exists() else {}
    beats=deck['beats']
    out=['<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width"><title>'+esc(deck['title'])+'</title>',
    '<style>body{background:#10151e;color:#ede9df;font:17px/1.5 system-ui;margin:5vw}header{max-width:900px}h1{font:italic 68px Georgia;margin:0}h2{font:36px Georgia;color:#fac684;margin:2em 0 0}article{border-top:1px solid #394352;display:grid;grid-template-columns:1.2fr 1fr;gap:4vw;padding:2vw 0}img{width:100%;display:block}b,small,a{color:#efc489}summary{cursor:pointer}aside{color:#b4c8d3}h3{font-size:26px;line-height:1.1;margin:.45em 0}p{max-width:82ch}nav{display:flex;gap:1em;flex-wrap:wrap}@media(max-width:740px){article{display:block}h1{font-size:42px}}</style>',
    '<header><h1>'+esc(deck['title'])+'</h1><p>'+esc(plan['thesis'])+'</p><aside>'+esc(' · '.join(plan['style'].values()))+'</aside></header><nav>']
    for s in plan['stages']:out.append('<a href="#'+s['id']+'">'+esc(s['name'])+'</a>')
    out.append('</nav>')
    n=0
    for s in plan['stages']:
        out.append('<h2 id="'+s['id']+'">'+esc(s['place'])+'</h2><p>'+esc(s['purpose'])+'<br>'+esc(s['join'])+'</p><aside>'+esc(s['from']+' → '+s['to'])+'</aside>')
        for id_ in s['ids']:
            b=beats[n];q=notes.get(id_,{})
            if q and q.get('signature')!=stamp(d,deck,plan,qa,n):q={}
            image='<img src="qa/%03d-00.jpg">'%(n+1) if fresh else ''
            trip=''.join('<img style="display:inline-block;width:33%%" src="qa/%03d-%02d.jpg">'%(n,i) for i in [25,50,75]) if n and fresh else ''
            out.append('<article><div>'+image+trip+'</div><div><small>%02d / %02d · '%(n+1,len(beats))+esc(b.get('edit','fly'))+' · '+str(b['ms'])+' ms</small><h3>'+esc(b['title'].replace('*',''))+'</h3><p>'+esc(b['notes'])+'</p><b>'+esc(b['action'])+'</b><p>'+esc(b['framing'])+'</p><aside>'+esc(q.get('observation',''))+'</aside></div></article>')
            n+=1
    put(d/'storyboard.html','\n'.join(out).encode())

def preview(d,deck,plan,ids,width):
    from qa import launch,sync_playwright,wait_frame
    beats=deck['beats']; order=[b['id'] for b in beats]
    check(set(ids)<=set(order),'unknown beat')
    html=compile_deck(d,partial=True)
    out=d/'preview';path=out/'index.html';put(path,html)
    ready={s['id'] for s in plan['stages'] if (d/s['file']).is_file()}
    check(beats[order.index(ids[0])]['scene'] in ready,'write the selected module first')
    with sync_playwright() as pw:
        browser=launch(pw)
        p=browser.new_page(offline=True,viewport={'width':width,'height':width*9//16})
        errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
        p.on('console',lambda m:errors.append(m.text[:260]) if m.type=='error' else None)
        p.goto(path.resolve().as_uri()+'#'+ids[0])
        wait_frame(p)
        targets=set()
        for key in ids:
            i=order.index(key)
            targets.add(float(i))
            for j in [i-1,i]:
                if 0<=j<len(beats)-1 and {beats[j]['scene'],beats[j+1]['scene']}<=ready:
                    targets.update(j+k/4 for k in range(5))
        for x in sorted(targets):
            state=p.evaluate('x=>{Flight.seek(x);return Flight.state()}',x)
            check(not errors and not state['failed'] and state['calls'],str(errors)+state['failed'])
            put(out/('%03d-%02d.jpg'%(int(x)+1,round((x%1)*100))),p.screenshot(type='jpeg',quality=91))
        browser.close()
    print(out,len(targets),'frames')

def stamp(d,deck,plan,qa,i):
    beats=deck['beats']; paths=beats[max(0,i-1):i+2]
    files=[fingerprint(d,s) for s in plan['stages'] if s['id'] in {b['scene'] for b in paths}]
    pics={k:v for k,v in qa['frames'].items() if i-1<=int(k[:3])-1+int(k[4:6])/100<=i+1}
    base=[digest(local(d,f).read_bytes()) for f in ('show.js','style.css')]
    raw=[paths,files,pics,base,plan['style'],plan['thesis'],[s for s in plan['stages'] if s['id'] in {b['scene'] for b in paths}]]
    return digest(json.dumps(raw,sort_keys=True).encode())

def inspect_evidence(d,plan):
    proof=load(local(d,'prototype.json'))
    fields(proof,'reviewer observation revision','prototype')
    check(proof['scene']==plan['prototype'] and not proof['blockers'],'unresolved prototype')
    check(len(proof['frames'])>=2 and len(set(proof['frames'].values()))>=2,'need distinct prototype frames')
    for rel,h in proof['frames'].items():
        check(rel.startswith('proof/') and digest(local(d,rel).read_bytes())==h,'stale prototype '+rel)
    entries=load(d/'deck.json').get('assets',{})
    generated={k for k,v in entries.items() if v.get('generated')}
    if generated:
        log=load(local(d,'materials.json'))
        check(log['recipe']==digest(local(d,'models.js').read_bytes()),'changed recipe, bake again')
        check(generated=={v['name'] for v in log['items']},'baked inventory changed')
        for v in log['items']:
            check(all(v[k]==entries[v['name']][k] for k in ('file','role','rights')),'asset manifest changed')
            check(digest(local(d,v['file']).read_bytes())==v['sha256'],'changed material '+v['file'])
    for item in plan.get('materials',[]):
        fields(item,'name source rights role file','material')
        check(digest(local(d,item['file']).read_bytes())==item.get('sha256'),'changed material '+item['name'])

def approve_series(d,qa):
    deck=load(d/'deck.json');plan=validate(d,deck);inspect_evidence(d,plan)
    if 'editorial' in plan:
        import editorial
        editorial.approve(d,deck,plan)
    notes=load(local(d,'checks.json'))
    for i,b in enumerate(deck['beats']):
        v=notes.get(b['id'],{})
        fields(v,'observation reviewer',b['id'])
        check(v['decision']=='pass' and v['signature']==stamp(d,deck,plan,qa,i),'recheck '+b['id'])

def freeze(d,deck,plan,width):
    key=plan['prototype']
    ids=next(s['ids'] for s in plan['stages'] if s['id']==key)
    check(not (d/'prototype.json').exists(),'preserve the existing prototype and its critique before a new pilot')
    preview(d,deck,plan,ids,width)
    a=next(i for i,b in enumerate(deck['beats']) if b['id']==ids[0])
    frames={}
    for j in range(4*a,4*(a+len(ids)-1)+1):
        name='%03d-%02d.jpg'%(j//4+1,j%4*25)
        data=local(d,'preview/'+name).read_bytes()
        put(d/'proof'/name,data);frames['proof/'+name]=digest(data)
    if len(frames)==1:
        from qa import launch,sync_playwright,wait_frame
        with sync_playwright() as pw:
            b=launch(pw);p=b.new_page(offline=True,viewport={'width':width,'height':width*9//16})
            p.goto((d/'preview/index.html').resolve().as_uri()+'#'+ids[0])
            wait_frame(p)
            p.evaluate('i=>Flight.seek(i,1.7)',a)
            data=p.screenshot(type='jpeg',quality=91);b.close()
            put(d/'proof/hold.jpg',data);frames['proof/hold.jpg']=digest(data)
    save(d/'prototype.json',dict(scene=key,frames=frames,reviewer='',observation='',revision='',blockers=['review pending']))

def run(a):
    d=a.project.resolve();deck=load(d/'deck.json');plan=validate(d,deck)
    ids=[b['id'] for b in deck['beats']]
    if a.action=='draft':
        import editorial
        check('editorial' in plan,'write plan.editorial first')
        editorial.generate(d,deck,plan)
        print(d/'draft.html')
        return
    if a.action=='pilot':
        freeze(d,deck,plan,a.width)
    elif a.action=='preview':
        preview(d,deck,plan,a.ids or next(s['ids'] for s in plan['stages'] if s['id']==plan['prototype']),a.width)
    elif a.action in ['status','record']:
        qa=load(local(d,'qa/report.json'))
        fresh=qa['sha256']==digest(compile_deck(d)) and qa['ok']
        if not fresh:
            check(a.action=='status','rehearse this revision first')
            print('Preview only. Rehearse before recording decisions.')
        records=load(d/'checks.json') if (d/'checks.json').exists() else {}
        if a.action=='record':
            inspect_evidence(d,plan)
            edits=load(a.file)
            for k,v in edits.items():
                fields(v,'observation reviewer',k)
                check(k in ids and v['decision'] in ('pass','revise'),'invalid review '+k)
                check(v.get('frame')==qa['frames']['%03d-00.jpg'%(ids.index(k)+1)],'review must cite rendered frame hash for '+k)
                records[k]=dict(v,signature=stamp(d,deck,plan,qa,ids.index(k)))
            save(d/'checks.json',records)
        if fresh:
            blanks={k:dict(reviewer='',observation='',decision='revise',frame=qa['frames']['%03d-00.jpg'%(i+1)]) for i,k in enumerate(ids) if records.get(k,{}).get('signature')!=stamp(d,deck,plan,qa,i) or records[k]['decision']!='pass'}
            save(d/'qa/pending.json',blanks)
        print('Pending',*[k for i,k in enumerate(ids) if records.get(k,{}).get('signature')!=stamp(d,deck,plan,qa,i) or records[k]['decision']!='pass'])
    if a.action in ['status','record'] and fresh and 'editorial' in plan:
        import editorial
        editorial.generate(d,deck,plan,qa,{k:v for k,v in records.items() if k not in blanks})
    board(d,deck,plan)
    print(len(plan['stages']),'locations',len(ids),'beats',d/'storyboard.html')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('action',choices=['draft','plan','preview','pilot','status','record'])
    p.add_argument('project',type=Path)
    p.add_argument('ids',nargs='*')
    p.add_argument('--file',type=Path)
    p.add_argument('--width',type=int,default=960)
    a=p.parse_args()
    if a.action=='record' and not a.file:p.error('supply --file NOTES.json')
    run(a)

