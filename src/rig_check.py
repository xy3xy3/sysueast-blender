"""Smoke-test the camera/lighting rig without loading any heavy scene geometry."""
from pathlib import Path
import os,sys,bpy
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
import sequence,assemble,shading
sc=assemble.init('CYCLES',4,1920);shading.sky(sc,'spring');shading.atmos(sc)
sequence.animate(sc)
print('GN available',hasattr(bpy.types,'GeometryNodeIsViewport'))
for q in sequence.SHOTS:
    i=q['start'];sc.frame_set(i)
    print('RIG',i,sc.camera.name,'eye',list(map(lambda v:round(v,2),sc.camera.location)),sc.world.node_tree.nodes['gold'].inputs[0].default_value)
    assert (sc.camera.location-sequence.Vector(q['e0'])).length<.12 if hasattr(sequence,'Vector') else sc.camera.name.startswith(str(q['number']).zfill(2))
print('RIG complete')
