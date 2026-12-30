"""Display-only geometry. No changes to the physics model."""
import mujoco as mj
import numpy as np
from PySide6.QtGui import QPixmap,QImage,QPainter,QColor,QFont
from PySide6.QtCore import Qt

def renderer(m,width,height):
    m.vis.global_.offwidth=width
    m.vis.global_.offheight=height
    return mj.Renderer(m,height,width)

def image(view,r,m,d,phase,caption):
    cam=view.cam
    small=m.body(1).name=='Trunk'
    h=1.19 if small else 1.84
    cam.azimuth=103
    cam.elevation=-8
    cam.distance=h*1.63
    cam.lookat[:]=[.08*h+(.16 if view.stairs else 0)+max(0,d.qpos[0]-.13*h),0,.54*h+max(0,d.qpos[2]-.58*h)]
    if not small:
        cam.lookat[0]=-.25+.5*d.qpos[0]
        cam.distance=max(3.15,(2.4+abs(d.qpos[0]))*r.height/r.width*1.55)
    if phase=="Lost balance":
        cam.lookat[0]=(d.xpos[1:,0].max()+d.xpos[1:,0].min())*.5
        cam.lookat[2]=.44*h
        cam.distance=h*1.98
    track=getattr(view,"track",False)
    if track:
        cam.azimuth=90
        cam.elevation=-10
        cam.distance=3.4
        cam.lookat[:]=[1.95,0,.96]
    if getattr(view,'overhead',False):
        cam.azimuth=90
        cam.elevation=-55
        cam.distance=4.8
        cam.lookat[:]=[1.15,0,.45]
    r.update_scene(d,camera=cam)
    sc=r.scene
    sc.flags[mj.mjtRndFlag.mjRND_SHADOW]=0
    def box(pos,size,color,kind=mj.mjtGeom.mjGEOM_BOX):
        g=sc.geoms[sc.ngeom]
        sc.ngeom+=1
        mj.mjv_initGeom(g,kind,np.asarray(size,float),np.asarray(pos,float),np.eye(3).flatten(),np.asarray(color,np.float32))
        return g
    if not small and not track:
        from observer import watch
        watch(m,d,box)
        caption="H1   /   Teacher       T1   /   Seated observer"
    dark=(.09,.14,.20,1)
    line=(.52,.68,.76,1)
    mint=(.13,.8,.72,1)
    box((0,2.5,2.45),(10,.02,2.45),dark)
    for k in range(-4,9):
        box((k,2.47,1.6),(.005,.006,1.6),(.21,.30,.38,1))
    for z in (.09,2.25):
        box((0,2.45,z),(10,.015,.009),line)
    for y in (-.57,.57):
        box((1,y,.001),(4,.009,.001),line)
        for k in range(-6,15):
            box((k*.25,y,.002),(.005,.065 if k%4==0 else .025,.001),mint if k==0 else line)
    if track:
        for mark in range(6):
            box([mark,0,.003],[.013,.56,.002],mint if mark==0 else line)
            box([mark,.64,.12],[.025,.025,.12],mint)
    if phase=='Push':
        xyz=d.xipos[1].copy()
        g=box(xyz,[.01]*3,(1,.32,.04,1),mj.mjtGeom.mjGEOM_ARROW)
        force=d.xfrc_applied[1,:3]
        unit=force/max(np.linalg.norm(force),1e-9)
        mj.mjv_connector(g,mj.mjtGeom.mjGEOM_ARROW,.035*h,xyz-.49*h*unit,xyz-.1*h*unit)
    pixels=r.render()
    height,width=pixels.shape[:2]
    pic=QImage(pixels.data,width,height,3*width,QImage.Format_RGB888).copy()
    painter=QPainter(pic)
    font=QFont('Segoe UI')
    font.setPixelSize(max(13,int(height*.034)))
    font.setBold(True)
    painter.setFont(font)
    painter.fillRect(0,0,width,int(height*.083),QColor('#0b1b2b'))
    painter.setPen(QColor('#ffffff'))
    painter.drawText(15,int(height*.053),caption)
    painter.setPen(QColor('#ffc461') if phase=='Push' else QColor('#73e7d3'))
    text=f'{d.time:.2f} s'
    painter.drawText(width-painter.fontMetrics().horizontalAdvance(text)-15,int(height*.053),text)
    if track and not getattr(view,"overhead",False):
        for mark in range(5):
            u=int(width*.5+(mark-1.95)*height*.35)
            painter.drawText(u-12,int(height*.88),f"{mark} m")
    painter.end()
    return pic

def present(view,pics):
    width=sum(p.width() for p in pics)
    canvas=QPixmap(width,pics[0].height())
    painter=QPainter(canvas)
    x=0
    for pic in pics:
        painter.drawImage(x,0,pic)
        if x:painter.fillRect(x-2,0,4,canvas.height(),QColor('#081424'))
        x+=pic.width()
    painter.end()
    canvas.setDevicePixelRatio(view.pic.devicePixelRatioF())
    view.pic.setPixmap(canvas)

