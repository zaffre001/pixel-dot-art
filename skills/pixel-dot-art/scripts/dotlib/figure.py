"""Characters of the house style: fixed proportions, a simple face, hair built from strands.

    c = Canvas(96, 96)
    F = Figure(cx=50, ground=88, height=66)            # 2.4 heads, three-quarter view, looking left
    face(c, F, iris='#3fa2f0')
    haircut(c, F, '#ff9f3a', 'short')
"""
import math

from .paint import Hair, Matte, blob, ellipse, limb, lin, mix, mul, Shape, unit


class Figure:
    """Landmarks of a character in three-quarter side view (the default view).

    heads 2 - 2.5: a big head, wider than tall, pushed back so that torso, arms and legs line up in front of it.
    heads 3: the head is still big but its face is narrow, so nothing has to be pushed.
    Use p(forward, up) for the body and head(forward, down) inside the head, both in head heights:
    forward is the way the character looks, whatever side that is."""

    def __init__(self, cx, ground, height, heads=2.4, look='left'):
        self.f = -1 if look == 'left' else 1
        self.cx, self.ground, self.heads = cx, ground, heads
        self.h = h = height / heads
        k = min(1., max(0., (heads - 2.5) / .5))       # 0 up to 2.5 heads, 1 from 3 heads
        self.push = .07 * (1 - k)
        self.head_w = 1.10 - .22 * k
        self.leg = (.25 + .07 * min(1., max(0., heads - 2.))) * heads   # hip height
        self.neck = heads - .97
        self.shoulder = heads - 1.12
        self.body_w = .50 + .02 * k
        self.head_s = -self.push + .02
        self.head_y = heads - .5

    def p(self, s, up):
        return self.cx + self.f * s * self.h, self.ground - up * self.h

    def head(self, s, down):
        """point in the head, from its centre; s is scaled with the head's width"""
        return self.cx + self.f * (self.head_s + s * self.head_w) * self.h, self.ground - (self.head_y - down) * self.h

    def path(self, pts, inside='body'):
        fn = self.head if inside == 'head' else self.p
        return [(*fn(q[0], q[1]), *q[2:]) for q in pts]

    def limb(self, pts):
        return limb([(*self.p(s, u), w * self.h) for s, u, w in pts])

# ---- face ------------------------------------------------------------------
SKIN = '#ffd0a8'


def skin(color=SKIN):
    return Matte(color, warm=1.25, soft=True)


def eye(c, x, y, h, iris, lash='#4b2c3a', far=False, look='left'):
    """One big, quiet eye, centred on x, y. h = height with the lash.
    Few marks: lash, dark iris, lighter lower iris, one soft highlight in a pale iris tone (never pure white)."""
    h = max(4, round(h))
    w = max(3, round(h * .62) - (1 if far else 0))
    rows = []
    for j in range(h):
        r = ''
        for i in range(w):
            edge = i in (0, w - 1)
            ch = 'd'
            if j == 0:
                ch = '.' if edge else 'L'
            elif j == 1:
                ch = 'L'
            elif j == h - 1:
                ch = '.' if edge else 'i'
            elif j >= h - 3 and not edge:
                ch = 'i'
            if j in (2, 3) and i == 1:
                ch = 'h'
            r += ch
        rows.append(r + ('.' if j != 1 or far else 'L'))       # one lash flick at the outer corner
    x0 = round(x - w / 2)
    if look != 'left':
        rows = [r[::-1] for r in rows]
        x0 -= 1
    i = lin(iris)
    c.dots(x0, round(y - h / 2), rows, {'L': lash, 'd': mix(mul(i, (.40, .40, .44)), lin(lash), .30),
                                        'i': mix(i, lin(lash), .15), 'h': mix(i, (1, .97, .93), .62)})


def face(c, F, iris='#3fa2f0', lash='#4b2c3a', color=SKIN, mouth=True):
    """One simple shape: straight down the front, one turn to the chin. No cheekbone, no nose, no blush.
    The eyes take 30% of the head's height, lash included, and never more than a third."""
    h, look = F.h, 'left' if F.f < 0 else 'right'
    s = blob(F.path([(.30, -.40), (.44, -.16), (.455, .12), (.40, .30), (.24, .43), (.02, .44), (-.20, .34),
                     (-.32, .1), (-.3, -.3), (0, -.46)], 'head'))
    x0, y0 = F.head(.10, -.16)
    c.add(s.ball(x0, y0, 1.35 * F.head_w * h, 1.25 * h), skin(color), group='head', light=.12)
    e = min(.30 * h, 11)
    eye(c, *F.head(.115, .165), e, iris, lash, look=look)
    eye(c, *F.head(.375, .165), e, iris, lash, far=True, look=look)
    if mouth:
        x, y = F.head(.25, .37)
        c.dots(round(x) - 1, round(y), ['mm'], {'m': '#c9685c'})


def ear(c, F, color=SKIN, s=-.20):
    x, y = F.head(s, .16)
    c.add(ellipse(x, y, .08 * F.h, .11 * F.h, F.f * -18), skin(color), group='ear', cast=1)


# ---- hair ------------------------------------------------------------------
# A haircut is strands laid over the skull like shingles: each is one plane that starts at the crown,
# follows the head and ends at its layer's cutting line. Points are (forward, down, width) in the head.
CUTS = {
    'short': {
        'cap': [(.36, -.44), (.10, -.60), (-.22, -.58), (-.49, -.38), (-.58, -.06), (-.52, .22), (-.38, .42), (-.20, .42),
                (-.18, .0), (.10, -.16), (.44, -.18)],
        'back': [[(-.16, -.54, .20), (-.52, -.26, .30), (-.58, .10, .26), (-.62, .34, .05)],
                 [(-.14, -.54, .20), (-.46, -.18, .32), (-.50, .20, .26), (-.50, .48, .05)],
                 [(-.12, -.54, .20), (-.36, -.16, .32), (-.40, .22, .26), (-.34, .50, .05)]],
        'side': [[(-.04, -.56, .16), (-.28, -.32, .32), (-.42, -.02, .28), (-.50, .22, .05)],
                 [(-.02, -.56, .16), (-.16, -.30, .32), (-.27, -.04, .27), (-.33, .15, .05)],
                 [(-.01, -.56, .14), (-.04, -.30, .28), (-.09, -.02, .21), (-.06, .27, .05)]],
        'fringe': [[(-.02, -.56, .14), (.08, -.34, .30), (.08, -.10, .24), (.16, .06, .05)],
                   [(-.02, -.57, .14), (.20, -.40, .30), (.23, -.15, .25), (.32, .03, .05)],
                   [(-.04, -.58, .14), (.31, -.47, .26), (.42, -.20, .23), (.55, .02, .05)]],
    },
    'long': {
        'cap': [(.36, -.44), (.10, -.60), (-.22, -.58), (-.49, -.38), (-.58, -.06), (-.60, .4), (-.40, .6),
                (-.18, .4), (-.16, .0), (.10, -.16), (.44, -.18)],
        'back': [[(-.16, -.54, .20), (-.54, -.22, .32), (-.64, .34, .32), (-.80, .92, .06)],
                 [(-.14, -.54, .20), (-.46, -.18, .34), (-.54, .42, .34), (-.62, 1.10, .06)],
                 [(-.12, -.54, .20), (-.36, -.16, .34), (-.42, .42, .34), (-.42, 1.04, .06)]],
        'side': [[(-.04, -.56, .16), (-.28, -.30, .32), (-.40, .10, .30), (-.42, .62, .05)],
                 [(-.02, -.56, .16), (-.16, -.28, .32), (-.25, .08, .28), (-.24, .54, .05)],
                 [(-.01, -.56, .14), (-.04, -.28, .28), (-.09, .08, .20), (-.02, .50, .05)]],
        'fringe': [[(-.02, -.56, .14), (.08, -.34, .30), (.09, -.10, .24), (.13, .06, .05)],
                   [(-.02, -.57, .14), (.21, -.40, .30), (.25, -.13, .25), (.29, .05, .05)],
                   [(-.04, -.58, .14), (.32, -.46, .26), (.43, -.16, .21), (.47, .16, .05)]],
    },
}


def strand(F, pts, curl=1.7):
    """One lock as a plane with a lit side and a shaded side. It has no outline: locks are told apart by their
    planes. At the crown they melt into one mass, toward the tips they separate."""
    s = limb([(*F.head(a, b), w * F.h) for a, b, w in pts])
    x0, y0 = F.head(-.03, -.02)
    rx, ry = .72 * F.head_w * F.h, .68 * F.h
    cx, cy = F.head(*pts[0][:2])
    out = {}
    for (x, y), n in s.px.items():
        u, v = (x + .5 - x0) / rx, (y + .5 - y0) / ry
        r = math.hypot(u, v)
        if r > .95:
            u, v = u * .95 / r, v * .95 / r
        k = curl * min(1., max(0., math.hypot(x + .5 - cx, y + .5 - cy) / (.60 * F.h) - .22))
        out[x, y] = unit((u * .75 + k * n[0], v * .75 + k * .4 * n[1], math.sqrt(max(.05, 1 - u * u - v * v))))
    return Shape(out)


def haircut(c, F, color, cut='short', parts=('back', 'side', 'fringe')):
    """Call with parts=('back',) before the face or body and with the rest after it."""
    spec = CUTS[cut] if isinstance(cut, str) else cut
    m = Hair(color)
    for part in parts:
        if part == 'back':
            c.add(blob(F.path(spec['cap'], 'head')), m, group='cap', light=-.15, cast=0)
        for i, pts in enumerate(spec[part]):
            lift = {'back': .20, 'side': .10, 'fringe': .08}[part] + (.06 if i % 2 else -.04)
            c.add(strand(F, pts), m, group=part, cast=2, light=lift)
