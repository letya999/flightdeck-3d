"""Create a presentation folder with its full artifact layout.

Templates are deliberately incomplete: they show the shape and then fail their gate,
so `status` can say exactly what is still owed instead of a placeholder passing silently.
"""
import json
from pathlib import Path
from contracts import ROOT,registry

RU={'а':'a','б':'b','в':'v','г':'g','д':'d','е':'e','ё':'e','ж':'zh','з':'z','и':'i','й':'y',
    'к':'k','л':'l','м':'m','н':'n','о':'o','п':'p','р':'r','с':'s','т':'t','у':'u','ф':'f',
    'х':'h','ц':'c','ч':'ch','ш':'sh','щ':'sch','ъ':'','ы':'y','ь':'','э':'e','ю':'yu','я':'ya',
    'і':'i','ї':'i','є':'e','ґ':'g','ў':'u','қ':'q','ғ':'g','ң':'n','ө':'o','ұ':'u','ү':'u','һ':'h','ә':'a','і':'i'}

def slugify(title,fallback='deck'):
    """A folder name a human can read: Cyrillic transliterated, everything else stripped."""
    import re,unicodedata
    text=''.join(RU.get(ch,ch) for ch in str(title).lower())
    text=unicodedata.normalize('NFKD',text).encode('ascii','ignore').decode()
    return re.sub(r'[^a-z0-9]+','-',text).strip('-')[:48] or fallback

def write(path,data,keep=True):
    if path.exists() and keep:return False
    path.parent.mkdir(parents=True,exist_ok=True)
    text=data if isinstance(data,str) else json.dumps(data,ensure_ascii=False,indent=2)
    path.write_text(text,encoding='utf8',newline='\n')
    return True

PROJECT_README="""# {title}

Built with the Flightdeck skill. Every stage leaves a file here; `status` reads the files, not a memory.

```sh
python <skill>/scripts/studio.py status "{slug}"
```

| File or folder | Stage | What it holds |
|---|---|---|
| `brief.json` | brief | Genre, depth, audience, goals, the terms that must reach the screen |
| `research.md`, `sources.json` | research | What was established and what it rests on |
| `refs/` | references | Frames captured from references, with what was seen in them |
| `knowledge.json` | knowledge | The concepts, their prerequisites, and what proves each one |
| `story.json` | story | Acts: a question, its answer, and the beat that proves it |
| `direction.json`, `looks/` | art | Three real style frames and the reason one was chosen |
| `assets/manifest.json` | assets | Every visual resource with its source and rights |
| `storyboard.json` | storyboard | Per beat: entering state, leaving state, focus, transition |
| `slice.json` | slice | The hardest beat, built with both neighbours, before anything scales |
| `review/` | reviews | Independent art and subject reviews, bound to a build hash |
| `deck.json`, `show.js`, `style.css` | production | The score and the world |
| `qa/` | qa | Report, frames, board |
| `dist/` | delivery | The single-file bundle |
| `production.json` | — | Repair rounds spent against the budget |

Private working notes do not belong in `deck.json`: everything in the score ships to the viewer.
"""

RESEARCH_MD="""# Research

## What is established

(Each claim with what it rests on. An invented example is labelled as an example.)

## What stayed open

(Questions you could not settle. Qualify them on screen, not only here.)

## Numbers

(Numerator, denominator, unit, cohort, window, source, method. Recompute the key one independently.)
"""

def scaffold(root,title,genre='lecture',depth='practitioner',lang='en'):
    root=Path(root)
    starter=ROOT/'assets/starter'
    root.mkdir(parents=True,exist_ok=True)
    for p in starter.iterdir():
        if p.is_file():write(root/p.name,p.read_text('utf-8-sig'))
    g=registry('genres').get(genre,{})
    write(root/'README.md',PROJECT_README.format(title=title,slug=root.name))
    write(root/'brief.json',{
        "title":title,"genre":genre,"depth":depth,"lang":lang,
        "audience":"","duration_min":15,
        "goals":[],"terms":[],"materials":[],"references":[],
        "constraints":{},"renderers":["svg","dom","webgl"],
        "_goals":"What the viewer can DO afterwards. Each one provable by a beat.",
        "_terms":"Words that must appear ON SCREEN. Speaker notes do not count.",
        "_ending":"This genre must end with: %s (%s)"%(g.get('ending','?'),g.get('ending_test',''))})
    write(root/'research.md',RESEARCH_MD)
    write(root/'sources.json',{"sources":[],
        "_item":{"id":"","title":"","where":"","kind":"document|code|interview|measurement|web|model-knowledge"}})
    write(root/'refs/README.md',
        "One folder per reference: `<slug>/frames/` with captured frames and `<slug>/analysis.md`\n"
        "with what you saw — composition, motion, colour roles, the one technique worth borrowing.\n\n"
        "A reference you could not open goes in `gaps.json` as "
        '`{\"unreachable\": {\"<ref>\": \"reason\"}}`.\n\n'
        "With no references of your own, pick proxies from the skill gallery in "
        '`proxy.json` as `{\"gallery\": [\"<golden scene id>\"]}`.\n')
    write(root/'knowledge.json',{"concepts":[{
        "id":"","name":"","says":"","requires":[],"pattern":"",
        "evidence":"","simplification":""}],
        "_pattern":"One of library/patterns.json. Choose the semantic shape before any metaphor."})
    write(root/'story.json',{
        "subject":"","acts":[{"id":"","question":"","answer":"","proof":"","covers":[]}],
        "ending":{"type":g.get('ending',''),"text":"","changes_it":""}})
    write(root/'storyboard.json',{"beats":[{
        "id":"","act":"","concepts":[],"pattern":"","layout":"left","renderer":"svg",
        "enter":"","exit":"","focus":"","transition":""}],
        "_layout":"left right bottom top corner callouts diagram none",
        "_renderer":"dom svg canvas webgl mixed",
        "_focus":"The id you register with kit.focus(). QA checks it is visible."})
    write(root/'assets/manifest.json',{"mode":"programmatic",
        "_items":"Replace mode with items[] when anything is not drawn in code: {file, source, rights, role}."})
    for folder in ('looks','review','qa','dist'):
        (root/folder).mkdir(exist_ok=True)
        write(root/folder/'.gitkeep','')
    return root
