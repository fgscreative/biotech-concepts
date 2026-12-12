import json, os, time, base64, requests
from concurrent.futures import ThreadPoolExecutor
B='/home/user/b22'; NEED=json.load(open(B+'/need.json')); DONE=B+'/done.json'
done=set(json.load(open(DONE))) if os.path.exists(DONE) else set()
def fetch(item):
    i,w=item
    for q in (75,62,50):
        try:
            b=requests.get(f'https://images.unsplash.com/photo-{i}?w={w}&fit=max&q={q}&fm=jpg',timeout=60).content
        except Exception as e: return i,w,None
        if len(b)<2_500_000: return i,w,b
    return i,w,b
def run(limit=45):
    t0=time.time(); todo=[(i,w) for i,w in NEED.items() if i not in done]; cur=[]; sz=0; n=0
    with ThreadPoolExecutor(4) as ex:
        for k in range(0,len(todo),4):
            if time.time()-t0>limit: break
            for i,w,b in ex.map(fetch,todo[k:k+4]):
                if b is None: continue
                if cur and sz+len(b)>2_700_000:
                    err=stage(cur,'staging: b22 images'); 
                    if err: print('ERR',err); return
                    done.update(p.split('/')[-1].split('_')[0] for p,_ in cur); json.dump(sorted(done),open(DONE,'w')); n+=len(cur); cur=[]; sz=0
                cur.append((f'_staging/raw/{i}_{w}.jpg',b)); sz+=len(b)
    if cur:
        err=stage(cur,'staging: b22 images')
        if not err: done.update(p.split('/')[-1].split('_')[0] for p,_ in cur); json.dump(sorted(done),open(DONE,'w')); n+=len(cur)
        else: print('ERR', err)
    print('staged',n,'done',len(done),'of',len(NEED),'secs',int(time.time()-t0))
