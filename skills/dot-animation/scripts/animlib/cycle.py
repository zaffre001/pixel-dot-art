"""Ready-made motions. Each returns a motion: frames with a time and a pose in whole dots, to be edited by hand after."""

# one leg over a walk of eight frames: on the floor for five, in the air for three
STEPS = ('닿기', '딛기', '지나기', '오르기', '밀기', '들기', '넘기기', '뻗기')
AIR = (4, 3, 2)
TILT = (-0.25, 0, 0, 0, 0.5, 0.6, 0.25, -0.2)


def walk(body, speed=4, ms=100, bob=1, arms=3, gap=6, held=(0, 0)):
    """speed: dots the ground moves in a frame. The foot on the floor goes back by exactly that, so it never slides.
    gap: rows between the two soles; held: where the end of the thing in the hand points, away from the drawing."""
    J = body.joints
    x = [2 * speed, speed, 0, -speed, -2 * speed, -2 * speed + 1, 1, 2 * speed + 1]
    rise = (0, bob, 0, -bob)
    mid = J['neck'][0]
    near, far = ('l', 'r') if sole(body, 'l') >= sole(body, 'r') else ('r', 'l')
    apart = sole(body, near) - sole(body, far)
    gap = min(gap, apart)
    down = {near: -((apart - gap) // 3), far: (apart - gap) - (apart - gap) // 3}
    home = {near: mid - 1 - J['ankle_' + near][0], far: mid - J['ankle_' + far][0]}
    flat = {s: 0.6 if height(body, s) > 6 else 1.0 for s in 'lr'}   # a foot drawn pointing at the viewer tilts less
    frames = []
    for f in range(8):
        pose, tilt = {'pelvis': [0, rise[f % 4]]}, {}
        for s, n in ((near, f), (far, (f + 4) % 8)):
            pose['foot_' + s] = [home[s] + x[n], down[s] - (AIR[n - 5] if n > 4 else 0)] + ([4] if s == far else [])      # the far leg comes a little nearer
            tilt[s] = round(TILT[n] * flat[s], 2)
        swing = [-1, -0.67, 0, 0.67, 1, 0.67, 0, -0.67]                 # the arm goes against the leg of its side
        pose['hand_' + near] = [round(arms * swing[f]), 0]
        pose['hand_' + far] = [round(-arms * 0.67 * swing[f]), 0]
        v = rise[f % 4] - rise[(f - 1) % 4]                             # cloth and hair arrive one frame later
        pose['drag'] = {'skirt': [-1, -v], 'hair': [-1, -v], 'wing': [-1, -2 * v]}
        if any(held):
            pose['weapon'] = [held[0] + round(arms * swing[(f - 1) % 8]), held[1]]
        frames.append({'name': STEPS[f] if f < 4 else STEPS[f - 4], 'ms': ms, 'pose': pose, 'tilt': [tilt['l'], tilt['r']],
                       'floor': [s for s, n in ((near, f), (far, (f + 4) % 8)) if n < 5]})
    return {'name': 'walk', 'title': '걷기', 'body': body.name, 'loop': True, 'speed': speed, 'order': far + near, 'frames': frames}


def idle(body, down=1, hold=280, move=140, chest=False):
    """Breathing in place: two poses held, two short frames between them in which cloth and hair catch up.
    chest: only the chest sinks. Hips and legs keep every dot; on long bare or trousered legs the knees would buckle."""
    frames = []
    for name, y, v, ms in (('들숨', 0, 0, hold), ('내려앉기', down, down, move), ('날숨', down, 0, hold), ('올라오기', 0, -down, move)):
        frames.append({'name': name, 'ms': ms, 'pose': {'pelvis': [0, y], 'foot_l': [0, 0], 'foot_r': [0, 0], 'drag': {'skirt': [0, -v], 'hair': [0, -v], 'wing': [0, -2 * v]}, 'weapon': [0, -y]},      # a cane keeps its tip on the floor
                       'tilt': [0, 0], 'floor': ['l', 'r']})
        if chest:
            p = frames[-1]['pose']
            p.update({'pelvis': [0, 0], 'chest': [0, y], 'hand_l': [0, y], 'hand_r': [0, y]})
    near = 'l' if sole(body, 'l') >= sole(body, 'r') else 'r'
    return {'name': 'idle', 'title': '대기', 'body': body.name, 'loop': True, 'speed': 0, 'order': 'rl' if near == 'l' else 'lr', 'frames': frames}


def sole(body, side):
    return max(y for _, y in body.of('foot_' + side))


def height(body, side):
    ys = [y for _, y in body.of('foot_' + side)]
    return max(ys) - min(ys)


MOTIONS = {'idle': idle, 'walk': walk}
