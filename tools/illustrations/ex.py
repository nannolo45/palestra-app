"""Exercise poses: each function poses the mannequin, builds its equipment and returns the joints.
Coordinates: metres, y up, the figure faces +x, its left is +z. Camera az 0 = from the left side, + toward the front."""
import numpy as np
from rig import pose, V
import kit
from kit import box, cyl

EX = {}
def ex(id, **cam):
    def d(fn): EX[id] = (fn, cam); return fn
    return d

def seat(x, top, half=(0.2, 0.04, 0.19)):
    kit.pad((x, top - half[1], 0), half)
    box(V(x, (top - 0.08) / 2, 0), V(0.035, (top - 0.08) / 2, 0.035), 'frame')
    box(V(x, 0.015, 0), V(0.3, 0.015, 0.22), 'frame')

def backpad(c, length=0.55, rot=90):
    kit.pad(c, (length / 2, 0.04, 0.16), rot=rot)

# ---------------- chest ----------------
@ex('Barbell_Bench_Press_-_Medium_Grip', cam_az=28, cam_el=24)
def _():
    J = pose((0.35, 0.57, 0), pitch=-90, head_pitch=0, hands={'L': (-0.05, 1.12, 0.33)},
             feet={'L': (0.88, 0.09, 0.26)}, knee_pole=(0.2, 1, 0.3), elbow_pole=(0, -0.3, 1))
    kit.bench(-0.5, 0.75); kit.barbell((-0.05, 1.12, 0))
    return J

@ex('Incline_Dumbbell_Press', cam_az=30, cam_el=16)
def _():
    J = pose((0.0, 0.57, 0), pitch=-45, hands={'L': (-0.16, 1.42, 0.17)}, feet={'L': (0.5, 0.09, 0.24)},
             elbow_pole=(0, -0.4, 1), knee_pole=(1, 0.3, 0.2))
    seat(0.05, 0.47, (0.2, 0.04, 0.17))
    backpad((-0.3, 0.66, 0), 0.75, rot=-45)
    box(V(-0.35, 0.3, 0), V(0.03, 0.3, 0.03), 'frame')
    for s in (1, -1): kit.dumbbell(V(-0.16, 1.42, 0.17 * s))
    return J

@ex('Dumbbell_Flyes', cam_az=55, cam_el=30)
def _():
    J = pose((0.35, 0.57, 0), pitch=-90, hands={'L': (-0.08, 0.66, 0.74)}, feet={'L': (0.88, 0.09, 0.26)},
             knee_pole=(0.2, 1, 0.3), elbow_pole=(0.2, -1, 0.3))
    kit.bench(-0.5, 0.75)
    for s in (1, -1): kit.dumbbell(V(-0.08, 0.66, 0.74 * s), axis=(1, 0, 0))
    return J

@ex('Cable_Crossover', cam_az=62, cam_el=10)
def _():
    J = pose((0.0, 0.97, 0), pitch=16, head_pitch=-10, hands={'L': (0.46, 1.05, 0.07)},
             feet={'L': (0.25, 0.09, 0.14), 'R': (-0.28, 0.1, -0.14)}, toes={'R': (-0.13, 0.02, -0.16)},
             elbow_pole=(-0.3, 0, 1))
    for s in (1, -1):
        kit.column((0.05, 0, 1.0 * s), h=2.2)
        kit.stack((0.05, 0, 0.82 * s), h=0.5, w=0.09)
        kit.pulley((0.05, 1.95, 0.92 * s))
        kit.cable((0.05, 1.95, 0.9 * s), (0.46, 1.05, 0.07 * s))
        kit.d_handle((0.46, 1.05, 0.07 * s))
    box(V(0.05, 2.22, 0), V(0.05, 0.03, 1.05), 'frame')
    return J

def _seated_machine(grip, pole, levers):
    J = pose((-0.05, 0.6, 0), pitch=-6, hands={'L': grip}, feet={'L': (0.42, 0.09, 0.2)},
             elbow_pole=pole, knee_pole=(1, 0, 0.2))
    seat(0.02, 0.5)
    backpad((-0.24, 1.02, 0), 0.7, rot=96)
    box(V(-0.36, 1.0, 0), V(0.05, 1.0, 0.06), 'frame')
    kit.stack((-0.62, 0, 0), h=0.65)
    box(V(-0.62, 1.7, 0), V(0.12, 0.03, 0.16), 'frame')
    for s in (1, -1):
        g = V(grip[0], grip[1], grip[2] * s); p = V(levers[0], levers[1], levers[2] * s)
        cyl(p, g + V(0, 0.07, 0), 0.022, 'frame'); cyl(g - V(0, 0.07, 0), g + V(0, 0.07, 0), 0.02, 'pad')
        cyl(V(-0.36, p[1], 0), p, 0.03, 'frame')
    return J

@ex('Butterfly', cam_az=50, cam_el=16)
def _():
    return _seated_machine((0.5, 1.12, 0.08), (-0.4, -0.2, 1), (-0.15, 1.75, 0.3))

@ex('Leverage_Chest_Press', cam_az=40, cam_el=14)
def _():
    return _seated_machine((0.52, 1.07, 0.25), (-0.6, -0.4, 0.6), (-0.1, 1.7, 0.28))

@ex('Pushups', cam_az=22, cam_el=14)
def _():
    J = pose((0.03, 0.44, 0), pitch=67.5, head_pitch=-10, hands={'L': (0.53, 0.05, 0.25)},
             feet={'L': (-0.78, 0.1, 0.1)}, toes={'L': (-0.7, 0.02, 0.1)}, elbow_pole=(-1, 0, 0.6), knee_pole=(0, -1, 0))
    kit.floor_mat(-0.95, 0.75, 0.42)
    return J

# ---------------- back ----------------
def _pulldown_frame(grip_c):
    seat(-0.16, 0.48, (0.2, 0.04, 0.19))
    cyl(V(0.24, 0.73, -0.22), V(0.24, 0.73, 0.22), 0.055, 'pad'); box(V(0.36, 0.73, 0), V(0.12, 0.02, 0.03), 'frame')
    kit.column((0.5, 0, 0), h=2.15)
    box(V(0.15, 2.12, 0), V(0.38, 0.035, 0.05), 'frame')
    kit.pulley((-0.14, 2.05, 0)); kit.cable((-0.14, 2.03, 0), grip_c)
    kit.stack((0.66, 0, 0), h=0.62)

@ex('Wide-Grip_Lat_Pulldown', cam_az=35, cam_el=12)
def _():
    J = pose((-0.15, 0.6, 0), pitch=-14, head_pitch=-12, hands={'L': (-0.04, 1.17, 0.42)},
             feet={'L': (0.32, 0.09, 0.15)}, elbow_pole=(-0.3, -1, 0.5), knee_pole=(1, 0.3, 0.1))
    _pulldown_frame((-0.04, 1.17, 0)); kit.handle_bar((-0.04, 1.17, 0), half=0.58)
    return J

@ex('Pullups', cam_az=40, cam_el=6)
def _():
    J = pose((0.02, 1.53, 0), pitch=-8, head_pitch=-18, hands={'L': (0.0, 2.3, 0.42)},
             feet={'L': (-0.3, 0.86, 0.07)}, elbow_pole=(-0.2, -1, 0.6), knee_pole=(1, 0, 0.1))
    for s in (1, -1): box(V(0.0, 1.2, 0.75 * s), V(0.035, 1.2, 0.035), 'frame'); box(V(0, 0.015, 0.75 * s), V(0.35, 0.015, 0.05), 'frame')
    cyl(V(0, 2.3, -0.78), V(0, 2.3, 0.78), 0.017, 'metal')
    return J

@ex('Seated_Cable_Rows', cam_az=28, cam_el=14)
def _():
    J = pose((0.0, 0.42, 0), pitch=-6, hands={'L': (0.33, 0.73, 0.05)}, feet={'L': (0.76, 0.3, 0.13)},
             toes={'L': (0.86, 0.45, 0.14)}, elbow_pole=(-1, -0.1, 0.35), knee_pole=(0, 1, 0.3))
    kit.pad((0.1, 0.27, 0), (0.6, 0.035, 0.15))
    for x in (-0.35, 0.55): box(V(x, 0.12, 0), V(0.03, 0.12, 0.03), 'frame')
    box(V(0.82, 0.33, 0), V(0.015, 0.17, 0.22), 'frame', rot=25)
    kit.column((1.05, 0, 0), h=1.3); kit.pulley((1.0, 0.72, 0))
    kit.cable((1.0, 0.72, 0), (0.37, 0.73, 0))
    cyl(V(0.33, 0.73, -0.06), V(0.33, 0.73, 0.06), 0.015, 'metal'); cyl(V(0.33, 0.73, 0), V(0.4, 0.73, 0), 0.012, 'metal')
    box(V(0.6, 0.015, 0), V(0.6, 0.015, 0.26), 'frame')
    return J

@ex('Bent_Over_Barbell_Row', cam_az=35, cam_el=12)
def _():
    J = pose((-0.18, 0.86, 0), pitch=65, head_pitch=-40, hands={'L': (0.13, 0.8, 0.27)},
             feet={'L': (0.0, 0.09, 0.15)}, elbow_pole=(-0.5, 1, 0.2), knee_pole=(1, 0, 0.15))
    kit.barbell((0.13, 0.8, 0))
    return J

@ex('One-Arm_Dumbbell_Row', cam_az=20, cam_el=18)
def _():
    J = pose((-0.25, 1.01, 0), pitch=85, head_pitch=-30,
             hands={'R': (0.3, 0.53, -0.2), 'L': (0.06, 0.86, 0.24)},
             feet={'R': (-0.69, 0.55, -0.12), 'L': (-0.15, 0.1, 0.27)},
             elbow_pole={'L': V(-0.3, 1, 0.2), 'R': V(-0.5, 0, -0.3)},
             knee_pole={'R': V(0.2, -1, 0), 'L': V(1, 0, 0.2)}, toes={'R': (-0.86, 0.53, -0.12)})
    kit.bench(-0.85, 0.45, top=0.48)  # centred under the right side
    kit.dumbbell(V(0.06, 0.86, 0.24), axis=(1, 0, 0))
    return J

@ex('Barbell_Deadlift', cam_az=35, cam_el=10)
def _():
    J = pose((-0.22, 0.62, 0), pitch=58, head_pitch=-35, hands={'L': (0.12, 0.225, 0.24)},
             feet={'L': (0.0, 0.09, 0.14)}, knee_pole=(1, 0, 0.45), elbow_pole=(-1, 0, 0.3))
    kit.barbell((0.12, 0.225, 0))
    return J

@ex('Romanian_Deadlift', cam_az=35, cam_el=10)
def _():
    J = pose((-0.22, 0.93, 0), pitch=70, head_pitch=-35, hands={'L': (0.2, 0.48, 0.22)},
             feet={'L': (0.0, 0.09, 0.13)}, knee_pole=(1, 0, 0.1), elbow_pole=(-1, 0, 0.3))
    kit.barbell((0.2, 0.48, 0))
    return J

# ---------------- legs ----------------
@ex('Barbell_Squat', cam_az=40, cam_el=12)
def _():
    J = pose((-0.17, 0.52, 0), pitch=42, head_pitch=-30, hands={'L': (0.03, 1.0, 0.36)},
             feet={'L': (0.0, 0.08, 0.17)}, elbow_pole=(-1, -0.6, 0.5), knee_pole=(1, 0, 0.35))
    kit.barbell((0.02, 1.02, 0))
    return J

@ex('Leg_Press', cam_az=25, cam_el=14)
def _():
    J = pose((0.0, 0.52, 0), pitch=-62, head_pitch=25, hands={'L': (0.1, 0.48, 0.3)},
             feet={'L': (0.62, 1.0, 0.17)}, toes={'L': (0.7, 1.13, 0.19)}, knee_pole=(0.2, 1, 0.5), elbow_pole=(-0.3, 0, 1))
    kit.pad((0.02, 0.4, 0), (0.22, 0.04, 0.2))
    backpad((-0.3, 0.68, 0), 0.7, rot=-30)
    box(V(0.72, 1.05, 0), V(0.035, 0.28, 0.32), 'frame', rot=-45)
    for s in (1, -1):
        cyl(V(0.35, 0.35, 0.38 * s), V(1.35, 1.35, 0.38 * s), 0.035, 'frame')
        cyl(V(0.8, 1.15, 0.45 * s), V(0.8, 1.15, 0.6 * s), 0.02, 'metal')
        cyl(V(0.8, 1.15, 0.6 * s), V(0.8, 1.15, 0.64 * s), 0.2, 'acc', bevel=0.006)
        cyl(V(0.1, 0.4, 0.27 * s), V(0.1, 0.55, 0.3 * s), 0.018, 'metal')
    box(V(0.4, 0.015, 0), V(0.9, 0.015, 0.45), 'frame')
    box(V(0.0, 0.18, 0), V(0.05, 0.18, 0.05), 'frame')
    return J

@ex('Leg_Extensions', cam_az=30, cam_el=14)
def _():
    J = pose((-0.12, 0.62, 0), pitch=-4, hands={'L': (-0.02, 0.52, 0.29)}, feet={'L': (0.76, 0.62, 0.12)},
             toes={'L': (0.82, 0.78, 0.13)}, knee_pole=(0, 1, 0.1), elbow_pole=(-1, 0, 0.3))
    seat(-0.05, 0.52, (0.25, 0.04, 0.19))
    backpad((-0.34, 0.98, 0), 0.6, rot=92)
    box(V(-0.44, 0.7, 0), V(0.04, 0.7, 0.05), 'frame'); kit.stack((-0.7, 0, 0), h=0.6)
    cyl(V(0.74, 0.69, -0.2), V(0.74, 0.69, 0.2), 0.05, 'pad')
    cyl(V(0.33, 0.5, 0.26), V(0.74, 0.69, 0.22), 0.022, 'frame')
    cyl(V(0.33, 0.5, 0.28), V(0.33, 0.5, 0.2), 0.04, 'metal')
    for s in (1, -1): cyl(V(-0.02, 0.48, 0.24 * s), V(-0.02, 0.48, 0.34 * s), 0.018, 'metal')
    return J

@ex('Lying_Leg_Curls', cam_az=20, cam_el=16)
def _():
    J = pose((-0.1, 0.67, 0), pitch=90, head_pitch=-25, hands={'L': (0.62, 0.5, 0.24)},
             feet={'L': (-0.62, 1.02, 0.12)}, toes={'L': (-0.74, 1.1, 0.12)},
             knee_pole=(-0.5, -1, 0), elbow_pole=(-0.2, -1, 0.4))
    kit.bench(-0.55, 0.62, top=0.55)
    cyl(V(-0.7, 0.98, -0.2), V(-0.7, 0.98, 0.2), 0.05, 'pad')
    cyl(V(-0.55, 0.52, 0.24), V(-0.7, 0.98, 0.22), 0.022, 'frame')
    for s in (1, -1): cyl(V(0.62, 0.5, 0.18 * s), V(0.62, 0.5, 0.3 * s), 0.018, 'metal')
    box(V(0.65, 0.25, 0), V(0.03, 0.25, 0.03), 'frame')
    return J

@ex('Standing_Calf_Raises', cam_az=30, cam_el=10)
def _():
    J = pose((0.0, 1.12, 0), pitch=2, hands={'L': (0.08, 1.55, 0.3)}, feet={'L': (0.0, 0.25, 0.13)},
             toes={'L': (0.16, 0.12, 0.14)}, elbow_pole=(-0.3, -1, 0.5), knee_pole=(1, 0, 0.1))
    box(V(0.1, 0.05, 0), V(0.16, 0.05, 0.28), 'frame')
    for s in (1, -1): kit.pad((0.0, 1.66, 0.19 * s), (0.12, 0.04, 0.06))
    box(V(-0.3, 1.2, 0), V(0.05, 1.2, 0.07), 'frame'); box(V(-0.15, 1.72, 0), V(0.15, 0.03, 0.25), 'frame')
    kit.stack((-0.48, 0, 0), h=0.65)
    return J

@ex('Dumbbell_Lunges', cam_az=8, cam_el=8)
def _():
    J = pose((-0.05, 0.6, 0), pitch=2, hands={'L': (-0.02, 0.44, 0.27)},
             feet={'L': (0.42, 0.08, 0.12), 'R': (-0.62, 0.24, -0.12)}, toes={'R': (-0.5, 0.025, -0.12)},
             knee_pole={'L': V(1, 0, 0.1), 'R': V(0.2, -1, 0)}, elbow_pole=(-1, 0, 0.3))
    for s in (1, -1): kit.dumbbell(V(-0.02, 0.44, 0.27 * s), axis=(1, 0, 0))
    return J

@ex('Barbell_Hip_Thrust', cam_az=25, cam_el=14)
def _():
    J = pose((0.12, 0.55, 0), pitch=-92, head_pitch=30, hands={'L': (0.12, 0.75, 0.3)},
             feet={'L': (0.58, 0.09, 0.18)}, knee_pole=(0.3, 1, 0.2), elbow_pole=(0, -0.3, 1))
    box(V(-0.5, 0.2, 0), V(0.18, 0.2, 0.55), 'pad', bevel=0.03)
    kit.barbell((0.12, 0.75, 0))
    return J

@ex('x_pendulum_squat', cam_az=12, cam_el=10)
def _():
    J = pose((-0.12, 0.62, 0), pitch=22, head_pitch=-15, hands={'L': (0.05, 1.33, 0.3)},
             feet={'L': (0.36, 0.26, 0.15)}, toes={'L': (0.52, 0.3, 0.16)}, knee_pole=(1, 0, 0.3), elbow_pole=(-0.2, -1, 0.5))
    box(V(0.4, 0.17, 0), V(0.25, 0.03, 0.3), 'frame', rot=12)
    box(V(0.3, 0.07, 0), V(0.05, 0.07, 0.05), 'frame')
    backpad((-0.32, 0.88, 0), 0.62, rot=112)
    for s in (1, -1):
        kit.pad((-0.03, 1.3, 0.2 * s), (0.11, 0.04, 0.06), rot=22)
        cyl(V(-0.4, 1.2, 0.3 * s), V(-0.8, 1.95, 0.3 * s), 0.03, 'frame')
        cyl(V(-0.6, 1.2, 0.4 * s), V(-0.6, 1.2, 0.5 * s), 0.02, 'metal')
        cyl(V(-0.6, 1.2, 0.5 * s), V(-0.6, 1.2, 0.54 * s), 0.18, 'acc', bevel=0.006)
    box(V(-0.85, 1.0, 0), V(0.05, 1.0, 0.06), 'frame'); box(V(-0.85, 1.98, 0), V(0.06, 0.04, 0.38), 'frame')
    box(V(-0.2, 0.015, 0), V(0.75, 0.015, 0.4), 'frame')
    return J

# ---------------- shoulders & arms ----------------
@ex('Dumbbell_Shoulder_Press', cam_az=50, cam_el=10)
def _():
    J = pose((0.0, 0.6, 0), pitch=-5, hands={'L': (0.02, 1.62, 0.27)}, feet={'L': (0.45, 0.09, 0.25)},
             elbow_pole=(-0.1, -0.3, 1), knee_pole=(1, 0, 0.3))
    seat(0.02, 0.5, (0.2, 0.04, 0.17)); backpad((-0.2, 0.95, 0), 0.6, rot=95)
    box(V(-0.28, 0.5, 0), V(0.03, 0.5, 0.03), 'frame')
    for s in (1, -1): kit.dumbbell(V(0.02, 1.62, 0.27 * s))
    return J

@ex('Side_Lateral_Raise', cam_az=72, cam_el=8)
def _():
    J = pose((0.0, 0.98, 0), pitch=4, hands={'L': (0.04, 1.4, 0.78)}, feet={'L': (0.0, 0.09, 0.14)},
             elbow_pole=(-0.4, 0.2, 0), knee_pole=(1, 0, 0.1))
    for s in (1, -1): kit.dumbbell(V(0.04, 1.4, 0.78 * s), axis=(1, 0, 0))
    return J

@ex('Barbell_Curl', cam_az=35, cam_el=10)
def _():
    J = pose((0.0, 0.98, 0), pitch=-3, hands={'L': (0.36, 1.08, 0.21)}, feet={'L': (0.0, 0.09, 0.14)},
             elbow_pole=(-1, -0.4, 0), knee_pole=(1, 0, 0.1))
    kit.barbell((0.36, 1.08, 0), half=0.72, plate_z=0.5, pr=0.15, plates=1)
    return J

@ex('Hammer_Curls', cam_az=40, cam_el=8)
def _():
    J = pose((0.0, 0.98, 0), pitch=0, hands={'L': (0.28, 1.28, 0.22), 'R': (0.03, 0.5, -0.25)},
             feet={'L': (0.0, 0.09, 0.13)}, elbow_pole=(-1, -0.3, 0), knee_pole=(1, 0, 0.1))
    kit.dumbbell(V(0.28, 1.28, 0.22), axis=(-0.5, 1, 0)); kit.dumbbell(V(0.03, 0.5, -0.25), axis=(1, 0, 0))
    return J

@ex('Triceps_Pushdown', cam_az=30, cam_el=10)
def _():
    J = pose((-0.05, 0.98, 0), pitch=8, head_pitch=-10, hands={'L': (0.24, 0.98, 0.1)}, feet={'L': (0.0, 0.09, 0.14)},
             elbow_pole=(-1, 0, 0.1), knee_pole=(1, 0, 0.1))
    kit.column((0.52, 0, 0), h=2.2); kit.stack((0.7, 0, 0), h=0.6)
    kit.pulley((0.45, 2.05, 0)); kit.cable((0.45, 2.03, 0), (0.27, 0.98, 0))
    kit.handle_bar((0.24, 0.98, 0), half=0.2, bend=0.04)
    return J

@ex('EZ-Bar_Skullcrusher', cam_az=30, cam_el=22)
def _():
    J = pose((0.35, 0.57, 0), pitch=-90, hands={'L': (-0.43, 0.8, 0.13)}, feet={'L': (0.88, 0.09, 0.26)},
             knee_pole=(0.2, 1, 0.3), elbow_pole=(0.25, 1, 0.15))
    kit.bench(-0.5, 0.75); kit.ezbar((-0.43, 0.8, 0))
    return J

# ---------------- core ----------------
@ex('Plank', cam_az=18, cam_el=14)
def _():
    J = pose((0.027, 0.25, 0), pitch=80.3, head_pitch=-10, hands={'L': (0.8, 0.06, 0.1)},
             feet={'L': (-0.85, 0.1, 0.1)}, toes={'L': (-0.78, 0.02, 0.1)}, elbow_pole=(0, -1, 0.1), knee_pole=(0, -1, 0))
    kit.floor_mat(-1.0, 0.95, 0.42)
    return J

@ex('Crunches', cam_az=25, cam_el=16)
def _():
    J = pose((0.0, 0.12, 0), pitch=-65, head_pitch=15, spine_bend=12, hands={'L': (-0.62, 0.47, 0.12)},
             feet={'L': (0.5, 0.08, 0.12)}, knee_pole=(0, 1, 0.2), elbow_pole=(0.2, 0.3, 1))
    kit.floor_mat(-0.8, 0.75, 0.42)
    return J
