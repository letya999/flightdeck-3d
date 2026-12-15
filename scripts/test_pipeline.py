"""Contracts, gates and the coverage check."""
import json,tempfile,unittest
from pathlib import Path
import contracts,pipeline

BRIEF=dict(title='A deck',genre='lecture',depth='practitioner',lang='ru',
           audience='Engineers who use the thing but never opened it.',
           goals=['predict the next token'],terms=['softmax'],materials=[],references=[])

def write(d,name,data):
    p=d/name;p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(data,ensure_ascii=False) if not isinstance(data,str) else data,encoding='utf8')

class Contracts(unittest.TestCase):
    def test_valid_brief_passes(self):
        self.assertEqual(contracts.validate(BRIEF,'brief'),[])
    def test_unknown_genre_names_the_registry(self):
        bad=contracts.validate(dict(BRIEF,genre='keynote'),'brief')
        self.assertTrue(any('library/genres.json' in m for m in bad),bad)
    def test_empty_list_is_a_statement_not_a_hole(self):
        self.assertEqual(contracts.validate(dict(BRIEF,materials=[]),'brief'),[])
    def test_short_prose_is_rejected(self):
        self.assertTrue(contracts.validate(dict(BRIEF,audience='devs'),'brief'))
    def test_every_genre_pattern_exists(self):
        patterns=contracts.registry('patterns')
        for name,g in contracts.registry('genres').items():
            for p in g['patterns']:self.assertIn(p,patterns,name)
    def test_every_genre_has_an_ending_test(self):
        for name,g in contracts.registry('genres').items():
            self.assertTrue(g.get('ending') and g.get('ending_test'),name)

class Gates(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.d=Path(self.tmp.name)
    def tearDown(self):self.tmp.cleanup()

    def test_missing_brief_is_the_first_stop(self):
        self.assertEqual(pipeline.current(self.d)['id'],'brief')
    def test_terms_required_above_child_depth(self):
        write(self.d,'brief.json',dict(BRIEF,terms=[]))
        self.assertTrue(any('terms' in m for m in pipeline.gate_brief(self.d)))
        write(self.d,'brief.json',dict(BRIEF,depth='child',terms=[]))
        self.assertEqual(pipeline.gate_brief(self.d),[])
    def test_lecture_cannot_end_with_a_decision(self):
        write(self.d,'brief.json',BRIEF)
        write(self.d,'story.json',{'acts':[{'id':'a','question':'what is it?','answer':'a mechanism','proof':'b1'},
                                           {'id':'b','question':'so what?','answer':'it predicts','proof':'b2'}],
                                   'ending':{'type':'decision','text':'ship it at ten percent'}})
        self.assertTrue(any('prediction' in m for m in pipeline.gate_story(self.d)))
    def test_concept_without_an_act_is_reported(self):
        write(self.d,'brief.json',BRIEF)
        write(self.d,'knowledge.json',{'concepts':[{'id':'softmax','name':'softmax','says':'turns scores into shares','pattern':'distribution','evidence':'the bars sum to one'}]})
        write(self.d,'story.json',{'acts':[{'id':'a','question':'what is it?','answer':'a mechanism','proof':'b1','covers':[]},
                                           {'id':'b','question':'so what?','answer':'it predicts','proof':'b2','covers':[]}],
                                   'ending':{'type':'prediction','text':'you can predict the next token'}})
        self.assertTrue(any('no act covers it' in m for m in pipeline.gate_story(self.d)))
    def test_unimplemented_storyboard_beat_blocks_production(self):
        write(self.d,'storyboard.json',{'beats':[
            {'id':'one','act':'a','pattern':'transformation','layout':'left','renderer':'svg',
             'enter':'text is whole','exit':'text is split','focus':'row','transition':'cut'},
            {'id':'two','act':'a','pattern':'matrix','layout':'diagram','renderer':'svg',
             'enter':'tokens sit still','exit':'weights appear','focus':'grid','transition':'fly'}]})
        write(self.d,'deck.json',{'lang':'ru','title':'t','beats':[{'id':'one'}]})
        self.assertTrue(any('two is not implemented' in m for m in pipeline.gate_production(self.d)))
    def test_four_identical_layouts_in_a_row_fail(self):
        beats=[{'id':'b%d'%i,'act':'a','pattern':'pipeline','layout':'left','renderer':'webgl',
                'enter':'state %d'%i,'exit':'state %d'%(i+1),'focus':'hero','transition':'fly'} for i in range(4)]
        write(self.d,'storyboard.json',{'beats':beats})
        self.assertTrue(any('share layout' in m for m in pipeline.gate_storyboard(self.d)))
    def test_beat_that_changes_nothing_is_rejected(self):
        write(self.d,'storyboard.json',{'beats':[
            {'id':'one','act':'a','pattern':'pipeline','layout':'left','renderer':'svg',
             'enter':'nothing moves','exit':'nothing moves','focus':'hero','transition':'cut'},
            {'id':'two','act':'a','pattern':'matrix','layout':'diagram','renderer':'svg',
             'enter':'tokens sit still','exit':'weights appear','focus':'grid','transition':'fly'}]})
        self.assertTrue(any('leaves the world unchanged' in m for m in pipeline.gate_storyboard(self.d)))
    def test_term_only_in_notes_fails_coverage(self):
        write(self.d,'brief.json',BRIEF)
        write(self.d,'deck.json',{'lang':'ru','title':'t','beats':[
            {'id':'one','title':'Шаг 1','sub':'','tag':'','notes':'здесь мы считаем softmax'}]})
        report={'text':{'one':[]}}
        self.assertTrue(any('softmax' in m for m in pipeline.coverage(self.d,report)))
    def test_term_rendered_as_a_label_passes_coverage(self):
        write(self.d,'brief.json',BRIEF)
        write(self.d,'deck.json',{'lang':'ru','title':'t','beats':[{'id':'one','title':'Шаг 1'}]})
        self.assertEqual(pipeline.coverage(self.d,{'text':{'one':['softmax по строке']}}),[])
    def test_review_must_match_the_build_and_be_calibrated(self):
        write(self.d,'review/slice.json',{'kind':'art','reviewer':'self','independent':False,
              'sha256':'a'*64,'calibrated':{'passed':False,'pairs':4,'missed':2},'findings':[]})
        out=pipeline.gate_slice_review(self.d)
        self.assertTrue(any('calibration' in m for m in out),out)
    def test_open_blocker_keeps_the_gate_shut(self):
        write(self.d,'review/slice.json',{'kind':'art','reviewer':'self','independent':False,
              'sha256':'a'*64,'calibrated':{'passed':True,'pairs':4,'missed':0},
              'findings':[{'frame':'001-00.jpg','severity':'blocker','category':'legibility',
                           'observation':'the subject is hidden behind the copy','repair':'reframe','stage':'storyboard'}]})
        self.assertTrue(any('open finding' in m for m in pipeline.gate_slice_review(self.d)))

class Harness(unittest.TestCase):
    def test_a_refused_skip_is_not_silenced(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            d=Path(tmp)
            write(d,'brief.json',dict(BRIEF,genre='postmortem',skips={'research':'no time'}))
            rows={r['id']:r for r in pipeline.survey(d,every=True)}
            self.assertEqual(rows['research']['state'],'open')
            self.assertTrue(any('cannot skip' in m for m in rows['research']['problems']))
    def test_an_allowed_skip_is_recorded_not_failed(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            d=Path(tmp)
            write(d,'brief.json',dict(BRIEF,skips={'assets':'every visual is drawn in code'}))
            rows={r['id']:r for r in pipeline.survey(d,every=True)}
            self.assertEqual(rows['assets']['state'],'skipped')
    def test_eval_run_is_green(self):
        import subprocess,sys
        out=subprocess.run([sys.executable,str(contracts.ROOT/'evals/run.py')],capture_output=True,text=True)
        self.assertEqual(out.returncode,0,out.stdout+out.stderr)

class Libraries(unittest.TestCase):
    def test_every_library_parses_and_is_reachable_from_the_skill(self):
        skill=(contracts.ROOT/'SKILL.md').read_text('utf8')
        for p in sorted((contracts.ROOT/'library').glob('*.json')):
            contracts.registry(p.stem)
            self.assertIn('library/'+p.name,skill,p.name+' is not routed from SKILL.md')
    def test_diagram_types_say_when_not_to_use_them(self):
        types=contracts.registry('diagrams')['types']
        self.assertGreaterEqual(len(types),40)
        for name,v in types.items():
            self.assertTrue(v.get('use'),name)
    def test_knowledge_types_name_their_forbidden_treatment(self):
        for name,v in contracts.registry('knowledge-types').items():
            if name.startswith('_'):continue
            for key in ('question','understood_when','treatments','forbidden','patterns'):
                self.assertTrue(v.get(key),name+'.'+key)
            for pat in v['patterns']:
                self.assertIn(pat,contracts.registry('patterns'),name)
    def test_composition_numbers_are_sane(self):
        c=contracts.registry('composition')
        self.assertLess(c['colour']['contrast']['large_text'],c['colour']['contrast']['body'])
        self.assertLess(c['words']['title_max'],c['words']['sub_max_presenter'])
        self.assertEqual(sum(c['colour']['split'].values()),100)
    def test_transitions_cover_every_edit_the_engine_accepts(self):
        from production import EDITS
        self.assertEqual(set(contracts.registry('transitions')['edits']),set(EDITS))
    def test_credits_name_every_adapted_source(self):
        credits=(contracts.ROOT/'CREDITS.md').read_text('utf8')
        for repo in ('power-design','diagram-design','visual-cognition-slides','awesome-design-md'):
            self.assertIn(repo,credits)

class Portability(unittest.TestCase):
    def test_entry_points_exist(self):
        for name in ('SKILL.md','AGENTS.md','README.md','LICENSE','CREDITS.md'):
            self.assertTrue((contracts.ROOT/name).is_file(),name)
    def test_skill_frontmatter_names_the_folder(self):
        head=(contracts.ROOT/'SKILL.md').read_text('utf8').split('---')[1]
        self.assertIn('name: '+contracts.ROOT.name,head)
        self.assertIn('description:',head)
    def test_build_needs_only_the_standard_library(self):
        import subprocess,sys,os
        env=dict(os.environ,PYTHONPATH='')
        out=subprocess.run([sys.executable,'-c',
            'import sys;sys.path.insert(0,r"%s");import deck,pipeline,contracts,scaffold;print("ok")'
            %(contracts.ROOT/'scripts')],capture_output=True,text=True,env=env)
        self.assertIn('ok',out.stdout,out.stderr)
    def test_a_project_scaffold_has_every_stage_artifact(self):
        import tempfile
        from scaffold import scaffold
        with tempfile.TemporaryDirectory() as tmp:
            root=scaffold(Path(tmp)/'deck','A title',genre='report',depth='general',lang='ru')
            for name in ('README.md','brief.json','research.md','sources.json','refs/README.md',
                         'knowledge.json','story.json','storyboard.json','assets/manifest.json',
                         'deck.json','show.js','style.css'):
                self.assertTrue((root/name).is_file(),name)
            brief=json.loads((root/'brief.json').read_text('utf8'))
            self.assertEqual(brief['genre'],'report')
            self.assertIn('proposal',brief['_ending'])

class Gallery(unittest.TestCase):
    def test_calibration_pairs_exist(self):
        golden=contracts.ROOT/'gallery/golden'
        pairs=[p for p in golden.iterdir() if (p/'frame.jpg').is_file() and (p/'twin-bad/frame.jpg').is_file()]
        self.assertGreaterEqual(len(pairs),4,'calibration needs four pairs')
        golden=[p for p in golden.iterdir() if (p/'frame.jpg').is_file()]
        self.assertGreaterEqual(len(golden),16,'the gallery is the reviewer\'s reference: keep it broad')
        for p in pairs:self.assertTrue((p/'analysis.md').is_file(),p.name)
    def test_every_anti_pattern_is_diagnosed(self):
        for p in (contracts.ROOT/'gallery/anti-patterns').iterdir():
            if p.is_dir():
                self.assertTrue((p/'frame.jpg').is_file() and (p/'README.md').is_file(),p.name)
    def test_each_stage_has_instructions(self):
        for sid,_,_,_,wf in pipeline.STAGES:
            self.assertTrue((contracts.ROOT/'workflows'/wf).is_file(),sid)
    def test_eval_cases_are_valid_briefs(self):
        cases=sorted((contracts.ROOT/'evals/cases').glob('*.json'))
        self.assertGreaterEqual(len(cases),6)
        genres=set()
        for c in cases:
            data=json.loads(c.read_text('utf8'))
            self.assertEqual(contracts.validate(data,'brief'),[],c.name)
            genres.add(data['genre'])
        self.assertGreaterEqual(len(genres),6,'cases must span genres')

if __name__=='__main__':unittest.main(verbosity=1)
