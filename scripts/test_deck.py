import json,shutil,struct,tempfile,unittest
from pathlib import Path
import deck

class Cases(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.d=Path(tmp.name)/'макет 1'
        shutil.copytree(deck.A/'starter',self.d)
        self.data=deck.load(self.d/'deck.json')
    def save(self,name,data):
        deck.put(self.d/name,json.dumps(data).encode())
    def build(self):
        self.save('deck.json',self.data)
        return deck.compile_deck(self.d)
    def test_rebuild(self):
        a=self.build()
        self.assertEqual(a,self.build())
        self.assertIn(b'Content-Security-Policy',a)
        self.assertNotIn(b'<script src=',a)
        self.assertIn(b'Copyright (c) 2026 Flightdeck authors',a)
        self.assertIn(b'SIL OPEN FONT LICENSE',a)
        self.assertIn(b'data:font/woff2;base64,',a)
    def test_project_data_cannot_close_script(self):
        self.data['beats'][0]['title']='</SCRIPT><i>@STYLE@'
        self.assertIn(br'\u003c/SCRIPT>\u003ci>@STYLE@',self.build())
    def test_invalid_cue(self):
        for k,v in [('id','closed'),('ms',-1),('ms',True),('window',[.7,.3]),('cam',[0]*8),
                    ('cam',[1,2,3,0,0,0,45,float('nan')]),('via',[[1]]),('audio','none'),('edit','typo'),
                    ('notes',''),('source',''),('focus',''),('title','*abc')]:
            with self.subTest(field=k):
                self.data=deck.load(deck.A/'starter/deck.json')
                self.data['beats'][1][k]=v
                with self.assertRaises(ValueError): self.build()
    def test_external_calls(self):
        for name,data in [('show.js','function createShow(){fetch("x")}'),('style.css','@import url(x);')]:
            f=self.d/name; original=f.read_bytes();f.write_text(data)
            with self.assertRaises(ValueError):self.build()
            f.write_bytes(original)
    def test_paths(self):
        (self.d.parent/'private.png').write_bytes(b'secret')
        for name in ('../private.png','https://example.org/a.png','/etc/passwd','C:/outside.png','absent.png'):
            with self.assertRaises(ValueError):deck.local(self.d,name)
    def test_asset_and_rights(self):
        (self.d/'pic.png').write_bytes(b'fixture')
        self.data['assets']={'sample':{'file':'pic.png'}}
        with self.assertRaises(ValueError):self.build()
        self.data['assets']['sample']['rights']='test-only'
        self.assertIn(b'data:image/png;base64,Zml4dHVyZQ==',self.build())
    def test_glb_external_buffer(self):
        s=b'{"buffers":[{"uri":"a.bin"}]}   '
        (self.d/'bad.glb').write_bytes(struct.pack('<4sIII4s',b'glTF',2,len(s)+20,len(s),b'JSON')+s)
        self.data['assets']={'model':{'file':'bad.glb','rights':'test'}}
        with self.assertRaisesRegex(ValueError,'bufferViews'):self.build()
    def test_release(self):
        data=self.build()
        with self.assertRaises(ValueError):deck.approve(self.d,data)
        plan=deck.load(self.d/'direction.json')
        for k in plan:
            if not plan[k]:plan[k]='fixture'
        for v in plan['directions']:
            v['observation']='fixture'
            deck.put(self.d/v['frame'],v['frame'].encode())
        self.save('direction.json',plan)
        evidence={'%03d-%02d.jpg'%(i//4+1,i%4*25):deck.digest(b'a') for i in range(9)}
        for k in evidence:deck.put(self.d/'qa'/k,b'a')
        report=dict(ok=True,count=3,live=True,errors=[],external=[],sha256=deck.digest(data),frames=evidence)
        review=dict(sha256=report['sha256'],reviewer='test',observation='test',decision='pass',revision='test',blockers=[],evidence=list(evidence))
        self.save('qa/report.json',report)
        self.save('review.json',review)
        self.assertEqual(deck.approve(self.d,data),'test')
        with self.assertRaisesRegex(ValueError,'stale'):deck.approve(self.d,data+b'x')
        first=dict(sha256=report['sha256'],ok=True,shots=[dict(id=b['id'],landed=True) for b in self.data['beats']])
        for bad in (dict(first,sha256='stale'),dict(first,shots=first['shots'][:-1]),dict(first,ok=False)):
            self.save('qa/first-pass.json',bad)
            with self.assertRaisesRegex(ValueError,'autoplay'):deck.approve(self.d,data)
        self.save('qa/first-pass.json',first)
        self.assertEqual(deck.approve(self.d,data),'test')
        review['blockers']=['overlap'];self.save('review.json',review)
        with self.assertRaisesRegex(ValueError,'blockers'):deck.approve(self.d,data)
        review['blockers']=[];self.save('review.json',review)
        self.save('qa/report.json',dict(report,live=False))
        with self.assertRaisesRegex(ValueError,'--live'):deck.approve(self.d,data)
        self.save('qa/report.json',report)
        deck.put(self.d/'qa'/'001-00.jpg',b'changed')
        with self.assertRaisesRegex(ValueError,'changed QA'):deck.approve(self.d,data)
    def test_atomic_output(self):
        path=self.d/'out/test.html'
        deck.put(path,b'first');deck.put(path,b'final')
        self.assertEqual(path.read_bytes(),b'final')
        self.assertEqual(list(path.parent.iterdir()),[path])
if __name__=='__main__': unittest.main()
