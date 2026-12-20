"""Low-cost single-CPU preview for checking the planned flight. No changes to source meshes."""
import sys,os,json,math,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from mathutils import Vector
import bpy,numpy as np
import assemble,sequence,shading
from functools import lru_cache
def lightweight():
    from math import tau,sin,cos
    scene=assemble.init('CYCLES',2,544)
    scene.cycles.max_bounces=1;scene.cycles.diffuse_bounces=0;scene.cycles.glossy_bounces=0
    scene.cycles.device='CPU';scene.render.threads_mode='FIXED';scene.render.threads=1
    scene.cycles.use_denoising=False
    scene.render.image_settings.compression=2
    scene.render.use_motion_blur=False
    real_get=shading.get
    @lru_cache(None)
    def swatch(name):
        v=shading.PALETTE.get(name,[None])[0] or name.split('_')[-1]
        m=bpy.data.materials.new(name)
        m.diffuse_color=shading.rgb(v)
        return m
    def addmesh(name,coords,indices,count,mi,mats,loc,angle):
        me=bpy.data.meshes.new(name)
        me.vertices.add(len(coords));me.vertices.foreach_set('co',coords.astype('f4',copy=False).ravel())
        me.loops.add(len(indices));me.loops.foreach_set('vertex_index',indices.astype('i4',copy=False))
        me.polygons.add(len(count));me.polygons.foreach_set('loop_start',(np.cumsum(count)-count).astype('i4'))
        for mat in mats:me.materials.append(swatch(mat))
        me.polygons.foreach_set('material_index',mi.astype('i4',copy=False))
        me.update(calc_edges=True)
        o=bpy.data.objects.new(name,me);o.location=loc;o.rotation_euler.z=angle
        scene.collection.objects.link(o)
        return o
    for path in (ROOT/'build/parts').glob('*/*.npz'):
        with np.load(path) as d:
            cfg=json.loads(str(d['meta']))
            if cfg['prototype']:continue
            z=cfg['zone']
            v=d['v'];ix=d['loops'];n=d['n'];mi=d['mi']
            th={'entry':.017,'study':.55,'north':.48,'dorm':1.7,'city':2.5,'west':1.46,'plinth':.0008}.get(z,.146)
            if z=='land' and '交通标线' not in path.name:th=.015
            o=np.cumsum(n)-n;a=v[ix[o]];b=v[ix[o+1]];c=v[ix[o+2]]
            sel=(np.linalg.norm(np.cross(b-a,c-a),axis=1)>th)|(n>5)
            if not sel.any():continue
            idx=ix[np.repeat(sel,n)];unique,inv=np.unique(idx,return_inverse=True)
            addmesh(cfg['name'],v[unique],inv,n[sel],mi[sel],cfg['materials'],cfg['origin'],cfg['angle'])
    # Baked low-polygon silhouettes for composition and occlusion. Use the same centre, scale and rotation as the full trees.
    forest=np.load(ROOT/'build/parts/grove/placements.inst')
    for k,t in enumerate(forest.keys()):
        inst=forest[t]
        if t.startswith('华南'):
            if t.startswith('华南乔木 0'):inst=inst[::2]
            h=11.8;width=4.5;z0=.42
        elif t.startswith('大王椰'):h=13.83;width=2.81;z0=.7
        elif t.startswith('灌木') or t.startswith('绿篱'):h=1.41;width=.68;z0=.115
        else:continue
        vs=[(0,0,h)]+[(width*cos(tau*j/5),width*sin(tau*j/5),h*.702) for j in range(5)]+[(0,0,h*z0)]
        fs=[[0,1+i,1+(i+1)%5] for i in range(5)]+[[6,1+(i+1)%5,1+i] for i in range(5)]
        if t.startswith(('大','华')):
            vs.extend([(-.28,-.18,-.27),(.26,-.21,-.25),(0,.32,-.28),(0,.02,h*.62)])
            fs.extend([[7,8,10],[8,9,10],[9,7,10]])
        v=inst[:,None,0:3]+np.array(vs,dtype='f')[None,:,:]*inst[:,None,6:9]
        f=(np.arange(len(inst))[:,None,None]*len(vs)+np.array(fs)[None,:,:]).reshape((-1,3))
        sel=np.tile(np.asarray([0]*10+[1]*(len(fs)-10)),len(inst))
        addmesh(t,v.reshape((-1,3)),f.ravel(),np.full(len(f),3),sel,[['#47662a','#527331','#3f602b','#557637'][k%4],'bark'],(0,0,0),0)
    assemble.make_heroes('all')
    w=bpy.data.worlds.new('代理天光');scene.world=w
    if not w.use_nodes:w.use_nodes=True
    w.node_tree.nodes['Background'].inputs[0].default_value=(.32,.438,.622,1.)
    sun=bpy.data.lights.new('key','SUN');obj=bpy.data.objects.new('key',sun);scene.collection.objects.link(obj)
    sun.energy=3.68;sun.color=(1.,.939,.812);sun.angle=.02
    scene.view_settings.look='AgX - Medium High Contrast'
    for s in sequence.SHOTS:
        if len(sys.argv)>sys.argv.index('--')+2 and str(s['number']) not in sys.argv[-1].split(','):continue
        az=math.radians(s['yaw']);el=math.radians(s['alt']);obj.rotation_euler=Vector((cos(az)*cos(el),sin(az)*cos(el),sin(el))).to_track_quat('Z','Y').to_euler()
        for fr in (s['start'],(s['start']+s['end'])//2,s['end']):
            assemble.aim(scene,*sequence.of(fr)[1]);assemble.render(scene,'checks/layout',f'{fr:04}')
if __name__=='__main__':
    assert os.environ['CAMPUS_DETAIL']=='1';lightweight()
