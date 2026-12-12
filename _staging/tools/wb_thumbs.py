import json, io, os, requests, base64
from PIL import Image, ImageDraw
from concurrent.futures import ThreadPoolExecutor
D = json.loads(open('/home/user/b22/dl.json').read())
H = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36'}
B = '/home/user/b22'; os.makedirs(B + '/sheets', exist_ok=True); os.makedirs(B + '/logos', exist_ok=True)
uniq = {}
for s, lst in D['P'].items():
    for n, src, w in lst: uniq[src] = w
def thumb(src):
    try:
        u = src if src.startswith('http') else f'https://images.unsplash.com/photo-{src}?w=360&fit=max&q=70&fm=jpg'
        r = requests.get(u, headers=H, timeout=30); im = Image.open(io.BytesIO(r.content)).convert('RGB'); im.thumbnail((360, 360))
        dims = None
        if not src.startswith('http'):
            j = requests.get(f'https://images.unsplash.com/photo-{src}?fm=json', timeout=30).json(); dims = (j.get('PixelWidth'), j.get('PixelHeight'))
        else: dims = Image.open(io.BytesIO(requests.get(src, headers=H, timeout=60).content)).size
        return src, im, dims
    except Exception as e: return src, None, str(e)[:80]
with ThreadPoolExecutor(10) as ex: res = {s: (im, d) for s, im, d in ex.map(thumb, list(uniq))}
info = {s: d for s, (im, d) in res.items()}
for slug, lst in D['P'].items():
    cols = 5; rows = (len(lst) + cols - 1) // cols; sh = Image.new('RGB', (cols * 370, rows * 400), 'white'); dr = ImageDraw.Draw(sh)
    for i, (n, src, w) in enumerate(lst):
        im, d = res[src]; x, y = (i % cols) * 370, (i // cols) * 400
        if im: sh.paste(im, (x + 5, y + 5))
        dr.text((x + 5, y + 370), f'{i}:{n} {d}', fill='black')
    sh.save(f'{B}/sheets/{slug}.jpg', quality=70)
def lg(t):
    s, k, u = t
    if not u: return
    try:
        r = requests.get(u, headers=H, timeout=30)
        ext = u.split('?')[0].rsplit('.', 1)[-1].lower()[:4]
        open(f'{B}/logos/{s}-{k}.{ext}', 'wb').write(r.content); return s, k, r.status_code, len(r.content)
    except Exception as e: return s, k, str(e)[:60]
with ThreadPoolExecutor(8) as ex: lr = list(ex.map(lg, [(s, k, v.get(k)) for s, v in D['LOGO'].items() for k in ('logo', 'mark')]))
json.dump({'dims': info, 'logos': [x for x in lr if x]}, open(B + '/info.json', 'w'))
print('bad', [s for s, (im, d) in res.items() if im is None], [x for x in lr if x and x[2] != 200])
