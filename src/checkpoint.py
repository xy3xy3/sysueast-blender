"""Populate and archive scene data, no render and no GUI evaluation."""
from pathlib import Path
import os,sys,bpy
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
import sequence,assemble,shading
assert os.environ.get('CAMPUS_DETAIL')
del os.environ['CAMPUS_DETAIL']
sc=assemble.init('CYCLES',16,1920);assemble.build_parts();assemble.make_heroes('all')
shading.sky(sc,'spring');shading.atmos(sc)
sequence.animate(sc)
assemble.configure_view(sc)
print('Checkpoint: objects',len(bpy.data.objects),'meshes',len(bpy.data.meshes),'polygons',sum(len(m.polygons) for m in bpy.data.meshes),flush=True)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'build/campus_stage.blend'),compress=True)
