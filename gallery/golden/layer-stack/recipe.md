Plates as a group with ribs, opacity driven by whether the row has passed them:

```js
const plate=new T.Group();
plate.add(new T.Mesh(new T.BoxGeometry(10.6,.05,3.1),
  new T.MeshStandardMaterial({color:new T.Color(C.body),transparent:true,opacity:0,depthWrite:false})));
[1.55,-1.55].forEach(z=>{const r=kit.solid(10.6,.07,.085,'trim',.02);r.position.z=z;plate.add(r)});
// per frame
const passed=plate.position.y<rowY+.1;
plate.userData.skin.material.opacity=.26*stack*(passed?.4:1);
```

The ribs are what make the plate read as a slab rather than a haze. `depthWrite:false` keeps the stack from fighting itself.
