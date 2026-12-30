import numpy as np,json,time,io,os,hashlib
from track_study import track,SOURCE
from concurrent.futures import ProcessPoolExecutor
banks=[json.load(open('walk_first_'+s+'.json')) for s in ['previous','candidate']]
def run(job):
 i,t,f,a,w=job
 st=time.process_time()
 if w is not None:
  path=io.BytesIO();np.savez(path,*w);path.seek(0)
 else:path=SOURCE
 r=track('Adjusted',f,t,path=path,angle=a,settings=banks[i]['settings'],require_walk=True)
 r['cpu']=time.process_time()-st
 return r
def risk(b,f,a):
 z=[r for r in b['rows'] if r['force']==f and r['angle_deg']%360==a]
 assert len(z)>=5
 return (1+sum(r['status']!='Walking' for r in z))/(len(z)+2)
if __name__=='__main__':
 rng=np.random.default_rng(30122672)
 ts=iter(rng.choice(sorted(set(range(2050,3000))-{r['tick'] for b in banks for r in b['rows']}),48,replace=False).tolist())
 cases=[]
 for k in range(3):
  for f in range(1,5):
   for a in range(0,360,90):
    q=[risk(b,f,a) for b in banks]
    cases.append(dict(t=next(ts),f=f,a=a,risk=q,choice=int(q[1]<q[0])))
 json.dump(cases,open('predictions.json','w'),indent=1)
 with ProcessPoolExecutor(6) as pool:
  rows=list(pool.map(run,[(i,c['t'],c['f'],c['a'],None) for c in cases for i in range(2)]))
  for j,c in enumerate(cases):c['results']=rows[2*j:2*j+2]
  json.dump(cases,open('fresh.json','w'),indent=1)
  print('fresh done',flush=True)
