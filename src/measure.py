"""Export the generated Blender-only landmark footprints for the coverage proof.
No file from a prior Blender session or user session is opened."""
import os,sys,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
import numpy as np,bpy,assemble
if os.environ.get('CAMPUS_DETAIL')!='1':raise SystemExit(1)
bpy.ops.wm.read_factory_settings(use_empty=True)
assemble.make_heroes('all')
bpy.context.view_layer.update()
where=ROOT/'build/maps/hero';where.mkdir(parents=True,exist_ok=True)
for j,o in enumerate(bpy.context.scene.objects):
    if o.type!='MESH':continue
    m=o.data;n=len(m.vertices);v=np.empty(n*3,'f4');m.vertices.foreach_get('co',v)
    T=np.array(o.matrix_world,dtype='f4');v=v.reshape((-1,3))@T[:3,:3].T+T[:3,3]
    if len(v)==0 or v[:,2].max()<1.8:continue
    a=np.empty(len(m.loops),'i4');m.loops.foreach_get('vertex_index',a)
    off=np.empty(len(m.polygons)+1,'i4');m.polygons.foreach_get('loop_start',off[:-1]);off[-1]=len(a)
    np.savez(where/(str(j)+'.npz'),meta=json.dumps(dict(origin=(0,0,0),angle=0,name=o.name),ensure_ascii=False),v=v,n=np.diff(off),loops=a)
print('Blender landmark geometry measured',len(list(where.glob('*.npz'))))
