"""Export 中山大学东校园_2026.blend into web-ready chunked GLBs, instanced transforms, and cameras.

Usage:
    blender -b 'output/中山大学东校园_2026.blend' -P src/export_web.py -- --out web/public/models
"""
import argparse
import csv
import json
import math
import struct
import sys
import time
from pathlib import Path

import bpy
from mathutils import Euler, Matrix, Vector

ROOT = Path(__file__).resolve().parent.parent

# Z-up (Blender) -> Y-up (glTF / Three.js): (x, y, z) -> (x, z, -y)
C_ZUP_TO_YUP = Matrix((
    (1.0, 0.0, 0.0, 0.0),
    (0.0, 0.0, 1.0, 0.0),
    (0.0, -1.0, 0.0, 0.0),
    (0.0, 0.0, 0.0, 1.0),
))
C_INV = C_ZUP_TO_YUP.inverted()

OUTER_PREFIXES = (
    '18 ', '19 ', '20 ', '21 ', '22 ', '23 ', '23A ',
    '24 ', '25 ', '26 ', '31 ', '32 ',
)

INSTANCE_CATEGORIES = {
    '04': 'roadside_trees',
    '05': 'woodland_trees',
    '06': 'garden',
    '27': 'bikes',
    '28': 'traffic',
    '29': 'lights',
    '30': 'people',
}


def parse_args():
    p = argparse.ArgumentParser()
    p.add_argument('--out', default=str(ROOT / 'web/public/models'))
    p.add_argument('--raw-dir', default=str(ROOT / 'build/web_raw'))
    p.add_argument('--arch-decimate', type=float, default=1.0,
                   help='Optional decimation ratio for non-hero buildings (<1.0 enables)')
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    return p.parse_args(argv)


def sanitize_materials():
    """Convert procedural Cycles node graphs into clean glTF-2.0 Principled BSDF materials."""
    cleaned = 0
    for m in bpy.data.materials:
        if not m.use_nodes or not m.node_tree:
            continue
        nt = m.node_tree
        bsdf = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)

        base_col = tuple(m.diffuse_color[:4])
        rough = float(m.roughness)
        metal = float(m.metallic)
        em_col = (0.0, 0.0, 0.0, 1.0)
        em_str = 0.0
        coat_w = 0.0
        coat_r = 0.1
        ior = 1.5

        if bsdf:
            if 'Emission Strength' in bsdf.inputs and not bsdf.inputs['Emission Strength'].is_linked:
                em_str = float(bsdf.inputs['Emission Strength'].default_value)
            if 'Emission Color' in bsdf.inputs and not bsdf.inputs['Emission Color'].is_linked:
                em_col = tuple(bsdf.inputs['Emission Color'].default_value[:4])
            elif em_str > 0:
                em_col = base_col
            if 'Coat Weight' in bsdf.inputs and not bsdf.inputs['Coat Weight'].is_linked:
                coat_w = float(bsdf.inputs['Coat Weight'].default_value)
            if 'Coat Roughness' in bsdf.inputs and not bsdf.inputs['Coat Roughness'].is_linked:
                coat_r = float(bsdf.inputs['Coat Roughness'].default_value)
            if 'IOR' in bsdf.inputs and not bsdf.inputs['IOR'].is_linked:
                ior = float(bsdf.inputs['IOR'].default_value)

        # Preserve leaf slight self-illumination gently so foliage doesn't crush to black
        if 'leaf_' in m.name:
            em_col = base_col
            em_str = min(em_str, 0.04)

        nt.nodes.clear()
        out = nt.nodes.new('ShaderNodeOutputMaterial')
        b = nt.nodes.new('ShaderNodeBsdfPrincipled')
        b.inputs['Base Color'].default_value = base_col
        b.inputs['Roughness'].default_value = rough
        b.inputs['Metallic'].default_value = metal
        if 'IOR' in b.inputs:
            b.inputs['IOR'].default_value = ior
        if em_str > 0.001 and 'Emission Strength' in b.inputs:
            b.inputs['Emission Color'].default_value = em_col
            b.inputs['Emission Strength'].default_value = em_str
        if coat_w > 0.01 and 'Coat Weight' in b.inputs:
            b.inputs['Coat Weight'].default_value = coat_w
            b.inputs['Coat Roughness'].default_value = coat_r
        nt.links.new(b.outputs['BSDF'], out.inputs['Surface'])
        cleaned += 1
    print(f'[export_web] Sanitized {cleaned} materials for glTF 2.0', flush=True)


def top_collection_name(obj):
    scene_col = bpy.context.scene.collection
    for col in obj.users_collection:
        # Walk up to find top-level child of scene.collection
        if col in scene_col.children.values():
            return col.name
        for top in scene_col.children:
            if col.name in [c.name for c in top.children_recursive]:
                return top.name
    return obj.users_collection[0].name if obj.users_collection else ''


def is_outer_collection(col_name):
    return any(col_name.startswith(p) for p in OUTER_PREFIXES)


def choose_prototype_source(orig_obj):
    """Pick clean low-poly proxy for dense foliage while keeping hero palms/trees/vehicles crisp."""
    name = orig_obj.name
    proxy_col = bpy.data.collections.get('B · 视口代理')
    proxy = proxy_col.objects.get('预览 · ' + name) if proxy_col else None

    # Use clean volumetric canopy proxies for dense trees/shrubs/grass so leaf clusters never collapse
    if proxy and name.startswith(('华南乔木 0.', '华南乔木 1.', '华南乔木 2.', '灌木', '绿篱', '麦冬草', '草尖')):
        return proxy, None, True  # (source_obj, decimate_target, smooth_crown)

    # Hero big trees (34 instances) & royal palms (46 instances): keep organic leaves with gentle decimation
    if name.startswith('华南乔木 3.'):
        return orig_obj, 6000, False
    if name.startswith('大王椰'):
        return orig_obj, 2200, False
    if name.startswith('路口指引牌'):
        return orig_obj, 600, False
    return orig_obj, None, False


def export_cameras(out_dir: Path):
    """Export all 23 film shots + 6 bonus cameras in Three.js Y-up coordinates."""
    scene = bpy.context.scene
    depsgraph = bpy.context.evaluated_depsgraph_get()

    shot_meta = {}
    csv_path = ROOT / 'output/镜头表.csv'
    if csv_path.exists():
        with open(csv_path, encoding='utf-8-sig') as f:
            for row in csv.DictReader(f):
                idx = int(row['镜号'])
                shot_meta[idx] = {
                    'index': idx,
                    'title': row['镜头'].strip(),
                    'in_frame': int(row['入帧']),
                    'out_frame': int(row['出帧（含）']),
                    'duration': float(row['时长（秒）']),
                }

    def sample_cam(cam_obj, frame):
        scene.frame_set(frame)
        depsgraph.update()
        ev = cam_obj.evaluated_get(depsgraph)
        mw = ev.matrix_world.copy()
        pos_b = mw.translation
        fwd_b = (mw.to_3x3() @ Vector((0.0, 0.0, -1.0))).normalized()

        # Estimate a smart OrbitControls target via raycast or ground plane intersection
        hit, loc, _norm, _idx, _obj, _mat = scene.ray_cast(depsgraph, pos_b + fwd_b * 1.0, fwd_b, distance=1800.0)
        if hit:
            dist = max(18.0, min((loc - pos_b).length, 450.0))
        elif fwd_b.z < -0.05:
            t = max(25.0, min((8.0 - pos_b.z) / fwd_b.z, 450.0))
            dist = t
        else:
            dist = 140.0
        tgt_b = pos_b + fwd_b * dist

        pos_y = C_ZUP_TO_YUP @ pos_b
        tgt_y = C_ZUP_TO_YUP @ tgt_b

        cam_data = ev.data
        lens = float(cam_data.lens)
        sw = float(cam_data.sensor_width)
        sh = sw * 9.0 / 16.0
        vfov = math.degrees(2.0 * math.atan(sh / (2.0 * max(lens, 1.0))))
        return {
            'pos': [round(pos_y.x, 3), round(pos_y.y, 3), round(pos_y.z, 3)],
            'target': [round(tgt_y.x, 3), round(tgt_y.y, 3), round(tgt_y.z, 3)],
            'fov': round(vfov, 2),
            'lens': round(lens, 1),
        }

    shots = []
    cam_col = bpy.data.collections.get('00  导演台 · 23 个镜头')
    if cam_col:
        for obj in sorted(cam_col.objects, key=lambda o: o.name):
            if obj.type != 'CAMERA':
                continue
            prefix = obj.name.split('/')[0].strip()
            try:
                idx = int(prefix)
            except ValueError:
                continue
            meta = shot_meta.get(idx, {'index': idx, 'title': obj.name, 'in_frame': 1, 'out_frame': 1, 'duration': 4.5})
            mid = (meta['in_frame'] + meta['out_frame']) // 2
            s_start = sample_cam(obj, meta['in_frame'])
            s_mid = sample_cam(obj, mid)
            s_end = sample_cam(obj, meta['out_frame'])
            shots.append({
                'id': f'shot_{idx:02d}',
                'index': idx,
                'name': meta['title'],
                'group': 'film',
                'duration': meta['duration'],
                'start': s_start,
                'mid': s_mid,
                'end': s_end,
            })

    bonus_col = bpy.data.collections.get('00A  拓展机位 · 不参与时间轴切换')
    if bonus_col:
        for i, obj in enumerate(sorted(bonus_col.objects, key=lambda o: o.name), start=1):
            if obj.type != 'CAMERA':
                continue
            s = sample_cam(obj, 1)
            label = obj.name.replace('备选 · ', '').strip()
            shots.append({
                'id': f'bonus_{i:02d}',
                'index': 100 + i,
                'name': label,
                'group': 'overview',
                'duration': 5.0,
                'start': s,
                'mid': s,
                'end': s,
            })

    scene.frame_set(1)
    out_path = out_dir / 'cameras.json'
    out_path.write_text(json.dumps({'shots': shots}, ensure_ascii=False, indent=2), encoding='utf-8')
    print(f'[export_web] Exported {len(shots)} cameras -> {out_path}', flush=True)


def export_instances_and_prototypes(raw_dir: Path, out_dir: Path):
    """Extract all GeometryNodes instances into instances.bin + instances.json and export decimated prototypes."""
    scene = bpy.context.scene
    proto_map = {}  # proto_name -> {id, obj, groups: {cat: [matrices]}}

    total_inst = 0
    for obj in scene.objects:
        n = obj.get('个体数量', 0)
        if not n or obj.type != 'MESH':
            continue
        mod = next((m for m in obj.modifiers if m.type == 'NODES' and m.node_group), None)
        if not mod:
            continue
        proto = None
        for nd in mod.node_group.nodes:
            if nd.type == 'OBJECT_INFO' and nd.inputs['Object'].default_value:
                proto = nd.inputs['Object'].default_value
                break
        if not proto or proto.type != 'MESH':
            continue

        col_name = top_collection_name(obj)
        col_prefix = col_name.split(' ')[0]
        cat = INSTANCE_CATEGORIES.get(col_prefix, 'other')

        me = obj.data
        count = len(me.vertices)
        if count == 0:
            continue

        rot_attr = me.attributes.get('姿态')
        scl_attr = me.attributes.get('比例')
        mw = obj.matrix_world

        entry = proto_map.setdefault(proto.name, {'obj': proto, 'by_cat': {}})
        buf = entry['by_cat'].setdefault(cat, [])

        for i in range(count):
            loc = me.vertices[i].co
            rot = rot_attr.data[i].vector if rot_attr else Vector((0.0, 0.0, 0.0))
            scl = scl_attr.data[i].vector if scl_attr else Vector((1.0, 1.0, 1.0))
            m_b = mw @ Matrix.LocRotScale(loc, Euler((rot.x, rot.y, rot.z), 'XYZ'), scl)
            m_y = C_ZUP_TO_YUP @ m_b @ C_INV
            # Store top 3 rows (12 float32s)
            buf.extend((
                m_y[0][0], m_y[0][1], m_y[0][2], m_y[0][3],
                m_y[1][0], m_y[1][1], m_y[1][2], m_y[1][3],
                m_y[2][0], m_y[2][1], m_y[2][2], m_y[2][3],
            ))
        total_inst += count

    # Write instances.bin and manifest instances.json
    manifest_groups = []
    bin_chunks = []
    float_offset = 0

    proto_id_map = {}
    for idx, pname in enumerate(sorted(proto_map.keys())):
        pid = f'p_{idx:03d}'
        proto_id_map[pname] = pid
        for cat, floats in sorted(proto_map[pname]['by_cat'].items()):
            cnt = len(floats) // 12
            if cnt == 0:
                continue
            bin_chunks.append(struct.pack(f'<{len(floats)}f', *floats))
            manifest_groups.append({
                'protoId': pid,
                'protoName': pname,
                'category': cat,
                'count': cnt,
                'floatOffset': float_offset,
            })
            float_offset += len(floats)

    bin_path = out_dir / 'instances.bin'
    bin_path.write_bytes(b''.join(bin_chunks))
    json_path = out_dir / 'instances.json'
    json_path.write_text(json.dumps({
        'totalInstances': total_inst,
        'strideFloats': 12,
        'groups': manifest_groups,
    }, ensure_ascii=False, indent=2), encoding='utf-8')
    print(f'[export_web] Exported {total_inst} instances ({len(manifest_groups)} groups, {bin_path.stat().st_size / 1e6:.2f} MB)', flush=True)

    # Create temporary decimated copies of all used prototypes and export as props_prototypes.glb
    tmp_col = bpy.data.collections.new('_web_export_protos')
    scene.collection.children.link(tmp_col)

    created = []
    before_polys = 0
    after_polys = 0
    for pname, pid in proto_id_map.items():
        orig = proto_map[pname]['obj']
        src_obj, target, smooth_crown = choose_prototype_source(orig)
        me_copy = src_obj.data.copy()
        me_copy.name = pid
        if smooth_crown:
            # Smooth-shade foliage proxies so crowns look soft & organic rather than faceted
            me_copy.polygons.foreach_set('use_smooth', [True] * len(me_copy.polygons))
        ob = bpy.data.objects.new(pid, me_copy)
        ob.location = (0.0, 0.0, 0.0)
        ob.rotation_euler = (0.0, 0.0, 0.0)
        ob.scale = (1.0, 1.0, 1.0)
        tmp_col.objects.link(ob)

        cur_p = len(me_copy.polygons)
        before_polys += len(orig.data.polygons)
        if target and cur_p > target * 1.15:
            ratio = max(0.08, min(1.0, target / cur_p))
            mod = ob.modifiers.new('Decimate', 'DECIMATE')
            mod.decimate_type = 'COLLAPSE'
            mod.ratio = ratio
            mod.use_collapse_triangulate = True
            bpy.context.view_layer.objects.active = ob
            bpy.ops.object.modifier_apply(modifier=mod.name)
        after_polys += len(ob.data.polygons)
        created.append(ob)

    bpy.ops.object.select_all(action='DESELECT')
    for ob in created:
        ob.select_set(True)

    raw_proto = raw_dir / 'props_prototypes.glb'
    bpy.ops.export_scene.gltf(
        filepath=str(raw_proto),
        export_format='GLB',
        use_selection=True,
        export_apply=True,
        export_texcoords=False,
        export_normals=True,
        export_materials='EXPORT',
        export_animations=False,
        export_yup=True,
    )
    print(f'[export_web] Exported {len(created)} prototypes: {before_polys:,} -> {after_polys:,} polys ({raw_proto.stat().st_size / 1e6:.2f} MB raw)', flush=True)

    # Clean up temporary prototype copies
    for ob in created:
        me = ob.data
        bpy.data.objects.remove(ob, do_unlink=True)
        bpy.data.meshes.remove(me, do_unlink=True)
    bpy.data.collections.remove(tmp_col)


def export_static_chunk(objs, out_path: Path, label: str):
    bpy.ops.object.select_all(action='DESELECT')
    polys = 0
    for ob in objs:
        ob.hide_viewport = False
        ob.hide_set(False)
        ob.select_set(True)
        polys += len(ob.data.polygons)

    t0 = time.time()
    bpy.ops.export_scene.gltf(
        filepath=str(out_path),
        export_format='GLB',
        use_selection=True,
        export_apply=True,
        export_texcoords=False,
        export_normals=True,
        export_materials='EXPORT',
        export_animations=False,
        export_yup=True,
    )
    print(f'[export_web] Exported {label}: {len(objs)} objs, {polys:,} polys -> {out_path.name} ({out_path.stat().st_size / 1e6:.2f} MB raw, {time.time()-t0:.1f}s)', flush=True)


def main():
    args = parse_args()
    out_dir = Path(args.out).resolve()
    raw_dir = Path(args.raw_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    raw_dir.mkdir(parents=True, exist_ok=True)

    t0 = time.time()
    bpy.context.scene.frame_set(1)
    sanitize_materials()
    export_cameras(out_dir)
    export_instances_and_prototypes(raw_dir, out_dir)

    core_objs = []
    outer_objs = []
    for ob in bpy.context.scene.objects:
        if ob.type != 'MESH':
            continue
        if ob.get('个体数量', 0) > 0:
            continue
        col_name = top_collection_name(ob)
        if is_outer_collection(col_name):
            outer_objs.append(ob)
        else:
            core_objs.append(ob)

    export_static_chunk(core_objs, raw_dir / 'campus_core.glb', 'campus_core')
    export_static_chunk(outer_objs, raw_dir / 'campus_outer.glb', 'campus_outer')
    print(f'[export_web] All raw exports done in {time.time() - t0:.1f}s', flush=True)


if __name__ == '__main__':
    main()
