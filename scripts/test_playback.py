"""End-to-end smoke test for offline examples plus a deliberate transition and camera matrix."""
import io,shutil,subprocess,sys,tempfile,unittest
from pathlib import Path
from PIL import Image
from qa import sync_playwright,launch,wait_frame,diff,first_play
from deck import A,compile_deck,load
from production import LIB,EDITS,CHARTS

class Playback(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temp=tempfile.TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        cls.folder=Path(temp.name)
        pw=sync_playwright().start()
        cls.addClassCleanup(pw.stop)
        cls.browser=launch(pw)
        cls.addClassCleanup(cls.browser.close)

    def open(self,root,name,variant=None):
        path=self.folder/(name+'.html')
        path.write_bytes(compile_deck(root,variant))
        page=self.browser.new_page(offline=True,viewport=dict(width=960,height=540),reduced_motion='no-preference')
        self.addCleanup(page.close)
        errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.on('console',lambda e:errors.append(e.text[:350]) if e.type=='error' else None)
        page.on('request',lambda req:errors.append(req.url[:80]) if not req.url.startswith(('data:','blob:',path.as_uri())) else None)
        page.goto(path.as_uri())
        wait_frame(page)
        self.assertFalse(page.evaluate('Flight.state().failed'),name)
        self.assertEqual(page.evaluate('Flight.cameraAudit()'),[],name)
        return page,errors

    def test_first_pass(self):
        root=A/'starter'
        case=load(root/'deck.json')
        for beat in case['beats']:beat.update(hold=500,ms=350)
        page,errors=self.open(root,'autoplay',case)
        shots=first_play(page,case['beats'])
        self.assertEqual([s['id'] for s in shots],[b['id'] for b in case['beats']])
        self.assertTrue(all(s['landed'] and 'hold' in s for s in shots))
        self.assertTrue(all('flight' in s for s in shots[1:]))
        self.assertFalse(errors)
        page.close()

    def test_shot_from_relative_project_with_async_scene(self):
        project = self.folder / 'async project'
        shutil.copytree(A / 'starter', project)
        show = project / 'show.js'
        source = show.read_text(encoding='utf-8')
        async_source = source.replace(
            'function createShow({T,scene,studio,track}) {',
            'async function createShow({T,scene,studio,track}) {\n'
            '  await new Promise(resolve => setTimeout(resolve, 500));',
            1,
        )
        self.assertNotEqual(source, async_source, 'could not inject an asynchronous initializer')
        show.write_text(async_source, encoding='utf-8')
        studio = Path(__file__).resolve().with_name('studio.py')
        result = subprocess.run(
            [sys.executable, str(studio), 'shot', project.name, '--width', '640', '--cue', '0', '1.5'],
            cwd=self.folder, capture_output=True, text=True, encoding='utf-8', timeout=120,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        for name in ('cue-0.jpg', 'cue-1_5.jpg'):
            with Image.open(project / 'qa' / 'shots' / name) as image:
                self.assertEqual((image.format, image.size), ('JPEG', (640, 360)))

    def test_hold_time_is_local_and_seekable(self):
        root = A / 'starter'
        case = load(root / 'deck.json')
        case['production'] = {'ambient': True, 'quality': 'draft'}
        page, errors = self.open(root, 'hold-clock', case)
        page.evaluate('Flight.seek(1,1.25)')
        self.assertEqual(page.evaluate('Flight.state().holdSeconds'), 1.25)
        page.keyboard.press('ArrowRight')
        departure = page.evaluate("""()=>new Promise(resolve=>{
          function frame(){
            const s=Flight.state();
            if(s.x>1&&s.index===1)resolve(s.holdSeconds);
            else if(s.index===2)resolve(null);
            else requestAnimationFrame(frame);
          }
          frame();
        })""")
        self.assertEqual(departure, 1.25)
        page.evaluate("""()=>new Promise(resolve=>{
          function frame(){if(Flight.state().x===2)resolve();else requestAnimationFrame(frame)}
          frame();
        })""")
        self.assertEqual(page.evaluate('Flight.state().holdSeconds'), 0)
        before = page.evaluate('Flight.state().ambient')
        page.evaluate('Flight.resume()')
        wait_frame(page, before)
        self.assertGreater(page.evaluate('Flight.state().holdSeconds'), 0)
        page.evaluate('Flight.seek(1.5,2)')
        self.assertEqual(page.evaluate('Flight.state().holdSeconds'), 0)
        self.assertEqual(page.evaluate('Flight.state().ambient'), 2)
        self.assertFalse(errors)

    def test_geometry_audit_finds_a_seam_that_opens_between_stills(self):
        project=self.folder/'geometry-check'
        shutil.copytree(A/'starter',project)
        case=load(project/'deck.json')
        case['production']={'ambient':True,'quality':'draft'}
        (project/'show.js').write_text('''
function createShow({T,scene,kit}){
  const limb=kit.flexTube([.15,.12,.095]);
  const mesh=new T.Mesh(limb.geometry,new T.MeshBasicMaterial());
  const shoe=new T.Group(),end=new T.Vector3();
  scene.add(mesh,shoe);
  kit.checkGeometry('ankle seam',mesh,()=>{
    const positions=limb.geometry.attributes.position;
    end.fromBufferAttribute(positions,positions.count-1);
    return end.distanceTo(shoe.position);
  },[0,.015]);
  return ({index,holdSeconds:t})=>{
    mesh.visible=index===0;
    limb.pose([new T.Vector3(0,1,0),new T.Vector3(0,.5,Math.sin(t)*.3),new T.Vector3()]);
    shoe.position.y=t>.4&&t<.8?.20:0;
  };
}
''',encoding='utf-8')
        page,errors=self.open(project,'geometry-check',case)
        early,broken,late,hidden=page.evaluate('''()=>[[0,0],[0,.625],[0,1.7],[1,.625]].map(([index,t])=>{
          Flight.seek(index,t);return Flight.geometryAudit();
        })''')
        self.assertEqual(early,dict(registered=1,active=1,failures=[]))
        self.assertEqual(broken,dict(registered=1,active=1,failures=[dict(id='ankle seam',value=.20,min=0,max=.015)]))
        self.assertEqual(late,early)
        self.assertEqual(hidden,dict(registered=1,active=0,failures=[]))
        self.assertFalse(errors)

    def test_examples(self):
        for name in ['starter','agent','attention','incident','post','search','harbor','atlas']:
            with self.subTest(example=name):
                root=A/'starter' if name=='starter' else A/'examples'/name
                if not (root/'deck.json').is_file():
                    self.skipTest(f'requires the optional {name} fixture')
                page,errors=self.open(root,name)
                beats=page.evaluate('Flight.beats')
                if name=='atlas':
                    self.assertEqual(len([b for b in beats if b['scene']=='lens']),len(LIB['views']))
                    self.assertEqual(len([b for b in beats if b['scene']=='rig']),len(LIB['lights']))
                    self.assertEqual({b['chart']['kind'] for b in beats if 'chart' in b},CHARTS)
                    self.assertEqual({n for b in beats for n in b.get('items',[])},set(page.evaluate('Flight.state().models')))
                page.evaluate('Flight.seek(0)')
                first=page.screenshot()
                for i in list(range(len(beats)))+list(range(len(beats)-2,-1,-1)):
                    result=page.evaluate("""i=>{
                      Flight.seek(i,.35);const s=Flight.state(),b=Flight.beats[i];
                      const el=document.querySelector('h1'),r=el.getBoundingClientRect();
                      const drawn=['dom','svg'].includes(b.renderer)
                        ? document.querySelector('#art').childElementCount>0
                        : s.calls>0;
                      return [s.failed,drawn,s.index===i,el.textContent===b.title.replaceAll('*',''),
                        r.x>=-1&&r.right<=innerWidth+1&&r.y>=-1&&r.bottom<=innerHeight+1,
                        !b.chart||!!document.querySelector('[data-chart-text]'),Flight.audit()]
                    }""",i)
                    self.assertEqual(result,['',True,True,True,True,True,[]],(name,i))
                page.evaluate('Flight.seek(0)')
                self.assertLess(diff(Image.open(io.BytesIO(first)).convert('RGB'),
                                     Image.open(io.BytesIO(page.screenshot())).convert('RGB')),.2)
                page.keyboard.press('End')
                self.assertEqual(page.evaluate("Flight.state().goal"),len(beats)-1)
                page.keyboard.press('n')
                self.assertIn(beats[-1]['notes'],page.locator('dialog').text_content())
                page.keyboard.press('Escape')
                self.assertFalse(errors)
                page.close()
                print(name,len(beats),'stops both directions',flush=True)

    def test_transition_matrix(self):
        root=A/'starter'
        d=load(root/'deck.json')
        d['production']={'quality':'draft'}
        source=d['beats'][:2]
        moves=['rail','orbit','truck','crane','rush','dolly','bow']
        recipes=[('fly',m) for m in moves]+[(e,None) for e in sorted(EDITS-{'fly'})]
        d['beats']=[dict(source[0],id='origin')]
        for i,(edit,move) in enumerate(recipes):
            b=dict(source[1-i%2],id='probe-'+str(i),edit=edit)
            b.pop('via',None)
            if move:b['move']=move
            d['beats'].append(b)
        page,errors=self.open(root,'matrix',d)
        for i,(edit,move) in enumerate(recipes):
            for t in [.25,.5,.75,.5,0,1]:
                state=page.evaluate("""x=>{
                  Flight.seek(x);const s=Flight.state();
                  return [s.failed,s.camera.every(Number.isFinite),
                    !document.querySelector('#mix').hidden,
                    Number(document.querySelector('#veil').style.opacity)]
                }""",i+t)
                self.assertEqual(state[:3],['',True,edit in ('dissolve','sweep') and 0<t<1],(edit,move,t))
                if t==.5:
                    self.assertEqual(state[3],int(edit in ('dip','iris','wipe','flare','shutter')))
                if t in (0,1):self.assertEqual(state[3],0)
        self.assertFalse(errors)
        print(len(EDITS),'edits',len(moves),'paths',flush=True)

if __name__=='__main__':unittest.main()

