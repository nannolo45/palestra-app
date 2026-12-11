"""Joint positions -> smooth clay mannequin mesh (signed distance field + marching cubes)."""
import numpy as np
from skimage.measure import marching_cubes

def _cap(p, a, b, ra, rb):
    pa = p - a; ba = b - a
    h = np.clip((pa @ ba) / (ba @ ba), 0, 1)
    return np.linalg.norm(pa - h[:, None] * ba, axis=-1) - (ra + (rb - ra) * h)

def _sph(p, c, r): return np.linalg.norm(p - c, axis=-1) - r

def _smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b * (1 - h) + a * h - k * h * (1 - h)

def parts(J):
    fw, up = J['fw'], J['up']
    L = [
        ('c', J['pelvis'] - up * 0.02, J['spine'], 0.125, 0.12, 0.04),
        ('c', J['spine'], J['chest'], 0.12, 0.14, 0.04),
        ('c', J['chest'], J['neck'], 0.135, 0.055, 0.03),
        ('c', J['shL'], J['shR'], 0.062, 0.062, 0.05),
        ('c', J['hipL'], J['hipR'], 0.088, 0.088, 0.04),
        ('c', J['neck'], J['head'] - J['headUp'] * 0.04, 0.048, 0.05, 0.02),
        ('s', J['head'], 0.098, 0.03),
        ('s', J['head'] - J['headUp'] * 0.045 + J['fw'] * 0.012, 0.08, 0.04),
    ]
    for s in 'LR':
        L += [('c', J['sh' + s], J['el' + s], 0.056, 0.042, 0.03),
              ('c', J['el' + s], J['wr' + s], 0.042, 0.03, 0.02),
              ('s', J['wr' + s], 0.044, 0.02),
              ('c', J['hip' + s], J['kn' + s], 0.088, 0.058, 0.03),
              ('c', J['kn' + s], J['an' + s], 0.057, 0.038, 0.02),
              ('c', J['an' + s], J['toe' + s], 0.04, 0.03, 0.015)]
    return L

def sdf(J, p):
    d = None
    for q in parts(J):
        x = _cap(p, q[1], q[2], q[3], q[4]) if q[0] == 'c' else _sph(p, q[1], q[2])
        k = q[-1]
        d = x if d is None else _smin(d, x, k)
    return d

def mesh(J, step=0.007):
    pts = np.array([v for k, v in J.items() if isinstance(v, np.ndarray) and k not in ('fw', 'up', 'lat', 'headUp')])
    lo = pts.min(0) - 0.2; hi = pts.max(0) + 0.2
    axes = [np.arange(lo[i], hi[i], step) for i in range(3)]
    G = np.stack(np.meshgrid(*axes, indexing='ij'), -1).reshape(-1, 3)
    d = np.full(len(G), 1.0)
    # only evaluate near the skeleton
    near = np.zeros(len(G), bool)
    for q in parts(J):
        if q[0] == 'c':
            near |= _cap(G, q[1], q[2], q[3] + 0.06, q[4] + 0.06) < 0
        else:
            near |= _sph(G, q[1], q[2] + 0.06) < 0
    d[near] = sdf(J, G[near])
    vol = d.reshape(len(axes[0]), len(axes[1]), len(axes[2]))
    v, f, n, _ = marching_cubes(vol, 0.0, spacing=(step, step, step))
    return v + lo, f
