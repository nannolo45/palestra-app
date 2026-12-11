"""Mannequin rig: a pose (pelvis, torso pitch, hand/foot targets) -> joint positions, by fixed bone lengths + 2-bone IK.
Axes: y up, the figure faces +x, its left side is +z. Metres; the figure is about 1.78 m tall."""
import numpy as np

UARM, FARM = 0.30, 0.33          # shoulder->elbow, elbow->grip centre
THIGH, SHIN = 0.44, 0.44         # hip->knee, knee->ankle
SPINE, NECK, HEAD = 0.36, 0.17, 0.14
SHW, HIPW = 0.19, 0.095

def V(*a): return np.array(a, dtype=float)
def unit(v): return v / (np.linalg.norm(v) + 1e-12)

def ik(a, t, l1, l2, pole):
    d = t - a; L = np.linalg.norm(d); du = unit(d)
    L = min(L, l1 + l2 - 1e-4); L = max(L, abs(l1 - l2) + 1e-3)
    tt = a + du * L
    cosA = (l1 * l1 + L * L - l2 * l2) / (2 * l1 * L)
    sinA = np.sqrt(max(0.0, 1 - cosA * cosA))
    n = pole - du * (pole @ du)
    n = unit(n) if np.linalg.norm(n) > 1e-6 else unit(np.cross(du, V(0, 0, 1)))
    return a + l1 * (cosA * du + sinA * n), tt

def pose(pelvis, pitch=0.0, head_pitch=None, yaw=0.0, roll=0.0,
         hands=None, feet=None, toes=None, elbow_pole=None, knee_pole=None, spine_bend=0.0, side=0.0):
    """pitch: torso lean in degrees (0 upright, + forward, 90 prone with head to +x, -90 supine with head to -x).
    hands/feet: {'L': point, 'R': point} world targets (grip centre / ankle). Missing side mirrors the other in z.
    toes: per side toe point, or a direction; default = forward along +x, on the floor-ish.
    elbow_pole/knee_pole: direction hints (world) per side or shared."""
    P = V(*pelvis)
    p = np.radians(pitch); yw = np.radians(yaw); rl = np.radians(roll)
    # body frame
    up = V(np.sin(p), np.cos(p), 0); fw = V(np.cos(p), -np.sin(p), 0); lat = V(0, 0, 1)
    if side:  # bend sideways: + toward the figure's left (+z)
        c, s_ = np.cos(np.radians(side)), np.sin(np.radians(side))
        up, lat = c * up + s_ * lat, c * lat - s_ * up
    if rl:  # roll around the spine (side-lying etc.)
        c, s = np.cos(rl), np.sin(rl)
        fw, lat = c * fw + s * lat, c * lat - s * fw
    if yw:
        R = np.array([[np.cos(yw), 0, np.sin(yw)], [0, 1, 0], [-np.sin(yw), 0, np.cos(yw)]])
        up, fw, lat = R @ up, R @ fw, R @ lat
    b = np.radians(spine_bend)  # extra forward bend of the upper spine
    up2 = unit(np.cos(b) * up + np.sin(b) * fw)
    J = {'pelvis': P}
    J['spine'] = P + up * SPINE * 0.5
    J['chest'] = J['spine'] + up2 * SPINE * 0.5
    J['neck'] = J['chest'] + up2 * NECK
    hp = np.radians(head_pitch if head_pitch is not None else 0)
    hup = unit(np.cos(hp) * up2 + np.sin(hp) * fw)
    J['head'] = J['neck'] + hup * HEAD
    J['headUp'] = hup; J['fw'] = fw; J['up'] = up; J['lat'] = lat
    for s, sg in (('L', 1), ('R', -1)):
        J['sh' + s] = J['neck'] - up2 * 0.06 + lat * SHW * sg
        J['hip' + s] = P - up * 0.03 + lat * HIPW * sg
    hands = hands or {}; feet = feet or {}
    def side(d, s):
        if s in d: return V(*d[s])
        o = 'R' if s == 'L' else 'L'
        if o in d: x = V(*d[o]); return V(x[0], x[1], -x[2])
        return None
    def pole_of(pp, s, default):
        if pp is None: return default
        if isinstance(pp, dict): pp = pp.get(s, pp.get('L' if s == 'R' else 'R'))
        q = V(*pp)
        return V(q[0], q[1], q[2] if s == 'L' else -q[2]) if isinstance(pp, (list, tuple)) else q
    for s, sg in (('L', 1), ('R', -1)):
        h = side(hands, s)
        if h is None: h = J['sh' + s] - up * 0.6 + fw * 0.02
        J['el' + s], J['wr' + s] = ik(J['sh' + s], h, UARM, FARM, pole_of(elbow_pole, s, -fw - up * 0.3 + lat * sg * 0.4))
        f = side(feet, s)
        if f is None: f = J['hip' + s] - up * 0.86 + lat * sg * 0.03
        J['kn' + s], J['an' + s] = ik(J['hip' + s], f, THIGH, SHIN, pole_of(knee_pole, s, fw + lat * sg * 0.15))
        t = side(toes, s) if toes and (s in toes or s not in feet) else None
        J['toe' + s] = t if t is not None else J['an' + s] + V(0.17, -0.045, sg * 0.02)
    return J
