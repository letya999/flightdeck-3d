function createShow({T,scene,studio,track}) {
  scene.background=new T.Color(0x161416);
  studio();
  const shape=new T.RoundedBoxGeometry(.88,.64,.88,4,.1);
  const layers=[];
  for(let i=-1;i<=1;i++){
    const layer=new T.Group();
    const material=new T.MeshStandardMaterial({color:i?0xe7dccc:0xf74b31,metalness:.23,roughness:.32});
    for(let j=0;j<8;j++){
      const piece=new T.Mesh(shape,material);
      piece.position.set(j%4-1.5,0,Math.floor(j/4)-.5);
      layer.add(piece);
    }
    scene.add(layer);layers.push(layer);
  }
  return ({x})=>{
    layers.forEach((layer,i)=>{
      layer.position.y=(i-1)*track(x,[[0,.68],[.85,1.72],[2,.92]]);
      layer.position.z=(i-1)*track(x,[[1,0],[2,2.45]]);
      layer.rotation.y=track(x,[[.2,0],[1,.26],[2,-.6]]);
    });
  };
}
