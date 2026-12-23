"""The hero, placed dot by dot: no shapes, no computed light. Proportions, face and hair are those of the base character.

Each line is 'y x run run ...'; a run is a colour letter and how many dots of it follow, '.' is empty.
What makes it read: puffed sleeves over a narrow waist, elbows out and hands in, one foot forward, the coat blown to one
side, one shade per colour laid as large diagonal areas, and trims one dot wide.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts'))
from dotlib.paint import Canvas  # noqa: E402

COLORS = {
    'K': '#46379b',  # coat line
    'B': '#5fb2ff',  # coat
    'b': '#637bee',  # coat shade
    'W': '#fffdf8',  # linen
    'w': '#e9cfe4',  # linen shade
    'v': '#a27ba6',  # linen line
    'R': '#ff5c69',  # sash
    'r': '#d81f6e',  # sash shade
    'm': '#790754',  # sash line
    'G': '#ffde45',  # gold, hair highlight
    'g': '#ffb733',  # hair
    'L': '#f5a75c',  # leather
    'l': '#e77a1a',  # leather and hair shade
    'o': '#992d0b',  # leather and hair line
    'S': '#ffe6d3',  # skin
    's': '#f7a895',  # skin shade
    'p': '#a6464b',  # skin line
    'H': '#1176dc',
    'h': '#2fa0f5',
    'D': '#4a2430',
    'd': '#b84814',
    'E': '#c8605e',
    'e': '#fed96a',
}

COAT_TAIL = """
78 63 K4
79 63 b4 K3
80 63 b7 K2
81 63 b9 K2
82 63 b4 B4 b3 K2
83 63 b5 B5 b2 K2
84 63 b6 B5 b3 K
85 62 b8 B4 b2 G K
86 62 b9 B2 b G3 K
87 62 b9 G5 K
88 62 b6 G5 K3
89 62 b3 G5 K3
90 62 G4 K4
91 60 K6
"""

BODY = """
51 44 p s6 p
52 44 p s7 p
53 40 v W3 v s5 v W2 w2 v
54 39 v W5 v s3 v W3 w2 v
55 37 K2 v W5 v s v W4 w v K3
56 36 K B2 v W4 v R2 v W4 v B3 K2
57 35 K B4 v W3 m R2 m W3 v B5 K2
58 34 K B6 v2 W m R2 m W v2 G B6 K2
59 33 K B6 G v W2 m R2 m W2 v G B7 K2
60 32 K B7 G v W2 m R2 m W2 v G B6 b2 K2
61 32 K G2 B5 G v W2 m R2 m W2 v G B6 b2 G K
62 30 v W w2 G2 B4 G v W3 m2 W3 v G B5 b2 G3 K
63 29 v W3 w2 K2 B3 G v W8 v G B4 K G3 w3 v
64 28 v W5 w2 K B3 G v W7 w v G B3 b K w3 W4 v
65 28 v W5 w2 K B3 G v W6 w2 v G B3 b K w2 W6 v
66 27 v W6 w2 K B3 G v W6 w2 v G B3 b K w W7 v
67 27 v W6 w2 K2 B2 G v W5 w3 v G B3 b K w W8 v
68 27 v W5 w3 v K B2 G v W5 w3 v G B2 b2 K w W7 w v
69 27 v W5 w3 v . m18 K w W7 w2 v
70 28 v W4 w3 v . m R11 r6 m w W5 w4 v
71 28 v W2 w W w3 v . m R4 m R3 r m R3 r4 m w2 W3 w W w3 v
72 29 v W w W w3 v . m R4 m R3 r m R3 r4 m w2 W2 w W w3 v
73 30 v w5 v . m r4 m R2 r2 m r7 m v w2 W2 w3 v
74 31 v w3 v .2 m6 r4 m9 . v w5 v
75 30 K6 .2 K B3 m R3 m R3 m B4 b K . K7
76 29 K B5 K . K B3 m R3 m2 R3 r m B3 b K2 B5 b2 K
77 29 K G5 K2 B4 m R2 r m w m R3 r m B2 b2 K G7 K
78 30 K5 . K B3 m R3 r m w2 m R3 r m B3 b K8
79 29 p S4 s K B4 m R2 r m w3 m R3 r m B2 b p S5 s2 p
80 28 p S5 s K B4 m R2 r m w4 m R3 r m B b p S6 s2 p
81 28 p S5 K B4 m R2 r m W3 w2 m R3 r m b p S7 s2 p
82 28 p S s S3 K B4 m R2 r m W4 w2 m R3 r m p S3 s S3 s2 p
83 28 p S s S2 K B5 m R2 r m W4 w2 m R3 r m p S3 s S2 s2 p
84 29 p s S2 K B4 m R2 r m W5 w3 m R3 r m p S s S2 s2 p
85 29 p3 K B5 m R2 r m W6 w2 m R3 r m p2 s3 p2
86 32 K B5 m R r2 m W6 w2 m R3 r2 m p4 K
87 31 K G3 B3 m r3 m W6 w3 m R3 r m b5 K
88 31 K G6 B m r m K2 W5 w3 m R3 r m b3 G2 K
89 31 K4 G4 m G3 K W5 w3 m R2 r2 m G5 K
90 35 K4 G4 K W5 w3 m R r m r m G2 K4
91 37 v w K4 w2 W2 v w4 m3 w m2 K2 v
92 36 v w6 W3 w v w12 v
93 36 v W9 w v W10 w2 v
94 35 v W9 w2 v W9 w3 v
95 35 v W8 w2 v2 W7 w5 v
96 34 v W9 w2 v . v W7 w4 v
97 34 v W8 w3 v . v W7 w4 v
98 33 v W8 w3 v .2 v W6 w5 v
99 33 v W w W6 w3 v .2 v W6 w5 v
100 33 v W2 w W4 w4 v .2 v w W5 w5 v
101 33 v W3 w W2 w5 v .2 v W w W3 w6 v
102 34 v W3 w6 v .3 v W2 w W w6 v
103 35 v2 w6 v .4 v2 w8 v
104 34 o10 .5 v w7 v2
105 33 o L7 l3 o .3 o12
106 33 o L7 l3 o .2 o L8 l4 o
107 33 o G10 o .2 o L8 l4 o
108 34 o10 .3 o G12 o
109 35 o L5 l2 o .4 o12
110 35 o l2 G2 l3 o .5 o L6 l3 o
111 33 o2 L6 l2 o .5 o l3 G2 l4 o
112 30 o3 L7 l3 o .4 o2 L6 l3 o
113 28 o2 L10 l3 o .2 o2 L7 l4 o
114 27 o L11 l4 o3 L9 l4 o
115 26 o L11 l5 o L10 l5 o
116 26 o L10 l5 o L10 l6 o
117 26 o L8 l7 o L9 l8 o
118 26 o L6 l9 o L8 l9 o
119 27 o l14 o L6 l11 o
120 28 o15 L3 l14 o
121 42 o l17 o
122 43 o17
"""

HEAD = """
5 55 o4
6 53 o2 g4 o3
7 52 o g9 o
8 51 o g11 o
9 50 o g13 o
10 42 o8 g9 o2 g4 o
11 39 o3 g14 o3 .2 o4
12 37 o2 g15 l o2
13 35 o2 g10 l10 o
14 34 o g10 l13 o3
15 33 o g9 l14 e4 o2
16 31 o2 g10 l13 g e6 o
17 30 o g13 l9 g6 e5 o
18 29 o e3 g e g13 d2 g9 e6 o
19 28 o e7 g12 l2 g5 e2 g2 e7 o
20 27 o e8 g8 l2 g l2 g5 e4 g2 e6 o
21 27 o e6 g7 l5 d l g7 e3 g3 e4 g2 o
22 26 o e6 g6 l5 d2 l g8 e3 g4 e2 g3 o
23 26 o e5 g2 l3 d l5 d l2 g9 e3 g2 l g e3 g3 o
24 25 o g2 e3 g2 l2 d2 l4 g2 l2 g10 e2 g3 l g2 e2 g3 o
25 25 o g3 e2 g l2 d l4 g4 l2 g15 l2 g6 o
26 24 o g6 l3 d l o3 g4 l2 o g14 l2 g7 o
27 24 o g6 l2 d l o s3 o g5 o2 g13 l2 g7 o
28 24 o g5 l2 d l3 o s3 o g4 o s o g12 l2 g5 l2 o
29 24 o g5 l2 o l3 o s S3 o g3 o s2 o2 g10 l2 g5 l2 o
30 24 o g5 l d s o l2 o S5 o2 g2 o S2 s o g9 l2 g4 l d l o
31 24 o g4 l2 d s2 o l o s S5 s o2 s S3 s o2 g7 l2 g4 l2 d o
32 24 o g4 l2 d s3 o s2 S6 s3 S5 o3 g5 l2 g4 l2 o
33 24 o g4 l2 d s o3 s2 S12 o5 g5 l2 g5 l o
34 24 o g4 l2 d s S3 o2 S9 o3 S4 o g4 l2 o s p g3 l o
35 24 o g4 l2 d s S21 o g4 l2 o s p g3 l o
36 24 o g4 l2 d D6 S8 D7 S o g4 l2 o s2 p g2 l2 o
37 24 o g4 l2 d D W H4 S7 D2 H6 D o g4 l o s3 p g2 l2 o
38 25 o g3 l2 o D W H W H2 S8 H W H3 W2 D o g3 l2 o s3 p g3 l o
39 25 o g5 o2 W H4 S8 H4 h W2 D o g4 o s4 p l g2 l o
40 26 o g4 o S W H3 h S8 H3 h2 W2 S o g4 o s3 p l4 o
41 26 o g4 o S2 H h3 S9 H h3 W S2 o g3 o s4 p l4 o
42 27 o g l2 o S3 h2 S10 H h2 S4 o l3 o s3 p d l4 o
43 28 o l3 o S21 o l2 o s4 p l d l3 o
44 28 o l3 o S21 o l2 d s3 p l3 d l2 o
45 29 o l2 o p S5 E S2 E S11 d l d l p3 d l3 d2 l o
46 30 o l o . p S5 E2 S11 p d l d l3 d l4 d l d o
47 31 o .3 p S16 p o l d l4 d l4 d l2 o
48 36 p2 S12 p2 . o l6 d l3 o l3 o
49 38 p2 S8 p2 .4 o l5 d l3 o2 l2 o
50 40 p8 .6 o l5 o l3 o . o2
51 55 o l3 o . o l2 o
52 56 o l2 o .2 o2
53 56 o l2 o
54 57 o2
"""


def draw(bg=None):
    c = Canvas(96, 128, bg=bg)
    for part in (COAT_TAIL, BODY, HEAD):
        c.runs(part, COLORS)
    return c


if __name__ == '__main__':
    print(draw().save('hero_dots', sys.argv[1] if len(sys.argv) > 1 else 'out'))
