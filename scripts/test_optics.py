"""GPU integration test on the optional echo fixture. Run with the rehearsal dependencies."""
import io,tempfile,unittest
from pathlib import Path
from PIL import Image
from deck import A,compile_deck
from qa import launch,sync_playwright,diff,wait_frame

@unittest.skipUnless((A/'examples'/'echo'/'deck.json').is_file(),
                     'requires the optional echo fixture')
class Optics(unittest.TestCase):
    def test_render_paths(self):
        with tempfile.TemporaryDirectory() as td,sync_playwright() as pw:
            f=Path(td)/'test.html'
            f.write_bytes(compile_deck(A/'examples'/'echo'))
            browser=launch(pw)
            errors=[]
            page=browser.new_page(offline=True,viewport=dict(width=960,height=540))
            page.on('pageerror',lambda e:errors.append(str(e)))
            page.on('console',lambda m:errors.append(m.text[:300]) if m.type=='error' else None)
            def cue(x,on):
                state=page.evaluate('x=>{Flight.seek(x,.53);return Flight.state()}',x)
                self.assertFalse(state['failed'])
                self.assertGreater(state['calls'],0)
                self.assertEqual(state['film'],on)
                return Image.open(io.BytesIO(page.screenshot())).convert('RGB')
            page.goto(f.as_uri())
            wait_frame(page)
            hdr=page.evaluate("!!document.querySelector('canvas').getContext('webgl2')?.getExtension('EXT_color_buffer_float')")
            self.assertEqual(page.evaluate('Flight.state().primed'),10)
            self.assertTrue(page.locator('#prep').is_hidden() and page.locator('#mix').is_hidden())
            self.assertTrue(page.evaluate("!document.querySelector('#stage').inert && document.querySelector('#mix').width===960"))
            self.assertTrue(page.evaluate("Flight.state().x===0 && document.querySelector('#stage').dataset.scene===Flight.beats[0].scene"))
            a=cue(28.55,hdr)
            city=cue(14,hdr)
            self.assertGreater(diff(city,cue(8,hdr)),2)
            self.assertEqual(page.evaluate('Flight.state().primed'),10)
            cue(17,hdr)
            self.assertLess(diff(city,cue(14,hdr)),.18)
            for index in (2,18):
                a0=cue(index,hdr)
                m=cue(index+.5,hdr)
                a1=cue(index+1,hdr)
                self.assertGreater(min(diff(m,a0),diff(m,a1)),2)
                self.assertLess(diff(m,cue(index+.5,hdr)),.18)
                self.assertLess(diff(a0,cue(index,hdr)),.18)
            self.assertTrue(page.locator('#mix').is_hidden())
            # Simulate a scheduler stall without actually blocking the GPU.
            delta,elapsed=page.evaluate("""async ()=>{
              Flight.seek(0);
              await new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)));
              const raf=window.requestAnimationFrame;
              try{
                let step;
                window.requestAnimationFrame=cb=>{step=cb;return 1};
                Flight.measure(true);
                document.body.dispatchEvent(new KeyboardEvent('keydown',{key:'ArrowRight',bubbles:true}));
                window.requestAnimationFrame=raf;
                step(performance.now()+1400);
                const result=[Flight.state().x,Flight.measure(false)[0][0]];
                Flight.seek(0);return result;
              }finally{window.requestAnimationFrame=raf}
            }""")
            self.assertGreater(elapsed,1300)
            self.assertAlmostEqual(delta,50/page.evaluate('Flight.beats[1].ms'))
            cue(4,hdr)
            cue(1.8,hdr)
            self.assertLess(diff(a,cue(28.55,hdr)),.18)
            page.set_viewport_size(dict(width=1280,height=720))
            self.assertEqual(cue(29,hdr).size,(1280,720))
            page.set_viewport_size(dict(width=960,height=540))
            page.goto(f.as_uri()+'?quality=draft')
            wait_frame(page)
            flat=cue(28.55,False)
            if hdr:self.assertGreater(diff(a,flat),.5)
            page.add_init_script("""const original=WebGL2RenderingContext.prototype.getExtension;
              WebGL2RenderingContext.prototype.getExtension=function(name){
                return name==='EXT_color_buffer_float'?null:original.call(this,name)
              }""")
            page.goto(f.as_uri()+'?quality=balanced')
            wait_frame(page)
            cue(26,False)
            cue(14,False)
            self.assertFalse(errors,errors[:3])
            browser.close()

if __name__=='__main__':unittest.main()
