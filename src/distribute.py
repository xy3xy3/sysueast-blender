"""Bundle the editable assets and model index without intermediate frames."""
from pathlib import Path
import os,zipfile
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'output'
folder='中山大学东校园_2026/'
files=['中山大学东校园_2026.blend','配乐/从江岸到东园.wav','东校园建模核对图.png','楼群投影核对.csv','镜头表.csv','镜头一览.jpg']
def package():
    name=OUT/'东校园_Blender工程包.zip';tmp=name.with_suffix('.tmp')
    notes=(OUT/'说明.md').read_text()
    credits=notes[notes.index('## 时间依据与取舍'):notes.index('## 打开三维工程')]
    opening='''# 中山大学广州校区东校园 · 2026

解压整个文件夹，用 Blender 5.3.1 打开同目录的工程。默认是实体视图，空格键预览，时间轴上有 23 个标记。第 433 帧进入纪念广场。镜头一览和时间表可用于定位。

图书馆中心是原点，正 Y 轴朝北门，单位为米。工程包含渲染用材质、环境贴图、按视口切换的植物实例、步态形态键、车辆和骑行动画及配乐。视频中的片头、地名、片尾和最终调色属于后期处理。工程保留干净画面。

工程已内嵌声音。请保留同目录的“配乐”文件夹以便 Blender 剪辑条找到备用源文件。模型较大，请避免同时启动多个完整渲染任务。

'''
    with zipfile.ZipFile(tmp,'w',compression=zipfile.ZIP_STORED) as z:
        for leaf in files:z.write(OUT/leaf,folder+leaf)
        z.writestr(folder+'打开工程.md',opening+credits,compress_type=zipfile.ZIP_DEFLATED)
    with zipfile.ZipFile(tmp) as z:
        assert z.testzip() is None
        assert all(z.getinfo(folder+f).file_size==(OUT/f).stat().st_size for f in files)
    os.replace(tmp,name)
    print('Checked',name.name,round(name.stat().st_size/2**20,2),'MiB')
if __name__=='__main__':package()
