"""Bake a reviewed, project-local models.js recipe using the bundled Three.js exporter."""
from pathlib import Path
from deck import local,read,load,put,V,check,asset,digest
from qa import launch,sync_playwright
import argparse,base64,re,json

def bake(d):
    recipe=local(d,'models.js')
    spec=load(local(d,'deck.json'))['assets']
    with sync_playwright() as pw:
        b=launch(pw)
        p=b.new_page(offline=True)
        p.set_content("""<meta http-equiv="Content-Security-Policy" content="default-src 'none';script-src 'unsafe-inline';img-src data: blob:;connect-src data: blob:">""")
        for script in [V/'three.js',V/'exporter.js',recipe]:p.add_script_tag(content=read(script))
        results=p.evaluate("""async ()=>{
          const out={};
          for (const [key,obj] of Object.entries(await buildAssets(THREE))) {
            if(obj instanceof HTMLCanvasElement)out[key]=obj.toDataURL('image/png');
            else {
              const data=await new GLTFExporter().parseAsync(obj,{binary:true,animations:obj.animations||[]});
              const reader=new FileReader();
              out[key]=await new Promise((resolve,reject)=>{
                reader.onload=()=>resolve(reader.result);reader.onerror=reject;
                reader.readAsDataURL(new Blob([data],{type:'model/gltf-binary'}))
              })
            }
          }
          return out
        }""")
        b.close()
    rows=[];seen=set()
    for key,url in results.items():
        entry=spec[key]
        ext='png' if url.startswith('data:image/png;') else 'glb'
        rel=entry['file'];dest=(d/rel).resolve()
        check(re.fullmatch(r'media/[a-z][a-z0-9-]*\.'+ext,rel) and dest.is_relative_to(d.resolve()) and rel not in seen,'generated path must be unique under media/')
        check(entry.get('generated') is True and entry['rights'].strip() and entry['role'].strip(),'declare generated, rights and role for '+key)
        seen.add(rel)
        data=base64.b64decode(url.split(',')[1],validate=True)
        rows.append((key,entry,data))
    check(seen and seen=={v['file'] for v in spec.values() if v.get('generated')},'recipe outputs do not match manifest')
    inventory=[]
    for key,item,data in rows:
        put(d/item['file'],data);asset(d,item)
        inventory.append(dict(name=key,source='models.js',file=item['file'],rights=item['rights'],role=item['role'],sha256=digest(data),bytes=len(data)))
        print(key,len(data))
    put(d/'materials.json',json.dumps(dict(recipe=digest(recipe.read_bytes()),items=inventory),indent=2,ensure_ascii=False).encode())

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('project',type=Path)
    bake(ap.parse_args().project.resolve())

