"""Production stages, their artifacts and the gate each one must pass."""
import json,re
from pathlib import Path
from contracts import ROOT,validate,registry,read_json,digest

def j(d,name):
    p=d/name
    try:return read_json(p) if p.is_file() else None
    except ValueError as e:return {'__broken__':str(e)}

def broken(doc,name):
    return [name+' is not valid JSON: '+doc['__broken__']] if isinstance(doc,dict) and '__broken__' in doc else []

def skipped(d,stage):
    b=j(d,'brief.json') or {}
    return isinstance(b,dict) and stage in (b.get('skips') or {})

def genre_of(d):
    b=j(d,'brief.json') or {}
    return registry('genres').get(b.get('genre'),{}),b

def slug(text):
    return re.sub(r'[^a-z0-9]+','-',str(text).lower()).strip('-')[:48] or 'ref'

def files(folder,*ext):
    return [p for p in sorted(folder.glob('*')) if p.is_file() and (not ext or p.suffix.lower() in ext)] if folder.is_dir() else []

# ---------------------------------------------------------------- gates
def gate_brief(d):
    b=j(d,'brief.json')
    if b is None:return ['brief.json is missing']
    out=broken(b,'brief.json') or validate(b,'brief')
    if out:return out
    depth=registry('depth')[b['depth']]
    if not b['terms'] and depth['terms_on_screen']!='named-objects-only':
        out.append('brief.terms is empty: name the concepts that must appear on screen, or lower the depth')
    return out

def gate_research(d):
    g,b=genre_of(d)
    if 'research' in b.get('skips',{}):
        return ['genre %s cannot skip research: it rests on sources'%b.get('genre')] if g.get('requires_sources') else []
    out=[];note=d/'research.md'
    if not note.is_file() or len(note.read_text('utf-8-sig').strip())<200:
        out.append('research.md is missing or thin: record what you established and what stayed open')
    src=j(d,'sources.json')
    if src is None:out.append('sources.json is missing (use {"sources": []} when nothing external was used)')
    elif not isinstance(src.get('sources'),list):out.append('sources.json needs a "sources" array')
    else:
        for i,s in enumerate(src['sources']):
            if not all(isinstance(s.get(k),str) and s[k].strip() for k in ('title','where')):
                out.append('sources.json[%d] needs title and where'%i)
    return out

def gate_references(d):
    if skipped(d,'references'):return []
    b=j(d,'brief.json') or {}
    wanted=b.get('references') or []
    out=[];gaps=(j(d,'refs/gaps.json') or {}).get('unreachable',{})
    for ref in wanted:
        folder=d/'refs'/slug(ref)
        if ref in gaps:continue
        if not (folder/'analysis.md').is_file():
            out.append('reference %r: no refs/%s/analysis.md — open it, capture frames, write what you saw'%(ref,slug(ref)))
        elif not files(folder/'frames','.png','.jpg','.jpeg'):
            out.append('reference %r: no captured frames in refs/%s/frames'%(ref,slug(ref)))
    if not wanted:
        proxy=j(d,'refs/proxy.json')
        ids=(proxy or {}).get('gallery') or []
        if not ids:
            out.append('no references given: pick golden scenes from the skill gallery into refs/proxy.json {"gallery": ["id"]}')
        for g in ids:
            if not (ROOT/'gallery'/'golden'/g).is_dir():
                out.append('refs/proxy.json names %r, which is not in gallery/golden'%g)
    return out

def gate_knowledge(d):
    g,b=genre_of(d)
    if 'knowledge' in b.get('skips',{}):
        return ['genre %s needs a concept model'%b.get('genre')] if g.get('requires_knowledge_graph') else []
    k=j(d,'knowledge.json')
    if k is None:return ['knowledge.json is missing: list the concepts, what each one says, and their prerequisites']
    out=broken(k,'knowledge.json') or validate(k,'knowledge')
    if out:return out
    ids=[c['id'] for c in k['concepts']]
    if len(set(ids))!=len(ids):out.append('knowledge.json has duplicate concept ids')
    for c in k['concepts']:
        for r in c.get('requires',[]):
            if r not in ids:out.append('concept %s requires unknown %s'%(c['id'],r))
    depth=registry('depth')[b['depth']]
    if depth.get('prerequisites_required'):
        for c in k['concepts']:
            if not str(c.get('evidence','')).strip():
                out.append('concept %s has no evidence: at depth %s every concept needs something visible that proves it'%(c['id'],b['depth']))
    names=' | '.join((c['name']+' '+c['id']+' '+c.get('says','')).lower() for c in k['concepts'])
    for t in b.get('terms',[]):
        if t.lower() not in names:
            out.append('brief term %r has no concept in knowledge.json'%t)
    return out

def gate_story(d):
    g,b=genre_of(d)
    s=j(d,'story.json')
    if s is None:return ['story.json is missing: acts with a question, an answer and the beat that proves it']
    out=broken(s,'story.json') or validate(s,'story')
    if out:return out
    if g and s['ending']['type']!=g['ending']:
        out.append('genre %s must end with %r (%s), not %r'%(b.get('genre'),g['ending'],g['ending_test'],s['ending']['type']))
    k=j(d,'knowledge.json')
    if k and '__broken__' not in k:
        covered={c for a in s['acts'] for c in a.get('covers',[])}
        for c in k['concepts']:
            if c['id'] not in covered:out.append('concept %s is in knowledge.json but no act covers it'%c['id'])
    return out

def gate_art(d):
    out=[];plan=j(d,'direction.json')
    if plan is None:return ['direction.json is missing']
    for key in 'audience question takeaway reference pivot palette continuity choice prototype'.split():
        if not str(plan.get(key,'')).strip():out.append('direction.json needs '+key)
    looks=[d/'looks'/(n+'.jpg') for n in 'ABC']
    missing=[p.name for p in looks if not p.is_file()]
    if missing:return out+['render three style frames first: looks/'+', looks/'.join(missing)]
    if len({digest(p.read_bytes()) for p in looks})<3:out.append('the three style frames are not actually different')
    settings=j(d,'looks/settings.json')
    if not (isinstance(settings,dict) and settings.get('neutral') is True) and not isinstance(settings,list):
        out.append('looks/settings.json must record neutral:true — compare palettes without the deck CSS tuned to one of them')
    return out

def gate_assets(d):
    if skipped(d,'assets'):return []
    m=j(d,'assets/manifest.json')
    if m is None:return ['assets/manifest.json is missing (use {"mode":"programmatic"} when every visual is drawn in code)']
    out=broken(m,'assets/manifest.json')
    if out:return out
    if m.get('mode')=='programmatic':return []
    items=m.get('items')
    if not isinstance(items,list) or not items:return ['assets/manifest.json needs items or mode:"programmatic"']
    for i,it in enumerate(items):
        for key in ('file','source','rights','role'):
            if not str(it.get(key,'')).strip():out.append('assets/manifest.json items[%d] needs %s'%(i,key))
        if it.get('file') and not (d/it['file']).is_file():out.append('missing asset file '+str(it.get('file')))
    return out

def gate_storyboard(d):
    sb=j(d,'storyboard.json')
    if sb is None:return ['storyboard.json is missing: per beat the entering state, the leaving state, focus and transition']
    out=broken(sb,'storyboard.json') or validate(sb,'storyboard')
    if out:return out
    ids=[x['id'] for x in sb['beats']]
    if len(set(ids))!=len(ids):out.append('storyboard.json has duplicate beat ids')
    for x in sb['beats']:
        if x['enter'].strip()==x['exit'].strip():
            out.append('beat %s leaves the world unchanged: enter and exit are the same'%x['id'])
    story=j(d,'story.json')
    if story and '__broken__' not in story:
        for a in story['acts']:
            if a['proof'] not in ids:out.append('act %s names proof beat %r, which is not in the storyboard'%(a['id'],a['proof']))
    k=j(d,'knowledge.json')
    if k and '__broken__' not in k:
        shown={c for x in sb['beats'] for c in x.get('concepts',[])}
        for c in k['concepts']:
            if c['id'] not in shown:out.append('concept %s never reaches a beat'%c['id'])
    run=1
    for a,b2 in zip(sb['beats'],sb['beats'][1:]):
        same=(a['layout'],a['renderer'])==(b2['layout'],b2['renderer'])
        run=run+1 if same else 1
        if run==4:out.append('four beats in a row share layout %s and renderer %s — vary the composition'%(b2['layout'],b2['renderer']))
    return out

def gate_slice(d):
    s=j(d,'slice.json')
    if s is None:return ['slice.json is missing: build the hardest beat with both neighbours before scaling']
    out=broken(s,'slice.json')
    for key in ('beat','why','frames'):
        if not s.get(key):out.append('slice.json needs '+key)
    if out:return out
    if len(s['frames'])<3:out.append('slice needs at least three frames: the beat and both neighbours')
    for f in s['frames']:
        if not (d/f).is_file():out.append('missing slice frame '+f)
    return out

def _review(d,name,kind,build_sha):
    r=j(d,name)
    if r is None:return ['%s is missing'%name]
    out=broken(r,name) or validate(r,'review',name)
    if out:return out
    if r['kind']!=kind:out.append('%s must be a %s review'%(name,kind))
    if build_sha and r['sha256']!=build_sha:
        out.append('%s reviewed %s… but the current build is %s… — review this version'%(name,r['sha256'][:8],build_sha[:8]))
    if kind=='art' and not (r.get('calibrated') or {}).get('passed'):
        out.append('%s: the reviewer has not passed gallery calibration'%name)
    open_=[f for f in r['findings'] if f['severity'] in ('blocker','major') and not f.get('resolved')]
    if open_:out.append('%s has %d open finding(s): %s'%(name,len(open_),'; '.join(f['observation'][:60] for f in open_[:3])))
    return out

def gate_slice_review(d):
    return _review(d,'review/slice.json','art',None)

def gate_production(d):
    sb=j(d,'storyboard.json');deck=j(d,'deck.json')
    if deck is None:return ['deck.json is missing']
    out=broken(deck,'deck.json')
    if out or not sb or '__broken__' in sb:return out
    plan={x['id'] for x in sb['beats']};built={b.get('id') for b in deck.get('beats',[])}
    for x in sorted(plan-built):out.append('storyboard beat %s is not implemented in deck.json'%x)
    for x in sorted(built-plan):out.append('deck.json beat %s is not in the storyboard'%x)
    out+=word_budget(d,deck)
    if deck.get('production',{}).get('focus') is True:
        want={x['id']:x['focus'] for x in sb['beats']}
        for b2 in deck.get('beats',[]):
            if b2.get('id') in want and str(b2.get('focus','')).strip()!=want[b2['id']]:
                out.append('beat %s: deck.json focus %r does not name the storyboard subject %r'
                           %(b2['id'],b2.get('focus'),want[b2['id']]))
    return out

def words(text):
    return len([w for w in re.split(r'[\s\n]+',re.sub(r'[*]','',str(text or ''))) if w.strip()])

def word_budget(d,deck):
    """A frame the audience reads in three seconds, not a paragraph on a wall."""
    b=j(d,'brief.json') or {}
    depth=registry('depth').get(b.get('depth'))
    comp=registry('composition')
    if not depth:return []
    out=[]
    for beat in deck.get('beats',[]):
        t=words(beat.get('title'))
        if t>comp['words']['title_max']:
            out.append('beat %s: the headline runs to %d words, budget is %d'%(beat.get('id'),t,comp['words']['title_max']))
        total=t+words(beat.get('sub'))+words(beat.get('tag'))
        if total>depth['max_words_per_beat']:
            out.append('beat %s: %d words on screen, budget at depth %s is %d'
                       %(beat.get('id'),total,b['depth'],depth['max_words_per_beat']))
    return out

def build_sha(d):
    try:
        from deck import compile_deck
        return digest(compile_deck(d))
    except Exception:return None

def gate_qa(d):
    q=j(d,'qa/report.json')
    if q is None:return ['qa/report.json is missing: run studio.py rehearse']
    out=broken(q,'qa/report.json')
    if out:return out
    sha=build_sha(d)
    if sha and q.get('sha256')!=sha:out.append('qa/report.json is stale: rebuild and rerun')
    if not q.get('ok'):out.append('technical QA failed: '+'; '.join(q.get('errors',[])[:3]))
    if not q.get('live'):out.append('run the full pass (--live) before release')
    out+=coverage(d,q)
    return out

def coverage(d,q):
    """Did the brief's terms actually reach the screen? Speaker notes do not count."""
    b=j(d,'brief.json') or {};terms=b.get('terms') or []
    if not terms:return []
    deck=j(d,'deck.json') or {}
    shown=[str(x.get(k,'')) for x in deck.get('beats',[]) for k in ('title','sub','tag')]
    shown+=[t for texts in (q.get('text') or {}).values() for t in texts]
    blob=re.sub(r'[*\n]',' ',' '.join(shown)).lower()
    return ['brief term %r never appears on screen: it lives only in the notes'%t
            for t in terms if t.lower() not in blob]

def gate_final_review(d):
    sha=build_sha(d)
    return _review(d,'review/art.json','art',sha)+_review(d,'review/subject.json','subject',sha)

def gate_delivery(d):
    out=[];sha=build_sha(d)
    bundles=[p for p in (d/'dist').glob('*.html')] if (d/'dist').is_dir() else []
    if not bundles:return ['no bundle in dist/']
    if sha and not any(digest(p.read_bytes())==sha for p in bundles):
        out.append('dist/ does not contain the reviewed build')
    return out

STAGES=[
 ('brief','Brief','brief.json',gate_brief,'01-brief.md'),
 ('research','Subject research','research.md, sources.json',gate_research,'02-research.md'),
 ('references','Reference analysis','refs/',gate_references,'03-references.md'),
 ('knowledge','Semantic model','knowledge.json',gate_knowledge,'04-knowledge.md'),
 ('story','Narrative','story.json',gate_story,'05-story.md'),
 ('art','Art direction','direction.json, looks/',gate_art,'06-art-direction.md'),
 ('assets','Assets','assets/manifest.json',gate_assets,'07-assets.md'),
 ('storyboard','Storyboard','storyboard.json',gate_storyboard,'08-storyboard.md'),
 ('slice','Vertical slice','slice.json',gate_slice,'09-slice.md'),
 ('slice-review','Slice review','review/slice.json',gate_slice_review,'10-review.md'),
 ('production','Scene production','deck.json, show.js',gate_production,'11-production.md'),
 ('qa','Technical QA','qa/report.json',gate_qa,'12-qa.md'),
 ('final-review','Final reviews','review/art.json, review/subject.json',gate_final_review,'10-review.md'),
 ('delivery','Build and handoff','dist/',gate_delivery,'13-delivery.md'),
]

def survey(d,every=False):
    b=j(d,'brief.json') or {}
    skips=b.get('skips',{}) if isinstance(b,dict) else {}
    rows=[];blocked=False
    for sid,title,artifacts,gate,wf in STAGES:
        if blocked and not every:
            rows.append(dict(id=sid,title=title,artifacts=artifacts,state='waiting',problems=[],workflow=wf));continue
        problems=gate(d)
        if problems:state='open'
        else:state='skipped' if sid in skips else 'done'
        rows.append(dict(id=sid,title=title,artifacts=artifacts,state=state,problems=problems,workflow=wf))
        if state=='open':blocked=True
    return rows

def current(d):
    for row in survey(d):
        if row['state']=='open':return row
    return None
