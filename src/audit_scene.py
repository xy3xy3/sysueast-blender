"""Audit the reopened, packaged .blend without rendering or changing it."""
import bpy,sys,numpy as np,json,math
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from sequence import SHOTS,TOTAL,FPS,WIDTH,HEIGHT,sample
s=bpy.context.scene
r=s.render
assert (r.resolution_x,r.resolution_y,r.resolution_percentage,r.fps,r.fps_base)==(WIDTH,HEIGHT,100,FPS,1.0)
assert s.frame_start==1 and s.frame_end==TOTAL
assert len(s.timeline_markers)==len(SHOTS)
assert r.use_motion_blur and abs(r.motion_blur_shutter-.42)<.001
assert not bpy.data.libraries and not r.use_sequencer
assert len(s.sequence_editor.strips)==1
sound=s.sequence_editor.strips[0]
assert sound.sound.packed_file and sound.content_start==1 and abs(sound.duration-TOTAL)<2
maps=[i for i in bpy.data.images if i.source=='FILE' and i.users>0]
print('Images',[(a.name,len(a.packed_files)) for a in maps],flush=True)
assert len(maps)>=8
assert all(im.packed_files for im in maps)
assert all(f.packed_file for f in bpy.data.fonts if f.filepath and f.filepath!='<builtin>' and f.users>0)
assert all(not o.animation_data for o in s.objects if '铜像' in o.name)
assert any('铜像' in o.name for o in s.objects)
assert sum(o.name.startswith('漫步') for o in s.objects)==29
assert sum(k.name.startswith('步行者') and k.data.shape_keys is not None for k in bpy.data.objects)==8
for ob in bpy.data.objects:
    if ob.name.startswith('步行者'):
        assert len(ob.data.shape_keys.key_blocks)==17 and abs(ob.data.shape_keys.key_blocks[-1].frame-160)<.001
rows=[]
for shot in SHOTS:
    first=shot['start'];last=shot['end']
    for fr in [first,(first+last)//2,last]:
        s.frame_set(fr);cam=s.camera
        assert cam.name.startswith(f"{shot['number']:02} ")
        pos,aim,lens=sample(shot,(fr-first)/(last-first))
        assert np.linalg.norm(np.array(cam.location)-pos)<.16, (fr,pos,list(cam.location))
        assert abs(cam.data.lens-lens)<.13
        root=s.world.node_tree.nodes
        assert all((root[key].inputs[0].default_value>.9)==(shot['style']==key) for key in ('day','gold'))
        rows.append(dict(frame=fr,cam=cam.name,lens=cam.data.lens))
s.frame_set(574)
who=bpy.data.objects['步行者 0'].data.shape_keys;t1=who.eval_time
s.frame_set(579);assert abs(who.eval_time-t1)>1.
s.frame_set(1)
data=dict(blender=bpy.app.version_string,dimensions=[r.resolution_x,r.resolution_y],fps=r.fps,frames=TOTAL,shots=len(SHOTS),objects=len(s.objects),meshes=len(bpy.data.meshes),mesh_polygons_including_proxies=sum(len(m.polygons) for m in bpy.data.meshes),all_materials=len(bpy.data.materials),instanced_items=sum(o.get('个体数量',0) for o in s.objects),images=[i.name for i in maps],audio_frames=int(sound.duration),marks=len(rows),links=len(bpy.data.libraries))
print('Saved project OK',data,flush=True)
data['camera_samples']=rows
(ROOT/'build/logs/audit_scene.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
