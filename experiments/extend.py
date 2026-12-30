from independent import *
if __name__=='__main__':
 with ProcessPoolExecutor(5) as pool:
  for seed in [42,41,43]:
   orig=json.load(open(f'c{seed}.json'));hist=orig['rows']
   if any(r[5] for r in hist):continue
   assert len(hist)==1680
   rng=np.random.default_rng(seed);start=time.monotonic()
   M=np.array([.49,.04,.47,0,.13,0,.25,.04,0,-.2,0,.4,-.04,0,-.45]);S=np.array([.06,.06,.11,.045,.05,.05,.35,.05,.05,.4,.04,.3,.05,.05,.35])
   for j in range(100):
    jobs=rng.normal(M,S,(42,15))
    if j<40:
     rows=hist[j*42:j*42+42]
     assert np.allclose(jobs,np.array([r[-1] for r in rows]))
    else:
     rows=list(pool.map(run,jobs));hist+=rows
     json.dump(dict(wall=orig['wall']+time.monotonic()-start,rows=hist),open(f'extended{seed}.json','w'))
     print(seed,j,max(rows)[:7],flush=True)
     if any(r[5] for r in rows):break
    elite=np.array([r[-1] for r in sorted(rows,reverse=True)[:6]])
    M=.25*M+.75*elite.mean(0);S=.45*S+.55*elite.std(0)+.001
