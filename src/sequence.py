"""Shot list, continuously moving 24 fps camera rig, sun and sky cues.
Distances are in metres. The 36 musical measures are divided into 23 views.
"""
import math,sys,json,os
from pathlib import Path
from math import sin,cos,pi,sqrt,radians
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
FPS=24;WIDTH=1920;HEIGHT=1080
SHOTS=[]
def shot(name,seconds,eye0,eye1,target0,target1,lens0,lens1,arc=(0,0,0),style='spring',yaw=None,alt=None,drift=(0,0,0),velocity=.60):
    fr=SHOTS[-1]['end']+1 if SHOTS else 1
    SHOTS.append(dict(name=name,number=len(SHOTS)+1,start=fr,end=fr+int(round(seconds*FPS))-1,
                      e0=eye0,e1=eye1,d0=target0,d1=target1,l0=lens0,l1=lens1,arc=arc,style=style,yaw=yaw,alt=alt,drift=drift,v=velocity))
# 01–06  North entrance; one short track down the shaded walk.
shot('江岸初见',6,(-51,837,180),(-12,725,140),(-24,243,0),(-8,227,3),37,36,(3,2,1),yaw=38,alt=30,velocity=.75)
shot('北门牌坊',4.5,(10.6,530,6.52),(1.6,513,7.45),(.55,468.4,6.1),(.13,468.8,6.8),38,41,(.7,.25,.27),yaw=38,alt=30)
shot('国立中山大学',3,(5.72,486.55,9.93),(.71,485.04,9.26),(.41,471.66,9.09),(-.27,471.67,9.13),49,52,(.09,.32,0),yaw=38,alt=30,velocity=.76)
shot('逸仙大道',4.5,(.71,449,38.71),(.12,377,28.11),(.42,147,4.1),(0,123,6.8),35,41,(.04,.2,.32),yaw=38,alt=30,velocity=.8)
shot('纪念广场',4.5,(-13.07,275.41,6.43),(-3.36,274.38,5.18),(-.31,247.15,3.47),(.09,247.33,3.44),39,43,(.05,.49,.22),yaw=38,alt=30)
shot('树影下的单车',3,(-24.76,190.8,2.47),(-23.92,174.38,2.34),(-17.74,75,4.84),(-14.87,68,5.86),34,35,(.13,.24,.023),yaw=39,alt=30,velocity=.89)
# 07–11  Library, main court and the lake
shot('图书馆',6,(-1.23,176.81,15.42),(.74,135.68,9.31),(0,5.,15.31),(0,9.9,15.04),38,31.5,(-.15,.3,1.12),yaw=46,alt=33,velocity=.65)
shot('活水来湖',4.5,(-187.9,96.,19.97),(-159.,109.68,18.24),(-28.,36.,6.08),(-19.,33.,6.42),36,32.5,(1.,-.67,-.05),yaw=115,alt=35)
shot('书山',4.5,(123,108,72),(70,145,53),(0,4.4,15.2),(0,1,14.8),31.5,33,(2.9,4.6,1.31),yaw=30,alt=35)
shot('公共教学楼与化材楼',4.5,(-65,338,84),(-25,328,65),(141,162,15),(147,165,15.6),37,39,(.8,.4,.12),'day',146,43)
shot('行政会议中心',4.5,(25.,68.,62),(-22.,64.,45),(-76,200,9.8),(-92,196,10.8),35,35,(1.2,2.6,1.32),'day',-36,42)
# 12–16  Research quadrangles, two scales along the valley axis and the western crest
shot('管理学院',4.5,(4,268,100),(-43,274,69),(-134,395,5.3),(-137,394,6),39.5,34.8,(-1.4,-3.9,-.5),'day',-36,42)
shot('国家超级计算广州中心',4.5,(67.6,257,98),(121,268,69),(195,458,15),(207,447,12),33,34,(.7,2.4,.88),'day',-41,40)
shot('谷河两岸',6,(-92,118,125),(-225,47,88),(-457,-192,4),(-525,-241,8),40,41,(-2.24,5.,-.42),'day',-41,40,velocity=.78)
shot('过桥',4.5,(-430.7,-136.12,5.53),(-463.1,-158.9,4.16),(-593,-255,13.1),(-592,-255,12.7),38,38.5,(-.93,.65,-.53),'day',22,39,velocity=.86)
shot('樱园四号',4.5,(-458,-139,66.5),(-506,-178,43.8),(-602.8,-267.,16.8),(-608.,-258.,20.35),41,40,(1.6,-2.4,-1.1),'spring',39,31)
# 17–21  Sports and the living district, reached via the underpass
shot('西田径场',4.5,(-518,-489,162),(-451,-463,142),(-289,-325,1.3),(-295,-324,1.2),34,32,(0,-6.3,.91),'day',-22,41)
shot('体育馆与东田径场',4.5,(213,-442,171),(118,-450,153),(82,-148,5.),(83,-151,6),30,30.5,(0,-4.8,.81),'day',-23,40)
shot('中环东路与格致园',4.5,(-446,-336,102),(-405,-371,77),(-329,-521,7.4),(-340,-508,7.7),35,32,(1.,1.,1.),'day',-8,37)
shot('明德园',4.5,(-336,-308,112),(-303,-366,87),(-135,-517,10),(-108,-520,9),39,38,(.65,-2.,1.2),'day',-112,38)
shot('至善园与慎思园',4.5,(167,-1015,118),(117,-1068,93),(-49,-825,8),(-64,-835,9),34,35,(1.8,-3.,1.4),'day',-35,37)
# 22–23  Late light over the river
shot('回望珠江',6,(-6,-139,80),(3,-29,73),(-3,398,6),(1,467,4),33,35,(1.5,1.,.52),'gold',159,17,velocity=.72)
shot('暮色东园',6,(95,369,96),(168,475,139),(-26,39,16),(-59,76,9),38,37,(2.1,1.4,-.84),'gold',181,14,velocity=.46)
TOTAL=SHOTS[-1]['end']
SECONDS=TOTAL/FPS
assert TOTAL==108*FPS
def sample(shot,u):
    v=shot['v'];t=v*u+(1-v)*(u*u*(3-2*u))
    def interp(a,b,c):return tuple(x+(y-x)*t+4*t*(1-t)*z for x,y,z in zip(a,b,c))
    return interp(shot['e0'],shot['e1'],shot['arc']),interp(shot['d0'],shot['d1'],shot['drift']),shot['l0']*(1-t)+shot['l1']*t
def of(frame):
    s=next((s for s in SHOTS if s['start']<=frame<=s['end']),SHOTS[-1]);return s,sample(s,(frame-s['start'])/(s['end']-s['start']))
def look(shot,scene):
    import shading
    shading.sky(scene,shot['style'],shot['yaw'],shot['alt'])
    nt=scene.compositing_node_group
    if nt:
        c=nt.nodes.get('Air colour')
        if c:c.inputs[7].default_value=(.88,.615,.421,1.) if shot['style']=='gold' else (.55,.74,.92,1.)
def interpolate(idblock,method='LINEAR'):
    if not idblock or not idblock.animation_data or not idblock.animation_data.action:return
    act=idblock.animation_data.action
    for layer in act.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for fc in bag.fcurves:
                    co=np.empty(len(fc.keyframe_points),dtype='i4')
                    for k in fc.keyframe_points:k.interpolation=method
                    fc.update()
def animate(scene):
    """One fully keyed tracking camera per cut prevents any motion blending across edits."""
    import bpy,shading,assemble
    from mathutils import Vector
    scene.render.fps=FPS;scene.render.resolution_x=WIDTH;scene.render.resolution_y=HEIGHT;scene.render.resolution_percentage=100
    scene.frame_start=1;scene.frame_end=TOTAL
    scene.render.filepath='//renders/east_';scene.render.use_motion_blur=True;scene.render.motion_blur_shutter=.42
    scene['片长']='01:48  /  1920 × 1080  /  24 fps'
    scene['坐标']='东校园图书馆地面为原点。+Y 方向为北门，+X 为筱园一侧。单位为米。'
    scene['说明']='各机位独立打帧，时间轴按标记自动切换。植物以实例呈现。渲染前请查看项目说明中的内存保护设置。'
    scene['来源']='广州市规划和自然资源局 2026年7月批后公布图、学校校园地图、实景参考。周边 © OpenStreetMap contributors · ODbL。'
    coll=assemble.collection('00  导演台 · 23 个镜头')
    old=scene.camera
    cameras=[]
    for s in SHOTS:
        label=f"{s['number']:02}  /  {s['name']}"
        cam=bpy.data.cameras.new(label);obj=bpy.data.objects.new(label,cam);coll.objects.link(obj)
        obj.rotation_mode='QUATERNION'
        cam.clip_start=.185;cam.clip_end=39000;cam.lens_unit='MILLIMETERS';cam.sensor_width=36
        last=None
        for i in sorted(set(list(range(s['start']-2,s['end']+2,4))+[s['start'],s['end'],s['end']+2])):
            u=(i-s['start'])/(s['end']-s['start'])
            eye,target,lens=sample(s,u)
            q=(Vector(target)-Vector(eye)).to_track_quat('-Z','Y')
            if last and last.dot(q)<0:q.negate()
            obj.rotation_quaternion=q;obj.location=eye;cam.lens=lens;last=q
            obj.keyframe_insert('location',frame=i)
            obj.keyframe_insert('rotation_quaternion',frame=i)
            cam.keyframe_insert('lens',frame=i)
        for t in (cam,obj):interpolate(t)
        marker=scene.timeline_markers.new(label,frame=s['start']);marker.camera=obj;cameras.append(obj)
    scene.camera=cameras[0]
    bpy.data.objects.remove(old,do_unlink=True)
    # The sky maps and the actual sun are both keyed, including altitude and strength.
    shading.sky(scene,'spring',38,30)
    nt=scene.world.node_tree;node,setv=shading.graph(nt)
    tex=next(it for it in nt.nodes if it.type=='TEX_ENVIRONMENT')
    mapper=next(it for it in nt.nodes if it.type=='MAPPING')
    clamp=next(it for it in nt.nodes if it.type=='VECT_MATH')
    mix=next(it for it in nt.nodes if it.type=='MIX_RGB')
    nt.nodes.get(tex.name).location=(-712,-55)
    envs={}
    out=tex.outputs[0]
    for j,style in enumerate(('day','gold')):
        hdri=shading.SKY[style][0]
        env=node('ShaderNodeTexEnvironment',-718,-360-j*320)
        env.image=bpy.data.images.load(str(ROOT/'assets/pbr'/(hdri+'_4k.hdr')),check_existing=True);setv(env,0,mapper.outputs[0])
        mixenv=node('ShaderNodeMixRGB',-412+j*224,-241-j*260,style);setv(mixenv,1,out);setv(mixenv,2,env.outputs[0]);envs[style]=mixenv
        out=mixenv.outputs[0]
    setv(clamp,0,out)
    sun=bpy.data.objects['岭南 · 日光']
    for s in SHOTS:
        idx=s['start']
        hdri,ambient,bright,power,sunrgb,_,_,expo=shading.SKY[s['style']]
        az=radians(s['yaw']);el=radians(s['alt'])
        sun.rotation_euler=Vector((cos(az)*cos(el),sin(az)*cos(el),sin(el))).to_track_quat('Z','Y').to_euler()
        sun.keyframe_insert('rotation_euler',frame=idx)
        sun.data.energy=power;sun.data.color=sunrgb;sun.data.angle=radians(1.65 if s['style']!='gold' else 1.25)
        for x in ['color','energy','angle']:sun.data.keyframe_insert(x,frame=idx)
        mapper.inputs['Rotation'].default_value[2]=-.62832-az;mapper.inputs['Rotation'].keyframe_insert('default_value',frame=idx)
        for st,me in envs.items():
            me.inputs[0].default_value=1. if st==s['style'] else 0.;me.inputs[0].keyframe_insert('default_value',frame=idx)
        for key,val in ((1,ambient),(2,bright)):
            mix.inputs[key].default_value=(val,val,val,1);mix.inputs[key].keyframe_insert('default_value',frame=idx)
        airlight=nt.nodes['天光']
        airlight.inputs[2].default_value=(.735,.931,1.176,1.) if s['style']!='gold' else (1.06,.98,.95,1.)
        airlight.inputs[2].keyframe_insert('default_value',frame=idx)
        horizon=nt.nodes.get('Horizon');hz=(.88,.615,.421) if s['style']=='gold' else (.55,.74,.92)
        horizon.inputs[2].default_value=tuple(x/bright for x in hz)+(1.,);horizon.inputs[2].keyframe_insert('default_value',frame=idx)
        scene.view_settings.exposure=expo;scene.view_settings.keyframe_insert('exposure',frame=idx)
        if scene.compositing_node_group and (c:=scene.compositing_node_group.nodes.get('Air colour')):
            c.inputs[7].default_value=(.88,.615,.421,1.) if s['style']=='gold' else (.55,.74,.92,1.)
            c.inputs[7].keyframe_insert('default_value',frame=idx)
    for d in (sun,sun.data,nt,scene,scene.compositing_node_group):interpolate(d,'CONSTANT')
    for name in ('pond','river'):
        if name in shading.cache:interpolate(shading.cache[name].node_tree)
    import motion
    motion.apply();motion.students()
    scene.frame_set(1)
    scene.camera=cameras[0]
    for o in scene.objects:o.select_set(False)
    scene.camera.select_set(True);bpy.context.view_layer.objects.active=scene.camera
if __name__=='__main__':
    t=ROOT/'output'/'镜头表.csv'
    import csv
    def tc(f):return f'{f//(FPS*60):02}:{(f//FPS)%60:02}:{f%FPS:02}'
    with open(t,'w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f);w.writerow(['镜号','镜头','起始码 (分:秒:帧)','结束码（不含）','入帧','出帧（含）','时长（秒）','起始镜头 mm','结束镜头 mm'])
        for s in SHOTS:w.writerow([s['number'],s['name'],tc(s['start']-1),tc(s['end']),s['start'],s['end'],(s['end']-s['start']+1)/FPS,s['l0'],s['l1']])
    print('TIMELINE',len(SHOTS),SHOTS[-1]['end'],WIDTH,HEIGHT)
