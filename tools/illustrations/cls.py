"""Map every catalogue exercise to a template + equipment + flags, from its name and free-exercise-db metadata."""
import json, re

EQ = {'barbell': 'bb', 'dumbbell': 'db', 'kettlebells': 'kb', 'cable': 'cable', 'bands': 'band', 'medicine ball': 'mb',
      'e-z curl bar': 'ez', 'machine': 'machine', 'body only': 'body', 'exercise ball': 'ball', 'other': 'other', '': 'body', 'foam roll': 'body'}

FLAGS = [
    ('incline', r'incline'), ('decline', r'decline'), ('seated', r'seated|sitting'), ('lying', r'lying|supine|prone'),
    ('one', r'one[ -]arm|single[ -]arm|one arm|alternat|single dumbbell|unilateral'), ('wide', r'wide'), ('close', r'close|narrow|diamond|triceps position'),
    ('neutral', r'neutral|palms[ -]in|palms facing in|hammer grip'), ('hammer', r'hammer'), ('two', r'two[ -]arm|two[ -]dumbbell|both'),
    ('behind', r'behind'), ('floor', r'floor'), ('standing', r'standing'), ('kneeling', r'kneeling'), ('smith', r'smith'),
    ('front', r'front'), ('box', r'box'), ('bench', r'bench'), ('band', r'band'), ('chains', r'chain'), ('rope', r'rope'),
    ('high', r'high'), ('low', r'low'), ('reverse', r'reverse'), ('deficit', r'deficit'), ('sumo', r'sumo'), ('plie', r'plie'),
    ('ball', r'ball'), ('split', r'split'), ('one_leg', r'one[ -]leg|single[ -]leg'), ('v', r'v-bar|v bar'),
]

RULES = [
    # cardio & conditioning
    (r'treadmill|trail running', 'run', {'treadmill'}), (r'walking treadmill', 'run', {'treadmill', 'walk'}),
    (r'recumbent', 'bike', {'recumbent'}), (r'bicycling|fan bike', 'bike', set()), (r'elliptical', 'elliptical', set()),
    (r'rowing, stationary|rowing stationary', 'rower', set()), (r'stairmaster|step mill|power stairs', 'stairs', set()),
    (r'rope jumping', 'jump_rope', set()), (r'battling ropes', 'battle_ropes', set()), (r'burpee', 'burpee', set()),
    (r'shadow boxing', 'boxing', set()), (r'heavy bag', 'boxing', {'bag'}),
    (r'bench sprint', 'step_up', set()), (r'prowler|sled push', 'sled_push', set()), (r'sledgehammer', 'slam', {'sledge'}), (r'sled|backward drag|forward drag', 'sled_drag', set()),
    (r'isometric neck', 'neck', set()), (r'isometric chest|svend', 'chest_squeeze', set()), (r'gorilla', 'hanging_leg_raise', {'knee'}),
    (r'knee/hip raise on parallel|knee hip raise on parallel', 'captains_chair', set()), (r'side bridge|push up to side plank', 'plank', {'side'}),
    (r'triceps press to chin', 'skullcrusher', set()), (r'calf-machine shoulder shrug', 'shrug', set()), (r'bent-knee hip raise', 'crunch', {'reverse'}),
    (r'kneeling.*high pulley row', 'row_kneeling_cable', set()), (r'lying close-grip bar curl on high pulley', 'curl_lying_cable', {'high'}),
    (r'upright.*row', 'upright_row', set()), (r'tricep.*kickback', 'tri_kickback', set()), (r'ball leg curl', 'ball_leg_curl', set()),
    (r'wrist curl|wrist rotation|finger curl|pronation|supination', 'wrist_curl', set()), (r'overhead kettlebell squat', 'overhead_squat', set()),
    (r'barbell hack squat', 'hack_squat_bb', set()), (r'hack squat', 'hack_machine', set()), (r'calf press', 'calf_leg_press', set()),
    (r'side bend', 'side_bend', set()), (r'standing cable chest press', 'fly', set()), (r'machine triceps extension', 'dips', set()),
    (r'straight-arm pulldown', 'straight_arm_pulldown', set()), (r'wood chop|cable lift|judo flip', 'woodchop', set()),
    (r'rear delt|reverse fly|back flyes|band pull apart|rear lateral|bent over low-pulley side lateral', 'rear_delt', set()),
    (r'farmer|yoke|conan|rickshaw carry', 'carry', set()), (r'rickshaw deadlift', 'carry', {'rickshaw'}),
    (r'atlas|keg|sandbag', 'stone_load', set()), (r'tire flip', 'tire_flip', set()), (r'log lift|circus bell', 'log_press', set()),
    (r'sledgehammer', 'slam', {'sledge'}), (r'slam|overhead throw|catch and overhead', 'slam', set()),
    (r'chest pass|chest push|return push|chest throw', 'slam', {'chest'}), (r'supine.*throw', 'slam', {'supine'}),
    (r'scoop throw|backward medicine', 'slam', {'scoop'}), (r'full twist|plate twist|seated barbell twist|landmine 180|spell caster', 'arms_forward_twist', set()),
    (r'balance board', 'balance', set()), (r'bradford.rocky', 'ohp', {'behind'}), (r'cross over - with bands', 'fly', set()),
    (r'downward facing balance', 'ball_pull_in', set()), (r'power partials', 'lateral_raise', set()), (r'bear crawl|spider crawl|moving claw', 'crawl', set()),
    (r'jumping jack', 'jump', {'jacks'}), (r'star jump', 'jump', {'star'}),
    (r'split jump|scissors jump|stride jump|bound|lunge sprint', 'jump', {'split'}),
    (r'tuck jump|knee tuck', 'jump', {'tuck'}),
    (r'jump|\bhops?\b|hop-|leap|skip|depth|quick step|carioca|box shuffle', 'jump', set()),
    (r'sprint|running|butt kick|skating|wall drill|start technique|single leg push-off|kneeling arm drill|3-part', 'run', set()),
    # olympic & kettlebell ballistics
    (r'turkish', 'getup', set()), (r'windmill|bent press', 'windmill', set()),
    (r'swing', 'swing', set()), (r'halo|figure 8|around the world|pass between', 'kb_around', set()), (r'pirate', 'arms_forward_twist', set()),
    (r'snatch balance|overhead squat|heaving snatch|snatch(?! pull| shrug| deadlift)|squat jerk', 'overhead_squat', set()),
    (r'split jerk|split clean|split snatch', 'push_press', {'split'}),
    (r'push press|jerk', 'push_press', set()),
    (r'high pull(?!ey)|clean pull|snatch pull|clean shrug|snatch shrug', 'pull_high', set()),
    (r'clean deadlift|snatch deadlift', 'deadlift', set()),
    (r'clean and press', 'push_press', set()),
    (r'clean|rack delivery|thruster', 'front_rack', set()),
    # pressing
    (r'handstand', 'pushup', {'handstand'}), (r'push-up|pushup|push up|body-up|isometric wipers|drop push|bodyweight flyes|body tricep press', 'pushup', set()),
    (r'dip', 'dips', set()),
    (r'leverage.*chest press|(?<!smith )machine bench press|chest press.*machine', 'machine_chest', set()),
    (r'leverage shoulder press|machine shoulder', 'machine_press_overhead', set()),
    (r'butterfly|pec deck', 'fly', {'machine'}),
    (r'crossover|cable iron cross|iron cross|fly|flye|crucifix', 'fly', set()),
    (r'pullover|front raise and pullover', 'pullover', set()),
    (r'arnold', 'arnold', set()), (r'cuban', 'cuban', set()), (r'landmine|jammer', 'landmine', set()),
    (r'bench press|floor press|board press|pin press|guillotine|chest press|jm press|tate press|close-grip dumbbell press|close-grip ez-bar press|neck press|incline dumbbell press|dumbbell press with|incline dumbbell bench|hammer grip incline|decline smith press|smith machine decline press|decline press|chain press|anti-gravity|shoulder raise|reverse triceps bench', 'bench_press', set()),
    (r'shoulder press|military press|overhead press|dumbbell press|kettlebell press|seesaw press|see-saw|bradford press|para press|press behind|barbell press|seated press|kettlebell seated press', 'ohp', set()),
    # pulling
    (r'muscle up|kipping', 'muscle_up', set()), (r'rope climb|london bridge', 'rope_climb', set()),
    (r'pulldown|pull-down', 'pulldown', set()),
    (r'pull-up|pullup|pull up|\bchin|scapular', 'pullup', set()),
    (r'straight-arm|straight arm', 'straight_arm_pulldown', set()),
    (r'face pull|rope rear-delt row', 'face_pull', set()),
    (r'renegade', 'renegade_row', set()),
    (r'inverted row|suspended row|bodyweight mid row', 'row_inverted', set()),
    (r'kneeling.*row|kneeling high pulley', 'row_kneeling_cable', set()),
    (r'one-arm dumbbell row', 'row_one_bench', set()),
    (r'incline row|incline bench pull|lying t-bar|lying cambered|bench mid row|chest-supported', 'row_chest_supported', set()),
    (r'seated cable row|cable pulley row|cable rows|leverage high row|leverage iso row|seated row|elevated cable|low pulley row to neck|shotgun row', 'row_seated', set()),
    (r'upright row', 'upright_row', set()),
    (r'rear delt|reverse fly|back flyes|band pull apart|sled reverse|deltoid raise.*bent|bent over.*lateral|rear lateral|bent over low-pulley side lateral', 'rear_delt', set()),
    (r't-bar|long bar', 'row_bent', {'tbar'}),
    (r'\brow', 'row_bent', set()),
    (r'shrug', 'shrug', set()),
    # legs & hinge
    (r'leg press|calf press on the leg press', 'leg_press', set()), (r'calf press', 'calf_leg_press', set()),
    (r'hack squat', 'hack_squat_bb', set()), (r'lying machine squat|pendulum', 'hack_machine', set()),
    (r'leg extension', 'leg_ext', set()),
    (r'seated leg curl|seated band hamstring', 'leg_curl_seated', set()), (r'standing leg curl', 'leg_curl_standing', set()),
    (r'leg curl', 'leg_curl_lying', set()), (r'ball leg curl|hamstring slides', 'ball_leg_curl', set()),
    (r'donkey calf', 'calf_donkey', set()), (r'seated.*calf|calf.*seated', 'calf_seated', set()), (r'calf', 'calf_standing', set()),
    (r'natural glute ham|prone manual hamstring|floor glute-ham', 'kneeling_glute_ham', set()), (r'glute ham raise|glute-ham raise', 'back_ext', {'glute_ham'}),
    (r'reverse hyperextension', 'back_ext', {'reverse'}), (r'hyperextensions with no|superman', 'back_ext', {'no_bench'}),
    (r'hyperextension|back extension', 'back_ext', set()),
    (r'hip thrust', 'hip_thrust', set()),
    (r'glute bridge|hip lift|butt lift|hip raise|hip bridge|bridge(?!s)', 'hip_thrust', {'floor', 'bridge'}),
    (r'kickback|kick back', 'kickback', set()), (r'hip extension with band', 'kickback', {'standing'}),
    (r'abduct|adduct', 'hip_abduction', set()), (r'monster walk', 'monster_walk', set()), (r'hip flexion', 'hip_abduction', set()),
    (r'pull through', 'pull_through', set()),
    (r'good morning', 'good_morning', set()),
    (r'romanian|stiff[- ]leg|one-legged deadlift|stiff legs', 'rdl', set()),
    (r'rack pull|good morning off pins', 'rack_pull', set()),
    (r'deadlift|car deadlift|axle', 'deadlift', set()),
    (r'trap bar', 'deadlift', {'trap'}),
    (r'sissy', 'sissy', set()), (r'pistol|single-leg high box|one leg barbell squat', 'pistol', set()),
    (r'step-up|step up|step ups', 'step_up', set()),
    (r'lunge|split squat|bulgarian|side split', 'lunge', set()),
    (r'front squat|front barbell squat|frankenstein|front squats', 'front_rack', {'deep'}),
    (r'goblet', 'squat', {'goblet'}),
    (r'squat', 'squat', set()),
    # arms
    (r'pushdown|push down', 'pushdown', set()),
    (r'skull|lying.*triceps|lying.*tricep|decline.*triceps extension|decline ez bar triceps|triceps press to chin|lying triceps press|incline barbell triceps|cable incline triceps', 'skullcrusher', set()),
    (r'kickback', 'tri_kickback', set()), (r'bent-over.*triceps extension', 'tri_kickback', set()),
    (r'kneeling cable triceps', 'tri_kneeling_cable', set()),
    (r'triceps|tricep|chain handle extension', 'tri_overhead', set()),
    (r'preacher', 'preacher', set()), (r'concentration', 'concentration', set()), (r'spider curl|prone incline curl', 'spider_curl', set()),
    (r'lying cable curl|lying close-grip bar curl on high pulley', 'curl_lying_cable', set()),
    (r'high cable curl|overhead cable curl', 'curl_high_cable', set()),
    (r'lying high bench|lying supine dumbbell curl|lying against an incline', 'curl_lying_bench', {'supine'}),
    (r'incline.*curl|seated.*curl(?!.*wrist)', 'curl_seated', set()),
    (r'wrist curl|wrist rotation|finger curl|pronation|supination', 'wrist_curl', set()),
    (r'wrist roller', 'grip_hold', {'roller'}), (r'car drivers', 'grip_hold', {'car_drivers'}),
    (r'plate pinch|hand squeeze', 'grip_hold', set()),
    (r'curl', 'curl', set()),
    # shoulders
    (r'scaption', 'scaption', set()),
    (r'external rotation|internal rotation', 'rotation', set()),
    (r'front.*raise|raise.*over head|straight-arm front|front plate|straight raises', 'front_raise', set()),
    (r'lateral|side laterals|deltoid raise|dumbbell raise|lateral raise|single dumbbell raise', 'lateral_raise', set()),
    # core
    (r'cable crunch|rope crunch|cable seated crunch|ab crunch machine|cable reverse crunch|bosu ball cable crunch', 'cable_crunch', set()),
    (r'exercise ball crunch|weighted ball', 'ball_crunch', set()),
    (r'suspended fallout', 'rollout', set()),
    (r'suspended reverse', 'plank', set()),
    (r'exercise ball pull-in', 'ball_pull_in', set()),
    (r'rollout|ab roller|roller', 'rollout', set()),
    (r'hanging|knee hip raise|hanging pike', 'hanging_leg_raise', set()),
    (r'russian twist|cocoons|seated leg tucks', 'vsit_twist', set()),
    (r'jackknife|v-up', 'vup', set()),
    (r'leg pull-in|flat bench leg pull', 'leg_pull_in', set()),
    (r'leg raise|leg lift|flutter|scissor', 'leg_raise_lying', set()),
    (r'dead bug', 'dead_bug', set()), (r'heel touch', 'heel_touch', set()),
    (r'side bend', 'side_bend', set()), (r'wood chop|cable lift|judo flip', 'woodchop', set()),
    (r'pallof', 'pallof', set()),
    (r'side bridge|side plank|push up to side plank', 'plank', {'side'}),
    (r'mountain climber', 'plank', {'climber'}), (r'butt-ups', 'plank', {'pike'}),
    (r'plank|isometric', 'plank', set()),
    (r'sit-up|situp|sit up|otis', 'situp', set()),
    (r'reverse crunch|tuck crunch|bottoms up|decline reverse crunch', 'crunch', {'reverse'}),
    (r'cross-body crunch|oblique|elbow to knee|air bike|bicycle', 'crunch', {'cross'}),
    (r'crunch', 'crunch', set()),
    (r'neck', 'neck', set()),
    (r'chest squeeze|svend', 'chest_squeeze', set()),
]

def flags_of(name):
    n = name.lower()
    f = {k for k, rx in FLAGS if re.search(rx, n)}
    if 'hands overhead' in n: f.add('overhead')
    if 'feet elevated' in n or 'decline push' in n: f.add('feet_up')
    if 'with a twist' in n: f.add('twist')
    if 'drag curl' in n: f.add('drag')
    if 'lying face up' in n: f.add('up')
    if 'over head' in n or 'above head' in n: f.add('over_head')
    if 'plate' in n: f.add('plate')
    if 'harness' in n: f.add('harness')
    if 'knee' in n: f.add('knee')
    if 'weighted' in n: f.add('weighted')
    if 'straps' in n: f.add('straps')
    if 'pull apart' in n: f.add('pull_apart')
    if 'internal' in n: f.add('internal')
    if 'cable lift' in n: f.add('lift')
    if 'bent' in n and 'pullover' in n: f.add('bent')
    if 'adduct' in n: f.add('adduct')
    if 'side lunge' in n or 'side split' in n or 'lateral lunge' in n: f.add('side')
    if 'elevated' in n or 'bulgarian' in n: f.add('elevated')
    if 'trap bar' in n: f.add('trap')
    if 'leg' in n and 'raise' in n: f.add('legs_up')
    return f

def equip_of(x, name):
    n = name.lower()
    e = EQ.get(x.get('equipment') or '', 'other')
    if 'smith' in n: return 'smith'
    if 'kettlebell' in n: return 'kb'
    if 'dumbbell' in n and e not in ('db',): return 'db'
    if 'ez' in n and 'bar' in n: return 'ez'
    if 'medicine ball' in n: return 'mb'
    if 'plate' in n and e in ('other', 'body'): return 'plate'
    if 'band' in n and e in ('other', 'body', 'bb'): return 'band' if e != 'bb' else 'bb'
    if 'exercise ball' in n or 'physioball' in n: return 'ball'
    if 'cable' in n or 'pulley' in n: return 'cable'
    if 'barbell' in n and e != 'bb': return 'bb'
    if e == 'other' and re.search(r'bar|axle', n) and not re.search(r'pull-up|chin|bars|parallel', n): return 'other_bar'
    return e

def classify(name, x):
    n = name.lower().replace('_', ' ')
    for rx, t, extra in RULES:
        if re.search(rx, n):
            return t, equip_of(x, name), flags_of(n) | extra
    return None, equip_of(x, name), flags_of(n)

EXTRA_MAP = {  # the 29 extra machines in js/catalog.js
    'x_pendulum_squat': ('HAND', 'machine', set()), 'x_belt_squat': ('squat', 'other', {'belt'}), 'x_v_squat': ('hack_machine', 'machine', set()),
    'x_reverse_hack': ('hack_machine', 'machine', set()), 'x_horizontal_leg_press': ('leg_press', 'machine', set()),
    'x_single_leg_press': ('leg_press', 'machine', set()), 'x_bulgarian': ('lunge', 'db', {'elevated'}),
    'x_trap_bar_deadlift': ('deadlift', 'bb', {'trap'}), 'x_db_rdl': ('rdl', 'db', set()),
    'x_hip_thrust_machine': ('hip_thrust', 'machine', set()), 'x_smith_hip_thrust': ('hip_thrust', 'smith', set()),
    'x_glute_machine': ('kickback', 'machine', set()), 'x_back_ext_machine': ('back_ext', 'machine', set()),
    'x_chest_supported_row': ('row_chest_supported', 'machine', set()), 'x_seated_row_machine': ('row_seated', 'machine', set()),
    'x_plate_pulldown': ('pulldown', 'machine', set()), 'x_assisted_pullup': ('pullup', 'machine', {'band'}),
    'x_meadows_row': ('row_bent', 'bb', {'tbar', 'one'}), 'x_seal_row': ('row_chest_supported', 'bb', set()),
    'x_assisted_dip': ('dips', 'body', set()), 'x_seated_dip': ('dips', 'machine', set()),
    'x_triceps_machine': ('machine_press_overhead', 'machine', set()), 'x_biceps_machine': ('curl', 'machine', set()),
    'x_bayesian_curl': ('curl', 'cable', {'one'}), 'x_lateral_machine': ('lateral_raise', 'machine', set()),
    'x_cable_lateral': ('lateral_raise', 'cable', {'one'}), 'x_cable_y_raise': ('scaption', 'cable', set()),
    'x_landmine_press': ('landmine', 'bb', set()), 'x_dead_bug': ('dead_bug', 'body', set()),
}

def build():
    import os
    d = json.load(open(os.environ.get('FEDB_JSON', '/home/claude/fedb/exercises.json')))
    out = {}
    for x in d:
        if x['category'] == 'stretching': continue
        out[x['id']] = classify(x['name'], x) + (x['name'],)
    for k, v in EXTRA_MAP.items(): out[k] = v + (k,)
    return out

if __name__ == '__main__':
    import collections
    m = build()
    miss = [k for k, v in m.items() if v[0] is None]
    print(len(m), 'unmatched', len(miss)); print(miss)
    print(collections.Counter(v[0] for v in m.values()).most_common())
