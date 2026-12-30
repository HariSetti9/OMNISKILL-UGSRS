from track_study import track,SOURCE
from transfer_physics import rig
from concurrent.futures import ProcessPoolExecutor
import time,json,numpy as np
from pathlib import Path
path=Path('new.npz')
def trial(p):
 st=time.process_time()
 r=track('Adjusted',0,None,path=path,settings=p.tolist(),require_walk=True)
 return [r['seconds']*.5+1.8*r['position']-abs(r['side_m'])+10*(r['status']=='Walking'),r['seconds'],r['position'],r['last_m'],None,int(r['status']=='Walking'),r['side_m'],time.process_time()-st,p.tolist()]
if __name__=='__main__':
 rig(True,0);rig(False,0)
 with ProcessPoolExecutor(6) as pool:
  for seed in [41,42,43]:
   start=time.monotonic();c=time.process_time();path.write_bytes(SOURCE.read_bytes());assert path.read_bytes()==SOURCE.read_bytes();copy=time.process_time()-c
   rng=np.random.default_rng(seed);M=np.array([.75,1.2,1,45,0]);S=np.array([.17,.17,.1,18,.04]);hist=[]
   for j in range(12):
    rows=list(pool.map(trial,rng.normal(M,S,(6,5))));hist+=rows;elite=np.array([r[-1] for r in sorted(rows,reverse=True)[:2]])
    M=.25*M+.75*elite.mean(0);S=.45*S+.55*elite.std(0)
    print(seed,j,max(rows)[:7],flush=True)
    json.dump(dict(seed=seed,wall=time.monotonic()-start,copy=copy,rows=hist),open(f'a{seed}.json','w'))
    if any(r[5] for r in rows):break
