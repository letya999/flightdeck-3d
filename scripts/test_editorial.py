import tempfile,unittest,json
from pathlib import Path
from PIL import Image
from deck import A,load
from editorial import acts,generate,approve,signature
from legibility import ratio,score,failures

@unittest.skipUnless((A/'examples'/'echo'/'deck.json').is_file(),
                     'requires the optional echo fixture')
class Editing(unittest.TestCase):
    def setUp(self):
        root=A/'examples/echo'
        self.d=load(root/'deck.json')
        self.plan=load(root/'plan.json')
    def test_proof_within_section(self):
        self.plan['editorial']['acts'][0]['proof']=self.d['beats'][-1]['id']
        with self.assertRaisesRegex(ValueError,'evidence'):acts(self.d,self.plan)
    def test_missing_opening(self):
        self.plan['editorial']['acts'].pop(0)
        with self.assertRaisesRegex(ValueError,'first beat'):acts(self.d,self.plan)
    def test_result(self):
        b=self.d['beats'][2];b['result']=b['action']
        with self.assertRaisesRegex(ValueError,'outcome'):acts(self.d,self.plan)
    def test_no_models_and_stale_copy(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)
            self.d['beats'][0]['notes']='<script>alert(1)</script>'
            generate(p,self.d,self.plan)
            html=(p/'draft.html').read_text('utf8')
            self.assertNotIn('<script>alert(1)',html)
            self.assertEqual(html.count('<article '),len(self.d['beats']))
            pending=load(p/'edit-pending.json')
            verdict=p/'edit-review.json'
            verdict.write_text(json.dumps(pending))
            with self.assertRaises(ValueError):approve(p,self.d,self.plan)
            pending.update({k:'trial' for k in ('reviewer','reading','proof','transition','revision','limitation')})
            pending.update(decision='pass',blockers=[])
            verdict.write_text(json.dumps(pending))
            approve(p,self.d,self.plan)
            for key in ('title','sub','source','notes'):
                text=self.d['beats'][0][key]
                self.d['beats'][0][key]+='!'
                with self.assertRaisesRegex(ValueError,'revised'):approve(p,self.d,self.plan)
                self.d['beats'][0][key]=text

class Legibility(unittest.TestCase):
    def test_local_contrast(self):
        self.assertAlmostEqual(ratio((0,0,0),(255,255,255)),21)
        mask=Image.new('L',(100,20),255)
        white=Image.new('RGB',mask.size,'white')
        bg=Image.new('RGB',mask.size,'black')
        def test():
            return failures([dict(name='title',p05=score(white,bg,mask,(0,0,100,20)),limit=3)])
        self.assertEqual(test(),[])
        bg.paste('white',(0,0,10,20))
        self.assertEqual(test(),['title'])
        mask.paste(0,(0,0,10,20))
        self.assertEqual(test(),[])
        mask.paste(0,(0,0,100,20))
        self.assertEqual(test(),['title'])
        self.assertTrue(failures([]))

if __name__=='__main__':unittest.main()

