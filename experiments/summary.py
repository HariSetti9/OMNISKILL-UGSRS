import json,csv
with open('trials.csv','w') as out:
 w=csv.writer(out);w.writerow(['approach','seed','attempt','time','x','last_gain','pass','side','cpu'])
 for file in ['extended41','extended42','c43','a41','a42','a43']:
  v=json.load(open(file+'.json'));rs=v['rows']
  for j,r in enumerate(rs):w.writerow(['H1' if file.startswith('a') else 'Independent',file[-2:],j+1,r[1],r[2],r[3],r[5],r[6],r[7]])
  print(file,len(rs),round(sum(x[7] for x in rs)+v.get('copy',0),3),sum(x[5] for x in rs))
