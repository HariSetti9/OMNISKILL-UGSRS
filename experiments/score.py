import json,numpy as np,csv
D=json.load(open('fresh.json'))
with open('matched.csv','w') as file:
 w=csv.writer(file);w.writerow(['case','seconds','N/kg','angle','earlier fall forecast','updated fall forecast','choice','earlier result','updated result','earlier m before push','updated m before push'])
 for i,c in enumerate(D):
  u,v=c['results'];w.writerow([i+1,c['t']/500,c['f'],c['a'],*c['risk'],['earlier','updated'][c['choice']],u['status'],v['status'],u['before_m'],v['before_m']])
for k in [0,1,2]:
 P=[];Y=[]
 for i,c in enumerate(D):
  j=c['choice'] if k==2 else k
  P.append(c['risk'][j]);r=c['results'][j];assert r['applied'];Y.append(r['status']!='Walking')
  if k==2 and c['choice']==1 and r['status']=='Walking' and c['results'][0]['status']=='Fell':print('example',i,c['risk'],c['f'],c['t'],c['a'])
 print(k,48-sum(Y),sum((np.array(P)>.5)==Y),np.mean((np.array(P)-Y)**2),np.mean(P))
print('updated choices',sum(c['choice'] for c in D))
