"""Equipment helpers built on scene primitives (app coordinates)."""
import numpy as np
from scene import cyl, box, sph
from rig import V

def barbell(c, half=0.98, plate_z=0.66, pr=0.2, plates=2):
    c = V(*c)
    cyl(c + V(0, 0, -half), c + V(0, 0, half), 0.014, 'metal')
    for s in (1, -1):
        cyl(c + V(0, 0, s * (plate_z - 0.035)), c + V(0, 0, s * (plate_z - 0.015)), 0.03, 'metal')
        for i in range(plates):
            z0 = plate_z + i * 0.045
            cyl(c + V(0, 0, s * z0), c + V(0, 0, s * (z0 + 0.038)), pr if i == 0 else pr * 0.78, 'acc', bevel=0.006)

def ezbar(c, half=0.6):
    barbell(c, half=half, plate_z=0.42, pr=0.13, plates=1)

def dumbbell(c, axis=(0, 0, 1), half=0.11, r=0.055):
    c = V(*c); a = V(*axis); a = a / np.linalg.norm(a)
    cyl(c - a * half, c + a * half, 0.014, 'metal')
    for s in (1, -1):
        cyl(c + a * s * half * 0.62, c + a * s * (half + 0.03), r, 'acc', bevel=0.006)

def kettlebell(c, r=0.1):
    c = V(*c)
    sph(c - V(0, r * 1.2, 0), r, 'acc')

def bench(x0, x1, top=0.45, half_w=0.14, incline=None):
    """Flat bench along x from x0 to x1. incline=(hinge_x, angle_deg, length): a back pad rising toward +x or -x."""
    xm = (x0 + x1) / 2; L = (x1 - x0) / 2
    box(V(xm, top - 0.04, 0), V(L, 0.04, half_w), 'pad', bevel=0.025)
    box(V(xm, top - 0.1, 0), V(L - 0.05, 0.02, 0.06), 'frame')
    for x in (x0 + 0.08, x1 - 0.08):
        box(V(x, (top - 0.1) / 2, 0), V(0.03, (top - 0.1) / 2, 0.03), 'frame')
        box(V(x, 0.015, 0), V(0.04, 0.015, half_w + 0.06), 'frame')

def pad(c, half, rot=None):
    box(V(*c), V(*half), 'pad', bevel=0.03, rot=rot)

def rack(x, h=1.75, w=0.58, hook_y=1.1):
    for s in (1, -1):
        box(V(x, h / 2, s * w), V(0.03, h / 2, 0.03), 'frame')
        box(V(x, 0.015, s * w), V(0.25, 0.015, 0.05), 'frame')
        box(V(x - 0.05, hook_y, s * w), V(0.06, 0.015, 0.03), 'frame')
    box(V(x, h, 0), V(0.03, 0.03, w + 0.03), 'frame')

def stack(c, h=0.6, w=0.13, d=0.09):
    """Weight stack with its guide rods."""
    c = V(*c)
    box(c + V(0, h / 2, 0), V(d, h / 2, w), 'acc', bevel=0.008)
    for s in (1, -1):
        cyl(c + V(0, 0, s * (w - 0.03)), c + V(0, h * 2.3, s * (w - 0.03)), 0.008, 'metal')

def column(c, h=2.1, hw=(0.05, 0.07)):
    c = V(*c); box(c + V(0, h / 2, 0), V(hw[0], h / 2, hw[1]), 'frame')

def cable(a, b):
    cyl(V(*a), V(*b), 0.005, 'metal')

def pulley(c, r=0.045):
    c = V(*c); cyl(c + V(0, 0, -0.02), c + V(0, 0, 0.02), r, 'metal', bevel=0.005)

def handle_bar(c, half=0.55, bend=0.08):
    c = V(*c)
    cyl(c + V(0, 0, -half), c + V(0, 0, half), 0.014, 'metal')
    for s in (1, -1):
        cyl(c + V(0, 0, s * half), c + V(0, -bend, s * (half + 0.08)), 0.014, 'metal')

def d_handle(c):
    c = V(*c); cyl(c + V(0, 0, -0.06), c + V(0, 0, 0.06), 0.016, 'metal')

def floor_mat(x0, x1, z=0.5):
    box(V((x0 + x1) / 2, 0.01, 0), V((x1 - x0) / 2, 0.01, z), 'pad', bevel=0.004)
