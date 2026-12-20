"""Offline camera map and shot selector. All geometry is derived from the same site coordinates."""
from pathlib import Path
import base64,json
from sequence import ROOT,SHOTS
PINS={2:(0,476),4:(0,354),5:(0,249),6:(-24,136),7:(0,7),8:(-156,99),10:(154,200),11:(-99,222),
      12:(-141,393),13:(212,434),14:(-269,-11),15:(-479,-170),16:(-621,-268),17:(-304,-318),
      18:(42,-146),19:(-350,-514),20:(-116,-491),21:(8,-866)}
NAMES=['江岸初见','北门牌坊','匾额与题字','逸仙大道','纪念广场 · 孙中山铜像','树影下的单车',
    '东校园图书馆','活水来湖','图书馆的屋顶','公共教学楼与化材楼','行政会议中心','兰园 · 管理学院',
    '国家超级计算广州中心','谷河两岸','过桥','樱园四号 · 校徽塔','西田径场','体育馆与东田径场',
    '中环东路与格致园','明德园','至善园与慎思园','回望珠江','暮色东园']
NOTES=[
 '从珠江一侧望向校园，牌坊、草坪与图书馆落在同一条轴线上。',
 '正面看六柱五门，沿台阶向两边找石鼓、花箱和绿瓦门岗。',
 '匾额题字从右往左读。石面雨痕、边饰和柱头纹样采用几何与材质共同表现。',
 '越过湖面，前方依次是纪念广场、升旗台和图书馆。',
 '铜像朝向北门。四面石阶、栏杆和竖排题字都在同一处独立模型上。',
 '跟着单车穿过西侧步道。轮子、脚踏和行人步态随镜头时间变化。',
 '红色门架下，两根白柱撑起挑空的顶盖。弧形墙面的方窗向中庭展开。',
 '沿栈桥斜看馆前广场，湖中映出图书馆西立面和临水植被。',
 '转到东侧上空，可以看到内院、椭圆形采光顶与屋顶光伏阵列。',
 '公教楼五座教学楼沿中轴排列，后排是红色的化学与材料楼。',
 '镜头绕向临湖一面，横向遮阳构件包住半圆形的会议空间。',
 '管理学院两座庭院之间，弧形玻璃幕墙顺着岸线转折。',
 '从白色塔亭和连接平台望向超算中心，屋顶分出绿化格和采光带。',
 '谷河把樱园、筱园两个建筑组团串在一起。数座小桥横跨水面。',
 '视线降低到桥面附近，过桥的单车和行人从水面倒影前穿过。',
 '弧廊尽头的红砖塔上有校徽和校名，顶部是分层的金属格栅。',
 '从跑道的两个弯道向内看，条纹草坪和球门围在红色跑道中间。',
 '体育馆、网球场、东侧看台和东田径场在同一画面里展开。',
 '从教学区向生活区看，隧道下穿大学城中环东路，格致园在路的另一侧。',
 '树冠间能看到成组的宿舍、阳台和屋顶设备，远处是食堂与生活服务设施。',
 '宿舍围绕环岛分布。研究生公寓地块和至善园十号的施工围挡依校方公告示意。',
 '镜头越过图书馆屋顶，顺中轴看向北门和珠江。远岸建筑作概略表现。',
 '跟随傍晚的光线拉远，图书馆、逸仙大道和谷河再次同框。']
assert len(SHOTS)==len(NOTES)==len(NAMES)
def data_url(p):return 'data:image/png;base64,'+base64.b64encode(p.read_bytes()).decode()
def aerial_layer():
    f=ROOT/'checks/orthographic/1322.png'
    if f.exists():
        import cv2
        from editor import grade
        # The centre of this 16:9 frame is cropped by CSS only, not a different camera.
        pic=grade(cv2.imread(str(f),cv2.IMREAD_UNCHANGED),1322,False)
        ok,blob=cv2.imencode('.jpg',pic,[cv2.IMWRITE_JPEG_QUALITY,96,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])
        assert ok
        return 'data:image/jpeg;base64,'+base64.b64encode(blob).decode()
    return ''
def build():
    d=[]
    for s,name,note in zip(SHOTS,NAMES,NOTES):
        n=s['number'];d.append(dict(**{k:s[k] for k in ['start','end','e0','e1','d0','d1','l0','l1','arc','drift','v','number']},name=name,note=note,pin=PINS.get(n)))
    html=(ROOT/'src/guide.html').read_text()
    html=html.replace('@@SCENE@@',json.dumps(d,ensure_ascii=False,separators=(',',':')))
    html=html.replace('@@ATLAS@@',data_url(ROOT/'build/maps/atlas-base.png')).replace('@@CREST@@',data_url(ROOT/'src/data/sysu_crest.png'))
    layer=aerial_layer()
    html=html.replace('@@PHOTO@@',layer or data_url(ROOT/'build/maps/atlas-base.png'))
    html=html.replace('@@AVAIL@@','' if layer else 'hidden')
    share=ROOT/'output/分享版/东校园_1080p.mp4'
    html=html.replace('@@SHARE@@', '<a href="分享版/东校园_1080p.mp4" download>分享版 MP4</a>' if share.is_file() else '')
    assert '@@' not in html
    dest=ROOT/'output/东校园导览.html'
    dest.write_text(html)
    print(dest,dest.stat().st_size)
if __name__=='__main__':build()
