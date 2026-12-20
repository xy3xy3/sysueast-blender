"""Project-level packaging for the self-contained Blender edition."""
from pathlib import Path
import bpy
import os,shutil
ROOT=Path(__file__).resolve().parents[1]
def attach_music(scene,save):
    # The audio data is packed, but Blender separately checks the sequencer's
    # source filename. Ship a relative stem alongside the self-contained project.
    original=ROOT/'build/score.wav'
    if not original.exists():raise FileNotFoundError(original)
    audio=Path(save).parent/'配乐'/'从江岸到东园.wav'
    audio.parent.mkdir(exist_ok=True,parents=True)
    shutil.copyfile(original,audio)
    seq=scene.sequence_editor or scene.sequence_editor_create()
    strip=seq.strips.new_sound('从江岸到东园 · 原创配乐',str(audio.resolve()),1,1)
    strip.volume=.870964
    scene.render.use_sequencer=False
    return strip
def setup(scene,save):
    import sequence
    from assemble import collection
    from mathutils import Vector
    attach_music(scene,save)
    scene.render.use_simplify=True;scene.cycles.texture_limit_render='2048'
    scene.cycles.texture_limit='512'
    scene.cycles.preview_samples=4
    scene.cycles.seed=711;scene.cycles.use_animated_seed=False
    scene.cycles.transparent_max_bounces=4
    scene.render.image_settings.color_depth='16'
    scene.render.use_motion_blur=True;scene.render.motion_blur_shutter=.42
    scene.render.filepath='//renders/east_'
    scene.render.use_persistent_data=False
    scene.cycles.denoising_prefilter='ACCURATE'
    scene.sync_mode='FRAME_DROP'
    scene.render.fps=24;scene.render.fps_base=1.
    scene.render.resolution_x=1920;scene.render.resolution_y=1080;scene.render.resolution_percentage=100
    scene['制作']='23 组独立运镜，时间线 1–2592。配乐位于视频编辑器，成片的调色、片头与地名由外部脚本合成。'
    # A separate, non-keyed camera bank for editing, including a north-up survey shot.
    col=collection('00A  拓展机位 · 不参与时间轴切换')
    for name,eye,target,lens,span in [
            ('全校园 · 正射俯视',(-152,-216,2132),(-152,-216,0),38,3130),
            ('全校园 · 东侧鸟瞰',(948,800,1067),(-174,-187,4),33,0),
            ('南向 · 生活区与教学区',(-401,-1430,653),(-112,-370,3),32,0),
            ('绿荫下 · 图书馆',(-22,146,2.4),(2.8,7,14),38,0),
            ('教学区 · 谷河',(-364,-77,7),(-588,-252,6),36,0),
            ('北门 · 西侧',(-19,511,6.6),(0,466,5.4),39,0)]:
        data=bpy.data.cameras.new(name);obj=bpy.data.objects.new('备选 · '+name,data);col.objects.link(obj)
        obj.location=eye;obj.rotation_euler=(Vector(target)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
        data.lens=lens;data.sensor_width=36.;data.clip_start=.15;data.clip_end=39500
        if span:data.type='ORTHO';data.ortho_scale=span
    # Scene-local notes stay useful even when this one file is moved to another machine.
    text=bpy.data.texts.new('从这里开始 · 东校园')
    text.write('中山大学广州校区东校园    /    2026\n\n')
    text.write('单位为米。图书馆中心为原点，北门在 +Y 方向。\n')
    text.write('时间轴共 2592 帧，1920 × 1080，24 帧/秒。按空格预览，时间轴标记切换机位。\n')
    text.write('默认打开实体视图。树木、灌木和车辆使用几何节点实例，部分物件在视图中自动简化。\n')
    text.write('“00A”含六个独立观察机位。要自由浏览，请退出相机视角。\n')
    text.write('背景音乐已打包至视频编辑器。地名、片尾和最后的调色在导出 MP4 时加入。\n')
    text.write('成片采取单进程、分批输出线性 EXR，再单独降噪合成。不要同时运行多个高负荷渲染。\n\n')
    text.write('资料依据\n广州市规划和自然资源局《中山大学广州校区东校园总平面设计》，2026-07-27。\n')
    text.write('https://ghzyj.gz.gov.cn/ywpd/cxgh/ghxkgsgb/phgbnew/gbt/2025/content/post_10917536.html\n')
    text.write('校方导览及公示、实景影像。公共轮廓、周边道路与水域 © OpenStreetMap contributors，ODbL。\n')
    text.write('https://www.openstreetmap.org/copyright\n')
    text.write('环境贴图和部分表面纹理由 Poly Haven 提供。原创配乐使用 VSCO 2 CE 的 CC0 单音采样。\n')
    text.write('公开资料推演的外观模型。楼高、立面、树木、施工进度与校外天际线含估算。\n\n')
    text.write('段落索引\n')
    for s in sequence.SHOTS:text.write(f"{s['start']:04d} – {s['end']:04d}    {s['number']:02d}    {s['name']}\n")
    text.write('\n音乐已内嵌。剪辑条的备用音源在同目录下的“配乐”中，可与工程一起移动。\n')
    text.use_fake_user=True
    for ob in bpy.data.objects:
        if ob.type=='CAMERA':ob.data.passepartout_alpha=1.
    scene.frame_set(1)
