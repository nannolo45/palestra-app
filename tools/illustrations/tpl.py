"""Pose templates: one function per movement family, with variants for equipment and position.
Each template: fn(eq, f) -> joints. eq: bb, db, kb, cable, band, mb, plate, ez, smith, machine, body, ball, other.
f: set of flags taken from the name (incline, decline, seated, one, wide, close, ...)."""
import numpy as np
from rig import pose, V
import kit, kit2
from kit import box, cyl

T = {}
def tpl(name, **cam):
    def d(fn): T[name] = (fn, cam); return fn
    return d

STAND = 0.98

def hold(eq, gL, gR=None, axis=(0, 0, 1), down=(0, -1, 0), anchor=None, anchorR=None, both=True):
    """Put the implement in the hands. gR defaults to gL mirrored."""
    gL = V(*gL); gR = V(gL[0], gL[1], -gL[2]) if gR is None else V(*gR)
    c = (gL + gR) / 2
    if eq in ('bb', 'smith', 'other_bar'):
        kit.barbell(c)
    elif eq == 'ez':
        kit.ezbar(c)
    elif eq == 'db':
        kit.dumbbell(gL, axis=axis)
        if both: kit.dumbbell(gR, axis=(axis[0], axis[1], -axis[2]) if len(axis) == 3 else axis)
    elif eq == 'kb':
        kit2.kettlebell(gL, down)
        if both: kit2.kettlebell(gR, (down[0], down[1], -down[2]))
    elif eq == 'cable':
        a = V(*anchor) if anchor is not None else c + V(0.9, 0, 0)
        aR = V(*anchorR) if anchorR is not None else a
        kit.d_handle(gL); kit.cable(gL, a)
        if both: kit.d_handle(gR); kit.cable(gR, aR)
    elif eq == 'band':
        a = V(*anchor) if anchor is not None else V(gL[0], 0.03, gL[2])
        kit2.band(gL, a)
        if both:
            aR = V(*anchorR) if anchorR is not None else V(a[0], a[1], -a[2])
            kit2.band(gR, aR)
    elif eq == 'mb':
        kit2.medball(c + V(0.04, 0, 0))
    elif eq == 'plate':
        kit2.plate(c, axis=(1, 0, 0) if abs(gL[2] - gR[2]) < 0.3 else (0, 0, 1))
    return c

def stand(hands=None, lean=0.0, drop=0.0, feet_w=0.14, px=0.0, head=None, elbow_pole=None, knee_pole=None,
          feet=None, toes=None, spine_bend=0.0, yaw=0.0):
    # hips move back as the torso leans, so the balance stays over the feet
    px = px - 0.25 * np.sin(np.radians(lean)) * (1 if lean > 0 else 0)
    p = (px, STAND - drop, 0)
    return pose(p, pitch=lean, head_pitch=head if head is not None else -0.6 * max(lean, 0) * 0.6,
                hands=hands, feet=feet or {'L': (0.0, 0.085, feet_w)}, toes=toes,
                elbow_pole=elbow_pole, knee_pole=knee_pole or (1, 0, 0.25), spine_bend=spine_bend, yaw=yaw)

def bench_flat(x0=-0.5, x1=0.75, top=0.45): kit.bench(x0, x1, top=top)

def lying_supine(hands, bench='flat', elbow_pole=(0, -0.3, 1), pelvis_x=0.35, head=0, feet=None, knee_pole=(0.2, 1, 0.3)):
    """Back on a flat bench, head toward -x, feet on the floor."""
    if bench == 'flat':
        bench_flat()
        return pose((pelvis_x, 0.57, 0), pitch=-90, head_pitch=head, hands=hands,
                    feet=feet or {'L': (pelvis_x + 0.53, 0.09, 0.26)}, knee_pole=knee_pole, elbow_pole=elbow_pole)
    if bench == 'floor':
        return pose((pelvis_x, 0.13, 0), pitch=-90, head_pitch=head, hands=hands,
                    feet=feet or {'L': (pelvis_x + 0.5, 0.085, 0.2)}, knee_pole=(0, 1, 0.2), elbow_pole=elbow_pole)
    if bench == 'incline':
        kit2.incline_bench(0.05, 0.47, 45)
        return pose((0.0, 0.58, 0), pitch=-45, hands=hands, feet=feet or {'L': (0.5, 0.09, 0.24)},
                    elbow_pole=elbow_pole, knee_pole=(1, 0.3, 0.2))
    if bench == 'decline':
        kit2.decline_bench(-0.55, 0.55, 18)
        # head low at -x; knees hooked over the high end
        return pose((0.3, 0.68, 0), pitch=-72, hands=hands, feet={'L': (0.78, 0.5, 0.14)}, toes={'L': (0.9, 0.48, 0.15)},
                    knee_pole=(0.2, 1, 0.1), elbow_pole=elbow_pole)

def seated(hands=None, seat_top=0.5, back=True, lean=-5, feet=None, elbow_pole=None, knee_pole=None, head=None, seat=True):
    p = (0.0, seat_top + 0.1, 0)
    if seat:
        kit.pad((0.02, seat_top - 0.04, 0), (0.2, 0.04, 0.17))
        box(V(0.02, (seat_top - 0.08) / 2, 0), V(0.03, (seat_top - 0.08) / 2, 0.03), 'frame')
        box(V(0.02, 0.015, 0), V(0.3, 0.015, 0.2), 'frame')
    if back:
        kit.pad((-0.2, seat_top + 0.45, 0), (0.3, 0.04, 0.16), rot=95)
        box(V(-0.27, (seat_top + 0.2) / 2, 0), V(0.03, (seat_top + 0.2) / 2, 0.03), 'frame')
    return pose(p, pitch=lean, head_pitch=head or 0, hands=hands, feet=feet or {'L': (0.45, 0.085, 0.22)},
                elbow_pole=elbow_pole, knee_pole=knee_pole or (1, 0, 0.25))

def prone_floor(hands, feet=None, pelvis=(0.03, 0.44), pitch=67.5, elbow_pole=(-1, 0, 0.6), toes=None, knee_pole=(0, -1, 0), head=-10):
    kit.floor_mat(-0.95, 0.8, 0.42)
    return pose((pelvis[0], pelvis[1], 0), pitch=pitch, head_pitch=head, hands=hands,
                feet=feet or {'L': (-0.78, 0.1, 0.1)}, toes=toes or {'L': (-0.7, 0.02, 0.1)},
                elbow_pole=elbow_pole, knee_pole=knee_pole)

# =============================== PRESSING ===============================
@tpl('bench_press', cam_az=28, cam_el=24)
def bench_press(eq, f):
    w = 0.42 if 'wide' in f else 0.17 if 'close' in f else 0.33
    angle = 'incline' if 'incline' in f else 'decline' if 'decline' in f else 'floor' if 'floor' in f else 'flat'
    if eq in ('db', 'kb'): w = 0.2 if 'close' in f else 0.24
    if angle == 'flat':
        g = (-0.05, 1.12, w)
    elif angle == 'floor':
        g = (-0.05, 0.62, w)
    elif angle == 'incline':
        g = (-0.16, 1.42, w)
    else:
        g = (-0.02, 1.15, w)
    if 'one' in f:
        J = lying_supine({'L': g, 'R': (0.0, 0.62 if angle != 'floor' else 0.15, -0.35)} if angle != 'floor' else {'L': g}, angle)
        hold(eq, g, both=False, axis=(1, 0, 0) if 'neutral' in f else (0, 0, 1), down=(-1, 0, 0))
        return J
    J = lying_supine({'L': g}, angle, elbow_pole=(0, -0.3, 1) if 'close' not in f else (0.4, -0.6, 0.6))
    if eq == 'smith' or 'smith' in f: kit2.smith(-0.05 if angle != 'incline' else -0.16)
    if eq == 'cable':
        for s in (1, -1): kit2.cable_station(g[0], 0.15, 1.05 * s, stack=False)
        hold('cable', g, anchor=(g[0], 0.15, 1.0), anchorR=(g[0], 0.15, -1.0))
    elif eq in ('bb', 'ez', 'smith', 'other', 'other_bar', 'machine', 'band'):
        kit.barbell(V(g[0], g[1], 0)) if eq != 'ez' else kit.ezbar(V(g[0], g[1], 0))
        if eq == 'band':
            for s in (1, -1): kit2.band(V(g[0], g[1], 0.7 * s), V(g[0], 0.03, 0.7 * s))
    else:
        hold(eq, g, axis=(1, 0, 0) if 'neutral' in f else (0, 0, 1), down=(-1, 0, 0))
    if angle == 'floor': kit.floor_mat(-0.9, 1.0, 0.45)
    return J

@tpl('machine_chest', cam_az=40, cam_el=14)
def machine_chest(eq, f):
    import ex
    J = ex._seated_machine((0.52, 1.07 + (0.15 if 'incline' in f else -0.12 if 'decline' in f else 0), 0.25),
                           (-0.6, -0.4, 0.6), (-0.1, 1.7, 0.28))
    return J

@tpl('machine_press_overhead', cam_az=40, cam_el=12)
def machine_press_overhead(eq, f):
    import ex
    return ex._seated_machine((0.05, 1.55, 0.27), (0, -0.4, 1), (-0.45, 1.9, 0.3))

@tpl('fly', cam_az=55, cam_el=30)
def fly(eq, f):
    if 'machine' in f or eq == 'machine':
        import ex
        return ex._seated_machine((0.5, 1.12, 0.08), (-0.4, -0.2, 1), (-0.15, 1.75, 0.3))
    if eq == 'cable' and not ({'flat', 'incline', 'decline'} & f):
        low = 'low' in f
        g = (0.42, 1.35 if low else 1.05, 0.08)
        J = stand({'L': g}, lean=16, head=-10, feet={'L': (0.25, 0.085, 0.14), 'R': (-0.28, 0.1, -0.14)},
                  toes={'L': (0.42, 0.035, 0.16), 'R': (-0.13, 0.02, -0.16)}, elbow_pole=(-0.3, 0, 1))
        for s in (1, -1):
            a = kit2.cable_station(0.05, 0.25 if low else 1.95, 0.95 * s)
            kit.cable(a, (g[0], g[1], g[2] * s)); kit.d_handle((g[0], g[1], g[2] * s))
        return J
    angle = 'incline' if 'incline' in f else 'decline' if 'decline' in f else 'flat'
    g = {'flat': (-0.08, 0.66, 0.74), 'incline': (-0.3, 1.05, 0.72), 'decline': (0.02, 0.75, 0.74)}[angle]
    J = lying_supine({'L': g} if 'one' not in f else {'L': g, 'R': (-0.05, 1.12, -0.24)}, angle, elbow_pole=(0.2, -1, 0.3))
    if eq == 'cable':
        for s in (1, -1): kit.cable((g[0], g[1], g[2] * s), (g[0], 0.15, 1.0 * s)); kit.d_handle((g[0], g[1], g[2] * s))
        for s in (1, -1): kit2.cable_station(g[0], 0.15, 1.05 * s)
    else:
        hold('db', g, axis=(1, 0, 0), both='one' not in f)
    return J

@tpl('pushup', cam_az=22, cam_el=14)
def pushup(eq, f):
    hw = 0.36 if 'wide' in f else 0.12 if 'close' in f else 0.25
    if 'feet_up' in f:
        kit2.box_step((-0.85, 0.22, 0), (0.18, 0.22, 0.25))
        return prone_floor({'L': (0.53, 0.05, hw)}, feet={'L': (-0.8, 0.5, 0.1)}, toes={'L': (-0.72, 0.46, 0.1)},
                           pelvis=(-0.05, 0.6), pitch=82)
    if 'incline' in f:
        kit2.box_step((0.6, 0.25, 0), (0.18, 0.25, 0.45))
        return prone_floor({'L': (0.6, 0.53, hw)}, feet={'L': (-0.75, 0.09, 0.1)}, pelvis=(-0.02, 0.6), pitch=58)
    if 'ball' in f:
        sph(V(-0.85, 0.32, 0), 0.32, 'acc')
        return prone_floor({'L': (0.53, 0.05, hw)}, feet={'L': (-0.85, 0.64, 0.08)}, toes={'L': (-0.78, 0.62, 0.08)},
                           pelvis=(-0.05, 0.62), pitch=85)
    if 'one' in f:
        return prone_floor({'L': (0.5, 0.05, 0.05), 'R': (0.05, 0.4, -0.3)}, feet={'L': (-0.78, 0.1, 0.3), 'R': (-0.78, 0.1, -0.3)})
    if 'handstand' in f:
        box(V(-0.25, 1.2, 0), V(0.03, 1.2, 0.8), 'frame')
        return pose((-0.12, 1.1, 0), pitch=178, head_pitch=0, hands={'L': (0.0, 0.05, 0.27)},
                    feet={'L': (-0.2, 1.95, 0.1)}, toes={'L': (-0.22, 2.1, 0.1)}, elbow_pole=(1, 0, 0.4), knee_pole=(1, 0, 0))
    return prone_floor({'L': (0.53, 0.05, hw)}, elbow_pole=(-1, 0, 0.6) if 'close' not in f else (-1, 0.3, 0.1))

def sph(c, r, m):
    from scene import sph as s
    return s(c, r, m)

@tpl('dips', cam_az=35, cam_el=8)
def dips(eq, f):
    if 'bench' in f:
        kit.bench(-0.75, 0.0, top=0.45)
        J = pose((0.12, 0.42, 0), pitch=-4, hands={'L': (-0.15, 0.47, 0.2)}, feet={'L': (0.78, 0.085, 0.12)},
                 knee_pole=(0, 1, 0.1), elbow_pole=(-1, 0.3, 0))
        return J
    if eq == 'machine':
        import ex
        return ex._seated_machine((0.12, 0.72, 0.3), (-1, 0.4, 0.3), (-0.35, 0.95, 0.32))
    kit2.parallel_bars(-0.5, 0.5, 1.2)
    lean = 22 if 'chest' in f else 4
    J = pose((-0.03, 1.08, 0), pitch=lean, head_pitch=-5, hands={'L': (0.03, 1.22, 0.27)},
             feet={'L': (-0.25, 0.5, 0.06)}, knee_pole=(1, 0, 0.1), elbow_pole=(-1, 0.4, 0))
    return J

@tpl('ohp', cam_az=50, cam_el=10)
def ohp(eq, f):
    w = 0.29 if eq in ('bb', 'smith', 'ez', 'other') else 0.26
    g = (0.02, 1.62 if 'seated' in f else 2.07, w)
    ap = {'L': g}
    if 'one' in f: ap = {'L': g, 'R': (0.08, 0.55 if 'seated' not in f else 0.75, -0.26)}
    if 'seated' in f:
        J = seated(ap, back=True, elbow_pole=(-0.1, -0.3, 1))
    else:
        J = stand(ap, elbow_pole=(-0.1, -0.3, 1), feet_w=0.15)
    if eq == 'smith': kit2.smith(0.02)
    if eq in ('bb', 'smith', 'other') or 'behind' in f:
        kit.barbell(V(g[0], g[1], 0), half=0.98)
    elif eq == 'cable':
        for s in (1, -1): kit2.cable_station(-0.1, 0.25, 0.75 * s)
        hold('cable', g, anchor=(-0.1, 0.25, 0.75), anchorR=(-0.1, 0.25, -0.75), both='one' not in f)
    elif eq == 'band':
        hold('band', g, anchor=(0.0, 0.03, 0.14), anchorR=(0.0, 0.03, -0.14), both='one' not in f)
    else:
        hold(eq, g, down=(-0.4, 0.5, 0) if eq == 'kb' else (0, -1, 0), both='one' not in f)
    return J

@tpl('push_press', cam_az=45, cam_el=10)
def push_press(eq, f):
    split = 'split' in f
    g = (0.0, 2.02, 0.3)
    if split:
        J = pose((0.0, 0.82, 0), pitch=0, hands={'L': g}, feet={'L': (0.45, 0.085, 0.15), 'R': (-0.55, 0.14, -0.15)},
                 toes={'R': (-0.42, 0.02, -0.15)}, knee_pole={'L': V(1, 0, 0.1), 'R': V(1, -0.5, 0)}, elbow_pole=(-0.1, -0.3, 1))
    else:
        J = stand({'L': g}, drop=0.1, elbow_pole=(-0.1, -0.3, 1), feet_w=0.17)
    if eq == 'kb': hold('kb', g, down=(-0.4, 0.5, 0), both='one' not in f)
    else: kit.barbell(V(0, 2.02, 0))
    return J

@tpl('overhead_squat', cam_az=40, cam_el=10)
def overhead_squat(eq, f):
    g = (-0.05, 1.45, 0.55)
    J = pose((-0.17, 0.52, 0), pitch=22, head_pitch=-10, hands={'L': g}, feet={'L': (0.0, 0.085, 0.2)},
             knee_pole=(1, 0, 0.4), elbow_pole=(-0.2, -0.2, 1))
    if eq == 'kb': hold('kb', g if 'one' not in f else g, down=(-0.3, 0.5, 0), both=False)
    else: kit.barbell(V(-0.05, 1.45, 0))
    return J

@tpl('front_rack', cam_az=40, cam_el=10)
def front_rack(eq, f):
    """Front squat / clean catch: bar on the front of the shoulders, elbows high."""
    deep = 'deep' in f
    P = (-0.12, 0.5, 0) if deep else (-0.08, 0.8, 0)
    J = pose(P, pitch=18 if deep else 10, head_pitch=-10, hands={'L': (0.18, 1.08 if deep else 1.36, 0.2)},
             feet={'L': (0.02, 0.085, 0.19)}, knee_pole=(1, 0, 0.4), elbow_pole=(1, 0.2, 0.3))
    if eq in ('kb',): hold('kb', (0.18, 1.08 if deep else 1.36, 0.2), down=(-0.3, -0.2, 0.6))
    elif eq == 'db': hold('db', (0.18, 1.08 if deep else 1.36, 0.2), axis=(1, 0, 0))
    else: kit.barbell(V(0.18, 1.1 if deep else 1.38, 0))
    return J

@tpl('pull_high', cam_az=40, cam_el=10)
def pull_high(eq, f):
    """Clean/snatch pull, high pull, shrug: extended, on the toes, bar at the hips or chest."""
    hi = 'high' in f
    g = (0.15, 1.25, 0.22) if hi else (0.08, 0.8, 0.27 if 'snatch' not in f else 0.45)
    J = stand({'L': g}, lean=-4, feet={'L': (0.0, 0.17, 0.15)}, toes={'L': (0.16, 0.03, 0.17)},
              elbow_pole=(0, 1, 0.5) if hi else (-1, 0, 0.3))
    if eq == 'kb': kit2.kettlebell((0.15, 1.25, 0), down=(0, -1, 0))
    elif eq == 'db': hold('db', g)
    else: kit.barbell(V(g[0], g[1], 0))
    return J

# =============================== PULLING ===============================
@tpl('pulldown', cam_az=35, cam_el=12)
def pulldown(eq, f):
    import ex
    w = 0.13 if ('close' in f or 'v' in f) else 0.42
    if 'one' in f:
        g = {'L': (-0.02, 1.25, 0.2), 'R': (0.1, 0.7, -0.25)}
    else:
        g = {'L': (-0.04, 1.17, w)}
    J = pose((-0.15, 0.6, 0), pitch=-14, head_pitch=-12, hands=g,
             feet={'L': (0.32, 0.09, 0.15)}, elbow_pole=(-0.3, -1, 0.5), knee_pole=(1, 0.3, 0.1))
    ex._pulldown_frame((-0.04, 1.17, 0))
    if 'one' in f: kit.d_handle((-0.02, 1.25, 0.2))
    elif w < 0.2: cyl(V(-0.04, 1.17, -0.08), V(-0.04, 1.17, 0.08), 0.015, 'metal')
    else: kit.handle_bar((-0.04, 1.17, 0), half=0.58)
    return J

@tpl('pullup', cam_az=40, cam_el=6)
def pullup(eq, f):
    w = 0.15 if ('close' in f or 'v' in f or 'chin' in f) else 0.42
    if 'one' in f:
        hands = {'L': (0.0, 2.3, 0.1), 'R': (0.05, 1.9, -0.12)}
    else:
        hands = {'L': (0.0, 2.3, w)}
    top = 'hang' not in f
    J = pose((0.02, 1.53 if top else 1.25, 0), pitch=-8, head_pitch=-18, hands=hands,
             feet={'L': (-0.3, 0.86 if top else 0.6, 0.07)}, elbow_pole=(-0.2, -1, 0.6), knee_pole=(1, 0, 0.1))
    kit2.pullup_bar()
    if 'band' in f: kit2.band((-0.25, 0.86, 0.0), (0.0, 2.3, 0.0))
    if 'weighted' in f: kit2.plate((-0.05, 0.85, 0), axis=(1, 0, 0), r=0.16)
    return J

@tpl('muscle_up', cam_az=40, cam_el=6)
def muscle_up(eq, f):
    kit2.pullup_bar()
    J = pose((-0.02, 1.92, 0), pitch=8, hands={'L': (0.0, 2.32, 0.3)}, feet={'L': (-0.1, 1.07, 0.08)},
             elbow_pole=(-1, 0.3, 0.2), knee_pole=(1, 0, 0))
    return J

@tpl('rope_climb', cam_az=40, cam_el=8)
def rope_climb(eq, f):
    cyl(V(0.1, 0.0, 0), V(0.1, 3.0, 0), 0.02, 'acc')
    J = pose((0.0, 1.25, 0), pitch=-5, hands={'L': (0.1, 2.15, 0.02), 'R': (0.1, 1.85, -0.02)},
             feet={'L': (0.12, 0.85, 0.05), 'R': (0.08, 0.75, -0.05)}, knee_pole=(1, 0, 0), elbow_pole=(-0.2, -1, 0.5))
    return J

@tpl('row_bent', cam_az=35, cam_el=12)
def row_bent(eq, f):
    if 'smith' in f: eq = 'smith'
    w = 0.17 if 'two' in f and eq == 'db' else 0.27
    if 'tbar' in f or 'long' in f:
        g = (0.18, 0.72, 0.08); lean = 55
    else:
        g = (0.13, 0.8, w); lean = 65
    if 'one' in f and 'bench' not in f and eq != 'kb':
        hands = {'L': g, 'R': (0.4, 0.75, -0.25)}
    else:
        hands = {'L': g}
    J = pose((-0.18, 0.86, 0), pitch=lean, head_pitch=-40, hands=hands, feet={'L': (0.0, 0.09, 0.15)},
             elbow_pole=(-0.5, 1, 0.2), knee_pole=(1, 0, 0.15))
    if 'tbar' in f or 'long' in f:
        cyl(V(-0.9, 0.05, 0), V(0.4, 0.75, 0), 0.016, 'metal')
        cyl(V(0.35, 0.72, 0), V(0.45, 0.72, 0), 0.02, 'metal')
        for i, r in enumerate((0.2, 0.16)): cyl(V(0.48 + i * 0.04, 0.78, -0.0), V(0.51 + i * 0.04, 0.8, 0), r, 'acc')
    elif eq == 'smith':
        kit2.smith(0.13); kit.barbell(V(0.13, 0.8, 0))
    elif eq in ('bb', 'ez', 'other'):
        kit.barbell(V(g[0], g[1], 0))
    elif eq == 'cable':
        a = kit2.cable_station(1.0, 0.3); hold('cable', g, anchor=a)
    else:
        hold(eq, g, axis=(1, 0, 0) if 'neutral' in f else (0, 0, 1), both=not ('one' in f))
    return J

@tpl('row_one_bench', cam_az=20, cam_el=18)
def row_one_bench(eq, f):
    import ex
    J = ex.EX['One-Arm_Dumbbell_Row'][0]()
    return J

@tpl('row_seated', cam_az=28, cam_el=14)
def row_seated(eq, f):
    import ex
    if eq == 'machine':
        J = pose((-0.1, 0.62, 0), pitch=-3, hands={'L': (0.25, 1.05 if 'high' in f else 0.95, 0.24)},
                 feet={'L': (0.42, 0.09, 0.2)}, elbow_pole=(-1, 0, 0.4), knee_pole=(1, 0, 0.2))
        seat_ = kit.pad((-0.05, 0.48, 0), (0.2, 0.04, 0.18)); box(V(-0.05, 0.24, 0), V(0.03, 0.24, 0.03), 'frame')
        kit.pad((0.32, 1.0, 0), (0.25, 0.05, 0.15), rot=92)
        for s in (1, -1):
            cyl(V(0.25, 1.0, 0.24 * s), V(0.6, 1.5, 0.3 * s), 0.025, 'frame')
            cyl(V(0.25, 0.92, 0.24 * s), V(0.25, 1.08, 0.24 * s), 0.02, 'pad')
        box(V(0.62, 0.95, 0), V(0.05, 0.95, 0.06), 'frame'); box(V(0.25, 0.015, 0), V(0.5, 0.015, 0.25), 'frame')
        return J
    if 'one' in f:
        J = ex.EX['Seated_Cable_Rows'][0]()
        return J
    return ex.EX['Seated_Cable_Rows'][0]()

@tpl('row_chest_supported', cam_az=28, cam_el=18)
def row_chest_supported(eq, f):
    kit2.incline_bench(-0.25, 0.5, 40, toward=1)
    J = pose((-0.35, 0.82, 0), pitch=55, head_pitch=-20, hands={'L': (0.15, 0.7, 0.24)},
             feet={'L': (-0.62, 0.085, 0.16)}, toes={'L': (-0.46, 0.03, 0.17)}, elbow_pole=(-0.5, 1, 0.3), knee_pole=(1, 0, 0.1))
    if eq in ('bb', 'ez', 'machine', 'other'): kit.barbell(V(0.15, 0.7, 0))
    else: hold('db', (0.15, 0.7, 0.24), axis=(1, 0, 0))
    return J

@tpl('row_inverted', cam_az=25, cam_el=12)
def row_inverted(eq, f):
    for s in (1, -1): box(V(0.1, 0.5, 0.65 * s), V(0.03, 0.5, 0.03), 'frame')
    if eq == 'other' and 'straps' in f:
        for s in (1, -1): cyl(V(0.1, 2.2, 0.2 * s), V(0.1, 0.95, 0.24 * s), 0.01, 'acc')
    cyl(V(0.1, 0.95, -0.68), V(0.1, 0.95, 0.68), 0.017, 'metal')
    J = pose((-0.4, 0.55, 0), pitch=-62, head_pitch=10, hands={'L': (0.1, 0.95, 0.3)},
             feet={'L': (-1.15, 0.09, 0.1)}, toes={'L': (-1.12, 0.25, 0.1)}, elbow_pole=(-0.5, -1, 0.4), knee_pole=(0, 1, 0))
    return J

@tpl('row_kneeling_cable', cam_az=30, cam_el=12)
def row_kneeling_cable(eq, f):
    a = kit2.cable_station(0.55, 2.1)
    J = pose((-0.1, 0.62, 0), pitch=5, hands={'L': (0.15, 1.15, 0.2)}, feet={'L': (-0.55, 0.09, 0.12)},
             toes={'L': (-0.68, 0.03, 0.12)}, knee_pole=(1, -1, 0), elbow_pole=(-1, -0.5, 0.3))
    hold('cable', (0.15, 1.15, 0.2), anchor=a, both='one' not in f)
    return J

@tpl('renegade_row', cam_az=25, cam_el=14)
def renegade_row(eq, f):
    J = pose((0.03, 0.44, 0), pitch=67.5, head_pitch=-10, hands={'L': (0.35, 0.3, 0.22), 'R': (0.53, 0.12, -0.22)},
             feet={'L': (-0.78, 0.1, 0.25)}, toes={'L': (-0.7, 0.02, 0.25)}, elbow_pole={'L': V(-0.6, 1, 0.3), 'R': V(-1, 0, -0.3)},
             knee_pole=(0, -1, 0))
    kit2.kettlebell((0.35, 0.3, 0.22), (0, -1, 0)) if eq == 'kb' else kit.dumbbell((0.35, 0.3, 0.22), axis=(1, 0, 0))
    kit2.kettlebell((0.53, 0.12, -0.22), (0, -1, 0)) if eq == 'kb' else kit.dumbbell((0.53, 0.07, -0.22), axis=(1, 0, 0))
    return J

@tpl('upright_row', cam_az=45, cam_el=8)
def upright_row(eq, f):
    g = (0.12, 1.33, 0.1 if eq != 'db' else 0.12)
    J = stand({'L': g} if 'one' not in f else {'L': g, 'R': (0.0, 0.55, -0.28)}, elbow_pole=(-0.2, 1, 1))
    if eq == 'smith': kit2.smith(0.12)
    if eq in ('bb', 'smith', 'ez', 'other'): kit.barbell(V(0.12, 1.33, 0), half=0.8, plate_z=0.55, pr=0.15, plates=1)
    elif eq == 'cable':
        a = kit2.cable_station(0.45, 0.25); cyl(V(0.12, 1.33, -0.12), V(0.12, 1.33, 0.12), 0.015, 'metal'); kit.cable(a, (0.12, 1.33, 0))
    elif eq == 'band': hold('band', g, anchor=(0.03, 0.03, 0.14), anchorR=(0.03, 0.03, -0.14))
    else: hold(eq, g, both='one' not in f)
    return J

@tpl('shrug', cam_az=40, cam_el=8)
def shrug(eq, f):
    behind = 'behind' in f
    g = (-0.12 if behind else 0.06, 0.82, 0.27)
    J = stand({'L': g}, elbow_pole=(-1, 0, 0.2) if not behind else (1, 0, 0.2))
    if eq == 'smith': kit2.smith(g[0])
    if eq in ('bb', 'smith', 'other', 'ez'): kit.barbell(V(g[0], g[1], 0))
    elif eq == 'cable':
        for s in (1, -1): kit2.cable_station(0.0, 0.25, 0.8 * s, stack=False)
        hold('cable', g, anchor=(0.0, 0.25, 0.8), anchorR=(0.0, 0.25, -0.8))
    elif eq == 'machine':
        for s in (1, -1): kit.pad((0.0, 1.48, 0.19 * s), (0.12, 0.04, 0.06))
        box(V(-0.3, 1.0, 0), V(0.05, 1.0, 0.07), 'frame'); kit.stack((-0.48, 0, 0), h=0.65)
    else: hold(eq, g, axis=(1, 0, 0))
    return J

@tpl('pullover', cam_az=30, cam_el=22)
def pullover(eq, f):
    bent = 'bent' in f
    g = (-0.65, 0.55 if not bent else 0.62, 0.06)
    J = lying_supine({'L': g}, 'flat', elbow_pole=(0, 1, 0.4) if bent else (0, 1, 0.2))
    if eq in ('bb', 'ez', 'other'): kit.barbell(V(g[0], g[1], 0), half=0.75, plate_z=0.5, pr=0.15, plates=1)
    else: kit.dumbbell(V(g[0] - 0.03, g[1], 0), axis=(0, 1, 0), half=0.1, r=0.07)
    return J

@tpl('straight_arm_pulldown', cam_az=30, cam_el=10)
def straight_arm_pulldown(eq, f):
    a = kit2.cable_station(0.75, 2.05)
    g = (0.35, 0.95, 0.12)
    J = stand({'L': g}, lean=30, elbow_pole=(-1, 1, 0.3))
    kit.handle_bar(V(0.35, 0.95, 0), half=0.22, bend=0.04) if 'rope' not in f else None
    kit.cable(a, (0.35, 0.95, 0))
    return J

@tpl('face_pull', cam_az=30, cam_el=10)
def face_pull(eq, f):
    a = kit2.cable_station(0.9, 1.6)
    g = (0.2, 1.55, 0.14)
    J = stand({'L': g}, elbow_pole=(-0.3, 0.6, 1))
    kit.cable(a, (0.25, 1.55, 0))
    for s in (1, -1): cyl(V(0.25, 1.55, 0), V(0.2, 1.55, 0.14 * s), 0.012, 'metal')
    return J

@tpl('rear_delt', cam_az=50, cam_el=14)
def rear_delt(eq, f):
    """Bent-over or prone reverse fly; standing for band pull-apart."""
    if 'band' in f and 'pull_apart' in f or (eq == 'band' and 'standing' in f):
        g = (0.38, 1.4, 0.62)
        J = stand({'L': g}, elbow_pole=(-0.3, 0, 1))
        kit2.band(g, (g[0], g[1], -g[2]))
        return J
    if eq == 'machine':
        import ex
        return ex._seated_machine((0.45, 1.25, 0.65), (0, -0.2, 1), (-0.15, 1.75, 0.3))
    if 'lying' in f or 'head' in f or 'incline' in f:
        kit2.incline_bench(-0.25, 0.5, 35, toward=1)
        J = pose((-0.35, 0.82, 0), pitch=60, head_pitch=-10, hands={'L': (0.12, 0.85, 0.68)},
                 feet={'L': (-0.62, 0.085, 0.16)}, toes={'L': (-0.46, 0.03, 0.17)}, elbow_pole=(0, 1, 0.3), knee_pole=(1, 0, 0.1))
        hold(eq if eq in ('db', 'bb') else 'db', (0.12, 0.85, 0.68), axis=(1, 0, 0), both='one' not in f)
        return J
    if 'seated' in f:
        kit.pad((0.0, 0.46, 0), (0.2, 0.04, 0.17))
        J = pose((0.0, 0.6, 0), pitch=70, head_pitch=-20, hands={'L': (0.25, 0.78, 0.62)}, feet={'L': (0.45, 0.085, 0.16)},
                 elbow_pole=(0, 1, 0.3), knee_pole=(1, 0, 0.1))
        hold('db', (0.25, 0.78, 0.62), axis=(1, 0, 0))
        return J
    g = (0.22, 1.0, 0.66)
    J = pose((-0.2, 0.86, 0), pitch=70, head_pitch=-35, hands={'L': g}, feet={'L': (0.0, 0.09, 0.15)},
             elbow_pole=(0, 1, 0.3), knee_pole=(1, 0, 0.15))
    if eq == 'cable':
        for s in (1, -1): kit2.cable_station(0.2, 0.15, 0.95 * s, stack=False)
        hold('cable', g, anchor=(0.2, 0.15, -0.95), anchorR=(0.2, 0.15, 0.95))
    elif eq == 'band': hold('band', g, anchor=(0.05, 0.03, -0.15), anchorR=(0.05, 0.03, 0.15))
    else: hold('db', g, axis=(1, 0, 0), both='one' not in f)
    return J

# =============================== HINGE & LEGS ===============================
@tpl('deadlift', cam_az=35, cam_el=10)
def deadlift(eq, f):
    sumo = 'sumo' in f
    if 'trap' in f:
        J = pose((-0.12, 0.66, 0), pitch=40, head_pitch=-30, hands={'L': (0.0, 0.33, 0.3)}, feet={'L': (0.0, 0.085, 0.15)},
                 knee_pole=(1, 0, 0.4), elbow_pole=(-1, 0, 0.3))
        for s in (1, -1): cyl(V(-0.3, 0.3, 0.3 * s), V(0.3, 0.3, 0.3 * s), 0.02, 'metal'); cyl(V(0, 0.3, 0.3 * s), V(0, 0.3, 0.3 * s + 0.001), 0.02, 'metal')
        for s in (1, -1): cyl(V(0, 0.33, 0.33 * s), V(0, 0.33, 0.6 * s), 0.016, 'metal'); cyl(V(0, 0.33, 0.62 * s), V(0, 0.33, 0.68 * s), 0.2, 'acc')
        cyl(V(-0.3, 0.3, -0.3), V(-0.3, 0.3, 0.3), 0.02, 'metal'); cyl(V(0.3, 0.3, -0.3), V(0.3, 0.3, 0.3), 0.02, 'metal')
        return J
    if sumo:
        J = pose((-0.15, 0.6, 0), pitch=40, head_pitch=-30, hands={'L': (0.12, 0.225, 0.15)}, feet={'L': (0.05, 0.085, 0.36)},
                 toes={'L': (0.17, 0.035, 0.45)}, knee_pole=(0.6, 0, 1), elbow_pole=(-1, 0, 0.2))
    else:
        J = pose((-0.22, 0.62, 0), pitch=58, head_pitch=-35, hands={'L': (0.12, 0.225, 0.24)},
                 feet={'L': (0.0, 0.085, 0.14)}, knee_pole=(1, 0, 0.45), elbow_pole=(-1, 0, 0.3))
    if 'deficit' in f: box(V(0.05, 0.03, 0), V(0.3, 0.03, 0.35), 'pad')
    if eq == 'db': hold('db', (0.12, 0.2, 0.2), axis=(1, 0, 0))
    elif eq == 'kb': kit2.kettlebell((0.12, 0.3, 0), (0, -1, 0))
    elif eq == 'cable': a = kit2.cable_station(0.7, 0.2); kit.barbell(V(0.12, 0.225, 0), half=0.3, plate_z=0.5, pr=0.01, plates=0); kit.cable(a, (0.12, 0.225, 0))
    elif eq == 'machine':
        for s in (1, -1): cyl(V(0.12, 0.25, 0.3 * s), V(-0.9, 0.25, 0.3 * s), 0.03, 'frame'); cyl(V(-0.9, 0.25, 0.35 * s), V(-0.9, 0.25, 0.42 * s), 0.2, 'acc')
    else:
        kit.barbell(V(0.12, 0.225, 0))
        if 'band' in f or 'chains' in f:
            for s in (1, -1): kit2.band(V(0.12, 0.225, 0.55 * s), V(0.12, 0.02, 0.55 * s))
    return J

@tpl('rack_pull', cam_az=35, cam_el=10)
def rack_pull(eq, f):
    J = pose((-0.2, 0.85, 0), pitch=50, head_pitch=-30, hands={'L': (0.15, 0.55, 0.24)}, feet={'L': (0.0, 0.085, 0.14)},
             knee_pole=(1, 0, 0.2), elbow_pole=(-1, 0, 0.3))
    kit.barbell(V(0.15, 0.55, 0)); kit.rack(0.15, h=1.6, hook_y=0.53)
    return J

@tpl('rdl', cam_az=35, cam_el=10)
def rdl(eq, f):
    if 'one_leg' in f:
        J = pose((-0.05, 0.9, 0), pitch=85, head_pitch=-30, hands={'L': (0.3, 0.38, 0.12), 'R': (0.3, 0.38, -0.12)},
                 feet={'L': (0.0, 0.085, 0.1), 'R': (-0.88, 0.75, -0.1)}, toes={'R': (-0.92, 0.6, -0.1)},
                 knee_pole={'L': V(1, 0, 0.1), 'R': V(0, -1, 0)}, elbow_pole=(-1, 0, 0.2))
        kit2.kettlebell((0.3, 0.38, 0), (0, -1, 0)) if eq == 'kb' else hold('db', (0.3, 0.38, 0.12), axis=(1, 0, 0))
        return J
    J = pose((-0.22, 0.93, 0), pitch=70, head_pitch=-35, hands={'L': (0.2, 0.48, 0.22 if eq != 'db' else 0.16)},
             feet={'L': (0.0, 0.085, 0.13)}, knee_pole=(1, 0, 0.1), elbow_pole=(-1, 0, 0.3))
    if 'deficit' in f: box(V(0.05, 0.03, 0), V(0.3, 0.03, 0.35), 'pad')
    if eq == 'smith': kit2.smith(0.2)
    if eq in ('bb', 'smith', 'other', 'ez'): kit.barbell(V(0.2, 0.48, 0))
    elif eq == 'band': hold('band', (0.2, 0.48, 0.2), anchor=(0.02, 0.03, 0.13), anchorR=(0.02, 0.03, -0.13))
    else: hold(eq if eq != 'machine' else 'db', (0.2, 0.48, 0.16), axis=(1, 0, 0))
    return J

@tpl('good_morning', cam_az=35, cam_el=10)
def good_morning(eq, f):
    if 'seated' in f:
        kit.pad((0.0, 0.46, 0), (0.2, 0.04, 0.17))
        J = pose((0.0, 0.6, 0), pitch=60, head_pitch=-25, hands={'L': (0.25, 0.97, 0.36)}, feet={'L': (0.45, 0.085, 0.25)},
                 elbow_pole=(-1, -0.6, 0.5), knee_pole=(1, 0, 0.25))
        kit.barbell(V(0.25, 0.99, 0))
        return J
    J = pose((-0.25, 0.94, 0), pitch=75, head_pitch=-30, hands={'L': (0.18, 1.1, 0.36)}, feet={'L': (0.0, 0.085, 0.15)},
             elbow_pole=(-1, -0.6, 0.5), knee_pole=(1, 0, 0.12))
    if eq == 'band': kit2.band((0.18, 1.12, 0.3), (0.0, 0.03, 0.14)); kit2.band((0.18, 1.12, -0.3), (0.0, 0.03, -0.14))
    else: kit.barbell(V(0.17, 1.12, 0))
    return J

@tpl('back_ext', cam_az=25, cam_el=14)
def back_ext(eq, f):
    if 'floor' in f or 'no_bench' in f:
        kit.floor_mat(-0.95, 0.9, 0.42)
        return pose((-0.1, 0.13, 0), pitch=82, head_pitch=-15, hands={'L': (0.55, 0.32, 0.3)}, feet={'L': (-0.98, 0.07, 0.1)},
                    toes={'L': (-1.12, 0.03, 0.1)}, elbow_pole=(0, 1, 0.3), knee_pole=(0, -1, 0))
    if 'reverse' in f:
        kit.bench(-0.2, 0.75, top=1.0)
        J = pose((-0.15, 1.08, 0), pitch=90, head_pitch=0, hands={'L': (0.65, 0.95, 0.24)}, feet={'L': (-1.0, 1.05, 0.1)},
                 toes={'L': (-1.1, 0.95, 0.1)}, knee_pole=(0, -1, 0), elbow_pole=(-0.3, -1, 0.3))
        return J
    if 'glute_ham' in f:
        kit.pad((0.0, 0.95, 0), (0.18, 0.06, 0.18)); box(V(-0.55, 0.9, 0), V(0.04, 0.12, 0.15), 'frame')
        box(V(-0.2, 0.45, 0), V(0.04, 0.45, 0.04), 'frame'); box(V(-0.2, 0.015, 0), V(0.6, 0.015, 0.25), 'frame')
        J = pose((0.1, 1.1, 0), pitch=82, head_pitch=-10, hands={'L': (0.55, 1.35, 0.25)}, feet={'L': (-0.62, 1.02, 0.1)},
                 toes={'L': (-0.72, 0.9, 0.1)}, knee_pole=(0, -1, 0), elbow_pole=(-0.3, 0, 1))
        return J
    # 45° hyperextension bench, torso down at the bottom
    kit.pad((0.0, 0.95, 0), (0.12, 0.06, 0.2), rot=-45)
    cyl(V(-0.55, 0.45, -0.15), V(-0.55, 0.45, 0.15), 0.05, 'pad')
    cyl(V(-0.6, 0.02, 0), V(0.25, 0.85, 0), 0.04, 'frame'); box(V(-0.2, 0.015, 0), V(0.6, 0.015, 0.25), 'frame')
    J = pose((-0.02, 0.94, 0), pitch=100, head_pitch=-10, hands={'L': (0.5, 1.1, 0.17)}, feet={'L': (-0.6, 0.38, 0.1)},
             toes={'L': (-0.66, 0.28, 0.1)}, knee_pole=(0, -1, 0), elbow_pole=(-0.3, 0.3, 1))
    if eq == 'ball': kit2.medball((0.45, 1.25, 0))
    return J

@tpl('squat', cam_az=40, cam_el=12)
def squat(eq, f):
    if 'smith' in f: eq = 'smith'
    wide = 'wide' in f or 'sumo' in f or 'plie' in f
    narrow = 'narrow' in f
    fw = 0.32 if wide else 0.1 if narrow else 0.17
    if 'box' in f or 'bench' in f: kit2.box_step((-0.38, 0.22, 0), (0.18, 0.22, 0.22))
    if eq in ('bb', 'smith', 'band', 'other_bar') and 'front' not in f and 'zercher' not in f:
        J = pose((-0.17, 0.52, 0), pitch=42, head_pitch=-30, hands={'L': (0.03, 1.0, 0.36)},
                 feet={'L': (0.0, 0.085, fw)}, toes={'L': (0.15, 0.03, fw + (0.08 if wide else 0.03))},
                 elbow_pole=(-1, -0.6, 0.5), knee_pole=(1, 0, 0.6 if wide else 0.35))
        if eq == 'smith': kit2.smith(0.02)
        kit.barbell((0.02, 1.02, 0))
        if 'band' in f or 'chains' in f:
            for s in (1, -1): kit2.band(V(0.02, 1.02, 0.6 * s), V(0.02, 0.03, 0.6 * s))
        return J
    if 'zercher' in f:
        J = pose((-0.15, 0.52, 0), pitch=25, head_pitch=-15, hands={'L': (0.3, 0.98, 0.1)}, feet={'L': (0.0, 0.085, fw)},
                 elbow_pole=(0.5, -1, 0.5), knee_pole=(1, 0, 0.35))
        kit.barbell((0.22, 0.85, 0))
        return J
    if eq in ('db', 'kb') and ('goblet' in f or eq == 'kb' or wide):
        if wide and eq == 'db':
            J = pose((-0.08, 0.52, 0), pitch=10, head_pitch=-5, hands={'L': (0.1, 0.3, 0.04)}, feet={'L': (0.02, 0.085, 0.36)},
                     toes={'L': (0.13, 0.035, 0.48)}, knee_pole=(0.6, 0, 1), elbow_pole=(-1, 0, 0.3))
            kit.dumbbell((0.1, 0.25, 0), axis=(0, 1, 0), half=0.12, r=0.07)
            return J
        J = pose((-0.12, 0.52, 0), pitch=22, head_pitch=-10, hands={'L': (0.25, 1.05, 0.07)}, feet={'L': (0.0, 0.085, fw)},
                 elbow_pole=(0, -1, 0.5), knee_pole=(1, 0, 0.4))
        if eq == 'kb': kit2.kettlebell((0.27, 1.05, 0), (0, -1, 0))
        else: kit.dumbbell((0.28, 0.98, 0), axis=(0, 1, 0), half=0.11, r=0.07)
        return J
    if eq == 'db':
        J = pose((-0.12, 0.55, 0), pitch=25, head_pitch=-15, hands={'L': (0.05, 0.35, 0.3)}, feet={'L': (0.0, 0.085, fw)},
                 knee_pole=(1, 0, 0.4), elbow_pole=(-1, 0, 0.2))
        hold('db', (0.05, 0.35, 0.3), axis=(1, 0, 0))
        return J
    # bodyweight: arms forward
    J = pose((-0.15, 0.52, 0), pitch=28, head_pitch=-10, hands={'L': (0.55, 1.1, 0.18)}, feet={'L': (0.0, 0.085, fw)},
             knee_pole=(1, 0, 0.4), elbow_pole=(-0.5, -1, 0.3))
    if eq == 'mb': kit2.medball((0.58, 1.1, 0))
    if eq == 'plate': kit2.plate((0.55, 1.1, 0))
    return J

@tpl('pistol', cam_az=25, cam_el=12)
def pistol(eq, f):
    if 'box' in f or 'high' in f: kit2.box_step((-0.25, 0.25, 0), (0.25, 0.25, 0.25))
    base = 0.5 if ('box' in f or 'high' in f) else 0.0
    J = pose((-0.12, 0.5 + base, 0), pitch=30, head_pitch=-10, hands={'L': (0.45, 1.05 + base, 0.15)},
             feet={'L': (0.05, 0.085 + base, 0.1), 'R': (0.75, 0.35 + base, -0.1)}, toes={'R': (0.82, 0.48 + base, -0.1)},
             knee_pole={'L': V(1, 0, 0.2), 'R': V(0, 1, 0)}, elbow_pole=(-0.5, -1, 0.3))
    if eq == 'smith': kit2.smith(0.05)
    if eq == 'kb': kit2.kettlebell((0.48, 1.05 + base, 0), (0, -1, 0))
    return J

@tpl('lunge', cam_az=8, cam_el=8)
def lunge(eq, f):
    if 'side' in f or 'lateral' in f:
        J = pose((-0.1, 0.6, 0), pitch=25, head_pitch=-10, hands={'L': (0.2, 0.45, 0.2)}, feet={'L': (0.05, 0.085, 0.55), 'R': (0.0, 0.085, -0.45)},
                 toes={'L': (0.17, 0.03, 0.62), 'R': (0.15, 0.03, -0.48)}, knee_pole={'L': V(1, 0, 0.5), 'R': V(1, 0, 0)}, elbow_pole=(-1, 0, 0.3))
        if eq == 'bb': kit.barbell((0.02, 0.98, 0))
        return J
    rear = 'elevated' in f or 'bulgarian' in f
    if rear: kit.bench(-0.95, -0.45, top=0.45)
    fr = {'L': (0.42, 0.085, 0.12), 'R': (-0.62 if not rear else -0.62, 0.24 if not rear else 0.49, -0.12)}
    toes = {'R': (-0.5, 0.025, -0.12)} if not rear else {'R': (-0.78, 0.47, -0.12)}
    if eq in ('bb', 'smith'):
        hands = {'L': (-0.02, 1.32, 0.36)}; pole = (-1, -0.6, 0.5)
    elif eq in ('db', 'kb'):
        hands = {'L': (-0.02, 0.44, 0.27)}; pole = (-1, 0, 0.3)
    elif eq == 'mb':
        hands = {'L': (0.3, 1.1, 0.12)}; pole = (0, -1, 0.5)
    else:
        hands = {'L': (0.0, 0.95, 0.22)}; pole = (1, 0, 1)
    J = pose((-0.05, 0.6, 0), pitch=2, hands=hands, feet=fr, toes=toes,
             knee_pole={'L': V(1, 0, 0.1), 'R': V(0.2, -1, 0)}, elbow_pole=pole)
    if eq == 'smith': kit2.smith(-0.02)
    if eq in ('bb', 'smith'): kit.barbell((-0.02, 1.34, 0))
    elif eq in ('db', 'kb'): hold(eq, (-0.02, 0.44, 0.27), axis=(1, 0, 0))
    elif eq == 'mb': kit2.medball((0.33, 1.1, 0))
    elif eq == 'other':
        for s in (1, -1): cyl(V(0.0, 2.2, 0.15 * s), V(-0.62, 0.55, -0.12), 0.01, 'acc') if s < 0 else None
    return J

@tpl('step_up', cam_az=20, cam_el=10)
def step_up(eq, f):
    kit2.box_step((0.3, 0.25, 0), (0.22, 0.25, 0.3))
    hands = {'L': (0.03, 1.38, 0.36)} if eq == 'bb' else {'L': (0.05, 0.72, 0.27)} if eq == 'db' else {'L': (0.25, 1.1, 0.25), 'R': (-0.2, 0.9, -0.25)}
    knee = 'knee' in f
    J = pose((0.12, 1.05, 0), pitch=8, hands=hands, feet={'L': (0.28, 0.585, 0.1), 'R': (0.0 if not knee else 0.25, 0.25 if not knee else 0.9, -0.1)},
             toes={'R': (0.1, 0.12, -0.1)} if not knee else None, knee_pole={'L': V(1, 0, 0.1), 'R': V(1, 0, 0)},
             elbow_pole=(-1, -0.4, 0.4) if eq == 'bb' else (-1, 0, 0.3))
    if eq == 'bb': kit.barbell((0.03, 1.4, 0))
    elif eq == 'db': hold('db', (0.05, 0.72, 0.27), axis=(1, 0, 0))
    return J

@tpl('hack_squat_bb', cam_az=35, cam_el=10)
def hack_squat_bb(eq, f):
    J = pose((-0.1, 0.55, 0), pitch=15, head_pitch=-5, hands={'L': (-0.2, 0.3, 0.25)}, feet={'L': (0.05, 0.085, 0.15)},
             knee_pole=(1, 0, 0.3), elbow_pole=(1, 0, 0.2))
    kit.barbell((-0.2, 0.3, 0), pr=0.2)
    return J

@tpl('sissy', cam_az=20, cam_el=8)
def sissy(eq, f):
    J = pose((0.15, 0.65, 0), pitch=-35, head_pitch=25, hands={'L': (0.35, 1.2, 0.1)}, feet={'L': (0.05, 0.17, 0.14)},
             toes={'L': (0.2, 0.03, 0.15)}, knee_pole=(1, 0, 0.1), elbow_pole=(0, -1, 0.5))
    if eq == 'bb' or eq == 'plate': kit2.plate((0.4, 1.2, 0), axis=(1, 0, 0), r=0.17)
    return J

@tpl('leg_press', cam_az=25, cam_el=14)
def leg_press(eq, f):
    import ex
    J = ex.EX['Leg_Press'][0]()
    return J

@tpl('calf_leg_press', cam_az=25, cam_el=14)
def calf_leg_press(eq, f):
    kit.pad((0.02, 0.4, 0), (0.22, 0.04, 0.2))
    import ex
    from scene import OBJS
    J = pose((0.0, 0.52, 0), pitch=-62, head_pitch=25, hands={'L': (0.1, 0.48, 0.3)},
             feet={'L': (0.74, 0.92, 0.15)}, toes={'L': (0.86, 1.04, 0.16)}, knee_pole=(0.2, 1, 0.5), elbow_pole=(-0.3, 0, 1))
    box(V(0.86, 1.02, 0), V(0.035, 0.28, 0.32), 'frame', rot=-45)
    for s in (1, -1): cyl(V(0.35, 0.35, 0.38 * s), V(1.4, 1.4, 0.38 * s), 0.035, 'frame')
    box(V(0.4, 0.015, 0), V(0.9, 0.015, 0.45), 'frame'); kit.pad((-0.3, 0.68, 0), (0.35, 0.04, 0.16), rot=-30)
    return J

@tpl('hack_machine', cam_az=25, cam_el=12)
def hack_machine(eq, f):
    import ex
    return ex.EX['x_pendulum_squat'][0]()

@tpl('leg_ext', cam_az=30, cam_el=14)
def leg_ext(eq, f):
    import ex
    return ex.EX['Leg_Extensions'][0]()

@tpl('leg_curl_lying', cam_az=20, cam_el=16)
def leg_curl_lying(eq, f):
    import ex
    return ex.EX['Lying_Leg_Curls'][0]()

@tpl('leg_curl_seated', cam_az=30, cam_el=14)
def leg_curl_seated(eq, f):
    J = pose((-0.12, 0.62, 0), pitch=-8, hands={'L': (-0.02, 0.52, 0.29)}, feet={'L': (0.35, 0.22, 0.12)},
             toes={'L': (0.5, 0.2, 0.13)}, knee_pole=(1, 0.2, 0.1), elbow_pole=(-1, 0, 0.3))
    kit.pad((-0.05, 0.48, 0), (0.25, 0.04, 0.19)); box(V(-0.05, 0.24, 0), V(0.035, 0.24, 0.035), 'frame')
    kit.pad((-0.34, 0.98, 0), (0.3, 0.04, 0.16), rot=92); kit.stack((-0.7, 0, 0), h=0.6)
    box(V(-0.44, 0.7, 0), V(0.04, 0.7, 0.05), 'frame'); box(V(0.0, 0.015, 0), V(0.6, 0.015, 0.25), 'frame')
    cyl(V(0.34, 0.27, -0.2), V(0.34, 0.27, 0.2), 0.05, 'pad'); cyl(V(0.2, 0.74, -0.2), V(0.2, 0.74, 0.2), 0.05, 'pad')
    cyl(V(0.33, 0.5, 0.26), V(0.34, 0.27, 0.22), 0.022, 'frame')
    if eq == 'band' or eq == 'other':
        kit2.band((0.35, 0.18, 0.12), (1.1, 0.25, 0.12))
    return J

@tpl('leg_curl_standing', cam_az=20, cam_el=10)
def leg_curl_standing(eq, f):
    J = pose((0.0, 0.98, 0), pitch=20, hands={'L': (0.35, 1.25, 0.2)}, feet={'L': (0.0, 0.085, 0.1), 'R': (-0.38, 0.6, -0.1)},
             toes={'R': (-0.5, 0.65, -0.1)}, knee_pole={'L': V(1, 0, 0.1), 'R': V(0, -1, 0)}, elbow_pole=(-1, -0.5, 0.3))
    kit.pad((0.3, 1.0, 0), (0.06, 0.1, 0.12)); box(V(0.45, 0.6, 0), V(0.04, 0.6, 0.05), 'frame')
    cyl(V(-0.42, 0.55, -0.15), V(-0.42, 0.55, 0.0), 0.045, 'pad'); kit.stack((0.65, 0, 0), h=0.6)
    box(V(0.2, 0.015, 0), V(0.5, 0.015, 0.25), 'frame')
    return J

@tpl('calf_standing', cam_az=30, cam_el=10)
def calf_standing(eq, f):
    if eq == 'machine' and 'smith' not in f:
        import ex
        return ex.EX['Standing_Calf_Raises'][0]()
    step = eq != 'band'
    if step: box(V(0.1, 0.05, 0), V(0.16, 0.05, 0.28), 'frame')
    b = 0.1 if step else 0.0
    if eq in ('bb', 'smith') or 'smith' in f:
        hands = {'L': (0.03, 1.5, 0.36)}; pole = (-1, -0.6, 0.5)
    elif eq in ('db', 'kb'):
        hands = {'L': (0.05, 0.6, 0.27)}; pole = (-1, 0, 0.3)
    else:
        hands = {'L': (0.05, 0.88, 0.27)}; pole = (-1, 0, 0.3)
    J = pose((0.0, 1.12 + (b - 0.1), 0), pitch=2, hands=hands, feet={'L': (0.0, 0.15 + b, 0.13)},
             toes={'L': (0.16, 0.02 + b, 0.14)}, elbow_pole=pole, knee_pole=(1, 0, 0.1))
    if 'smith' in f or eq == 'smith': kit2.smith(0.03)
    if eq in ('bb', 'smith') or 'smith' in f: kit.barbell((0.03, 1.52, 0))
    elif eq in ('db', 'kb'): hold(eq, (0.05, 0.6, 0.27), axis=(1, 0, 0))
    elif eq == 'band': hold('band', (0.05, 0.88, 0.27), anchor=(0.1, 0.03, 0.13), anchorR=(0.1, 0.03, -0.13))
    return J

@tpl('calf_seated', cam_az=30, cam_el=12)
def calf_seated(eq, f):
    kit.pad((-0.1, 0.46, 0), (0.22, 0.04, 0.18))
    box(V(-0.1, 0.23, 0), V(0.03, 0.23, 0.03), 'frame'); box(V(0.2, 0.06, 0), V(0.08, 0.04, 0.22), 'frame')
    J = pose((-0.12, 0.6, 0), pitch=-2, hands={'L': (0.28, 0.66, 0.2)}, feet={'L': (0.25, 0.2, 0.12)},
             toes={'L': (0.4, 0.1, 0.13)}, knee_pole=(1, 0.2, 0.1), elbow_pole=(-1, 0, 0.3))
    if eq == 'db': hold('db', (0.3, 0.64, 0.12), axis=(0, 0, 1), both=False)
    elif eq == 'bb': kit.barbell((0.3, 0.64, 0))
    else:
        cyl(V(0.3, 0.64, -0.22), V(0.3, 0.64, 0.22), 0.05, 'pad'); cyl(V(0.3, 0.64, 0.3), V(-0.4, 0.75, 0.3), 0.025, 'frame')
    return J

@tpl('calf_donkey', cam_az=25, cam_el=12)
def calf_donkey(eq, f):
    box(V(0.1, 0.05, 0), V(0.16, 0.05, 0.28), 'frame')
    kit.pad((0.65, 0.9, 0), (0.12, 0.05, 0.2)); box(V(0.65, 0.42, 0), V(0.04, 0.42, 0.04), 'frame')
    J = pose((-0.0, 1.02, 0), pitch=88, head_pitch=-10, hands={'L': (0.65, 1.0, 0.18)}, feet={'L': (0.0, 0.25, 0.13)},
             toes={'L': (0.16, 0.12, 0.14)}, elbow_pole=(-1, 0, 0.2), knee_pole=(1, 0, 0.1))
    return J

@tpl('hip_thrust', cam_az=25, cam_el=14)
def hip_thrust(eq, f):
    floor = 'floor' in f or 'bridge' in f
    if floor:
        kit.floor_mat(-0.95, 0.8, 0.42)
        one = 'one' in f
        J = pose((0.05, 0.37, 0), pitch=-72, head_pitch=25, hands={'L': (-0.05, 0.05, 0.3)} if eq not in ('bb', 'smith') else {'L': (0.05, 0.6, 0.3)},
                 feet={'L': (0.45, 0.085, 0.16)} if not one else {'L': (0.45, 0.085, 0.12), 'R': (0.6, 0.65, -0.12)},
                 knee_pole=(0.3, 1, 0.2), elbow_pole=(0, -1, 0.3) if eq not in ('bb', 'smith') else (0, -0.3, 1))
        if eq in ('bb', 'smith'): kit.barbell((0.05, 0.6, 0))
        if eq == 'band': kit2.band((0.05, 0.52, 0.2), (0.05, 0.02, 0.25)); kit2.band((0.05, 0.52, -0.2), (0.05, 0.02, -0.25))
        if eq == 'ball': kit2.medball((0.5, 0.3, 0), r=0.3)
        if eq == 'smith': kit2.smith(0.05)
        return J
    import ex
    return ex.EX['Barbell_Hip_Thrust'][0]()

@tpl('ball_leg_curl', cam_az=25, cam_el=14)
def ball_leg_curl(eq, f):
    kit.floor_mat(-0.95, 0.9, 0.42)
    from scene import sph
    sph(V(0.62, 0.3, 0), 0.3, 'acc')
    return pose((0.0, 0.38, 0), pitch=-78, head_pitch=25, hands={'L': (-0.05, 0.05, 0.3)}, feet={'L': (0.52, 0.55, 0.1)},
                toes={'L': (0.6, 0.68, 0.1)}, knee_pole=(0.2, 1, 0), elbow_pole=(0, -1, 0.3))

@tpl('kickback', cam_az=15, cam_el=14)
def kickback(eq, f):
    if eq == 'cable' or 'standing' in f:
        a = kit2.cable_station(0.75, 0.2)
        J = pose((0.0, 0.98, 0), pitch=25, hands={'L': (0.55, 1.15, 0.2)}, feet={'L': (0.0, 0.085, 0.1), 'R': (-0.55, 0.3, -0.1)},
                 toes={'R': (-0.62, 0.18, -0.1)}, knee_pole={'L': V(1, 0, 0.1), 'R': V(0, -1, 0)}, elbow_pole=(-1, -0.4, 0.3))
        kit.cable(a, (-0.55, 0.3, -0.1))
        return J
    if eq == 'machine':
        kit.pad((0.3, 0.9, 0), (0.15, 0.05, 0.15), rot=-30); box(V(0.45, 0.5, 0), V(0.04, 0.5, 0.05), 'frame')
    kit.floor_mat(-0.95, 0.8, 0.42)
    # quadruped, one leg pushed back and up
    J = pose((-0.2, 0.62, 0), pitch=92, head_pitch=-20, hands={'L': (0.35, 0.05, 0.18)},
             feet={'L': (-0.6, 0.09, 0.1), 'R': (-0.95, 0.85, -0.1)}, toes={'L': (-0.72, 0.03, 0.1), 'R': (-1.05, 0.95, -0.1)},
             knee_pole={'L': V(0, -1, 0), 'R': V(0, -1, 0)}, elbow_pole=(-1, 0, 0.2))
    return J

@tpl('hip_abduction', cam_az=60, cam_el=14)
def hip_abduction(eq, f):
    if eq == 'machine':
        add = 'adduct' in f
        kit.pad((-0.05, 0.46, 0), (0.22, 0.04, 0.2)); kit.pad((-0.3, 0.95, 0), (0.3, 0.04, 0.16), rot=100)
        box(V(-0.05, 0.23, 0), V(0.03, 0.23, 0.03), 'frame'); box(V(0.1, 0.015, 0), V(0.5, 0.015, 0.4), 'frame')
        w = 0.28 if not add else 0.4
        J = pose((-0.12, 0.6, 0), pitch=-15, hands={'L': (0.0, 0.52, 0.3)}, feet={'L': (0.4, 0.3, w + 0.05)},
                 toes={'L': (0.52, 0.35, w + 0.07)}, knee_pole=(0.4, 1, 0.5), elbow_pole=(-1, 0, 0.3))
        for s in (1, -1): kit.pad((0.2, 0.55, (w + 0.08) * s), (0.18, 0.06, 0.03))
        return J
    J = pose((0.0, 0.98, 0), pitch=0, hands={'L': (0.25, 1.1, 0.25)}, feet={'L': (0.0, 0.085, 0.1), 'R': (0.0, 0.25, -0.5)},
             knee_pole=(1, 0, 0), elbow_pole=(-1, 0, 0.3))
    if eq == 'cable':
        a = kit2.cable_station(0.0, 0.15, 0.9); kit.cable(a, (0.0, 0.18, 0.13))
    elif eq == 'band':
        kit2.band((0.0, 0.18, 0.12), (0.0, 0.2, -0.5))
    return J

@tpl('monster_walk', cam_az=60, cam_el=10)
def monster_walk(eq, f):
    J = pose((-0.1, 0.8, 0), pitch=15, hands={'L': (0.3, 1.0, 0.2)}, feet={'L': (0.05, 0.085, 0.3), 'R': (-0.05, 0.12, -0.25)},
             knee_pole=(1, 0, 0.5), elbow_pole=(-1, 0, 0.3))
    kit2.band((0.02, 0.45, 0.26), (0.0, 0.45, -0.22))
    return J

@tpl('pull_through', cam_az=30, cam_el=10)
def pull_through(eq, f):
    a = kit2.cable_station(-0.95, 0.15) if eq == 'cable' else V(-0.95, 0.05, 0)
    J = pose((-0.22, 0.9, 0), pitch=72, head_pitch=-30, hands={'L': (-0.05, 0.4, 0.05)}, feet={'L': (0.0, 0.085, 0.22)},
             knee_pole=(1, 0, 0.3), elbow_pole=(1, 0, 0.3))
    kit.cable(a, (-0.05, 0.4, 0)) if eq == 'cable' else kit2.band(a, (-0.05, 0.4, 0))
    return J

@tpl('swing', cam_az=30, cam_el=10)
def swing(eq, f):
    g = (0.55, 1.2, 0.04)
    J = stand({'L': g} if 'one' not in f else {'L': g, 'R': (0.1, 0.75, -0.3)}, feet_w=0.2, elbow_pole=(0, -1, 0.3))
    if eq == 'db': kit.dumbbell((0.6, 1.2, 0), axis=(0, 1, 0), half=0.11, r=0.07)
    elif eq == 'other': cyl(V(0.5, 1.2, 0), V(1.0, 1.6, 0), 0.02, 'frame'); box(V(1.02, 1.62, 0), V(0.06, 0.05, 0.1), 'metal')
    else: kit2.kettlebell((0.57, 1.2, 0), down=(1, 0.1, 0))
    return J

# =============================== ARMS ===============================
@tpl('curl', cam_az=35, cam_el=10)
def curl(eq, f):
    hammer = 'hammer' in f
    if 'one' in f or 'alternate' in f or 'concentration_standing' in f:
        hands = {'L': (0.28, 1.28, 0.22), 'R': (0.03, 0.5, -0.25)}
    else:
        w = 0.33 if 'wide' in f else 0.12 if 'close' in f else 0.21
        hands = {'L': (0.36, 1.08, w if eq != 'db' else 0.22)}
    J = stand(hands, lean=-3 if 'drag' not in f else -3, elbow_pole=(-1, -0.4, 0) if 'drag' not in f else (-1, 0.2, 0.2))
    gL = hands['L']
    if eq in ('bb', 'other') or (eq == 'band' and False):
        kit.barbell(V(gL[0], gL[1], 0), half=0.72, plate_z=0.5, pr=0.15, plates=1)
    elif eq == 'ez': kit.ezbar(V(gL[0], gL[1], 0))
    elif eq == 'cable':
        a = kit2.cable_station(0.75, 0.2)
        if 'rope' in f or hammer: kit.cable(a, (gL[0], gL[1], 0)); [cyl(V(gL[0], gL[1], 0), V(gL[0], gL[1], 0.1 * s), 0.014, 'metal') for s in (1, -1)]
        elif 'R' in hands: kit.d_handle(gL); kit.cable(a, gL)
        else: kit.handle_bar(V(gL[0], gL[1], 0), half=0.25, bend=0.03); kit.cable(a, (gL[0], gL[1], 0))
    elif eq == 'band': hold('band', gL, anchor=(0.0, 0.03, 0.13), both='R' not in hands)
    elif eq == 'machine':
        import ex
        return ex._seated_machine((0.25, 1.3, 0.22), (1, -0.6, 0.2), (0.4, 0.95, 0.3))
    else:
        if 'R' in hands:
            kit.dumbbell(gL, axis=(-0.5, 1, 0) if hammer else (0, 0, 1)); kit.dumbbell(hands['R'], axis=(1, 0, 0) if hammer else (0, 0, 1))
        else:
            hold(eq, gL, axis=(-0.5, 1, 0) if hammer else (0, 0, 1), down=(0, -1, 0))
    return J

@tpl('curl_seated', cam_az=35, cam_el=12)
def curl_seated(eq, f):
    incline = 'incline' in f
    hammer = 'hammer' in f
    if incline:
        kit2.incline_bench(0.05, 0.47, 55)
        J = pose((0.0, 0.58, 0), pitch=-35, hands={'L': (0.05, 0.6, 0.3), 'R': (0.0, 0.25, -0.33)}, feet={'L': (0.5, 0.085, 0.24)},
                 elbow_pole=(-1, 0, 0.2), knee_pole=(1, 0.3, 0.2))
        kit.dumbbell((0.05, 0.6, 0.3), axis=(-0.5, 1, 0) if hammer else (0, 0, 1)); kit.dumbbell((0.0, 0.25, -0.33), axis=(1, 0, 0) if hammer else (0, 0, 1))
        return J
    J = seated({'L': (0.3, 1.03, 0.25), 'R': (0.02, 0.38, -0.3)}, back=False, lean=0, elbow_pole=(-1, -0.4, 0))
    kit.dumbbell((0.3, 1.03, 0.25), axis=(-0.5, 1, 0) if hammer else (0, 0, 1)); kit.dumbbell((0.02, 0.38, -0.3), axis=(1, 0, 0) if hammer else (0, 0, 1))
    return J

@tpl('preacher', cam_az=35, cam_el=12)
def preacher(eq, f):
    kit2.preacher(0.22)
    kit.pad((-0.15, 0.56, 0), (0.18, 0.04, 0.17)); box(V(-0.15, 0.28, 0), V(0.03, 0.28, 0.03), 'frame')
    g = (0.55, 1.0, 0.18)
    J = pose((-0.15, 0.7, 0), pitch=20, head_pitch=-10, hands={'L': g} if 'one' not in f else {'L': g, 'R': (0.0, 0.6, -0.3)},
             feet={'L': (0.1, 0.085, 0.22)}, knee_pole=(1, 0, 0.3), elbow_pole=(0, -1, 0.3))
    if eq in ('bb', 'ez', 'other'): kit.ezbar((0.55, 1.0, 0))
    elif eq == 'cable': a = kit2.cable_station(1.0, 0.4); kit.handle_bar((0.55, 1.0, 0), half=0.22, bend=0.03); kit.cable(a, (0.55, 1.0, 0))
    elif eq == 'machine': cyl(V(0.55, 1.0, -0.25), V(0.55, 1.0, 0.25), 0.018, 'metal')
    else: hold('db', g, axis=(0, 1, 0) if 'hammer' in f else (0, 0, 1), both='one' not in f)
    return J

@tpl('concentration', cam_az=40, cam_el=14)
def concentration(eq, f):
    kit.pad((-0.1, 0.46, 0), (0.22, 0.04, 0.18)); box(V(-0.1, 0.23, 0), V(0.03, 0.23, 0.03), 'frame')
    J = pose((-0.1, 0.6, 0), pitch=35, head_pitch=-20, hands={'L': (0.33, 0.95, 0.12), 'R': (0.32, 0.6, -0.25)},
             feet={'L': (0.38, 0.085, 0.3)}, knee_pole=(1, 0, 0.5), elbow_pole={'L': V(0, -1, 0.2), 'R': V(-1, 0, -0.2)})
    if eq in ('bb', 'ez'): kit.barbell((0.33, 0.95, 0), half=0.5, plate_z=0.35, pr=0.12, plates=1)
    else: kit.dumbbell((0.33, 0.95, 0.12))
    return J

@tpl('spider_curl', cam_az=28, cam_el=18)
def spider_curl(eq, f):
    kit2.incline_bench(-0.25, 0.5, 40, toward=1)
    J = pose((-0.35, 0.82, 0), pitch=55, head_pitch=-20, hands={'L': (0.35, 0.95, 0.18)},
             feet={'L': (-0.62, 0.085, 0.16)}, toes={'L': (-0.46, 0.03, 0.17)}, elbow_pole=(0, -1, 0.2), knee_pole=(1, 0, 0.1))
    if eq in ('ez', 'bb'): kit.ezbar((0.35, 0.95, 0))
    else: hold('db', (0.35, 0.95, 0.18))
    return J

@tpl('curl_lying_cable', cam_az=30, cam_el=20)
def curl_lying_cable(eq, f):
    a = kit2.cable_station(-1.3, 0.3) if 'high' not in f else kit2.cable_station(0.0, 2.1)
    if 'high' in f:
        J = pose((0.2, 0.13, 0), pitch=-90, hands={'L': (-0.3, 0.6, 0.08)}, feet={'L': (0.72, 0.085, 0.2)}, knee_pole=(0, 1, 0.2), elbow_pole=(0, 1, 0))
        kit.floor_mat(-0.9, 1.0, 0.42); kit.cable(a, (-0.3, 0.6, 0))
        return J
    kit.floor_mat(-0.9, 1.0, 0.42)
    J = pose((0.2, 0.13, 0), pitch=-90, hands={'L': (-0.05, 0.5, 0.12)}, feet={'L': (0.72, 0.085, 0.2)}, knee_pole=(0, 1, 0.2), elbow_pole=(1, 0, 0))
    kit.cable(a, (-0.05, 0.5, 0)); kit.handle_bar((-0.05, 0.5, 0), half=0.2, bend=0.03)
    return J

@tpl('curl_high_cable', cam_az=70, cam_el=10)
def curl_high_cable(eq, f):
    g = (0.0, 1.6, 0.3)
    J = stand({'L': g}, elbow_pole=(0, -0.2, 1))
    for s in (1, -1): a = kit2.cable_station(0.0, 1.75, 1.0 * s); kit.cable(a, (0.0, 1.6, 0.3 * s)); kit.d_handle((0.0, 1.6, 0.3 * s))
    return J

@tpl('curl_lying_bench', cam_az=30, cam_el=20)
def curl_lying_bench(eq, f):
    """Lying on a high bench (supine or prone), arms hanging and curling."""
    kit.bench(-0.5, 0.75, top=0.8)
    J = pose((0.35, 0.92, 0), pitch=-90 if 'supine' in f else 90, hands={'L': (0.0, 0.55, 0.25)},
             feet={'L': (0.85, 0.5, 0.15)}, knee_pole=(1, 0, 0.2), elbow_pole=(0, -1, 0.1))
    hold(eq if eq in ('db', 'bb') else 'db', (0.0, 0.55, 0.25))
    return J

@tpl('wrist_curl', cam_az=40, cam_el=18)
def wrist_curl(eq, f):
    behind = 'behind' in f
    if behind:
        J = stand({'L': (-0.15, 0.8, 0.24)}, elbow_pole=(1, 0, 0.2))
        kit.barbell((-0.15, 0.8, 0)); return J
    if 'cable' == eq:
        kit2.cable_station(0.9, 0.2)
    kit.pad((-0.1, 0.46, 0), (0.22, 0.04, 0.18)); box(V(-0.1, 0.23, 0), V(0.03, 0.23, 0.03), 'frame')
    J = pose((-0.12, 0.6, 0), pitch=35, head_pitch=-25, hands={'L': (0.5, 0.58, 0.14)}, feet={'L': (0.42, 0.085, 0.18)},
             knee_pole=(1, 0, 0.3), elbow_pole=(0, 1, 0.3))
    if eq in ('bb', 'other', 'ez', 'cable'): kit.barbell((0.52, 0.56, 0), half=0.5, plate_z=0.36, pr=0.12, plates=1 if eq != 'cable' else 0)
    else: hold('db', (0.52, 0.56, 0.14), both='one' not in f)
    return J

@tpl('grip_hold', cam_az=40, cam_el=10)
def grip_hold(eq, f):
    if 'roller' in f:
        g = (0.55, 1.4, 0.15)
        J = stand({'L': g}, elbow_pole=(0, -1, 0.3))
        cyl(V(0.55, 1.4, -0.25), V(0.55, 1.4, 0.25), 0.025, 'frame'); cyl(V(0.55, 1.4, 0), V(0.55, 0.6, 0), 0.006, 'metal'); kit2.plate((0.55, 0.55, 0), axis=(1, 0, 0), r=0.12)
        return J
    if 'car_drivers' in f or 'plate_front' in f:
        g = (0.62, 1.38, 0.12)
        J = stand({'L': g}, elbow_pole=(0, -1, 0.3)); kit2.plate((0.65, 1.38, 0), axis=(1, 0, 0)); return J
    J = stand({'L': (0.03, 0.82, 0.27)}, elbow_pole=(-1, 0, 0.2))
    if eq in ('plate', 'other'):
        for s in (1, -1): kit2.plate((0.03, 0.75, 0.3 * s), axis=(0, 0, 1), r=0.2)
    elif eq == 'bb': kit.barbell((0.03, 0.82, 0))
    else: hold('db', (0.03, 0.82, 0.27), axis=(1, 0, 0))
    return J

@tpl('pushdown', cam_az=30, cam_el=10)
def pushdown(eq, f):
    import ex
    if eq == 'band':
        J = stand({'L': (0.24, 0.98, 0.1)}, lean=8, elbow_pole=(-1, 0, 0.1))
        kit2.band((0.24, 0.98, 0.1), (0.4, 2.2, 0.0)); kit2.band((0.24, 0.98, -0.1), (0.4, 2.2, 0.0)); return J
    return ex.EX['Triceps_Pushdown'][0]()

@tpl('tri_overhead', cam_az=40, cam_el=10)
def tri_overhead(eq, f):
    seated_ = 'seated' in f
    one = 'one' in f
    g = (-0.2, (1.25 if seated_ else 1.7), 0.06 if not one else 0.15)
    hands = {'L': g} if not one else {'L': g, 'R': (0.1, 1.3 if not seated_ else 0.85, -0.2)}
    if seated_:
        J = seated(hands, back=True, elbow_pole=(0.3, 1, 0.3))
    elif eq == 'cable' and 'kneeling' not in f:
        J = stand({'L': (0.38, 1.65, 0.08)}, lean=35, elbow_pole=(0.2, 1, 0.4), feet={'L': (0.25, 0.085, 0.14), 'R': (-0.3, 0.1, -0.14)},
                  toes={'L': (0.42, 0.035, 0.16), 'R': (-0.15, 0.02, -0.16)})
        a = kit2.cable_station(-0.65, 1.3); kit.cable(a, (0.38, 1.65, 0)); [cyl(V(0.38, 1.65, 0), V(0.38, 1.65, 0.08 * s), 0.014, 'metal') for s in (1, -1)]
        return J
    else:
        J = stand(hands, elbow_pole=(0.3, 1, 0.3))
    if eq in ('bb', 'ez', 'other'): kit.ezbar(V(g[0], g[1], 0)) if eq != 'bb' else kit.barbell(V(g[0], g[1], 0), half=0.72, plate_z=0.5, pr=0.15, plates=1)
    elif eq == 'kb': kit2.kettlebell((g[0], g[1], 0), down=(0, -1, 0))
    elif eq == 'band': kit2.band((g[0], g[1], 0), (-0.1, 0.03, 0))
    elif eq == 'cable': a = kit2.cable_station(-0.7, 0.25); kit.cable(a, (g[0], g[1], 0))
    elif eq == 'body': cyl(V(g[0], g[1], 0), V(-0.15, 0.6, 0), 0.03, 'acc')
    elif one: kit.dumbbell(g, axis=(1, 0, 0))
    else: kit.dumbbell((g[0], g[1], 0), axis=(0, 1, 0), half=0.11, r=0.07)
    return J

@tpl('skullcrusher', cam_az=30, cam_el=22)
def skullcrusher(eq, f):
    angle = 'incline' if 'incline' in f else 'decline' if 'decline' in f else 'flat'
    g = {'flat': (-0.43, 0.8, 0.13), 'incline': (-0.55, 1.05, 0.13), 'decline': (-0.45, 0.75, 0.13)}[angle]
    if angle == 'flat':
        J = lying_supine({'L': g}, 'flat', elbow_pole=(0.25, 1, 0.15))
    elif angle == 'incline':
        J = lying_supine({'L': g}, 'incline', elbow_pole=(0.25, 1, 0.15))
    else:
        J = lying_supine({'L': g}, 'decline', elbow_pole=(0.25, 1, 0.15))
    if eq in ('bb', 'ez', 'other'): kit.ezbar(V(g[0], g[1], 0))
    elif eq == 'cable': a = kit2.cable_station(-1.4, 0.3); kit.handle_bar(V(g[0], g[1], 0), half=0.2, bend=0.03); kit.cable(a, (g[0], g[1], 0))
    elif eq == 'band': kit2.band((g[0], g[1], 0.1), (-1.0, 0.4, 0.1)); kit2.band((g[0], g[1], -0.1), (-1.0, 0.4, -0.1))
    else: hold('db', g, axis=(1, 0, 0), both='one' not in f)
    return J

@tpl('tri_kickback', cam_az=25, cam_el=12)
def tri_kickback(eq, f):
    if 'seated' in f:
        kit.pad((0.0, 0.46, 0), (0.2, 0.04, 0.17))
        J = pose((0.0, 0.6, 0), pitch=60, head_pitch=-20, hands={'L': (-0.15, 0.95, 0.24)}, feet={'L': (0.45, 0.085, 0.16)},
                 elbow_pole=(0, 1, 0.1), knee_pole=(1, 0, 0.1))
        hold('db', (-0.15, 0.95, 0.24), axis=(1, 0, 0) if 'neutral' in f else (0, 0, 1), both='one' not in f)
        return J
    g = (-0.33, 1.0, 0.22)
    J = pose((-0.2, 0.86, 0), pitch=65, head_pitch=-35, hands={'L': g} if 'two' in f else {'L': g, 'R': (0.4, 0.62, -0.22)},
             feet={'L': (0.0, 0.09, 0.15)}, elbow_pole=(0, 1, 0.1), knee_pole=(1, 0, 0.15))
    if eq == 'cable': a = kit2.cable_station(0.9, 0.3); kit.cable(a, g); kit.d_handle(g)
    else: hold('db', g, axis=(1, 0, 0), both='two' in f)
    return J

@tpl('tri_kneeling_cable', cam_az=30, cam_el=12)
def tri_kneeling_cable(eq, f):
    a = kit2.cable_station(-0.8, 1.9)
    J = pose((-0.05, 0.62, 0), pitch=45, head_pitch=-20, hands={'L': (0.6, 1.1, 0.08)}, feet={'L': (-0.5, 0.09, 0.12)},
             toes={'L': (-0.62, 0.03, 0.12)}, knee_pole=(1, -1, 0), elbow_pole=(0.2, 1, 0.3))
    kit.cable(a, (0.6, 1.1, 0))
    return J

# =============================== SHOULDERS ===============================
@tpl('lateral_raise', cam_az=72, cam_el=8)
def lateral_raise(eq, f):
    one = 'one' in f
    g = (0.04, 1.4, 0.78)
    hands = {'L': g} if not one else {'L': g, 'R': (0.05, 0.6, -0.25)}
    if 'lying' in f or 'incline' in f:
        kit2.incline_bench(0.05, 0.47, 30)
        J = pose((0.0, 0.58, 0), pitch=-55, hands={'L': (0.1, 1.1, 0.68), 'R': (0.1, 0.6, -0.3)}, feet={'L': (0.5, 0.085, 0.24)},
                 elbow_pole=(0, 1, 0.3), knee_pole=(1, 0.3, 0.2))
        kit.dumbbell((0.1, 1.1, 0.68), axis=(1, 0, 0)); return J
    if 'seated' in f:
        J = seated({'L': (0.04, 1.02, 0.78)} if not one else {'L': (0.04, 1.02, 0.78), 'R': (0.05, 0.3, -0.3)}, back=False, lean=0, elbow_pole=(-0.4, 0.2, 0))
        g = (0.04, 1.02, 0.78)
    else:
        J = stand(hands, lean=4, elbow_pole=(-0.4, 0.2, 0))
    if eq == 'cable':
        a = kit2.cable_station(0.0, 0.15, -1.0); kit.cable(a, g); kit.d_handle(g)
    elif eq == 'machine':
        import ex
        return ex._seated_machine((0.05, 1.05, 0.62), (0, 1, 0.5), (-0.1, 1.05, 0.25))
    elif eq == 'band': hold('band', g, anchor=(0.0, 0.03, 0.14), anchorR=(0.0, 0.03, -0.14), both=not one)
    elif eq == 'plate': kit2.plate(g, axis=(0, 0, 1)); kit2.plate((g[0], g[1], -g[2]), axis=(0, 0, 1))
    else: hold('db', g, axis=(1, 0, 0), both=not one)
    return J

@tpl('front_raise', cam_az=30, cam_el=8)
def front_raise(eq, f):
    over = 'over_head' in f
    g = (0.62, 1.5, 0.12) if not over else (0.2, 2.05, 0.15)
    one = 'one' in f or 'single' in f
    hands = {'L': g} if not one else {'L': g, 'R': (0.05, 0.6, -0.25)}
    if 'incline' in f:
        kit2.incline_bench(0.05, 0.47, 40)
        J = pose((0.0, 0.58, 0), pitch=-50, hands={'L': (0.1, 1.2, 0.2)}, feet={'L': (0.5, 0.085, 0.24)}, elbow_pole=(0, -1, 0.3), knee_pole=(1, 0.3, 0.2))
        hold(eq if eq in ('db', 'bb') else 'db', (0.1, 1.2, 0.2), axis=(0, 0, 1)); return J
    J = stand(hands, elbow_pole=(0, -1, 0.3))
    if eq in ('bb', 'ez', 'other'): kit.barbell(V(g[0], g[1], 0), half=0.72, plate_z=0.5, pr=0.15, plates=1)
    elif eq == 'plate' or 'plate' in f: kit2.plate((g[0] + 0.03, g[1], 0), axis=(1, 0, 0))
    elif eq == 'cable': a = kit2.cable_station(-0.5, 0.15); kit.cable(a, g); kit.d_handle(g)
    elif eq == 'band': hold('band', g, anchor=(0.0, 0.03, 0.13), both=not one)
    elif 'single' in f or 'two_hand' in f: kit.dumbbell((g[0], g[1], 0), axis=(0, 0, 1))
    else: hold('db', g, both=not one)
    return J

@tpl('scaption', cam_az=60, cam_el=8)
def scaption(eq, f):
    g = (0.35, 1.75, 0.5)
    J = stand({'L': g}, elbow_pole=(0, -1, 0.5))
    hold('db' if eq != 'band' else 'band', g, axis=(1, 0, 0))
    return J

@tpl('rotation', cam_az=60, cam_el=10)
def rotation(eq, f):
    internal = 'internal' in f
    g = (0.28, 1.12, 0.45) if not internal else (0.28, 1.12, 0.05)
    J = stand({'L': g, 'R': (0.0, 0.55, -0.25)}, elbow_pole=(-1, -0.5, 0))
    if eq == 'cable': a = kit2.cable_station(0.28, 1.12, -0.9 if not internal else 0.9); kit.cable(a, g); kit.d_handle(g)
    elif eq == 'band': kit2.band(g, (0.28, 1.12, -0.9 if not internal else 0.9))
    else: kit.dumbbell(g, axis=(0, 1, 0))
    return J

@tpl('arnold', cam_az=45, cam_el=10)
def arnold(eq, f):
    g = (0.22, 1.42, 0.17)
    J = seated({'L': g}, back=True, elbow_pole=(0, -1, 0.1)) if 'standing' not in f else stand({'L': g}, elbow_pole=(0, -1, 0.1))
    if eq == 'kb': hold('kb', g, down=(-0.4, 0.6, 0))
    else: hold('db', g, axis=(0, 0, 1))
    return J

@tpl('cuban', cam_az=60, cam_el=8)
def cuban(eq, f):
    g = (0.0, 1.72, 0.45)
    J = stand({'L': g}, elbow_pole=(0, -0.3, 1))
    hold('db', g)
    return J

@tpl('windmill', cam_az=55, cam_el=10)
def windmill(eq, f):
    J = pose((0.0, 0.9, 0.05), pitch=8, side=-45, head_pitch=0, hands={'L': (0.0, 1.75, 0.65), 'R': (0.05, 0.3, -0.45)},
             feet={'L': (0.0, 0.085, 0.25), 'R': (0.0, 0.085, -0.25)}, toes={'L': (0.15, 0.03, 0.35), 'R': (0.17, 0.03, -0.27)},
             knee_pole=(1, 0, 0.1), elbow_pole=(-1, 0, 0))
    kit2.kettlebell((0.0, 1.75, 0.65), down=(0, 0.6, 0.3)) if eq == 'kb' else kit.dumbbell((0.0, 1.75, 0.65))
    if 'double' in f: kit2.kettlebell((0.05, 0.3, -0.45), down=(0, -1, 0))
    return J

@tpl('getup', cam_az=40, cam_el=12)
def getup(eq, f):
    kit.floor_mat(-0.9, 0.9, 0.5)
    J = pose((-0.1, 0.12, 0), pitch=-55, roll=25, head_pitch=10, hands={'L': (0.0, 1.0, 0.25), 'R': (-0.45, 0.06, -0.35)},
             feet={'L': (0.45, 0.085, 0.18), 'R': (0.65, 0.07, -0.15)}, knee_pole=(0, 1, 0.3), elbow_pole=(-1, 0, 0.2))
    kit2.kettlebell((0.0, 1.0, 0.25), down=(0, 0.5, 0.5))
    return J

@tpl('kb_around', cam_az=40, cam_el=10)
def kb_around(eq, f):
    g = (0.15, 1.72, 0.08)
    J = stand({'L': g}, elbow_pole=(-0.3, -0.3, 1))
    kit2.kettlebell((0.15, 1.72, 0), down=(0, 1, 0)) if eq == 'kb' else kit.dumbbell((0.15, 1.72, 0), axis=(0, 1, 0), half=0.1, r=0.06)
    return J

@tpl('arms_forward_twist', cam_az=50, cam_el=10)
def arms_forward_twist(eq, f):
    g = (0.55, 1.3, 0.1)
    J = stand({'L': g}, yaw=-25, elbow_pole=(0, -1, 0.3), feet_w=0.18)
    if eq == 'kb': kit2.kettlebell((0.55, 1.3, -0.25), down=(0, -1, 0))
    elif eq == 'mb': kit2.medball((0.5, 1.3, -0.2))
    elif eq == 'db': kit.dumbbell((0.5, 1.3, -0.2))
    elif eq in ('bb', 'other'): cyl(V(0.6, 1.3, -0.3), V(-0.9, 0.04, 0.0), 0.016, 'metal'); kit2.plate((-0.88, 0.2, 0), axis=(1, -0.8, 0), r=0.2)
    return J

@tpl('landmine', cam_az=40, cam_el=10)
def landmine(eq, f):
    g = (0.32, 1.35, 0.06)
    J = stand({'L': g}, lean=12, feet={'L': (0.15, 0.085, 0.16), 'R': (-0.25, 0.1, -0.16)}, toes={'R': (-0.1, 0.03, -0.17)},
              elbow_pole=(-0.3, -1, 0.2))
    cyl(V(0.35, 1.36, 0), V(1.6, 0.05, 0), 0.016, 'metal'); cyl(V(0.3, 1.38, 0), V(0.2, 1.48, 0), 0.016, 'metal')
    cyl(V(0.25, 1.43, 0), V(0.22, 1.46, 0), 0.2, 'acc')
    box(V(1.62, 0.04, 0), V(0.08, 0.04, 0.08), 'frame')
    return J

# =============================== CORE ===============================
@tpl('crunch', cam_az=25, cam_el=16)
def crunch(eq, f):
    kit.floor_mat(-0.8, 0.75, 0.42)
    over = 'overhead' in f
    hands = {'L': (-0.62, 0.47, 0.12)} if not over else {'L': (-1.0, 0.6, 0.12)}
    if 'cross' in f or 'oblique' in f or 'elbow_knee' in f or 'bicycle' in f:
        J = pose((0.0, 0.12, 0), pitch=-62, roll=-20, head_pitch=15, spine_bend=12, hands={'L': (-0.62, 0.47, 0.12), 'R': (-0.55, 0.47, -0.2)},
                 feet={'L': (0.55, 0.55, 0.12), 'R': (0.7, 0.2, -0.12)}, knee_pole={'L': V(0, 1, 0.3), 'R': V(0, 1, 0)}, elbow_pole=(0.2, 0.3, 1))
        return J
    if 'ball' in f and eq == 'body':
        from scene import sph
        sph(V(0.55, 0.3, 0), 0.3, 'acc')
        return pose((0.0, 0.12, 0), pitch=-65, head_pitch=15, spine_bend=12, hands=hands, feet={'L': (0.65, 0.62, 0.12)},
                    toes={'L': (0.75, 0.7, 0.12)}, knee_pole=(0, 1, 0.2), elbow_pole=(0.2, 0.3, 1))
    if 'tuck' in f or 'reverse' in f or 'legs_up' in f:
        return pose((0.0, 0.16, 0), pitch=-80, head_pitch=10, hands={'L': (0.2, 0.05, 0.3)}, feet={'L': (-0.05, 0.62, 0.1)},
                    toes={'L': (-0.02, 0.75, 0.1)}, knee_pole=(0.5, 0.5, 0), elbow_pole=(0, -1, 0.3))
    J = pose((0.0, 0.12, 0), pitch=-65, head_pitch=15, spine_bend=12, hands=hands,
             feet={'L': (0.5, 0.085, 0.12)}, knee_pole=(0, 1, 0.2), elbow_pole=(0.2, 0.3, 1) if not over else (0, 1, 0.3))
    if eq == 'mb': kit2.medball((-0.4, 0.62, 0))
    if eq == 'plate': kit2.plate((-0.25, 0.6, 0), axis=(1, 0.6, 0), r=0.16)
    return J

@tpl('situp', cam_az=25, cam_el=14)
def situp(eq, f):
    kit.floor_mat(-0.8, 0.75, 0.42)
    hands = {'L': (0.2, 0.95, 0.15)} if eq not in ('bb',) else {'L': (0.05, 1.45, 0.3)}
    J = pose((0.0, 0.12, 0), pitch=-25, head_pitch=5, spine_bend=10, hands=hands,
             feet={'L': (0.55, 0.085, 0.12)}, knee_pole=(0, 1, 0.2), elbow_pole=(-0.2, -1, 0.3))
    if eq == 'bb': kit.barbell((0.05, 1.47, 0))
    if eq == 'plate' or eq == 'other': kit2.plate((0.22, 0.95, 0), axis=(1, 0.3, 0), r=0.16)
    if eq == 'band': kit2.band((0.2, 0.95, 0.15), (-0.9, 0.2, 0.15))
    return J

@tpl('vup', cam_az=25, cam_el=14)
def vup(eq, f):
    kit.floor_mat(-0.8, 0.75, 0.42)
    J = pose((0.0, 0.12, 0), pitch=-40, head_pitch=10, hands={'L': (0.55, 0.85, 0.12)},
             feet={'L': (0.78, 0.75, 0.08)}, toes={'L': (0.85, 0.88, 0.08)}, knee_pole=(0, 1, 0), elbow_pole=(0, -1, 0.2))
    return J

@tpl('vsit_twist', cam_az=45, cam_el=16)
def vsit_twist(eq, f):
    kit.floor_mat(-0.8, 0.75, 0.42)
    J = pose((0.0, 0.12, 0), pitch=-40, yaw=0, head_pitch=10, hands={'L': (0.35, 0.45, -0.25)},
             feet={'L': (0.5, 0.3, 0.1)}, knee_pole=(0, 1, 0.1), elbow_pole=(-0.3, -1, 0.6))
    if eq in ('mb',): kit2.medball((0.38, 0.45, -0.3))
    elif eq in ('plate', 'other'): kit2.plate((0.38, 0.45, -0.28), axis=(0.3, 1, 0), r=0.16)
    elif eq == 'bb': kit.barbell((0.35, 0.45, 0))
    elif eq == 'cable': a = kit2.cable_station(0.3, 0.35, 1.0); kit.cable(a, (0.35, 0.45, -0.25))
    return J

@tpl('leg_raise_lying', cam_az=25, cam_el=16)
def leg_raise_lying(eq, f):
    if 'bench' in f:
        kit.bench(-0.5, 0.75, top=0.45)
        return pose((0.1, 0.57, 0), pitch=-90, hands={'L': (-0.55, 0.42, 0.12)}, feet={'L': (0.55, 1.35, 0.08)},
                    toes={'L': (0.52, 1.5, 0.08)}, knee_pole=(1, 0, 0), elbow_pole=(0, 1, 0.3))
    kit.floor_mat(-0.8, 0.8, 0.42)
    flutter = 'flutter' in f or 'scissor' in f
    return pose((0.1, 0.13, 0), pitch=-90, head_pitch=10, hands={'L': (0.0, 0.05, 0.25)},
                feet={'L': (0.75, 0.75 if not flutter else 0.55, 0.08), 'R': (0.85, 0.35, -0.08)} if flutter else {'L': (0.55, 0.95, 0.08)},
                toes={'L': (0.6, 1.08, 0.08)} if not flutter else None, knee_pole=(1, 0.3, 0), elbow_pole=(0, -1, 0.2))

@tpl('hanging_leg_raise', cam_az=35, cam_el=6)
def hanging_leg_raise(eq, f):
    kit2.pullup_bar()
    knees = 'knee' in f or 'tuck' in f or 'gorilla' in f
    J = pose((0.02, 1.4, 0), pitch=-5, head_pitch=0, hands={'L': (0.0, 2.3, 0.32)},
             feet={'L': (0.75, 1.35, 0.08)} if not knees else {'L': (0.15, 1.15, 0.08)},
             toes={'L': (0.82, 1.48, 0.08)} if not knees else None, knee_pole=(1, 0, 0) if not knees else (1, 0.5, 0), elbow_pole=(-1, 0, 0.3))
    return J

@tpl('captains_chair', cam_az=30, cam_el=8)
def captains_chair(eq, f):
    kit2.parallel_bars(-0.45, 0.25, 1.25, w=0.25)
    kit.pad((-0.45, 1.3, 0), (0.04, 0.3, 0.16))
    J = pose((-0.3, 0.92, 0), pitch=-3, hands={'L': (0.18, 1.29, 0.25)}, feet={'L': (0.05, 0.75, 0.08)},
             knee_pole=(1, 0.5, 0), elbow_pole=(0, -1, 0.1))
    return J

@tpl('plank', cam_az=18, cam_el=14)
def plank(eq, f):
    import ex
    if 'side' in f:
        kit.floor_mat(-1.0, 0.95, 0.5)
        J = pose((0.0, 0.32, 0), pitch=78, roll=-90, head_pitch=0, hands={'R': (0.62, 0.06, -0.08), 'L': (0.1, 1.0, 0.12)},
                 feet={'L': (-0.9, 0.12, 0.06), 'R': (-0.9, 0.08, -0.06)}, toes={'L': (-0.85, 0.1, 0.2), 'R': (-0.85, 0.05, 0.08)},
                 elbow_pole=(0, -1, 0), knee_pole=(1, 0, 0))
        return J
    if 'climber' in f:
        return prone_floor({'L': (0.53, 0.05, 0.25)}, feet={'L': (-0.78, 0.1, 0.1), 'R': (-0.15, 0.2, -0.12)},
                           toes={'L': (-0.7, 0.02, 0.1), 'R': (-0.05, 0.04, -0.12)}, knee_pole={'L': V(0, -1, 0), 'R': V(0.3, -1, 0)})
    if 'ball' in f:
        from scene import sph
        sph(V(-0.55, 0.32, 0), 0.32, 'acc')
        return prone_floor({'L': (0.53, 0.05, 0.25)}, feet={'L': (-0.45, 0.62, 0.08)}, toes={'L': (-0.4, 0.58, 0.08)},
                           pelvis=(-0.02, 0.68), pitch=100, knee_pole=(0, -1, 0))
    if 'pike' in f:
        return prone_floor({'L': (0.45, 0.05, 0.25)}, feet={'L': (-0.55, 0.1, 0.1)}, pelvis=(-0.05, 0.85), pitch=140)
    return ex.EX['Plank'][0]()

@tpl('rollout', cam_az=25, cam_el=14)
def rollout(eq, f):
    kit.floor_mat(-0.9, 1.1, 0.42)
    J = pose((-0.15, 0.4, 0), pitch=70, head_pitch=-10, hands={'L': (0.9, 0.12, 0.12)}, feet={'L': (-0.62, 0.09, 0.1)},
             toes={'L': (-0.76, 0.03, 0.1)}, knee_pole=(0, -1, 0), elbow_pole=(0, -1, 0))
    if eq in ('bb',): kit.barbell((0.9, 0.2, 0), pr=0.2)
    else: cyl(V(0.9, 0.11, -0.05), V(0.9, 0.11, 0.05), 0.11, 'acc', bevel=0.01); cyl(V(0.9, 0.11, -0.16), V(0.9, 0.11, 0.16), 0.014, 'metal')
    return J

@tpl('dead_bug', cam_az=25, cam_el=18)
def dead_bug(eq, f):
    kit.floor_mat(-0.8, 0.8, 0.42)
    return pose((0.1, 0.13, 0), pitch=-90, head_pitch=0, hands={'L': (-0.55, 0.35, 0.2), 'R': (-0.05, 0.75, -0.2)},
                feet={'L': (0.45, 0.55, 0.12), 'R': (0.95, 0.2, -0.12)}, knee_pole={'L': V(0, 1, 0), 'R': V(0, 1, 0)}, elbow_pole=(0, 1, 0.2))

@tpl('side_bend', cam_az=70, cam_el=8)
def side_bend(eq, f):
    J = pose((0.0, 0.98, 0), pitch=0, side=-16, hands={'L': (0.05, 1.62, 0.2), 'R': (0.02, 0.6, -0.42)},
             feet={'L': (0.0, 0.085, 0.15)}, elbow_pole=(-1, 0, 0.3), knee_pole=(1, 0, 0.1))
    if eq == 'cable': a = kit2.cable_station(0.0, 2.05, -0.9); kit.cable(a, (0.02, 0.6, -0.42))
    elif eq == 'bb': kit.barbell((0.02, 1.48, 0))
    elif eq == 'ball': kit2.medball((0.05, 1.75, 0.25))
    else: kit.dumbbell((0.02, 0.6, -0.42), axis=(1, 0, 0))
    return J

@tpl('woodchop', cam_az=45, cam_el=10)
def woodchop(eq, f):
    low = 'lift' in f
    a = kit2.cable_station(0.1, 2.05 if not low else 0.2, 0.95)
    g = (0.4, 0.65 if not low else 1.7, -0.35)
    J = stand({'L': g, 'R': (0.4, 0.65 if not low else 1.7, -0.25)}, yaw=-30, drop=0.06, feet_w=0.25, elbow_pole=(0, -1, 0.5))
    kit.cable(a, (0.4, g[1], -0.3)); kit.d_handle((0.4, g[1], -0.3))
    return J

@tpl('pallof', cam_az=40, cam_el=10)
def pallof(eq, f):
    a = kit2.cable_station(0.15, 1.2, 1.0)
    g = (0.55, 1.2, 0.02)
    J = stand({'L': g}, feet_w=0.22, drop=0.04, elbow_pole=(0, -1, 0.3))
    kit.cable(a, (0.55, 1.2, 0)); kit.d_handle((0.55, 1.2, 0))
    return J

@tpl('cable_crunch', cam_az=30, cam_el=12)
def cable_crunch(eq, f):
    if 'standing' in f:
        a = kit2.cable_station(-0.45, 2.1)
        J = stand({'L': (0.12, 1.5, 0.1)}, lean=40, elbow_pole=(0.3, -1, 0.5))
        kit.cable(a, (0.12, 1.5, 0)); return J
    if 'seated' in f or eq == 'machine':
        J = seated({'L': (0.22, 1.18, 0.15)}, back=eq == 'machine', lean=35, elbow_pole=(0, -1, 0.4), head=-20)
        if eq == 'cable': a = kit2.cable_station(-0.4, 2.1); kit.cable(a, (0.22, 1.2, 0))
        return J
    a = kit2.cable_station(0.75, 2.05)
    J = pose((-0.1, 0.66, 0), pitch=75, head_pitch=-30, spine_bend=20, hands={'L': (0.32, 0.85, 0.1)}, feet={'L': (-0.55, 0.09, 0.12)},
             toes={'L': (-0.68, 0.03, 0.12)}, knee_pole=(1, -1, 0), elbow_pole=(0, -1, 0.4))
    kit.cable(a, (0.35, 0.9, 0))
    return J

@tpl('ball_crunch', cam_az=25, cam_el=12)
def ball_crunch(eq, f):
    from scene import sph
    sph(V(-0.05, 0.32, 0), 0.32, 'acc')
    J = pose((0.05, 0.62, 0), pitch=-60, head_pitch=15, spine_bend=15, hands={'L': (-0.5, 0.95, 0.12)} if 'pull' not in f else {'L': (-0.5, 0.95, 0.12)},
             feet={'L': (0.55, 0.085, 0.18)}, knee_pole=(0, 1, 0.2), elbow_pole=(0.2, 0.3, 1))
    return J

@tpl('ball_pull_in', cam_az=22, cam_el=14)
def ball_pull_in(eq, f):
    from scene import sph
    sph(V(-0.3, 0.32, 0), 0.32, 'acc')
    return prone_floor({'L': (0.53, 0.05, 0.25)}, feet={'L': (-0.25, 0.6, 0.08)}, toes={'L': (-0.2, 0.55, 0.08)},
                       pelvis=(0.0, 0.72), pitch=110, knee_pole=(0, -1, 0))

@tpl('leg_pull_in', cam_az=30, cam_el=14)
def leg_pull_in(eq, f):
    if 'bench' in f or 'seated' in f: kit.bench(-0.6, 0.6, top=0.45)
    else: kit.floor_mat(-0.8, 0.8, 0.42)
    y = 0.58 if ('bench' in f or 'seated' in f) else 0.13
    return pose((0.0, y, 0), pitch=-45, head_pitch=10, hands={'L': (-0.25, y - 0.05, 0.2)}, feet={'L': (0.55, y + 0.25, 0.08)},
                knee_pole=(0, 1, 0), elbow_pole=(-1, 0.3, 0.2))

@tpl('heel_touch', cam_az=40, cam_el=18)
def heel_touch(eq, f):
    kit.floor_mat(-0.8, 0.75, 0.42)
    return pose((0.0, 0.12, 0), pitch=-72, roll=-15, head_pitch=15, spine_bend=8, hands={'L': (0.35, 0.08, 0.32), 'R': (0.25, 0.1, -0.32)},
                feet={'L': (0.5, 0.085, 0.18)}, knee_pole=(0, 1, 0.2), elbow_pole=(0, 1, 0.2))

# =============================== OLYMPIC, STRONGMAN, CONDITIONING ===============================
@tpl('jump', cam_az=30, cam_el=8)
def jump(eq, f):
    up = 0.35
    if 'box' in f or 'bench' in f or 'depth' in f: kit2.box_step((0.6, 0.25, 0), (0.25, 0.25, 0.3))
    if 'hurdle' in f or 'cone' in f:
        for x in (0.7,): box(V(x, 0.3, 0), V(0.015, 0.3, 0.25), 'acc'); box(V(x, 0.015, 0), V(0.12, 0.015, 0.3), 'frame')
    if 'split' in f or 'scissor' in f or 'stride' in f or 'bound' in f:
        J = pose((0.0, 0.85 + 0.2, 0), pitch=5, hands={'L': (0.35, 1.45, 0.25), 'R': (-0.3, 1.1, -0.25)},
                 feet={'L': (0.42, 0.45, 0.12), 'R': (-0.55, 0.55, -0.12)}, knee_pole={'L': V(1, 0, 0.1), 'R': V(0.2, -1, 0)}, elbow_pole=(-1, 0, 0.3))
        return J
    if 'star' in f or 'jacks' in f:
        J = pose((0.0, 0.98 + (0.15 if 'star' in f else 0), 0), pitch=0, hands={'L': (0.0, 2.0, 0.55)},
                 feet={'L': (0.0, 0.085 + (0.15 if 'star' in f else 0), 0.42)}, knee_pole=(1, 0, 0.3), elbow_pole=(0, -1, 0.3))
        return J
    tuck = 'tuck' in f or 'knee' in f
    J = pose((0.0, 0.98 + up, 0), pitch=8, head_pitch=-5, hands={'L': (0.25, 2.05, 0.3)} if not tuck else {'L': (0.35, 1.2, 0.25)},
             feet={'L': (0.05, 0.3 + up, 0.13)} if not tuck else {'L': (0.0, 0.75 + up * 0.5, 0.13)},
             toes={'L': (0.15, 0.2 + up, 0.15)} if not tuck else None, knee_pole=(1, 0, 0.2), elbow_pole=(0, -1, 0.3))
    if eq == 'db': hold('db', (0.05, 1.0, 0.3), axis=(1, 0, 0))
    if eq == 'bb': kit.barbell((0.02, 1.38 + up, 0))
    return J

@tpl('run', cam_az=10, cam_el=6)
def run(eq, f):
    J = pose((0.0, 0.98, 0), pitch=10, head_pitch=-5, hands={'L': (-0.25, 1.05, 0.2), 'R': (0.3, 1.25, -0.2)},
             feet={'L': (0.35, 0.12, 0.1), 'R': (-0.45, 0.45, -0.1)}, toes={'L': (0.5, 0.06, 0.1), 'R': (-0.55, 0.38, -0.1)},
             knee_pole={'L': V(1, 0, 0), 'R': V(1, -0.3, 0)}, elbow_pole={'L': V(-0.3, -1, 0.2), 'R': V(-1, 0, -0.2)})
    if 'treadmill' in f:
        kit2.treadmill()
        J = pose((0.0, 1.13, 0), pitch=8, head_pitch=-5, hands={'L': (-0.2, 1.2, 0.2), 'R': (0.28, 1.35, -0.2)},
                 feet={'L': (0.3, 0.27, 0.1), 'R': (-0.35, 0.5, -0.1)}, toes={'L': (0.45, 0.2, 0.1), 'R': (-0.45, 0.45, -0.1)},
                 knee_pole={'L': V(1, 0, 0), 'R': V(1, -0.3, 0)}, elbow_pole={'L': V(-0.3, -1, 0.2), 'R': V(-1, 0, -0.2)})
    if 'walk' in f and 'treadmill' in f:
        J = pose((0.0, 1.14, 0), pitch=2, hands={'L': (-0.12, 0.75, 0.22), 'R': (0.18, 0.78, -0.22)},
                 feet={'L': (0.25, 0.25, 0.1), 'R': (-0.25, 0.25, -0.1)}, toes={'L': (0.4, 0.2, 0.1), 'R': (-0.13, 0.18, -0.1)},
                 knee_pole=(1, 0, 0), elbow_pole=(-1, 0, 0.2))
    return J

@tpl('bike', cam_az=15, cam_el=8)
def bike(eq, f):
    rec = 'recumbent' in f
    if rec:
        kit.pad((-0.2, 0.5, 0), (0.22, 0.05, 0.2)); kit.pad((-0.45, 0.85, 0), (0.3, 0.04, 0.18), rot=-65)
        cyl(V(0.6, 0.5, -0.05), V(0.6, 0.5, 0.05), 0.2, 'acc'); box(V(0.25, 0.2, 0), V(0.5, 0.03, 0.08), 'frame'); box(V(0.1, 0.015, 0), V(0.7, 0.015, 0.25), 'frame')
        return pose((-0.22, 0.62, 0), pitch=-25, hands={'L': (-0.15, 0.5, 0.3)}, feet={'L': (0.65, 0.55, 0.12), 'R': (0.45, 0.4, -0.12)},
                    knee_pole=(0.3, 1, 0), elbow_pole=(-1, 0, 0.3))
    kit2.bike()
    return pose((-0.25, 0.98, 0), pitch=35, head_pitch=-20, hands={'L': (0.22, 0.95, 0.2)},
                feet={'L': (0.18, 0.4, 0.12), 'R': (-0.05, 0.22, -0.12)}, knee_pole=(1, 0.3, 0.1), elbow_pole=(0, -1, 0.3))

@tpl('elliptical', cam_az=15, cam_el=8)
def elliptical(eq, f):
    box(V(0.0, 0.1, 0), V(0.8, 0.05, 0.15), 'frame'); cyl(V(0.85, 0.35, -0.08), V(0.85, 0.35, 0.08), 0.25, 'acc')
    for s, x in ((1, 0.15), (-1, -0.2)): box(V(x, 0.3, 0.13 * s), V(0.18, 0.02, 0.07), 'pad')
    for s in (1, -1): cyl(V(0.35, 0.35, 0.3 * s), V(0.25, 1.45, 0.3 * s), 0.02, 'metal')
    return pose((0.0, 1.22, 0), pitch=5, hands={'L': (0.28, 1.3, 0.3), 'R': (0.2, 1.4, -0.3)},
                feet={'L': (0.12, 0.42, 0.13), 'R': (-0.25, 0.4, -0.13)}, knee_pole=(1, 0, 0), elbow_pole=(-1, -0.5, 0.3))

@tpl('rower', cam_az=20, cam_el=10)
def rower(eq, f):
    kit2.rower()
    return pose((-0.35, 0.4, 0), pitch=-15, hands={'L': (-0.02, 0.62, 0.15)}, feet={'L': (0.62, 0.33, 0.12)},
                toes={'L': (0.7, 0.45, 0.12)}, knee_pole=(0, 1, 0.1), elbow_pole=(-1, 0, 0.4))

@tpl('stairs', cam_az=15, cam_el=8)
def stairs(eq, f):
    kit2.stairs(0.0)
    return pose((-0.05, 1.28, 0), pitch=10, hands={'L': (0.25, 1.15, 0.33)}, feet={'L': (0.28, 0.5, 0.1), 'R': (0.0, 0.3, -0.1)},
                knee_pole=(1, 0, 0), elbow_pole=(-1, 0, 0.3))

@tpl('jump_rope', cam_az=30, cam_el=8)
def jump_rope(eq, f):
    J = pose((0.0, 1.08, 0), pitch=2, hands={'L': (0.1, 0.95, 0.33)}, feet={'L': (0.0, 0.2, 0.1)}, toes={'L': (0.15, 0.12, 0.11)},
             knee_pole=(1, 0, 0.1), elbow_pole=(-1, -0.3, 0.3))
    pts = [V(0.1, 0.95, 0.33), V(0.05, 0.5, 0.55), V(0.0, 0.03, 0.4), V(0.0, 0.03, -0.4), V(0.05, 0.5, -0.55), V(0.1, 0.95, -0.33)]
    for a, b in zip(pts, pts[1:]): cyl(a, b, 0.008, 'acc')
    return J

@tpl('battle_ropes', cam_az=30, cam_el=10)
def battle_ropes(eq, f):
    J = pose((-0.15, 0.68, 0), pitch=25, head_pitch=-15, hands={'L': (0.4, 0.95, 0.2), 'R': (0.4, 0.75, -0.2)},
             feet={'L': (0.0, 0.085, 0.22)}, knee_pole=(1, 0, 0.4), elbow_pole=(-0.5, -1, 0.3))
    for s, y in ((1, 0.95), (-1, 0.75)):
        pts = [V(0.4, y, 0.2 * s), V(0.8, 0.3, 0.2 * s), V(1.2, 0.5, 0.18 * s), V(1.7, 0.1, 0.1 * s), V(2.0, 0.15, 0.0)]
        for a, b in zip(pts, pts[1:]): cyl(a, b, 0.02, 'acc')
    box(V(2.05, 0.15, 0), V(0.05, 0.15, 0.1), 'frame')
    return J

@tpl('burpee', cam_az=22, cam_el=12)
def burpee(eq, f):
    return prone_floor({'L': (0.53, 0.05, 0.25)}, feet={'L': (-0.78, 0.1, 0.15)})

@tpl('boxing', cam_az=40, cam_el=8)
def boxing(eq, f):
    J = pose((-0.05, 0.92, 0), pitch=6, head_pitch=-5, hands={'L': (0.55, 1.45, 0.08), 'R': (0.18, 1.5, -0.12)},
             feet={'L': (0.2, 0.085, 0.18), 'R': (-0.25, 0.12, -0.1)}, toes={'R': (-0.12, 0.03, -0.12)},
             knee_pole=(1, 0, 0.2), elbow_pole={'L': V(0, -1, 0.3), 'R': V(0, -1, -0.3)})
    if 'bag' in f: cyl(V(0.85, 0.7, 0), V(0.85, 1.75, 0), 0.18, 'acc'); cyl(V(0.85, 1.75, 0), V(0.85, 2.4, 0), 0.01, 'metal')
    return J

@tpl('sled_push', cam_az=25, cam_el=10)
def sled_push(eq, f):
    kit2.sled(0.95)
    return pose((-0.15, 0.82, 0), pitch=55, head_pitch=-30, hands={'L': (0.7, 1.15, 0.25)}, feet={'L': (0.25, 0.12, 0.12), 'R': (-0.5, 0.2, -0.12)},
                toes={'L': (0.38, 0.03, 0.12), 'R': (-0.38, 0.02, -0.12)}, knee_pole={'L': V(1, 0, 0), 'R': V(1, -0.3, 0)}, elbow_pole=(-0.5, -1, 0.3))

@tpl('sled_drag', cam_az=25, cam_el=10)
def sled_drag(eq, f):
    back = 'backward' in f or 'row' in f or 'reverse' in f or 'overhead' in f
    kit2.sled(-1.6 if not back else 1.6, handles=False)
    if back:
        J = pose((-0.25, 0.75, 0), pitch=-5, hands={'L': (0.35, 0.95, 0.15)} if 'overhead' not in f else {'L': (0.1, 2.0, 0.25)},
                 feet={'L': (0.15, 0.085, 0.15), 'R': (-0.4, 0.1, -0.15)}, knee_pole=(1, 0, 0.2), elbow_pole=(-1, -0.5, 0.3))
        for s in (1, -1): cyl(V(0.35, 0.95, 0.15 * s) if 'overhead' not in f else V(0.1, 2.0, 0.25 * s), V(1.3, 0.15, 0.2 * s), 0.01, 'acc')
        return J
    J = pose((0.05, 0.85, 0), pitch=35, head_pitch=-20, hands={'L': (-0.15, 0.85, 0.25), 'R': (0.4, 1.1, -0.25)},
             feet={'L': (0.45, 0.12, 0.1), 'R': (-0.35, 0.25, -0.1)}, toes={'L': (0.58, 0.03, 0.1), 'R': (-0.25, 0.05, -0.1)},
             knee_pole={'L': V(1, 0, 0), 'R': V(1, -0.3, 0)}, elbow_pole=(-0.5, -1, 0.3))
    cyl(V(-0.1, 1.0, 0), V(-1.3, 0.15, 0), 0.01, 'acc')
    return J

@tpl('carry', cam_az=20, cam_el=8)
def carry(eq, f):
    feet = {'L': (0.25, 0.09, 0.15), 'R': (-0.25, 0.14, -0.15)}; toes = {'R': (-0.12, 0.03, -0.15)}
    if 'yoke' in f:
        J = pose((0.0, 0.96, 0), pitch=4, hands={'L': (0.0, 1.35, 0.35)}, feet=feet, toes=toes, elbow_pole=(-1, -0.5, 0.5))
        kit.barbell((-0.02, 1.38, 0), half=0.6, plate_z=0.45, pr=0.15, plates=1)
        for s in (1, -1): box(V(-0.02, 0.7, 0.6 * s), V(0.04, 0.7, 0.04), 'frame')
        return J
    if 'conan' in f:
        J = pose((0.0, 0.96, 0), pitch=8, hands={'L': (0.3, 1.25, 0.15)}, feet=feet, toes=toes, elbow_pole=(0, -1, 0.5))
        cyl(V(0.2, 1.15, -0.8), V(0.2, 1.15, 0.4), 0.025, 'metal'); return J
    J = pose((0.0, 0.96, 0), pitch=2, hands={'L': (0.0, 0.55, 0.28)}, feet=feet, toes=toes, elbow_pole=(-1, 0, 0.2))
    if 'rickshaw' in f:
        for s in (1, -1): cyl(V(-0.6, 0.55, 0.3 * s), V(0.5, 0.55, 0.3 * s), 0.025, 'frame')
        box(V(-0.7, 0.4, 0), V(0.05, 0.4, 0.35), 'frame')
    else:
        for s in (1, -1):
            cyl(V(0.0, 0.55, 0.28 * s), V(0.0, 0.55, 0.28 * s + 0.001), 0.02, 'metal')
            kit.dumbbell((0.0, 0.55, 0.28 * s), axis=(1, 0, 0), half=0.14, r=0.07)
    return J

@tpl('stone_load', cam_az=30, cam_el=10)
def stone_load(eq, f):
    from scene import sph
    J = pose((-0.12, 0.55, 0), pitch=30, head_pitch=-15, hands={'L': (0.25, 0.68, 0.2)}, feet={'L': (0.0, 0.085, 0.25)},
             knee_pole=(1, 0, 0.6), elbow_pole=(0, -1, 0.5))
    if 'keg' in f or 'sandbag' in f: cyl(V(0.25, 0.68, -0.25), V(0.25, 0.68, 0.25), 0.18, 'acc', bevel=0.05)
    else: sph(V(0.32, 0.7, 0), 0.24, 'acc')
    box(V(1.05, 0.42, 0), V(0.2, 0.42, 0.25), 'frame')
    return J

@tpl('tire_flip', cam_az=30, cam_el=14)
def tire_flip(eq, f):
    kit2.tire((0.85, 0.15, 0))
    return pose((-0.25, 0.62, 0), pitch=55, head_pitch=-30, hands={'L': (0.25, 0.3, 0.3)}, feet={'L': (-0.15, 0.085, 0.22)},
                knee_pole=(1, 0, 0.5), elbow_pole=(-1, 0, 0.3))

@tpl('log_press', cam_az=45, cam_el=10)
def log_press(eq, f):
    J = stand({'L': (0.02, 2.05, 0.2)}, elbow_pole=(-0.1, -0.3, 1), feet_w=0.17)
    if 'bell' in f: kit.dumbbell((0.02, 2.05, 0.2), half=0.25, r=0.12)
    else: cyl(V(0.02, 2.08, -0.8), V(0.02, 2.08, 0.8), 0.15, 'acc', bevel=0.04)
    return J

@tpl('slam', cam_az=35, cam_el=8)
def slam(eq, f):
    over = not ('chest' in f or 'scoop' in f or 'backward' in f or 'supine' in f)
    if 'supine' in f:
        kit.floor_mat(-0.9, 0.8, 0.42)
        J = pose((0.2, 0.13, 0), pitch=-90, hands={'L': (-0.5, 0.35, 0.12)}, feet={'L': (0.7, 0.085, 0.2)}, knee_pole=(0, 1, 0.2), elbow_pole=(0, 1, 0.3))
        kit2.medball((-0.55, 0.4, 0)); return J
    if 'chest' in f:
        J = stand({'L': (0.55, 1.35, 0.13)}, lean=10, feet={'L': (0.2, 0.085, 0.16), 'R': (-0.3, 0.1, -0.16)}, elbow_pole=(0, -1, 0.5))
        kit2.medball((0.62, 1.35, 0)); return J
    if 'scoop' in f or 'backward' in f:
        J = pose((-0.15, 0.65, 0), pitch=45, head_pitch=-25, hands={'L': (0.25, 0.4, 0.13)}, feet={'L': (0.0, 0.085, 0.22)},
                 knee_pole=(1, 0, 0.4), elbow_pole=(-1, 0, 0.3))
        kit2.medball((0.28, 0.33, 0)); return J
    J = stand({'L': (0.05, 2.05, 0.13)}, lean=-5, feet_w=0.2, elbow_pole=(0, -1, 0.5))
    if eq == 'other' and 'sledge' in f:
        cyl(V(0.05, 2.05, 0), V(-0.4, 2.4, 0), 0.02, 'frame'); box(V(-0.45, 2.45, 0), V(0.06, 0.05, 0.1), 'metal')
    else: kit2.medball((0.05, 2.2, 0))
    return J

@tpl('neck', cam_az=30, cam_el=14)
def neck(eq, f):
    if 'lying' in f:
        kit.bench(-0.2, 1.0, top=0.45)
        J = pose((0.55, 0.57, 0), pitch=-90 if 'up' in f else 90, head_pitch=20, hands={'L': (0.5, 0.45, 0.25)},
                 feet={'L': (1.05, 0.085, 0.24)} if 'up' in f else {'L': (1.3, 0.1, 0.1)}, knee_pole=(0.2, 1, 0.3), elbow_pole=(0, -1, 0.3))
        kit2.plate(J['head'] + (V(0, 0.12, 0) if 'up' in f else V(0, -0.12, 0)), axis=(0, 1, 0), r=0.16)
        return J
    if 'harness' in f:
        J = seated({'L': (0.3, 0.6, 0.2)}, back=False, lean=20, head=-30)
        cyl(J['head'] + V(0.05, 0, 0), V(0.25, 0.3, 0), 0.008, 'metal'); kit2.plate((0.25, 0.3, 0), axis=(0, 1, 0), r=0.13)
        return J
    J = stand({'L': (0.15, 1.75, 0.05), 'R': (0.15, 1.75, -0.05)} if 'side' not in f else {'L': (0.05, 1.72, 0.12)},
              elbow_pole=(0, -0.5, 1))
    return J

@tpl('balance', cam_az=35, cam_el=10)
def balance(eq, f):
    cyl(V(0.0, 0.05, -0.3), V(0.0, 0.05, 0.3), 0.06, 'frame'); box(V(0.0, 0.13, 0), V(0.25, 0.015, 0.35), 'acc')
    return pose((0.0, 1.0, 0), pitch=8, hands={'L': (0.25, 1.15, 0.45)}, feet={'L': (0.0, 0.23, 0.2)}, knee_pole=(1, 0, 0.3), elbow_pole=(-1, 0, 0.3))

@tpl('crawl', cam_az=22, cam_el=14)
def crawl(eq, f):
    kit.floor_mat(-0.95, 0.9, 0.45)
    return pose((-0.15, 0.62, 0), pitch=90, head_pitch=-20, hands={'L': (0.5, 0.05, 0.2), 'R': (0.3, 0.05, -0.2)},
                feet={'L': (-0.45, 0.09, 0.15), 'R': (-0.65, 0.09, -0.15)}, toes={'L': (-0.35, 0.03, 0.15), 'R': (-0.55, 0.03, -0.15)},
                knee_pole=(0.3, -1, 0), elbow_pole=(-1, 0, 0.3))

@tpl('chest_squeeze', cam_az=40, cam_el=8)
def chest_squeeze(eq, f):
    g = (0.3, 1.32, 0.03)
    J = stand({'L': g}, elbow_pole=(0, -0.3, 1))
    if eq in ('plate', 'other'): kit2.plate((0.33, 1.32, 0), axis=(0, 0, 1), r=0.12)
    return J

@tpl('kneeling_glute_ham', cam_az=20, cam_el=12)
def kneeling_glute_ham(eq, f):
    kit.floor_mat(-0.9, 0.9, 0.42)
    return pose((-0.05, 0.75, 0), pitch=55, head_pitch=-10, hands={'L': (0.45, 0.65, 0.2)}, feet={'L': (-0.5, 0.09, 0.12)},
                toes={'L': (-0.6, 0.03, 0.12)}, knee_pole=(1, -1, 0), elbow_pole=(-0.5, -1, 0.3))
