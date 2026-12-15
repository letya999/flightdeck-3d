# Scenes without WebGL

A beat declares its renderer: `"renderer": "svg" | "dom" | "canvas" | "webgl" | "mixed"`. Default is `webgl`. When a beat declares `svg` or `dom` the player hides the WebGL canvas, so the stage background and your own layer are all that render — a deck can contain no 3D at all, or mix 3D and 2D beats under one clock.

`createShow` receives `art`, a 1600 × 900 overlay sitting above the canvas. Build into it once, then move things from the frame function exactly as in 3D: the function stays pure in `x`, so `seek` lands on the right state from anywhere and QA can sample any moment.

```js
function createShow({art,track,gate,smooth}){
  const NS='http://www.w3.org/2000/svg';
  const svg=document.createElementNS(NS,'svg');
  svg.setAttribute('viewBox','0 0 1600 900');
  Object.assign(svg.style,{position:'absolute',inset:0,width:'100%',height:'100%'});
  art.append(svg);
  const bar=document.createElementNS(NS,'rect'); /* … */ svg.append(bar);
  return ({x,beat})=>{ bar.setAttribute('width',940*smooth(gate(x,0,1))); };
}
```

Rules that still apply, and the checks that enforce them:

- **Declare the subject.** Put `data-focus="<id>"` on the group that carries the beat, matching `storyboard.focus`. QA checks it is on screen, large enough and not behind the copy block.
- **Mark readable text.** Put `data-read` on SVG `text` you expect the audience to read. The contrast pass measures it on real pixels, the same way it measures the headline. White on a mid-tone fill usually lands near 4.0 and fails; this is the most common 2D defect.
- **Land content before its own stop.** If a label is still fading in at the hold, the contrast pass measures nothing and reports it. Arrive early, then settle.
- **Pick a layout.** `anchor` accepts `diagram` (small plate top-left) and `corner` (small plate bottom-left) for dense pictures, `callouts` and `none` to hand the whole frame to the drawing with the reading carried by `data-read` labels.
- **Camera.** A `cam` is still required by the score and is ignored by a 2D beat. The "camera travels" check only applies to decks that use the camera as an instrument.

## The flat scene kit

`createShow` also receives `d2`, a kit bound to its own SVG root in the overlay. Builders return handles; you animate them from the frame function. Colours come from the palette, so a scene follows the deck's art direction.

| Builder | For | Handle |
|---|---|---|
| `d2.axis({x,y,w,h,from,to,ticks,orient,format,label})` | a scale with units | `.at(v)` maps a value to pixels |
| `d2.curve({x,y,w,h,fn or points,from,to,low,high})` | a shape over a range | `.draw(points)`, `.reveal(t)` |
| `d2.matrix({x,y,cell,values,rows,cols,digits,title})` | a relation between two sets | `.cells[r][k]`, `.highlight(r,k,on)` |
| `d2.heatmap({...,scale})` | the same, coloured by value | as matrix |
| `d2.cloud({x,y,w,h,points})` | position carrying meaning | `.dots`, `.px`, `.py` |
| `d2.nodes(items,{w,h})` / `d2.edges(links)` | boxes and the links between them | `.index[id]`, `.links` |
| `d2.swimlanes(names)` / `d2.timeline({from,to,events})` | ownership, real elapsed time | `.lanes`, `.cover(a,b)`, `.marks` |
| `d2.uiFrame({x,y,w,h,title,dark})` | an interface | `.screen`, `.row(i,{label,value,state})` |
| `d2.cursor()` / `d2.toast(text)` | a person acting, a system answering | `.move(x,y)`, `.click(t)`, `.show(t)` |
| `d2.formula(mathml,{x,y,w,h,size})` | the operation itself | native MathML, measured for contrast |
| `d2.callout(text,x,y,{to})` | a label with a leader line | |

Plus the primitives `d2.text`, `d2.line`, `d2.box`, `d2.el`, `d2.group`, and `d2.mix(a,b,t)` for colour blending.

Charts stay separate: `beat.chart` binds a declared metric with its unit, rounding and source panel. Use a chart when the numbers are evidence, and the kit when the picture is the explanation. Chart boxes accept `"place": "right" | "left" | "bottom-right" | "bottom" | "top-right" | "full"` instead of pixels, and `"highlight"` names the row that gets the accent instead of always accenting the last.

Two worked examples live in `assets/examples`: `incident` (a postmortem: timeline, fault tree, nodes and edges) and `attention` (a lecture: heatmap of q·k/√d, causal mask, softmax, temperature curves, MathML). Both run at zero WebGL draw calls and pass every gate.

Start from one with `python scripts/deck.py new "P" --example incident` or `--example attention`.
