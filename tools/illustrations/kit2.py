"""More equipment: held implements by kind, machines, cardio, props (app coordinates, see rig.py)."""
import numpy as np
from rig import V, unit
import kit
from scene import cyl, box, sph

def mid(a, b): return (V(*a) + V(*b)) / 2

def kettlebell(grip, down=(0, -1, 0), r=0.095):
    g = V(*grip); d = unit(V(*down)); side = unit(np.cross(d, V(1, 0, 0.001)))
    if np.linalg.norm(np.cross(d, V(1, 0, 0))) < 0.2: side = V(0, 0, 1)
    cyl(g - side * 0.055, g + side * 0.055, 0.012, 'metal')
    for s in (1, -1):
        cyl(g + side * s * 0.055, g + side * s * 0.05 + d * 0.09, 0.012, 'metal')
    sph(g + d * (0.09 + r * 0.85), r, 'acc')

def medball(c, r=0.12): sph(V(*c), r, 'acc')

def plate(c, axis=(1, 0, 0), r=0.2):
    c = V(*c); a = unit(V(*axis)) * 0.02
    cyl(c - a, c + a, r, 'acc', bevel=0.006)

def band(a, b): cyl(V(*a), V(*b), 0.009, 'acc')

def smith(x, top=2.1, w=0.7):
    for s in (1, -1):
        box(V(x, top / 2, s * w), V(0.03, top / 2, 0.03), 'frame')
        box(V(x, 0.015, s * w), V(0.3, 0.015, 0.05), 'frame')
    box(V(x, top, 0), V(0.035, 0.035, w + 0.03), 'frame')

def incline_bench(seat_x, seat_top, angle, back_len=0.75, toward=-1):
    """Seat at seat_x and a back pad hinged behind it rising at `angle` degrees (toward -x by default)."""
    kit.pad((seat_x, seat_top - 0.04, 0), (0.2, 0.04, 0.17))
    a = np.radians(angle); d = V(toward * np.cos(a), np.sin(a), 0)
    h = V(seat_x + toward * 0.2, seat_top - 0.02, 0)
    c = h + d * back_len / 2
    rot = np.degrees(np.arctan2(d[1], d[0]))
    kit.pad(c - V(-d[1], d[0], 0) * 0.04 * (1 if toward < 0 else -1), (back_len / 2, 0.04, 0.16), rot=rot)
    box(V(seat_x, (seat_top - 0.08) / 2, 0), V(0.03, (seat_top - 0.08) / 2, 0.03), 'frame')
    box(V(seat_x + toward * 0.15, 0.015, 0), V(0.45, 0.015, 0.2), 'frame')
    sup = h + d * back_len * 0.55
    cyl(V(sup[0], 0.03, 0), sup - d * 0.0 - V(0, 0.06, 0), 0.025, 'frame')

def decline_bench(x_head, x_feet, angle=18):
    """Bench whose head end (x_head) is lower; feet roller at the high end."""
    a = np.radians(angle); L = abs(x_feet - x_head)
    hx, hy = x_head, 0.38; fx, fy = x_feet, 0.38 + L * np.tan(a)
    c = V((hx + fx) / 2, (hy + fy) / 2, 0)
    rot = np.degrees(np.arctan2(fy - hy, fx - hx))
    kit.pad(c, (L / 2 / np.cos(a), 0.04, 0.15), rot=rot)
    for x, y in ((hx, hy), (fx, fy)):
        box(V(x, (y - 0.04) / 2, 0), V(0.03, (y - 0.04) / 2, 0.03), 'frame')
    sgn = 1 if fx > hx else -1
    cyl(V(fx + sgn * 0.12, fy + 0.02, -0.18), V(fx + sgn * 0.12, fy + 0.02, 0.18), 0.045, 'pad')
    box(V((hx + fx) / 2, 0.015, 0), V(L / 2 + 0.1, 0.015, 0.2), 'frame')

def preacher(x, pad_top=0.95, angle=45):
    """Preacher pad facing -x (the person sits at x - ...)."""
    kit.pad((x, pad_top - 0.12, 0), (0.18, 0.04, 0.2), rot=-angle)
    box(V(x + 0.1, pad_top / 2 - 0.1, 0), V(0.04, pad_top / 2 - 0.1, 0.04), 'frame')
    box(V(x + 0.1, 0.015, 0), V(0.3, 0.015, 0.22), 'frame')

def box_step(c, half=(0.22, 0.22, 0.25)):
    box(V(*c), V(*half), 'pad', bevel=0.02)

def parallel_bars(x0, x1, y=1.15, w=0.27):
    for s in (1, -1):
        cyl(V(x0, y, s * w), V(x1, y, s * w), 0.02, 'metal')
        for x in (x0 + 0.05, x1 - 0.05):
            box(V(x, y / 2, s * w), V(0.025, y / 2, 0.025), 'frame')

def pullup_bar(y=2.3, w=0.75, x=0.0):
    for s in (1, -1):
        box(V(x, y / 2 + 0.05, w * s), V(0.035, y / 2 + 0.05, 0.035), 'frame'); box(V(x, 0.015, w * s), V(0.35, 0.015, 0.05), 'frame')
    cyl(V(x, y, -w - 0.03), V(x, y, w + 0.03), 0.017, 'metal')

def cable_station(x, pulley_y, z=0.0, stack=True):
    kit.column((x + 0.06, 0, z), h=2.2)
    if stack: kit.stack((x + 0.24, 0, z), h=0.55, w=0.1)
    kit.pulley((x, pulley_y, z))
    return V(x, pulley_y, z)

def treadmill(x0=-0.7, x1=0.75):
    box(V((x0 + x1) / 2, 0.1, 0), V((x1 - x0) / 2, 0.06, 0.32), 'pad', bevel=0.03)
    box(V((x0 + x1) / 2, 0.165, 0), V((x1 - x0) / 2 - 0.04, 0.005, 0.24), 'acc', bevel=0.003)
    for s in (1, -1): cyl(V(x1 - 0.05, 0.16, 0.3 * s), V(x1 + 0.1, 1.1, 0.3 * s), 0.025, 'frame')
    box(V(x1 + 0.12, 1.15, 0), V(0.08, 0.06, 0.32), 'frame', rot=-30)

def bike(seat=(-0.25, 0.9), bars=(0.3, 1.05), crank=(0.0, 0.32)):
    kit.pad((seat[0], seat[1] - 0.03, 0), (0.13, 0.03, 0.1))
    cyl(V(seat[0], seat[1] - 0.05, 0), V(crank[0], crank[1], 0), 0.03, 'frame')
    cyl(V(crank[0], crank[1], 0), V(bars[0] - 0.08, bars[1] - 0.1, 0), 0.03, 'frame')
    cyl(V(bars[0] - 0.08, bars[1] - 0.1, -0.22), V(bars[0] - 0.08, bars[1] - 0.1, 0.22), 0.018, 'metal')
    cyl(V(crank[0] + 0.15, 0.32, -0.05), V(crank[0] + 0.15, 0.32, 0.05), 0.22, 'acc', bevel=0.01)
    box(V(crank[0], 0.015, 0), V(0.55, 0.015, 0.22), 'frame')
    for s in (1, -1): cyl(V(crank[0], crank[1], 0.12 * s), V(crank[0], crank[1], 0.06 * s), 0.02, 'metal')

def rower():
    box(V(0.2, 0.2, 0), V(1.0, 0.025, 0.06), 'frame')
    kit.pad((-0.35, 0.27, 0), (0.15, 0.03, 0.12))
    cyl(V(1.15, 0.45, -0.06), V(1.15, 0.45, 0.06), 0.26, 'acc', bevel=0.01)
    for s in (1, -1): box(V(0.62, 0.28, 0.12 * s), V(0.06, 0.01, 0.05), 'frame', rot=60)
    box(V(-0.75, 0.1, 0), V(0.04, 0.1, 0.2), 'frame'); box(V(0.95, 0.15, 0), V(0.06, 0.15, 0.15), 'frame')

def stairs(x=0.25):
    for i in range(4):
        box(V(x + 0.28 * i, 0.1 + 0.2 * i, 0), V(0.14, 0.1 + 0.2 * i, 0.32), 'frame')
    for s in (1, -1): cyl(V(x - 0.2, 0.0, 0.36 * s), V(x + 0.1, 1.15, 0.36 * s), 0.02, 'metal')

def sled(x, handles=True):
    box(V(x, 0.12, 0), V(0.35, 0.05, 0.3), 'frame')
    box(V(x, 0.2, 0), V(0.25, 0.04, 0.22), 'acc')
    if handles:
        for s in (1, -1): cyl(V(x - 0.25, 0.12, 0.25 * s), V(x - 0.25, 1.25, 0.25 * s), 0.025, 'metal')

def tire(c, r=0.55):
    cyl(V(*c) - V(0, 0.13, 0), V(*c) + V(0, 0.13, 0), r, 'pad', bevel=0.08)
