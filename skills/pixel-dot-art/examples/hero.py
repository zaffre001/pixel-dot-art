"""The base character of the house style: three heads tall, three-quarter view, facing left.

Order of work: what is behind first (scarf tail, back hair, far arm), then legs, clothes, near arm, head, front hair.
Clothes are flat shapes whose folds run diagonally; density comes from trims, straps and hems one or two dots wide.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts'))
from dotlib.figure import brows, eyes, strand  # noqa: E402
from dotlib.paint import Canvas, Mat, Skin, blob, ellipse, limb, poly, rect  # noqa: E402


def draw(mood='firm', bg=None):
    c = Canvas(96, 128, bg=bg)
    H=Mat("#ffa336",gloss=.5);Sk=Skin();Gr=Mat("#43c66e",contrast=.9);Cr=Mat("#fff3dc",contrast=.8);Go=Mat("#ffcb45",contrast=1.4,gloss=.9)
    Re=Mat("#f4474e",contrast=.9,gloss=.4,shift=.6);Bl=Mat("#5f86ec",contrast=.9);Br=Mat("#b8703e",gloss=.6);Dk=Mat("#7a4030")
    B=lambda *p:blob(list(p));F=(0,0)
    # scarf tail, blown back
    c.add(B((52,54),(61,51),(70,55),(79,51),(87,53,0),(83,57),(87,62,0),(77,62),(67,64),(56,60)).flat().fold([(56,57),(66,60.5),(78,58),(84,58)],.42,4),Re,group="tail")
    c.add(limb([(77,51,1.6),(79,57,1.6),(77.5,63,1.6)])&B((52,54),(61,51),(70,55),(79,51),(87,53,0),(83,57),(87,62,0),(77,62),(67,64),(56,60)),Go,group="tail",line=False,cast=0)
    # back of the hair, in the shade
    for p in([(57,28,12),(62.5,38,10),(65,45,6),(68,50,1)],[(55,30,13),(60.5,43,9),(63,52,1)],[(54,34,12),(57,46,7),(58,54,1)]):
        c.add(strand(p,root=.40,shine=.42,tip=.24,at=.3),H,group=("b",p[0][0]),part="hair")
    c.add(ellipse(46.8,28,19.2,17).flat(),H,group=("h",0),part="hair",light=-.05)
    # far arm
    c.add(B((39,56),(35.5,60),(32,68),(28.5,78),(33,81),(38.6,80),(41,72),(42,62)).flat().fold([(38,60),(37,70),(37,81)],.42,4).fold([(33.4,70),(33,75),(31.5,80)],.22),Gr,group="farm")
    c.add(limb([(28.4,77.6,3.6),(33,80.4,4),(38.6,79.4,3.6)]).tube(),Cr,group="fcuff",cast=2)
    c.add(B((30,81),(29,84),(29.8,87.6),(32.6,89.6),(36,88),(37,82)).flat().fold([(37,83),(35,90)],.4,3),Sk,group="fhand")
    c.add(limb([(32,85.4,1),(31.6,88,1)]),Sk,group="fhand",line=False,cast=0,light=-.36)
    # legs
    for d,g,u in((0,"f",-2.4),(10.5,"n",0)):
        l=-.10 if d==0 else 0
        B=lambda *q,u=u:blob([(a[0],a[1]+(u if a[1]>90 else 0),*a[2:]) for a in q])
        c.add(B((38+d,82,0),(37.5+d,95),(36+d,110,0),(47.5+d,110,0),(48+d,96),(50+d,82,0)).flat().fold([(50+d,85),(45+d,94),(43+d,109)],.50,5),Bl,group=g+"leg",light=l)
        c.add(B((37+d,108,0),(35.5+d,113),(29+d,115),(26.5+d,119),(28+d,122.5,0),(46+d,122.5,0),(47.6+d,118),(47+d,108,0)).puff(5).fold([(35+d,113.5+u),(40+d,116+u),(46+d,114+u)],.3),Br,group=g+"boot",light=l+.04)
        c.add(limb([(28+d,121.6+u,1.7),(46.5+d,121.6+u,1.7)]),Dk,group=g+"boot",line=False,cast=0)
        c.add(B((35+d,105.5),(41+d,107.5),(48.6+d,105.5),(49+d,109.5),(41+d,112),(34.5+d,109.5)).puff(),Cr,group=g+"cuff",light=l,cast=2)
    B=lambda *p:blob(list(p))
    # tunic: narrow shoulders, waist, flared hem
    sk=B((40,70,0),(55,70,0),(60,78),(64,87,0),(56,89.5),(48,87.5),(40,89.5),(31,86,0),(36,77))
    c.add(sk.flat(*F).fold([(43,72),(39,80),(37,90)],.42,4.5).fold([(52,72),(56,80),(58,90)],.45,5).fold([(47.5,73),(48,81),(47,89)],.32,3.4),Gr,group="skirt")
    c.add((sk&limb([(31,84.6,2.8),(40,87.6,2.8),(48,85.8,2.8),(56,87.6,2.8),(64,85.2,2.8)])).flat(-.1,-.2),Go,group="skirt",line=False,cast=0)
    to=B((41,52),(38,56),(39,63),(40,71,0),(55,71,0),(56,63),(57,56),(54,52))
    c.add(to.flat(*F).fold([(51,58),(48,65),(46,71)],.3,3.4).fold([(55,60),(53,66),(54,71)],.35,4),Gr,group="top")
    c.add((to&limb([(43.5,53,2.2),(43,62,2.2),(44,71,2.2)])),Cr,group="top",line=False,cast=0)
    c.add(limb([(39.5,70.6,4.6),(47,72.2,4.6),(55.5,70.6,4.6)]).tube(),Br,group="belt",cast=2)
    c.add(poly([(42,70.2),(47.4,70.6),(47,75),(41.6,74.6)]).flat(-.2,-.2),Go,group="buckle",cast=0);c.dots(44,72,["kk"],{"k":"#8a4c24"})
    st=limb([(56,57,3),(48,64,3),(39.5,70.5,3)]);c.add(st.flat()&to,Br,group="strap",cast=2,light=.03)
    c.add(B((36,72),(43,73.5),(44.5,81),(39,83),(34,80)).puff(3),Mat("#dc9a58"),group="pouch",cast=2,light=.06);c.add(limb([(35,75.6,1.2),(39,78.4,1.4),(44,76.2,1.2)]),Dk,group="pouch",line=False,cast=0);c.dots(39,77,["yy","yy"],{"y":"#ffd968"})
    for x,y in((46,83.6),(50,83.6)):c.dots(x,round(y)-1,["c","c"],{"c":"#d9f7c8"})
    # near arm: the sleeve opens toward the wrist
    c.add(B((52.5,55),(56.5,54),(60.5,60),(64,68),(66.4,78),(61,82),(53.6,79.5),(54,70),(52.5,62)).flat().fold([(60.5,60),(62,69),(61,81)],.45,4.6).fold([(55,64),(58,69),(56,79)],.26,2.6),Gr,group="narm",cast=4)
    c.add(limb([(54,76.6,1.4),(60,79,1.4),(65.6,75.4,1.4)]),Go,group="narm",line=False,cast=0,light=.2)
    c.add(limb([(53.4,79.4,4),(60,82,4.4),(66.6,78,4)]).tube(),Cr,group="ncuff",cast=2)
    c.add(B((55.6,83),(54.8,86.5),(56.4,90.2),(59.6,92),(63.4,89.6),(64.4,82.5)).flat().fold([(65,84),(62,92)],.45,3.4),Sk,group="nhand")
    c.add(limb([(58.2,86,1),(58,89.6,1)]),Sk,group="nhand",line=False,cast=0,light=-.36);c.add(limb([(60.8,88,1),(60.6,90.6,1)]),Sk,group="nhand",line=False,cast=0,light=-.30)
    # neck, head
    c.add(rect(43,48,9,6).tube(),Sk,group="neck",light=-.22)
    fc=B((33,24),(31.6,34),(32,41),(35,46.5),(41,50),(47,50),(53,46.5),(57,40),(58,30),(54,20),(42,18))
    c.add(fc.flat(-.1,-.1).fold([(59,34),(56,44),(47,51)],.34,6),Sk,group="face",cast=2)
    c.add(B((38,52),(44,53.4),(54,50),(58,53),(57.4,57.6),(49,60.5),(41,59.5),(37,56)).flat().fold([(39,55),(47,58.5),(58,54)],.42,4),Re,group="scarf",cast=3)
    eyes(c,32,36,"#3f93e0");brows(c, 33, 33, "#ffa336", mood);c.dots(39,45,["m..m",".mm."],{"m":"#c4706c"})
    # strand over strand: sides, far side, fringe. Root at the dark crown, light band, deeper tips.
    A=lambda *p,**k:c.add(strand(list(p),**k),H,group=("h",p[-1]),part="hair",cast=2)
    A((50,15,3),(54,9.6,5),(60,8.6,3.6),(65,11,1),root=.46,shine=.78)
    for q in([(54,18,6),(61,20,8),(65.5,26,6),(68.5,31,1)],[(54,19,8),(61,26,9.5),(65,34,6),(68.5,39,1)],[(54,20,9),(60.5,29,9),(64.5,38,6),(67.5,45,1)]):A(*q)
    c.add(B((57,36),(60,33.5),(63.5,35.5),(63.5,40.5),(60,45),(57,43)).puff(),Sk,group="ear",light=.24)
    c.add(limb([(60.6,36.6,1.6),(61.4,39.4,1.6),(59.6,42,1.4)]),Sk,group="ear",line=False,light=-.06,cast=0)
    for q in([(53,19,8),(57.5,27,9),(58,36,5.5),(55.5,46,1)],[(52,18,8),(55.4,23,9),(57.4,28,5),(60,34,1)],[(49,18,8),(48.6,22.6,9),(50,26.4,5.4),(54,31.6,1)],
             [(46,18,8),(41.6,22,9),(41.6,25.4,5.6),(45.4,31,1)],[(44,18,8),(37,21.5,9),(33,25.4,5),(36,31.4,1)],[(42,18,6),(34,20.5,8),(28.8,27.5,7),(28,37,5.4),(32,47,1)]):A(*q)
    # the crown: a small dark oval where all strands start
    c.add(ellipse(50,15.6,7,2.5,-6).flat(),H,group=("h",0),part="hair",line=False,cast=0,light=-.26)
    return c


if __name__ == '__main__':
    print(draw().save('hero', sys.argv[1] if len(sys.argv) > 1 else 'out'))
