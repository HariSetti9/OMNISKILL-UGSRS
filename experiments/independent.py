from transfer_physics import rig,mj
import numpy as np,ctypes as c,time,json
from concurrent.futures import ProcessPoolExecutor
fn=c.CDLL('./c.so').run;fn.restype=c.c_double;fn.argtypes=[c.c_void_p]*5
m=rig(True,0);d=mj.MjData(m)
def run(p,record=False):
 st=time.process_time();o=np.zeros(6);tr=np.zeros((325,m.nq)) if record else None
 score=fn(m._address,d._address,p.ctypes.data,o.ctypes.data,tr.ctypes.data if record else None)
 if record:return tr,o
 return [score,*o.tolist(),time.process_time()-st,p.tolist()]
if __name__=='__main__':
 with ProcessPoolExecutor(6) as pool:
  for seed in [41,42,43]:
   rng=np.random.default_rng(seed);start=time.monotonic();M=np.array([.49,.04,.47,0,.13,0,.25,.04,0,-.2,0,.4,-.04,0,-.45]);S=np.array([.06,.06,.11,.045,.05,.05,.35,.05,.05,.4,.04,.3,.05,.05,.35])
   hist=[]
   for j in range(40):
    rows=list(pool.map(run,rng.normal(M,S,(42,15))));hist.extend(rows);elite=np.array([r[-1] for r in sorted(rows,reverse=True)[:6]])
    M=.25*M+.75*elite.mean(0);S=.45*S+.55*elite.std(0)+.001
    print(seed,j,max(rows)[:7],round(time.monotonic()-start,2),flush=True)
    json.dump(dict(seed=seed,wall=time.monotonic()-start,rows=hist),open(f'c{seed}.json','w'))
    if any(r[5] for r in rows):break
