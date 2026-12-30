from transfer_physics import frames, ROOT
SOURCE=ROOT/'data/h1/weights.npz'
ADAPTER=(.85,1.25,1.,30,0.)
import numpy as np

def track(role,force,tick=897,path=SOURCE,draw=None,angle=0,settings=None,require_walk=False):
    teacher=role=='H1'
    adjusted=role=='Adjusted'
    clock=dict(tick=tick if force else None,finish=5200,require_walk=require_walk)
    if angle:clock['angle']=np.deg2rad(angle)
    stream=frames(not teacher,False,[.45,0,10],force,policy=path,
                  adapter=settings if settings is not None else ADAPTER if adjusted else None,walk_push=clock)
    history=[]
    try:
        while True:
            m,d,phase=next(stream)
            history.append((float(d.time),float(d.qpos[0])))
            if draw:draw(m,d,phase)
    except StopIteration as done:
        fell=done.value['result']=='Fell'
    x=history[-1][1]
    final_gain=x-next(xx for time,xx in history if time>=history[-1][0]-1)
    status='Fell' if fell else 'Walking' if x>=2 and final_gain>.1 and d.xmat[1,8]>.85 else 'Incomplete'
    evidence={}
    if require_walk:
        evidence={k:clock.get(k) for k in ('applied','before_m','feet_before_m')}
        if force and not clock['applied'] and not fell:status='No push'
    return dict(**evidence,angle_deg=angle,side_m=round(float(d.qpos[1]),3),role=role,force=force,tick=clock['tick'],status=status,
                seconds=round(history[-1][0],3),position=round(x,3),last_m=round(final_gain,3))

