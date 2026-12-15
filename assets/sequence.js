// Modules share a stage and resources. Only the current location and its fly-through partner update.
async function sequence(env, shared) {
  const {T,beats,scene}=env, groups=new Map();
  for(const [id,build] of Object.entries(locationFactories)){
    const start=beats.findIndex(b=>b.scene===id);
    const length=beats.filter(b=>b.scene===id).length;
    const root=new T.Group();root.visible=false;root.name=id;scene.add(root);
    const draw=await build({...env,...shared,root,start,length});
    if(typeof draw!=='function')throw Error('Expected frame handler for '+id);
    groups.set(id,{start,length,root,draw});
  }
  return frame=>{
    const {x,beat,start,end,edit}=frame;
    if(!groups.has(beat.scene))throw Error('Unbuilt location '+beat.scene);
    for(const [id,g] of groups){
      const active=id===beat.scene;
      const crossing=edit==='fly' && x>start && x<end && (id===beats[start].scene||id===beats[end].scene);
      g.root.visible=active||crossing;
      if(g.root.visible)g.draw({...frame,active,k:Math.max(0,Math.min(g.length-1,x-g.start))});
    }
  };
}
