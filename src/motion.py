"""Bake an understated campus traffic layer to Blender data blocks without frame handlers."""
import bpy,math,numpy as np,json
from pathlib import Path
from mathutils import Vector
from sequence import interpolate,FPS,SHOTS,ROOT
def apply():
    from assemble import collection
    db=ROOT/'src'/'data'/'traffic.json'
    if not db.exists():return
    col=collection('31  动态 · 骑行与通勤')
    def clone(source,name,parent=None):
        data=bpy.data.objects.get(source)
        if not data:return None
        ob=bpy.data.objects.new(name,data.data);col.objects.link(ob)
        if parent:ob.parent=parent
        return ob
    def span(o,a,b,fr):
        vec=b-a;o.location=a;o.scale=(1.,1.,vec.length);o.rotation_mode='QUATERNION'
        o.rotation_quaternion=vec.to_track_quat('Z','Y')
        for ch in ('location','scale','rotation_quaternion'):o.keyframe_insert(ch,frame=fr)
    for entry in json.loads(db.read_text()):
        name=entry['name'];obj=clone(entry['key'],name)
        if obj is None:continue
        s=entry['scale'];obj.scale=(s,s,s)
        coords=np.array(entry['points']);length=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(coords,axis=0),axis=1))]
        a=entry['start'];b=entry['end'];distance=length[-1]
        def xy(d):return np.array([np.interp(d,length,coords[:,k]) for k in (0,1)])
        last=None
        for f in range(a,b+4,4 if len(coords)>2 else b-a):
            t=min(1.,(f-a)/(b-a));d=t*distance
            p=xy(d);q=xy(min(d+4.32,distance))-xy(max(0,d-4.32))
            ang=math.atan2(q[1],q[0])
            if last is not None:ang=last+((ang-last+math.pi)%(math.pi*2)-math.pi)
            obj.location=(*p,entry['z']);obj.rotation_euler.z=ang
            obj.keyframe_insert('location',frame=f);obj.keyframe_insert('rotation_euler',frame=f)
            last=ang
        for fr,hide in [(a-1,True),(a,False),(b,False),(b+1,True)]:
            obj.hide_render=hide;obj.keyframe_insert('hide_render',frame=fr)
            obj.hide_viewport=hide;obj.keyframe_insert('hide_viewport',frame=fr)
        interpolate(obj)
        if not entry['rider']:continue
        if entry['key'].startswith('单车车架'):
            for is_front in (False,True):
                wheel=clone(entry['key'].replace('车架','车轮'),name+(' 前轮' if is_front else ' 后轮'),obj)
                wheel.location=(.566 if is_front else -.564,0,.344)
                for t,angle in ((a,0.),(b,distance/(s*.344))):
                    wheel.rotation_euler.y=angle;wheel.keyframe_insert('rotation_euler',frame=t)
                for t,flag in ((a-1,True),(a,False),(b,False),(b+1,True)):
                    wheel.hide_render=flag;wheel.keyframe_insert('hide_render',frame=t)
                interpolate(wheel)
        src=entry['rider'];clone(src+' · 身体',name+' 上身',obj)
        for sign in (-1,1):
            upper=clone(src+' · 大腿',name+' 上',obj);lower=clone(src+' · 小腿',name+' 下',obj);foot=clone(src+' · 鞋',name+' 足',obj)
            for fr in range(a,b+3,3):
                t=(fr-a)/FPS*4.09+sign*math.pi/2.
                hip=Vector((-.213,sign*.105,1.018));ankle=Vector((-.048+.146*math.sin(t),sign*.139,.406+.146*math.cos(t)))
                dp=ankle-hip;right=Vector((-dp.z,0.,dp.x)).normalized()
                knee=(hip+ankle)*.5+right*math.sqrt(max(.005,.424**2-(dp.length/2)**2))
                span(upper,hip,knee,fr);span(lower,knee,ankle,fr)
                foot.location=ankle;foot.keyframe_insert('location',frame=fr)
            for bone in (upper,lower,foot):
                interpolate(bone)
                for fr,hide in [(a-1,True),(a,False),(b,False),(b+1,True)]:
                    bone.hide_render=hide;bone.keyframe_insert('hide_render',frame=fr)
            for sub in obj.children:
                if not sub.animation_data or '上身' in sub.name:
                    for fr,hide in [(a-1,True),(a,False),(b,False),(b+1,True)]:
                        sub.hide_render=hide;sub.keyframe_insert('hide_render',frame=fr)
                for fr,hide in [(a-1,True),(a,False),(b,False),(b+1,True)]:
                    sub.hide_viewport=hide;sub.keyframe_insert('hide_viewport',frame=fr)
def students():
    """Animate linked walkers with a repeated continuous mesh cycle; no drivers."""
    from assemble import collection
    col=collection('32  动态 · 步行与校园生活')
    file=ROOT/'src/data/commute.json'
    if not file.exists():return
    maps=np.load(ROOT/'build/maps/gaits.npz')
    objects={}
    for n,(index,period,start,end,p,q,a,scale) in enumerate(json.loads(file.read_text())):
        key='步行者 '+str(index)
        if key not in objects:
            ob=bpy.data.objects.get(key)
            if ob is None:continue
            for j,vs in enumerate(maps[key]):
                block=ob.shape_key_add(name='步态 '+str(j).zfill(2),from_mix=False)
                block.data.foreach_set('co',vs.ravel());block.interpolation='KEY_LINEAR'
            block=ob.shape_key_add(name='步态 · 闭环',from_mix=False)
            block.data.foreach_set('co',maps[key][0].ravel());block.interpolation='KEY_LINEAR'
            keys=ob.data.shape_keys;keys.use_relative=False
            for t,value in ((index*.73,0.),(index*.73+period,160.)):
                keys.eval_time=value;keys.keyframe_insert('eval_time',frame=t)
            interpolate(keys)
            for layer in keys.animation_data.action.layers:
                for strip in layer.strips:
                    for bag in strip.channelbags:
                        for fc in bag.fcurves:fc.modifiers.new('CYCLES')
            objects[key]=ob
        walker=bpy.data.objects.new(f'漫步 {n+1:02}',objects[key].data);col.objects.link(walker)
        walker.scale=(scale,)*3;walker.rotation_euler.z=a
        for t,loc in ((start,p),(end,q)):
            walker.location=loc;walker.keyframe_insert('location',frame=t)
        for t,on in ((start-1,True),(start,False),(end,False),(end+1,True)):
            for channel in ('hide_render','hide_viewport'):
                setattr(walker,channel,on);walker.keyframe_insert(channel,frame=t)
        interpolate(walker)
    maps.close()
