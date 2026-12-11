import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
from comp import comp
src = sys.argv[1]; ids = sys.argv[2].split(',') if sys.argv[2] != 'all' else sorted(f[:-4] for f in os.listdir(src) if f.endswith('.png') and not f.endswith('_acc.png'))
out = sys.argv[3]; per = int(sys.argv[4]) if len(sys.argv) > 4 else 24; cols = 6; S = 200
for p in range(0, len(ids), per):
    chunk = ids[p:p + per]; rows = (len(chunk) + cols - 1) // cols
    W = Image.new('RGB', (cols * S, rows * (S + 14)), (228, 234, 226)); d = ImageDraw.Draw(W)
    for k, i in enumerate(chunk):
        try: im = comp(os.path.join(src, i), 'salvia', S)
        except Exception: continue
        x, y = (k % cols) * S, (k // cols) * (S + 14)
        W.paste(im, (x, y)); d.text((x + 3, y + S), i[:34], fill=(20, 20, 20))
    W.save(f'{out}_{p // per}.png')
print((len(ids) + per - 1) // per, 'sheets')
