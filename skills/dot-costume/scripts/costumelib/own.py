"""A body of your own: numbers of a 3D figure in, a body picture with its joints out."""
import json
import os

from . import body as B, scene

SKIN = {'skin': '#f7c8a8', 'body': '#a9a8b4', 'lash': '#4b4058', 'iris': '#c4557a', 'white': '#f1ecf6', 'brow': '#8a6f7c', 'blush': '#f39a9a'}
OF = {'head': 'head', 'neck': 'neck', 'shoulder': 'sh', 'elbow': 'el', 'wrist': 'wr', 'hand': 'ha', 'hip': 'hi', 'knee': 'kn', 'ankle': 'an'}


def one(v):
    return json.dumps(v, ensure_ascii=False)


def text(sk):
    """The skeleton as JSON that a person can read: joints a few to a line, trunk rows one to a line."""
    def few(d, n, pad):
        it = list(d.items())
        return ',\n'.join(pad + ', '.join(f'{one(a)}: {one(q)}' for a, q in it[i:i + n]) for i in range(0, len(it), n))
    out = []
    for k, v in sk.items():
        if k == 'joints':
            out.append('  "joints": {\n' + few(v, 5, '    ') + '\n  }')
        elif k == 'face':
            out.append('  "face": [\n' + ',\n'.join('    ' + one(r) for r in v) + '\n  ]')
        elif k == 'turns':
            out.append('  "turns": {\n' + ',\n'.join(f'    {one(a)}: [\n' + ',\n'.join('      ' + one(r) for r in v[a]) + '\n    ]' for a in v) + '\n  }')
        elif k == 'figure':
            f = []
            for a, q in v.items():
                f.append('    "joints": {\n' + few(q, 4, '      ') + '\n    }' if a == 'joints' else
                         '    "trunk": [\n' + ',\n'.join('      ' + one(r) for r in q) + '\n    ]' if a == 'trunk' else f'    {one(a)}: {one(q)}')
            out.append('  "figure": {\n' + ',\n'.join(f) + '\n  }')
        else:
            out.append(f'  {one(k)}: {one(v)}')
    return '{\n' + ',\n'.join(out) + '\n}\n'


def make(name, sk, folder):
    """Draw the figure itself, one dot a unit, and read its joints back from the picture."""
    fig = sk['figure']
    looks = scene.looks_of({'materials': SKIN})
    turns = {int(a): rows for a, rows in sk.get('turns', {}).items()}        # faces of a head that looks away, by degrees
    files, marks = scene.shoot(fig, looks, None, [scene.job('own', doll='body')] + [scene.job(f'own{a}', {'look': a}, doll='body') for a in turns])
    tones = {scene.rgb(h): i for i, h in enumerate(looks['']['skin'])}

    def drawn(file, face):                  # calmer light on the head, then the face dot by dot
        dots = scene.read(file)
        lit = {p for p, c in dots.items() if tones.get(c) == 4 and p[1] < marks['own']['joints']['neck'][1]}
        for x, y in lit:
            if any((x + i, y + j) not in lit for i in range(-3, 4) for j in range(-3, 4) if abs(i) + abs(j) <= 3):
                dots[x, y] = scene.rgb(looks['']['skin'][3])
        for material, tone, *places in face:
            for x, y in places:
                dots[x, y] = scene.rgb(looks[''][material][tone])
        return dots

    dots = drawn(files['own'], sk.get('face', []))
    P = marks['own']['joints']
    J = {'head': P['head'], 'neck': P['neck']}
    J['chin'] = [P['head'][0] + 3, P['head'][1] + 7.5]
    J['waist'] = [(P['neck'][0] + P['pelvis'][0]) / 2, (P['neck'][1] + P['pelvis'][1]) / 2 + 3]
    J['crotch'] = [P['pelvis'][0], P['pelvis'][1] + 3]
    for s in 'LR':
        for j in ('shoulder', 'elbow', 'wrist', 'hand', 'hip', 'knee', 'ankle'):
            J[f'{j}_{s.lower()}'] = P[OF[j] + s]
        d = fig['toe'][s]
        ax, ay = P['an' + s]
        J['toe_' + s.lower()] = [ax + 8.5 * (d[0] + d[2]) * 0.707, ay + 5 + 2.2 * (d[2] - d[0])]
    joints = {k: [round(v[0]), round(v[1])] for k, v in J.items()}
    b, skin, also = B.Body(name, dots, {**sk, 'joints': joints, 'also': {}}), {scene.rgb(h) for h in looks['']['skin']}, {}
    for s in 'lr':                          # the end of the arm and a thigh beside the hand are no hand: the picture tells them apart by color
        for p in sorted(b.of('hand_' + s)):
            if tuple(dots[p][:3]) not in skin:
                also.setdefault(('arm_' if p[1] <= joints['wrist_' + s][1] else 'leg_') + s, []).append(list(p))
    out = {'title': sk.get('title', name), 'dots': len(dots), 'front': sk.get('front', []), 'behind': sk.get('behind', []),
           'joints': joints, 'also': also, 'face': sk.get('face', []), **({'turns': sk['turns']} if turns else {}), 'figure': fig}
    os.makedirs(folder, exist_ok=True)
    B.save_picture(dots, os.path.join(folder, name + '.png'))
    for a, face in turns.items():
        head = {p: c for p, c in drawn(files[f'own{a}'], face).items() if p[1] <= joints['chin'][1] or b._region(p) in ('head', 'neck')}
        B.save_picture(head, os.path.join(folder, f'{name}_look{a}.png'))
    with open(os.path.join(folder, name + '.json'), 'w', encoding='utf-8') as f:
        f.write(text(out))
    return out
