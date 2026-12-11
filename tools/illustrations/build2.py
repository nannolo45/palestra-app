"""Render the whole catalogue. usage: build2.py preview|final ids|all [outdir]"""
import sys, time, traceback, json
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scene, body
from ex import EX
from tpl import T
from cls import build
mode = sys.argv[1]; sel = sys.argv[2]; out = sys.argv[3] if len(sys.argv) > 3 else os.path.join(os.path.dirname(os.path.abspath(__file__)), mode)
os.makedirs(out, exist_ok=True)
M = build()
if sel.startswith('shard:'):  # shard:3/20 = every 20th id starting at the 3rd
    k, n = map(int, sel[6:].split('/')); ids = list(M)[k::n]
elif sel.startswith('ids:'):  # ids:a,b,c@3/20 = this shard's share of a list
    lst, kn = sel[4:].rsplit('@', 1); k, n = map(int, kn.split('/'))
    ids = [x.strip() for x in lst.split(',') if x.strip()][k::n]
else:
    ids = list(M) if sel == 'all' else sel.split(',')
size, step = (200, 0.012) if mode == 'preview' else (480, 0.007)
scene.SAMPLES = 8 if mode == 'preview' else 48
fails = []
for i in ids:
    t0 = time.time()
    try:
        scene.reset(); scene.OBJS.clear()
        if i in EX:
            fn, cam = EX[i]; J = fn()
        else:
            tn, eq, f, name = M[i]
            fn, cam = T[tn]; J = fn(eq, f)
        v, fc = body.mesh(J, step=step); scene.add_body(v, fc)
        scene.setup(size=size, **cam); scene.render(f'{out}/{i}')
        print(i, round(time.time() - t0, 1), flush=True)
    except Exception as e:
        fails.append(i); print('FAIL', i, repr(e), traceback.format_exc().splitlines()[-3:], flush=True)
print('FAILS', len(fails), fails)
