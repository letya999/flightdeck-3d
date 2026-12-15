"""Run with Python from the skill root. No browser required."""
import copy,json,shutil,tempfile,unittest
from pathlib import Path
from series import validate,stamp,inspect_evidence
from deck import A,compile_deck,digest,load

@unittest.skipUnless((A/'examples'/'echo'/'deck.json').is_file(),
                     'requires the optional echo fixture')
class Series(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.p=Path(tmp.name)/'case'
        shutil.copytree(A/'examples'/'echo',self.p)
        self.d=load(self.p/'deck.json')
        self.plan=validate(self.p,self.d)
    def test_full(self):
        self.assertEqual(len(self.d['beats']),30)
        self.assertEqual(len(self.plan['stages']),10)
        data=compile_deck(self.p)
        self.assertIn(b'locationFactories',data)
        self.assertIn(b'data:model/gltf-binary;base64,',data)
        self.assertIn(b'data:audio/wav;base64,',data)
    def test_handoff(self):
        self.plan['stages'][2]['from']='broken'
        (self.p/'plan.json').write_text(json.dumps(self.plan),encoding='utf8')
        with self.assertRaisesRegex(ValueError,'handoff'):validate(self.p,self.d)
    def test_cause(self):
        self.d['beats'][4]['because']='changed'
        with self.assertRaisesRegex(ValueError,'causal'):validate(self.p,self.d)
    def test_sequence(self):
        self.d['beats'][2:4]=reversed(self.d['beats'][2:4])
        with self.assertRaisesRegex(ValueError,'mismatch'):validate(self.p,self.d)
    def test_missing_in_final(self):
        (self.p/'scenes/loft.js').unlink()
        compile_deck(self.p,partial=True)
        with self.assertRaisesRegex(ValueError,'missing'):compile_deck(self.p)
    def test_untrusted(self):
        (self.p/'scenes/hall.js').write_text("()=>fetch('https://example.invalid')")
        with self.assertRaisesRegex(ValueError,'remote'):compile_deck(self.p)
    def test_neighbours(self):
        qa={'frames':{'002-25.jpg':'a'}}
        scores=lambda:[stamp(self.p,self.d,self.plan,qa,i) for i in range(5)]
        a=scores()
        self.d['beats'][2]['framing']='new shot'
        b=scores()
        self.assertEqual([i for i in range(5) if a[i]!=b[i]],[1,2,3])
        qa['frames']['002-25.jpg']='b'
        c=scores()
        self.assertEqual([i for i in range(5) if b[i]!=c[i]],[1,2])
    def test_model_recipe(self):
        (self.p/'proof').mkdir()
        frames={'proof/'+str(i):str(i).encode() for i in range(2)}
        for f,data in frames.items():(self.p/f).write_bytes(data)
        obj=dict(scene=self.plan['prototype'],frames={f:digest(b) for f,b in frames.items()},
          reviewer='test',observation='test',revision='test',blockers=[])
        (self.p/'prototype.json').write_text(json.dumps(obj))
        inspect_evidence(self.p,self.plan)
        (self.p/'models.js').write_text('//changed')
        with self.assertRaisesRegex(ValueError,'recipe'):inspect_evidence(self.p,self.plan)
if __name__=='__main__':unittest.main()
