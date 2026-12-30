"""MuJoCo models and walking trials for H1 and T1."""
import xml.etree.ElementTree as ET
from functools import lru_cache
from pathlib import Path
import numpy as np
import mujoco as mj
from math import sin,cos,acos,atan2,pi
ROOT=Path(__file__).resolve().parent
T1=ROOT/'models_lab/booster_t1/t1.xml'

@lru_cache(12)
def rig(t1,height,stance=False):
    path=T1 if t1 else ROOT/'data/h1/h1.xml'
    xml=ET.parse(path).getroot()
    xml.find('compiler').set('meshdir',(path.parent/('assets' if t1 else 'meshes')).as_posix())
    add=ET.SubElement
    world=xml.find('worldbody')
    asset=xml.find('asset')
    add(xml,'visual').append(ET.Element('global',offwidth='960',offheight='540'))
    add(xml.find('visual'),'quality',offsamples='2')
    add(asset,'texture',type='skybox',builtin='gradient',rgb1='.08 .18 .32',rgb2='.45 .64 .76',width='128',height='128')
    add(asset,'texture',name='grid',type='2d',builtin='checker',rgb1='.16 .22 .28',rgb2='.17 .23 .29',width='128',height='128',mark='edge',markrgb='.36 .46 .54')
    add(asset,'material',name='floor',texture='grid',texrepeat='1 1',texuniform='true')
    add(world,'geom',name='floor',type='plane',size='0 0 .1',material='floor')
    add(world,'light',pos='1 -2 4',dir='-.2 .35 -1')
    if height:
        for j in (1,2):
            start=(.38 if t1 else .58)+(j-1)*(.29 if t1 else .39)
            width=.65 if j==2 else (.145 if t1 else .195)
            add(world,'geom',name=f'step{j}',type='box',size=f'{width} .65 {height*j/2}',pos=f'{start+width} 0 {height*j/2}',rgba=('.98 .48 .14 1' if j==1 else '.08 .71 .67 1'))
    if not t1:
        for part in (T1.parent/'assets').glob('*.stl'):
            add(asset,'mesh',name='watch_'+part.stem,file=part.resolve().as_posix())
    m=mj.MjModel.from_xml_string(ET.tostring(xml,encoding='unicode'))
    m.opt.timestep=.002
    m.vis.headlight.ambient[:]=.38
    if t1:
        m.actuator_gainprm[11:,0]=700
        m.actuator_biasprm[11:,1]=-700
        m.actuator_biasprm[11:,2]=-18
        if not stance:
            m.actuator_gainprm[11:,0]=1
            m.actuator_ctrllimited[11:]=0
            m.actuator_biasprm[11:,1:3]=0
    else:
        for i in range(m.ngeom):
            if m.geom_type[i]==mj.mjtGeom.mjGEOM_MESH:m.geom_rgba[i,:3]=[.58,.66,.74]
    return m

def frames(t1,stairs,w,case,draw=None,policy=None,stance=False,adapter=None,walk_push=None):
    h=case if stairs else 0
    m=rig(t1,h,stance)
    d=mj.MjData(m)
    if t1:mj.mj_resetDataKeyframe(m,d,0)
    mass=m.body_mass.sum()
    L=.516 if t1 else .8
    feet=[m.body(side+('_foot_link' if t1 else '_ankle_link')).id for side in ('left','right')]
    from legs import Legs
    proxy=mj.MjData(rig(False,0)) if t1 else d
    ctrl=Legs('h1',rig(False,0),proxy)
    if policy is not None:
        with np.load(policy) as data:ctrl.w=[data[f'arr_{j}'] for j in range(8)]
    ids=np.array([13,12,11,14,15,19,18,17,20,21])
    if t1 and not stance:
        gain,rate,pose,roll,bias,*extra=adapter or (.4,1.,1.,80.,0.)
        offset=(d.qpos[7+ids]-ctrl.zero)*pose
        offset[[2,7]]+=bias
        offset[[4,9]]-=bias
        previous=-1
    speed,lift,duration=w
    floor=m.geom('floor').id
    top=m.geom('step2').id if stairs else floor
    stable=0
    fallen=False
    landed=set()
    high=np.zeros(2)
    initial=None
    final_contacts=set()
    finish=2600 if stairs else 1800
    if walk_push is not None:finish=walk_push.get("finish",finish)
    end_x=None
    moved=set()
    lifted=set()
    guarded=walk_push is not None and walk_push.get("require_walk",False)
    if guarded:
        mj.mj_forward(m,d)
        start_feet=d.xpos[feet,0].copy()
        start_x=float(d.qpos[0])
        walk_push["applied"]=False
    for i in range(finish):
        t=i*.002
        hit=case!=0 and not stairs and .8<=t<.92
        if walk_push is not None:
            hit=walk_push["tick"] is not None and 0<=i-walk_push["tick"]<60
        if guarded and hit:
            if i==walk_push["tick"]:
                forward=d.xpos[feet,0]-start_feet
                distance=float(d.qpos[0]-start_x)
                ready=distance>=.5 and min(forward)>.1 and d.xmat[1,8]>.85
                walk_push.update(applied=bool(ready),before_m=round(distance,3),
                                 feet_before_m=forward.round(3).tolist())
            hit=walk_push["applied"]
        d.xfrc_applied[1,0]=mass*case if hit else 0
        if walk_push is not None and "angle" in walk_push:
            angle=walk_push["angle"]
            d.xfrc_applied[1,:2]=np.array([cos(angle),sin(angle)])*mass*case if hit else 0.
        cmd=speed if stairs and .35<t<duration else speed*np.sign(case) if not stairs and .8<t<.8+duration else 0
        if walk_push is not None:
            cmd=speed if .35<t<.35+duration else 0
        if not stance:
            if t1:
                proxy.qpos[:7]=d.qpos[:7]
                proxy.qvel[:6]=d.qvel[:6]/rate
                proxy.qpos[7:]=d.qpos[7+ids]-offset
                proxy.qvel[6:]=d.qvel[6+ids]/rate
                now=int(i*rate)
                for tick in range(previous+1,now+1):ctrl.tick(tick,[cmd,0,0])
                previous=now
            else:ctrl.tick(i,[cmd,0,0])
            if cmd:
                for j in (0,1):
                    add=lift*max(0,sin(2*pi*i/400+j*pi))
                    proxy.ctrl[2+5*j:5+5*j]+=np.array([-75,400,-20])*add
            if t1:
                d.ctrl[ids]=proxy.ctrl*gain
                d.ctrl[[16,22]]=-roll*d.qpos[[23,29]]-2*d.qvel[[22,28]]
                if extra:
                    damp,hip,ankle,lat=extra
                    pitch=d.xmat[1,2]+.14*d.qvel[4]
                    lean=-d.xmat[1,5]+.14*d.qvel[3]
                    for off in (0,6):
                        d.ctrl[11+off]+=hip*pitch
                        d.ctrl[12+off]+=lat*lean
                        d.ctrl[15+off]+=ankle*pitch
                        d.ctrl[16+off]-=damp*d.qvel[22+off]
        mj.mj_step(m,d)
        if i==(0 if stairs else 400):initial=d.xpos[feet,0].copy()
        on=set()
        for c in d.contact:
            for a,b in ((c.geom1,c.geom2),(c.geom2,c.geom1)):
                body=m.geom_bodyid[b]
                if a==top and body in feet and abs(c.frame[2])>.8:on.add(body)
                if stairs and a==m.geom('step1').id and body in feet and abs(c.frame[2])>.8:landed.add(body)
        if i>460:high=np.maximum(high,d.xpos[feet,2])
        progress=float(min((d.xpos[feet,0]-initial)*np.sign(case))) if initial is not None else 0.
        if i>=finish-300:
            final_contacts.update(on)
            if end_x is None:end_x=d.qpos[:2].copy()
        if not stairs and i>460:
            for k,f in enumerate(feet):
                if f not in on and d.xpos[f,2]>(.03 if t1 else .076)+.02*L:lifted.add(f)
                if f in on and f in lifted and (d.xpos[f,0]-initial[k])*np.sign(case)>.09*L:moved.add(f)
        stable=stable+1 if d.xmat[1,8]>.95 else 0
        fallen=d.qpos[2]<.62*L or d.xmat[1,8]<.65
        if i%16==0 or fallen or i==finish-1:yield (m,d,'Push' if hit else 'Step' if cmd and not stance else 'Stand')
        if fallen:
            for step in range(350):
                d.xfrc_applied[:]=0
                d.ctrl[:]=0
                mj.mj_step(m,d)
                if step%16==0:yield (m,d,'Lost balance')
            break
    drift=float(np.linalg.norm(d.qpos[:2]-end_x)) if end_x is not None else None
    success=(not fallen and stable>=300 and len(final_contacts)==2 and drift<.11
             and (len(landed)==2 and min(d.xpos[feet,0])>(.67 if t1 else .97) if stairs else len(moved)>0))
    return dict(upright=bool(not fallen and stable>=300 and drift is not None and drift<.11),result=('Climbed' if stairs else 'Recovered') if success else 'Fell' if fallen else 'Incomplete',success=bool(success),seconds=round(d.time,3),progress_m=round(progress,4),stable_s=stable*.002,first_step_feet=len(landed),peak_foot_m=high.tolist(),feet_stepped=len(moved),drift=drift,final_contacts=len(final_contacts))

