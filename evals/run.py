"""Exercise the gates across every genre, and check the regression fixture still fails.

This measures the harness, not the art. Whether a deck is beautiful or true needs a
reviewer; what runs here is whether the contracts behave the same way for a fairy tale,
a lecture, a postmortem and a report, and whether a deck we know to be hollow is still
refused.
"""
import json,sys,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
import contracts,pipeline

def survey_case(brief,extra=None):
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        (d/'brief.json').write_text(json.dumps(brief,ensure_ascii=False),encoding='utf8')
        for name,data in (extra or {}).items():
            p=d/name;p.parent.mkdir(parents=True,exist_ok=True)
            p.write_text(json.dumps(data,ensure_ascii=False) if not isinstance(data,str) else data,encoding='utf8')
        rows=pipeline.survey(d,every=True)
        return {r['id']:r for r in rows}

def main():
    cases=sorted((ROOT/'evals/cases').glob('*.json'))
    out={'cases':[],'checks':[],'failures':[]}
    def check(ok,text):
        out['checks'].append({'ok':bool(ok),'text':text})
        if not ok:out['failures'].append(text)

    for path in cases:
        brief=json.loads(path.read_text('utf8'))
        check(contracts.validate(brief,'brief')==[],path.name+': brief is valid')
        rows=survey_case(brief)
        blocked=[k for k,r in rows.items() if r['state']=='open']
        out['cases'].append({'case':path.stem,'genre':brief['genre'],'depth':brief['depth'],
                             'terms':len(brief['terms']),'blocked':blocked,
                             'first':next((k for k in rows if rows[k]['state']=='open'),None)})
        check(rows['brief']['state']=='done',path.stem+': a complete brief passes its own gate')
        check(rows['knowledge']['state']=='open',path.stem+': an empty project owes a concept model')
        check(rows['storyboard']['state']=='open',path.stem+': an empty project owes a storyboard')
        for stage,row in rows.items():
            check(all(isinstance(m,str) and m for m in row['problems']),
                  '%s/%s: every problem is a readable sentence'%(path.stem,stage))

    # genre rules that must hold whatever the subject
    genres=contracts.registry('genres')
    for name,g in genres.items():
        brief=dict(title='T',genre=name,depth=g.get('default_depth','general'),lang='ru',
                   audience='People who need this explained, with a stated starting belief.',
                   goals=['do the thing afterwards'],terms=['термин'],materials=[],references=[])
        rows=survey_case(brief,{'story.json':{'acts':[
            {'id':'a','question':'what is this thing?','answer':'a mechanism with parts','proof':'b1'},
            {'id':'b','question':'why does it matter?','answer':'it changes the outcome','proof':'b2'}],
            'ending':{'type':'wrong-ending','text':'some closing sentence'}}})
        check(any('must end with' in m for m in rows['story']['problems']),
              name+': the wrong ending type is refused')
        if g.get('requires_sources'):
            rows=survey_case(dict(brief,skips={'research':'no time'}))
            check(any('cannot skip research' in m for m in rows['research']['problems']),
                  name+': cannot skip research')
        if g.get('requires_knowledge_graph'):
            rows=survey_case(dict(brief,skips={'knowledge':'not needed'}))
            check(any('concept model' in m for m in rows['knowledge']['problems']),
                  name+': cannot skip the concept model')

    # Reproduce the missing explanation recorded in baselines/llm-presentation.json.
    brief = json.loads((ROOT/'evals/cases/llm-attention.json').read_text('utf8'))
    shown_term, *notes_only = brief['terms']
    rows = survey_case(brief, {
        'deck.json': {'beats': [{'title': shown_term, 'notes': ', '.join(notes_only)}]},
        'qa/report.json': {'ok': True, 'live': True, 'text': {}},
    })
    for stage in ('knowledge', 'story', 'storyboard', 'qa', 'final-review'):
        check(rows[stage]['state']=='open', 'regression: %s blocks the incomplete deck'%stage)
    missing = [message for message in rows['qa']['problems'] if 'never appears on screen' in message]
    check(len(missing)==len(notes_only) and all(
        message.startswith('brief term %r '%term) for message,term in zip(missing,notes_only)
    ), 'regression: all terms confined to notes are reported and the visible term counts')
    out['regression'] = {'checked': True, 'blocked': [k for k,r in rows.items() if r['state']=='open'],
                         'terms_missing': len(missing)}

    out['summary']={'cases':len(cases),'checks':len(out['checks']),'failed':len(out['failures'])}
    (ROOT/'evals/results/harness.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf8')
    print('%d cases, %d checks, %d failed'%(out['summary']['cases'],out['summary']['checks'],out['summary']['failed']))
    for f in out['failures'][:12]:print('  FAIL',f)
    print('regression:',out['regression'])
    return 1 if out['failures'] else 0

if __name__=='__main__':sys.exit(main())
