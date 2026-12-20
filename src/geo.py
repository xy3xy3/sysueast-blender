"""OSM context, July 2026 survey alignment & conversion to a metric Blender local grid."""
import json, math, sys, os
import shapely as sh
from shapely import geometry as g, ops
from survey import BASE, Map
def pos(lon,lat):
    return ((lon-113.3864123)*102494.4, (lat-23.069294)*110744.81)
def ways(group='near'):
    for e in json.load(open(BASE/f'references/maps/osm_{group}.json'))['elements']:
        coords=[pos(z['lon'],z['lat']) for z in e['geometry'] if z]
        if len(coords)<2:continue
        t=e['tags']
        closed=coords[0]==coords[-1] and len(coords)>3
        if closed and ('highway' not in t or t.get('area')=='yes'):shape=g.Polygon(coords).buffer(0)
        else:shape=g.LineString(coords)
        if shape.is_empty: continue
        yield e['id'],t,shape
def report():
    m=Map((-1000,-1120,640,840),.82)
    ix=0
    for i,t,p in ways():
        x,y=map(round,p.centroid.coords[0])
        if t.get('natural')=='water':m.show(p,'#59a7c9')
        if 'highway' in t:m.show(p,'#b5a38f',w=1)
        if not 'building' in t:continue
        if (-800<x<482 and -1050<y<620 and y>.62*x-1020 and x<y*.4+443):
            ix+=1
            m.show(p,'#95b791','#315253')
            m.txt((x,y),ix,size=11)
            print(ix, i, t.get('name','--'), t.get('building:levels','?'), x,y,int(p.area))
        else:m.show(p,'#e1d6c9')
    m.end('build/maps/osm.png')
if __name__=='__main__':
    report()

def water_relations():
    for rel in json.load(open(BASE/'references/maps/osm_water_full.json'))['elements']:
        def collect(role):
            a=[g.LineString([pos(pt['lon'],pt['lat']) for pt in f.get('geometry',[])]) for f in rel['members'] if f['type']=='way' and f['role']==role and len(f.get('geometry',[]))>1]
            return sh.union_all(list(ops.polygonize(a)))
        p=collect('outer').buffer(0).difference(collect('inner').buffer(0))
        yield rel['id'],rel['tags'],p
