"""Keep the editable campus easy to navigate on Apple Silicon.
Low-poly proxies are used only by the interactive viewport. F12 uses the full crowns.
"""
import bpy,math,numpy as np
from math import cos,sin,pi,tau
def new_proxy(proto):
    me=proto.data;name=proto.name
    if not name.startswith(('华南乔木','绿篱','灌木','大王椰','私家车','两轮','麦冬草','草尖')):return None
    vs=[];fs=[];mi=[]
    def shape(cx,cy,z,w,d,h,profile,mat,n=6):
        o=len(vs)
        for dz,r,rot in profile:
            for k in range(n):
                a=tau*k/n+rot;vs.append((cx+w*r*cos(a),cy+d*r*sin(a),z+h*dz))
        for j in range(len(profile)-1):
            for k in range(n):
                u=o+j*n+k;v=o+j*n+(k+1)%n
                fs.append((u,v,v+n,u+n));mi.append(mat)
        fs.append(tuple(reversed(range(o,o+n))));u=o+(len(profile)-1)*n;fs.append(tuple(range(u,u+n)));mi.extend([mat,mat])
    q=np.zeros(len(me.vertices)*3,'f');me.vertices.foreach_get('co',q);q=q.reshape(-1,3)
    lo=q.min(axis=0);hi=q.max(axis=0);d=hi-lo;c=(lo+hi)*.5
    leaf=next((i for i,m in enumerate(me.materials) if 'leaf_' in m.name and i>=3),0)
    if name.startswith('华南乔木'):
        shape(0,0,0,.26,.26,hi[2]*.56,[(0,1,0),(1,.58,0)],0,4)
        shape(c[0],c[1],hi[2]*.359,d[0]*.434,d[1]*.435,hi[2]*.63,[(0,.54,0),(.44,1.,.36),(.84,.71,0),(1,.22,.16)],leaf)
    elif name.startswith('大王椰'):
        shape(0,0,.01,.25,.25,hi[2]*.87,[(0,1,0),(1,.71,0)],0,5)
        shape(0,0,hi[2]*.65,d[0]*.44,d[1]*.44,d[2]*.37,[(0,.63,0),(.59,1.,.39),(.9,.28,.11)],leaf)
    elif name.startswith('私家车'):
        shape(0,0,.19,2.92,1.25,1.2,[(0,1,pi/4),(.54,1,pi/4),(1,.67,pi/4)],0,4)
    elif name.startswith('两轮'):
        shape(0,0,.22,1.02,.311,.59,[(0,1,pi/4),(1,1,pi/4)],0,4)
    else:
        shape(c[0],c[1],lo[2],d[0]*.448,d[1]*.446,d[2]*.95,[(0,.73,0),(.59,1.,.24),(1,.6,.14)],leaf,5)
    proxy=bpy.data.meshes.new('预览 · '+name);proxy.from_pydata(vs,[],fs)
    for mat in me.materials:proxy.materials.append(mat)
    proxy.polygons.foreach_set('material_index',np.array(mi,'i4'));proxy.update()
    o=bpy.data.objects.new(proxy.name,proxy);o.use_fake_user=True
    return o
def attach(proto,tree,inst,objinfo):
    import shading
    proxy=new_proxy(proto)
    if proxy is None:return
    node,setv=shading.graph(tree)
    objinfo.location=(-880,243)
    preview=node('GeometryNodeObjectInfo',-861,-86);setv(preview,'Object',proxy);setv(preview,'As Instance',True)
    mode=node('GeometryNodeIsViewport',-823,404)
    switch=node('GeometryNodeSwitch',-204,576);switch.input_type='GEOMETRY'
    switch.label='视口简模  /  渲染原模'
    setv(switch,'Switch',mode.outputs[0]);setv(switch,'True',preview.outputs['Geometry']);setv(switch,'False',objinfo.outputs['Geometry'])
    setv(inst,'Instance',switch.outputs[0])
    return proxy
