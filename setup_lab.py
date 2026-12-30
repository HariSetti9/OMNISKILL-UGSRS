from pathlib import Path
from urllib.request import urlopen
from urllib.parse import quote
import json,hashlib,time
from concurrent.futures import ThreadPoolExecutor
base=Path(__file__).resolve().parent
commit='0b8773ab17a2472e819ac366cd9f73d4df352435'
url='https://raw.githubusercontent.com/google-deepmind/mujoco_menagerie/'+commit+'/'
def get(item):
    name,sha=item
    p=base/'models_lab'/name
    p.parent.mkdir(exist_ok=True,parents=True)
    if p.exists() and hashlib.sha256(p.read_bytes()).hexdigest()==sha:return
    for i in range(3):
        try:
            with urlopen(url+quote(name),timeout=60) as resp: data=resp.read()
            if hashlib.sha256(data).hexdigest()!=sha: raise ValueError('File check failed: '+name)
            p.write_bytes(data)
            print('Ready',name,flush=True)
            return
        except Exception:
            if i==2:raise
            time.sleep(i+1)
if __name__=='__main__':
    files=json.loads((base/'models_lab.json').read_text())
    print('Checking robot models. First setup downloads the T1 model from Google DeepMind.')
    with ThreadPoolExecutor(4) as pool:list(pool.map(get,files.items()))

