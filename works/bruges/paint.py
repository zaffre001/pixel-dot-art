"""An afternoon in Bruges: 464 x 261 dots, a loop of 96 pictures: the camera goes a little to the right, to the left and back while the water turns round three times.
Staged in planes like the screen of a metroidvania: a dark frame at the edges (pier, lantern, reeds, tree), the people against the light with the strongest
contrast and their heads before the pale sky, the town behind without its light tones. Every plane is a picture of its own and is painted once; the camera
moves it by whole dots, the near ones far, the belfry hardly, the sky not at all. Painted on the block-out in canal.js / people.js by the skill's
references/coloring.md: every material in the five tones of its own ramp, shade first, planes with clean edges, no dither, no lone dot. Needs numpy and Pillow, unlike the skill itself.

    python3 ../../skills/pixel-dot-art/scripts/dot.py model canal.js --out /tmp/clay      after a change of the model (writes canal.ref)
    python3 paint.py                                                                       writes bruges.png and bruges.gif here, three screen dots to a dot
    python3 paint.py still                                                                 the camera stands: 32 pictures. Writes over the same two files
    python3 paint.py front                                                                 the people lit from the front; the same, and goes together with `still`
"""
import math, os, sys, time; import numpy as np; from PIL import Image
HERE=os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode=True; sys.path.insert(0,os.path.join(HERE,'..','..','skills','pixel-dot-art','scripts'))
from dotlib import ramps; from dotlib.color import oklch_to_rgb; from dotlib.model import Reference
W,H=528,270; U=352/W; LEFT=-176; CROP=40; EYE,FAR=94.,460.; HOR=H-(EYE+12)/U; TO_SUN=np.array([-.80,.46,.38]); TO_SUN/=np.linalg.norm(TO_SUN); BEHIND=np.array([-.36,.36,-.86]); BEHIND/=np.linalg.norm(BEHIND)     # the far side is lit from the front, what stands on the bank from behind
XX,YY=np.meshgrid(np.arange(W),np.arange(H)); SX=LEFT+(XX+.5)*U; SY=-12+(H-YY-.5)*U; _T=np.random.default_rng(7).random((256,256))
# ---- what the block-out tells about every dot ----
def vn(x,y):
    i,j=np.floor(x).astype(int),np.floor(y).astype(int); f,g=x-i,y-j; f=f*f*(3-2*f); g=g*g*(3-2*g); t=lambda a,b:_T[a&255,b&255]
    return (t(i,j)*(1-f)+t(i+1,j)*f)*(1-g)+(t(i,j+1)*(1-f)+t(i+1,j+1)*f)*g
def fbm(x,y,o=4): return sum(vn(x*2.03**k+17*k,y*2.03**k+9*k)*.5**(k+1) for k in range(o))/(1-.5**o)
def blur(a,r):
    k=np.exp(-np.arange(-2*r,2*r+1)**2/(2*r*r)); k/=k.sum(); p=np.pad(a,2*r,mode='edge'); p=np.apply_along_axis(lambda v:np.convolve(v,k,'valid'),0,p); return np.apply_along_axis(lambda v:np.convolve(v,k,'valid'),1,p)
class View:
    def __init__(s,name,lo=None,flip=False):
        v=Reference(os.path.join(HERE,'canal'))[name]; s.name,s.v=name,v; s.part=np.full((H,W),-1); s.n=np.zeros((H,W,3)); s.near=np.full((H,W),-1e4); s.fold=np.zeros((H,W)); s.names=list(v.px); s.mats=dict((p[0],p[1]) for p in v.info)
        for k,p in enumerate(s.names):
            for (x,y),(n,z,f) in v.px[p].items():
                if flip: y=H-1-y; n=(n[0],-n[1],n[2])
                s.part[y,x]=k; s.n[y,x]=(n[0],-n[1],n[2]); s.near[y,x]=z; s.fold[y,x]=f
        s.on=s.part>=0; s.flip=flip
        if lo is None: w=s.part==s.names.index('water'); lo=np.median((-FAR*EYE/np.maximum(EYE-SY,1)-s.near)[w])
        s.lo=lo; dist=np.where(s.on,-(s.near+lo),2400.); s.dist=dist; k=dist/FAR; s.X=SX*k
        s.Y=(-(EYE-SY)*k+EYE) if not flip else None
        if flip: yy=-12+(YY+.5)*U; s.Y=-(EYE-(EYE-yy)*k)          # the real height of what the water mirrors
        s.Z=FAR-dist
    def where(s,*w): return np.isin(s.part,[k for k,n in enumerate(s.names) if any(n==q or n.startswith(q+'*') or (q.endswith('*') and n.startswith(q[:-1])) or n.endswith('/'+q) for q in w)])
    def of(s,*m): return np.isin(s.part,[k for k,n in enumerate(s.names) if s.mats[n] in m])
def shadow(v,to=TO_SUN,own=None,steps=90,reach=150,by=None,theirs=None):
    """walk from every dot toward the sun and see whether something stands in the way (own: what a dot belongs to; its own body does not count)
    by: the view whose things throw the shade, the whole scene for a picture of one plane; theirs: `own` of that view"""
    b=by or v; theirs=own if theirs is None else theirs; hit=np.zeros((H,W)); top=np.where(b.on,b.dist,9e3); fat=np.where(b.of('FOLIAGE'),46.,np.where(b.of('BARK'),14.,np.where(b.of('ROSE','CREAM','BRICK','OCHRE','TOWER','STONE'),30.,13.))); up=1
    for i in range(1,steps+1):
        t=1.6+reach*(i/steps)**1.5; x,y,z=v.X+to[0]*t,v.Y+to[1]*t,v.Z+to[2]*t; k=FAR/np.maximum(FAR-z,60); px=np.round((x*k-LEFT)/U-.5).astype(int)
        sy=EYE-(EYE-(y if not v.flip else -y))*k if not v.flip else EYE-(EYE+y)*k; py=np.round(H-(sy+12)/U-.5).astype(int)
        if v.flip: py=H-1-py
        ok=(px>=0)&(px<W)&(py>=0)&(py<H); d=np.where(ok,top[np.clip(py,0,H-1),np.clip(px,0,W-1)],9e3); fa=fat[np.clip(py,0,H-1),np.clip(px,0,W-1)]; q=(FAR-z)-d; hit=np.maximum(hit,((q>1.2)&(q<fa if own is None else q<fa+9)&(True if own is None else theirs[np.clip(py,0,H-1),np.clip(px,0,W-1)]!=own))*1.)
    return hit
def hollow(v):
    z=np.where(v.on,v.near,-60.); o=np.zeros((H,W))
    for r,w in ((1,.22),(3,.34),(7,.42)):
        a=0
        for i in range(12): c,s_=math.cos(i*.5236)*r,math.sin(i*.5236)*r; q=np.roll(z,(round(s_),round(c)),(0,1)); a=a+np.clip((q-z)/(r*1.3),0,1)*((q-z)<r*9)
        o+=w*a/12
    return np.clip(o,0,1)
def pools(X,Z,edge=-24):
    """the shade that trees outside the picture and the row on the bank throw on the grass"""
    n=fbm(X*.045+3,Z*.09,3); front=1/(1+np.exp(-(Z-edge+(n-.5)*(70 if edge<0 else 34)+ (X-60)*.05)/4)); s=front
    for cx,cz,rx,rz in ((214,-196,98,26),(236,-306,96,26),(250,-430,130,24)): s=np.maximum(s,1/(1+np.exp((np.hypot((X-cx)/rx,(Z-cz)/rz)-1+(n-.5)*.9).clip(-9,9)/.07)))
    fleck=np.clip((fbm(X*.10,Z*.21,3)-.56)*9,0,1)*np.clip(1-abs(Z-10)/110,0,1); return np.clip(s-fleck*.85,0,1)
# ---- colours and tones ----
LOW,DEEP,SHADE,BASE,LIGHT,BRIGHT=range(6); SUN2=np.array([-.80,-.60]); SUN2/=np.linalg.norm(SUN2); RIM2=np.array([-.707,-.707]); BACKLIT='front' not in sys.argv
MID={'ROSE':(.68,.10,36),'CREAM':(.86,.055,86),'BRICK':(.55,.125,36),'OCHRE':(.76,.115,78),'LIME':(.88,.03,88),'PANE':(.40,.045,262),'TILE':(.58,.13,42),'STONE':(.70,.035,78),'TOWER':(.76,.06,78),'FOLIAGE':(.55,.12,130),'LEAVES':(.46,.105,134),'BARK':(.40,.04,48),
 'GRASS':(.70,.145,121),'EARTH':(.50,.055,76),'PLUM':(.42,.13,345),'CORAL':(.67,.15,36),'PARASOL':(.68,.195,43),'NIGHT':(.36,.12,288),'ROBE':(.72,.085,308),'COAT':(.27,.03,275),'GREY':(.55,.025,290),'LINEN':(.90,.025,88),'BLUE':(.52,.13,254),'STRAW':(.82,.105,88),'RED':(.52,.19,27),
 'SWAN':(.93,.015,95),'ORANGE':(.68,.18,48),'BOOT':(.33,.045,42),'WOOD':(.50,.09,58),'SKIN':(.80,.085,58),'HAIR':(.34,.055,45),'AUBURN':(.45,.115,40),'DOG':(.33,.045,45),'WATER':(.5,.05,230)}
AFTERNOON=ramps.Path([(.15,285,.075),(.45,278,.06),(.66,200,.005),(.80,92,.055),(1.,92,.05)],pull=(.0,.22,.40))      # darks lean to blue-violet, lights to yellow; the middle keeps its own hue
def ramp(m):
    L,C,h=MID[m]; t=ramps.tones_of(L,C,h); hold=.4 if m in('SKIN','HAIR','AUBURN') else 1.; low=ramps.tones_of(*t[1])
    if m in('GRASS','FOLIAGE','LEAVES'):                                      # leaves and grass let the sun through: the light tones turn to yellow and stay strong
        out=[oklch_to_rgb(*AFTERNOON.lead(low,1.)[0])]+[oklch_to_rgb(*q) for q in AFTERNOON.lead(t,.8)[:2]]; return out+[oklch_to_rgb(L,C,h),oklch_to_rgb(t[3][0]-.01,C*1.12,h-9),oklch_to_rgb(t[4][0]-.02,C*1.02,h-16)]
    if m in('LINEN','SWAN') and BACKLIT: return [oklch_to_rgb(.48,.045,285),oklch_to_rgb(.63,.036,288),oklch_to_rgb(.76,.026,292)]+[oklch_to_rgb(*q) for q in AFTERNOON.lead(t,hold)[2:]]
    return [oklch_to_rgb(*AFTERNOON.lead(low,hold)[0])]+[oklch_to_rgb(*q) for q in AFTERNOON.lead(t,hold)]
NAMES=list(MID); PAL=[c for m in NAMES for c in ramp(m)]; KEY=lambda m,t:NAMES.index(m)*6+t
def more(*c): PAL.append(oklch_to_rgb(*c)); return len(PAL)-1
AIRS=[more(*c) for c in((.62,.085,252),(.685,.078,248),(.75,.066,242),(.81,.052,232),(.865,.040,205),(.905,.045,110),(.925,.062,86),(.90,.075,70))]; CLOUD=[more(*c) for c in((.77,.035,295),(.86,.035,45),(.955,.035,88))]
POND=[more(*c) for c in((.44,.05,222),(.51,.058,228),(.575,.062,232),(.64,.06,232),(.71,.05,225),(.775,.04,190),(.82,.045,100),(.85,.055,84))]; INKC=more(.17,.035,290); GLINT=CLOUD[2]
_N8=[(a,b) for a in(-1,0,1) for b in(-1,0,1) if a or b]
sh=lambda a,dx,dy:np.roll(a,(dy,dx),(0,1))
def soften(v,part,times):
    for _ in range(times):
        s=v.copy(); 
        for a,b in _N8: s+=np.where((sh(part,a,b)==part)[...,None],sh(v,a,b),v)
        v=s/np.maximum(np.linalg.norm(s,axis=2,keepdims=True),1e-6)
    return v
def vote(t,key,times=1):
    """every dot takes the tone most of its neighbours of the same piece have"""
    for _ in range(times):
        n=np.stack([sum(((sh(t,a,b)==k)&(sh(key,a,b)==key)).astype(int) for a,b in _N8)+(t==k)*2 for k in range(6)]); t=n.argmax(0)
    return t
def tidy(t,key,least):
    """patches smaller than `least` go to the tone around them"""
    lab=np.zeros((H,W),int); q=0
    T,K=t.tolist(),key.tolist(); seen=[[0]*W for _ in range(H)]; lst=least.tolist() if hasattr(least,'tolist') else None
    for y in range(H):
        for x in range(W):
            if seen[y][x] or K[y][x]<0: continue
            k,c=K[y][x],T[y][x]; st=[(x,y)]; seen[y][x]=1; pc=[]; rim={}
            while st:
                i,j=st.pop(); pc.append((i,j))
                for a,b in((1,0),(-1,0),(0,1),(0,-1)):
                    u,v=i+a,j+b
                    if 0<=u<W and 0<=v<H and K[v][u]==k:
                        if T[v][u]==c:
                            if not seen[v][u]: seen[v][u]=1; st.append((u,v))
                        else: rim[T[v][u]]=rim.get(T[v][u],0)+1
            if rim and len(pc)<(lst[y][x] if lst else least):
                n=max(rim,key=rim.get)
                for i,j in pc: T[j][i]=n
    return np.array(T)
TUFT=[[(0,0),(0,-1),(1,0)],[(0,0),(1,0),(1,-1),(2,0)],[(0,0),(-1,0),(0,-1),(1,-1)],[(0,0),(1,0),(0,1)],[(0,0),(1,0),(2,0),(1,1)],[(0,0),(1,-1),(1,0),(2,-1)]]
def against(v,t,key,obj,size,near,body,p,ao,by=None):
    """Backlight. A thing shows the side that lies in its own shade, two dark tones; the sun only catches the edges that look its way, one or two dots wide.
    Thin cloth lets it through: the bright parasol glows. -> tones, tone of the lit edge (0: none), what lies in the shadow thrown toward us"""
    n=soften(v.n,p,3); sb=blur(shadow(v,BEHIND,whose(v),110,230,by,whose(by) if by else None),1)>.5; fill=n@(np.array([-.25,.72,.65])); t=np.where(near,np.where((fill<.62)|(ao>.42),DEEP,SHADE),t); rim=np.zeros((H,W),int); dist=v.dist
    for (w,m),i in obj.items():
        r=(key==i)&near
        if not r.any(): continue
        if m=='SKIN': t[r]=SHADE
        elif m=='PARASOL': t[r]=np.where(n[...,0]<.05,LIGHT,BASE)[r]
        else: c=np.quantile(fill[r],.45 if MID[m][0]>.85 else .66); t[r]=np.where((fill<c)|(ao>.6),DEEP,SHADE)[r]       # the darker tone leads, the next one stays where the sky fills the shade
    t=np.where(near,vote(t,key,2),t); open_=np.zeros((H,W),bool)
    for a,b in((1,0),(0,1),(1,1)): open_|=near&((sh(body,a,b)!=body)&(sh(dist,a,b)>dist+2)|(sh(body,a,b)==body)&(sh(dist,a,b)>dist+3.2))
    two=near&(np.isin(body,[w for w in set(body[near]) if (body==w).sum()>900])); second=two&(sh(open_,1,0)&(sh(p,1,0)==p)|sh(open_,0,1)&(sh(p,0,1)==p))&(n@BEHIND>-.80)
    on=(open_|second)&~sb; tone=np.full((H,W),BRIGHT)
    for (w,m),i in obj.items():
        if w and (m in('SKIN','ORANGE') or size[i]<24): tone[key==i]=LIGHT if m in('SKIN','ORANGE') else BASE
    on&=~np.isin(key,[i for (w,m),i in obj.items() if m in('PARASOL','WOOD')]); return t,np.where(on,tone,0),sb
WHO=('madam','sir','sitter','rower','angler','dog','bridge lady','bridge man','swan','mate')
def whose(v): return np.array([WHO.index(n.split('/')[0])+1 if n.split('/')[0] in WHO else 0 for n in v.names]+[0])[v.part]
def paint(v,seed=7,by=None):
    """-> index of the colour of every dot (-1: empty); by: the whole scene, if v shows one plane of it"""
    rng=np.random.default_rng(seed); X,Y,Z=v.X,v.Y,v.Z; nm=np.array(v.names+['']); mats=[('DOG' if n.startswith('dog') else v.mats[n]) for n in v.names]; p=v.part
    fig=np.array([n.split('/')[0] if '/' in n and not n.startswith('m/') else '' for n in v.names]+['']); body=fig[p]; folk=body!=''; obj={}; key=np.full((H,W),-1)
    for k,(n,m) in enumerate(zip(v.names,mats)): key[p==k]=obj.setdefault((fig[k],m) if fig[k] else ('',n),len(obj))
    is_=lambda *m:np.isin(p,[k for k,q in enumerate(mats) if q in m]); g=is_('GRASS')
    n=soften(v.n,p,4); s=shadow(v,by=by); s=blur(s,1)>.5; ao=hollow(v); f=n@TO_SUN; t=np.full((H,W),BASE)
    if by: seen=np.array(by.names+['?'])[by.part]==np.array(v.names+['-'])[p]; ao=np.where(seen&v.on,hollow(by),ao)      # corners between planes: feet on the grass
    # 1. shade first, as one connected shape; 2. the light only on what is left (rule 1)
    dark=(f<.16)|s|(ao>.42); t=np.where(dark,SHADE,BASE); t=np.where(~dark&(f>.80),LIGHT,t); t=np.where((ao>.60)|(dark&(f<-.35)),DEEP,t); t=np.where(~dark&(f>.93)&(n[...,2]>.2),BRIGHT,t)
    size=np.bincount(key[key>=0],minlength=len(obj)); skin={}
    for (w,m),i in obj.items():
        if m=='SKIN': skin[w]=skin.get(w,0)+size[i]
    for (w,m),i in obj.items():
        if not w: continue
        r=key==i; lo,hi=(SHADE,BASE) if m=='SKIN' else (SHADE,LIGHT) if size[i]>=skin.get(w,300) else (DEEP,BRIGHT); t[r]=np.clip(t[r],lo,hi)
        if hi==LIGHT and (t[r]==LIGHT).mean()>.22: c=np.quantile(f[r],.82); t[r&(t==LIGHT)&(f<c)]=BASE
    t=np.where(folk,vote(t,key,2),t)
    bank=folk&~np.char.startswith(body,'bridge')&BACKLIT; rim=np.zeros((H,W),bool)
    if BACKLIT: t,rim,sb=against(v,t,key,obj,size,bank,body,p,ao,by)
    # places: walls in the sun, courses of stone and brick as short runs of a darker or lighter tone
    wall=is_('ROSE','CREAM','BRICK','OCHRE','TILE'); stone=is_('STONE','TOWER'); w=wall|stone
    side=(n[...,0]>.35)|s; t[w]=np.where(side,SHADE,BASE)[w]; 
    def courses(ch,cw,lo,hi,seed):
        row=np.floor(Y/ch).astype(int); cell=np.floor((X+row%2*cw/2+_T[row&255,seed]*cw*.6)/cw).astype(int); return _T[(cell*7+seed)&255,(row*13+cell//9)&255],row,cell
    r,_,_=courses(5.4,13,0,0,3); t[wall&(r<.10)&~side]=SHADE; r,row,cell=courses(8.2,14,0,0,9); t[stone&(r<.17)]-=1; t[stone&(r>.90)&~side]+=1
    stain=(fbm(X*.06+3,Y*.03,3)+np.clip(1-Y/22,0,1)*.45)>.80; t[w&stain&~side&(Y<60)]=SHADE; t[w&stain&side&(Y<14)]=DEEP; t[w]=np.clip(t[w],DEEP,LIGHT)
    b=is_('BARK')&~folk; r=fbm(X*.42+fbm(X*.1,Y*.03)*3,Y*.055,3)+f*.30; t[b]=np.select([r<.42,r<.62,r<.80],[DEEP,SHADE,BASE],LIGHT)[b]; t[b&s]=np.minimum(t,SHADE)[b&s]; t[is_('PANE')]=np.where(_T[(X/16).astype(int)&255,(Y/18).astype(int)&255]>.72,LIGHT,BASE)[is_('PANE')]; t[is_('LIME')&~folk]=np.where(side,SHADE,np.where(n[...,1]>.4,LIGHT,BASE))[is_('LIME')&~folk]
    # the far plane steps back: the light tones of the same ramps are left out, pale things go down one more (rule 5)
    away=(p>=0)&~folk&is_('ROSE','CREAM','BRICK','OCHRE','TILE','STONE','TOWER','LIME','PANE'); pale=is_('CREAM','TOWER','LIME')&away; t[away]=np.minimum(t,BASE)[away]; t[pale]=np.clip(t-1,DEEP,SHADE)[pale]
    t[is_('PANE')&~folk]=BASE; off=np.char.startswith(body,'bridge'); t[off]=np.minimum(t,BASE)[off]
    # grass: the shade of the trees first, then tufts
    pool=pools(X,Z,72 if BACKLIT else -24)>.5; gs=pool|((sb if BACKLIT else s)&g); t[g]=np.where(gs,SHADE,BASE)[g]; deep=g&gs&((pools(X+6,Z-9,72 if BACKLIT else -24)>.5)&(fbm(X*.03+9,Z*.07,3)>(.42 if BACKLIT else .55))|(ao>(.24 if BACKLIT else .35))); t[deep]=DEEP
    warm=g&~gs&(fbm(X*.022+2,Z*.06,3)>.53); t[warm]=LIGHT; t=np.where(g,vote(t,np.where(g,1,0),2),t)
    ys,xs=np.nonzero(g&(((XX*7+YY*3)%5==0)|(YY%3==0))); o=rng.permutation(len(ys))[:int(g.sum()*.075)]
    for x,y in zip(xs[o],ys[o]):
        q=t[y,x]; near=FAR/v.dist[y,x]; hh=max(1,round(near*2.2+rng.random()-.2)); up=q+(1 if rng.random()<(.30 if BACKLIT and q<=SHADE else .62) else -1); up=min(max(up,DEEP),LIGHT); lean=int(rng.integers(-1,2)); wide=1+int(rng.random()*2.6/near+.6)
        cells=[(x+i,y) for i in range(wide+1)]+[(x+(lean if j>1 else 0),y-j) for j in range(1,hh+1)]
        if near>.8: cells+=[(x+wide+(1 if j>1 else 0),y-j) for j in range(1,hh)]
        for a,c in cells:
            if 0<=a<W and 0<=c<H and g[c,a]: t[c,a]=up
    idx=np.full((H,W),-1); 
    # crowns: tufts of leaves laid from the dark ones inside to the light ones on top
    lay=np.zeros((H,W),bool); K=np.array([KEY(m,0) for m in mats]+[-1])
    order=[('m/grove*','grove*'),('m/crown*','crown*')]; crowns=[]
    for names in order:
        c=v.where(*names)
        if not c.any(): continue
        big=names[0]!='m/grove*'; k=1.; clump=np.clip((fbm(X*.070*k+4,Y*.095*k+Z*.01,3)-.5)*1.9+.5,0,1); val=np.where(s,.0,np.clip(f,0,1)*.75)+(clump-.5)*1.15+np.clip(n[...,1],-1,1)*.22+(ao<.2)*.05
        val=blur(np.where(c,val,.2),2) if big else val; lo_,hi_=np.quantile(val[c],[.24,.62] if big else [.0,.40]); c0=np.where(val<hi_,SHADE,BASE); c0=np.where(val<lo_,DEEP,c0) if big else c0; t[c]=c0[c]; t=np.where(c,vote(t,np.where(c,1,0),1),t); ys,xs=np.nonzero(c); n_=int(len(ys)*(.17 if big else .13)); o=rng.choice(len(ys),n_,replace=False); o=o[np.argsort(val[ys[o],xs[o]])]; mat='FOLIAGE'; crowns.append((names,mat,c,val,(lo_,hi_),[(xs[i],ys[i],val[ys[i],xs[i]],int(rng.integers(0,len(TUFT))),rng.random()) for i in o]))
    idx=np.where(p>=0,K[p]+t,-1); LK=np.array([KEY('FOLIAGE',0)]); own=np.where(p>=0,v.dist,9e3)
    for names,mat,c,val,(lo_,hi_),tufts in crowns:
        far=np.median(v.dist[c]); base=KEY(mat,0); top=BASE; edge=c&~(sh(c,1,0)&sh(c,-1,0)&sh(c,0,1)&sh(c,0,-1))
        for x,y,a,sp,r in tufts:
            edgy=min(abs(a-lo_),abs(a-hi_))<.07; q=int(np.select([a<lo_,a<hi_],[DEEP,SHADE],BASE)); q=min(top,max(DEEP,q+((1 if r<.45 else -1 if r>.60 else 0) if edgy else 0)))      # leaves only where two tones meet: no dashes strewn over a quiet face (rule 8)
            q=max(q,SHADE) if names[0]=='m/grove*' else q
            for a_,b_ in TUFT[sp]:
                i,j=x+a_,y+b_
                if 0<=i<W and 0<=j<H and own[j,i]>v.dist[y,x]-30 and (own[j,i]>v.dist[y,x]+30 or c[j,i]): idx[j,i]=base+q
        ys,xs=np.nonzero(edge)
        for x,y in zip(xs,ys):                                               # leaves that break the rim
            if rng.random()<.42:
                a=val[y,x]; q=int(np.select([a<lo_,a<hi_],[DEEP,SHADE],BASE)); 
                for a_,b_ in TUFT[int(rng.integers(0,len(TUFT)))]:
                    i,j=x+a_*(1 if x%2 else -1),y+b_
                    if 0<=i<W and 0<=j<H and own[j,i]>v.dist[y,x]-30: idx[j,i]=base+q
    # figures and swans: clean patches, then the outline in the dark tones of what it runs along, by the way it faces (rule 7)
    ff=folk; t=np.where(ff,tidy(t,np.where(ff,key,-1),7),t); t=np.where(rim>0,rim,t); idx=np.where(ff,K[p]+t,idx); line={}
    ys,xs=np.nonzero(ff); bl,pl,tl=body.tolist(),p.tolist(),t.tolist()
    for x,y in zip(xs.tolist(),ys.tolist()):
        me=bl[y][x]; out=[(a,b) for a,b in((1,0),(-1,0),(0,1),(0,-1)) if not(0<=x+a<W and 0<=y+b<H) or bl[y+b][x+a]!=me]
        if not out: continue
        nx=ny=0.
        for a in range(-2,3):
            for b in range(-2,3):
                if (a or b) and 0<=x+a<W and 0<=y+b<H and bl[y+b][x+a]!=me: r=a*a+b*b; nx+=a/r; ny+=b/r
        r=math.hypot(nx,ny) or 1; c=(nx*SUN2[0]+ny*SUN2[1])/r; small=size[key[y,x]]<24; q=(DEEP if small else SHADE) if c>.75 else DEEP if c>-.1 else LOW; line[x,y]=LOW if tl[y][x]<=SHADE and c<.3 else q
        if bank[y,x]: c=(nx*RIM2[0]+ny*RIM2[1])/r; line[x,y]=tl[y][x] if rim[y,x] else DEEP if c>-.1 else LOW             # against the light: the side to the sun shines, the rest is dark
    tiny={w for w in set(fig) if w and (body==w).sum()<700}
    for (x,y),q in line.items():
        if bl[y][x] in tiny: q=max(q,DEEP)
        idx[y,x]=K[p[y,x]]+q
    under=np.zeros((H,W),bool)
    for a,b in((-1,0),(0,-1),(-1,-1)): under|=ff&(sh(body,-a,-b)==body)&(sh(p,-a,-b)!=p)&(sh(v.near,-a,-b)>v.near+1.4)          # a piece on top throws its shade on the one below (rule 4)
    for y,x in zip(*np.nonzero(under)):
        if (x,y) not in line and not rim[y,x]: idx[y,x]=K[p[y,x]]+max(SHADE if bank[y,x] and mats[p[y,x]]=='SKIN' else DEEP,tl[y][x]-1)
    return idx,p
def faces(v,idx):
    S=lambda t:KEY('SKIN',t)
    for who in('madam','sir','sitter','rower','angler','mother'):
        try: e,nn,mo=v.v.at(who+'/eyes'),v.v.at(who+'/nose'),v.v.at(who+'/mouth')
        except Exception: continue
        x,y=e[-1]
        if who in('angler','mother'): idx[y,x]=INKC; continue
        if idx[y,x]//6!=NAMES.index('SKIN'): continue
        idx[y,x]=INKC; idx[y+1,x]=INKC if who!='madam' else S(DEEP); idx[y,x+1]=S(SHADE); idx[y-2,x:x+3]=np.where(idx[y-2,x:x+3]//6==NAMES.index('SKIN'),KEY('HAIR',BASE),idx[y-2,x:x+3]); 
        if idx[mo[1],mo[0]]//6==NAMES.index('SKIN'): idx[mo[1],mo[0]:mo[0]+2]=KEY('RED',SHADE) if who!='rower' else S(DEEP)
    return idx
def ahead(v):
    """The plane before everything, a frame at the edges of the picture: two dark tones, and a thin line of light where the sun gets round. -> index, -1: open"""
    p=v.part; X,Y=v.X,v.Y; rng=np.random.default_rng(5); at=lambda *w:v.where(*w); c=v.on&~at('water'); n=soften(v.n,p,4); t=np.full((H,W),LOW); mat=np.full((H,W),-1)
    for name,m in(('pier','BARK'),('iron','COAT'),('glass','STRAW'),('trunk','BARK'),('leaves','LEAVES')): mat[at(name)]=NAMES.index(m)*6
    row=np.floor((Y+4)/8.4).astype(int); q=at('pier'); t[q]=np.where((_T[row&255,40]>.40)&((Y+4)%8.4>1.3)&(n[...,2]>.6),DEEP,LOW)[q]
    b=at('trunk'); bark=fbm(X*.42+fbm(X*.1,Y*.03)*3,Y*.055,3); t[b]=np.where(bark>.52,DEEP,LOW)[b]
    f=at('leaves'); clump=fbm(X*.10+4,Y*.13,3); t[f]=np.where(clump>.53,DEEP,LOW)[f]; t=np.where(c,vote(t,mat,2),t); g=at('glass'); t[g]=np.where(X<-90,LIGHT,BASE)[g]
    open_=lambda a:~sh(c,a,0)                                                 # the side to the sun is the left one
    e=b&(open_(1)|open_(2)); t[e]=np.where(bark>.40,LIGHT,BASE)[e]; e=at('iron')&(open_(1)|~sh(c,0,1)); t[e]=BRIGHT; idx=np.where(c,mat+t,-1); L=NAMES.index('LEAVES')*6
    ys,xs=np.nonzero(f&~(sh(f,1,0)&sh(f,-1,0)&sh(f,0,1)&sh(f,0,-1)))
    for x,y in zip(xs,ys):                                                    # leaves that break the rim; the thin outer ones let the light through
        if rng.random()<.55:
            q=BASE if rng.random()<.20 else DEEP if rng.random()<.4 else LOW; s_=1 if rng.random()<.5 else -1
            for a,b_ in TUFT[int(rng.integers(0,len(TUFT)))]:
                i,j=x+a*s_,y-b_
                if 0<=i<W and 0<=j<H and not(c[j,i] and not f[j,i]): idx[j,i]=L+q
    return idx
_r=np.random.default_rng(21); BLADES=[]
for lo,hi,many,tall in((14,96,46,(26,74)),(90,172,40,(7,15)),(404,452,34,(8,20)),(446,482,30,(20,46)),(-8,14,14,(62,74)),(482,504,20,(40,52))):      # reeds on the left, grass along the edge, a tuft under the tree
    for _ in range(many): x=_r.uniform(lo,hi); u=(x-lo)/(hi-lo); u=1-u if lo<200 else u; BLADES.append((x+24,tall[0]+(tall[1]-tall[0])*(u*.75+.25)*_r.uniform(.45,1.),_r.uniform(-9,11),_r.random()*6.283,_r.random(),tall[1]>40))
BLADES.sort(key=lambda q:-q[1])
def fringe(o,t,go=0):
    """reeds and grass at the lower edge, drawn blade by blade; the tips give way by a dot"""
    G=NAMES.index('LEAVES')*6
    def dot(x,y,c):
        x+=go
        if 0<=x<W and 0<=y<H: o[y,x]=c
    for k,(x,h,lean,ph,r,big) in enumerate(BLADES):
        lean=lean*min(1,h/30)+(math.sin(6.283*t+ph)*1.3 if big else 0); tone=LOW if k<len(BLADES)*.5 or r<.35 else DEEP; lit=big and r>.72; head=big and h>40 and r<.30 and x<200; n=int(h)
        for i in range(n+1):
            s_=i/h; cx=round(x+lean*(s_*.35 if head else s_**1.9)); y=262-i; w=(5 if big else 4) if i<(9 if big else 1+r*5) else 1 if head or s_>.62 else 2 if s_>.25 else 3
            for a in range(w): dot(cx+a,y,G+(BASE if lit and a==0 and s_>.45 else tone))
        if head:
            B=NAMES.index('WOOD')*6
            for i in range(n-3,n+7): 
                for a in range(-1,2): dot(cx+a,262-i,B+(BASE if a<0 and n-2<i<n+6 else LOW if i in(n-3,n+6) else DEEP))
            for i in range(n+7,n+11): dot(cx,262-i,B+DEEP)
    return o
def heaven():
    """-> index and the same one step darker for the water; rows count up from the horizon"""
    h=np.arange(175)[:,None]*1.+0*np.arange(W)[None]; x=np.arange(W)[None]-24.+0*h; u,w=x*.010,np.sqrt(h+10)*.60; q=fbm(u*.8+9,w*.8,3)*.8; f=fbm(u+q+4.3,w*1.25+1.7,4); up=fbm(u+q+4.3-.05,w*1.25+1.7+.16,4)
    b=np.clip(np.maximum((165-h)/165,0)**1.15*8+(fbm(x*.006,h*.11,2)-.5)*1.5,0,7.99).astype(int); a=b.copy(); c=(f>.545)&(h>16); lit=(f-up)>-.012; thick=f>.60; k=np.where(c,np.where(lit&thick,2,np.where(lit|thick,1,0)),-1)
    kk=np.where(np.ones_like(k,bool),k+1,0); 
    for _ in range(3):
        n=np.stack([sum((sh(kk,i,j)==m).astype(int) for i in(-2,-1,0,1,2) for j in(-1,0,1)) for m in range(4)]); kk=n.argmax(0)
    k=kk-1; A=np.array(AIRS); P=np.array(POND); return np.where(k>=0,np.array(CLOUD)[np.maximum(k,0)],A[a]),np.where(k>=0,np.array([POND[3],POND[5],POND[7]])[np.maximum(k,0)],P[np.minimum(a,7)])
# ---- the planes: how far each one moves when the camera moves by one dot at z = 0 (the distance of the picture's plane over its own distance) ----
from functools import lru_cache
PLACE={'madam':32,'sir':12,'dog':58,'sitter':-42,'rower':34,'angler':-164,'swan':-44,'mate':-150}; ROW=np.clip((EYE-SY)/(EYE-12),.495,1.4)          # the grass: every line of dots has a distance of its own
PACE={'tower':.37,'town':.51,'row':.655,'front':1.3}                          # what stands before everything moves faster than its distance says, as in a game
@lru_cache(None)
def reference(): return Reference(os.path.join(HERE,'canal'))
@lru_cache(None)
def whole(): return View('all')
def paces(name,v):
    if name in PACE: return np.full((H,W),PACE[name])
    f=np.array([FAR/(FAR-PLACE[n.split('/')[0]]) if n.split('/')[0] in PLACE else 0. for n in v.names]+[0.])[v.part]
    return np.where(f>0,f,ROW if name=='ground' else np.where(v.of('GRASS','EARTH'),np.clip(FAR/v.dist,.495,1.4),PACE['row']))
def job(name):
    if name=='sky': return heaven()
    if name=='front': return ahead(View('front')),paces(name,None)
    if name[0]!='m': v=View(name)
    else:                                                                       # the same plane upside down; its depth is set by a piece that both pictures show
        c=View({'mbank':'row','mswans':'swans'}.get(name,name[1:])); w=reference()[name]; pick={'mtower':('belfry',),'mtown':('wall 1','wall 2','wall 3'),'mbank':('stem 0','stem 1'),'mswans':('swan/body','mate/body')}[name]
        z=[q for p in pick for _,q,_ in c.v.px[p].values()]; q=[q for p in pick for _,q,_ in w.px[p if p in w.px else 'm/'+p].values()]; v=View(name,lo=c.lo+np.median(z)-np.median(q),flip=True)
    i,p=paint(v,by=whole() if name in('tower','town','ground','row','folk','others') else None); tip=None
    if name=='mtown': b=np.isin(p,[k for k,n in enumerate(v.names) if n.startswith('m/bars')]); i=np.where(b,KEY('PANE',BASE),i); i=np.where(i//6==NAMES.index('PANE'),KEY('PANE',LIGHT),i)
    if name in('folk','others'):
        i=faces(v,i)
        for k,n in enumerate(v.names):                                        # a hole of one dot in a ribbon closes
            if '/' in n and 0<(p==k).sum()<24:
                for y,x in zip(*np.nonzero((p!=k)&(sum((sh(p,a,b)==k).astype(int) for a,b in((1,0),(-1,0),(0,1),(0,-1)))>=3))): i[y,x]=KEY(v.mats[n],SHADE); v.part[y,x]=k
        if name=='others': tip=v.v.at('angler/tip')
    if name=='swans':
        for w in('swan','mate'): x,y=v.v.at(w+'/eye'); i[y,x]=INKC
    if not v.flip: i=np.where(v.of('WATER',*(() if name=='ground' else('GRASS','EARTH')))&np.isin(i//6,[NAMES.index(m) for m in('WATER','GRASS','EARTH')]),-1,i)      # water is laid by frame(), the ground is a plane of its own
    f=paces(name[1:] if name in('mtower','mtown') else name,v); 
    if v.flip: i,f=i[::-1],f[::-1]
    return i,f,tip
LAYERS=('town','folk','others','mbank','mtown','ground','row','swans','tower','front','mtower','mswans','sky')
def painted():
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(4) as P: return dict(zip(LAYERS,P.map(job,LAYERS)))
def slide(o,i,f,cam,lift=None):
    """lay a plane over the picture o as a camera sees it that stands `cam` dots further right: whole dots, the near pieces last"""
    go=-np.round(cam*f).astype(int); 
    for g in sorted(set(go[i>=0].tolist()),key=abs):
        for up,m in(lift or {0:True}).items(): k=sh(np.where((go==g)&m,i,-1),g,up); o=np.where(k>=0,k,o)
    return o
def darker(i):                                                                # what the water shows of a thing: the next tone down of its own ramp (rule 5: no new colour)
    k=len(NAMES)*6; return np.where((i>=0)&(i<k),np.where(i%6>DEEP,i-1,i),i)
POOL=SY<EYE-FAR*EYE/940; FARW=FAR*EYE/np.maximum(EYE-SY,20.); XW,ZW=SX*FARW/FAR,FAR-FARW; STEP=FARW**2/(FAR*EYE)*U; NONE=np.full((H,W),-1)      # the water, level as far as the houses
def frame(d,t,cam=0.):
    """t: 0..1, the water; cam: how many dots the camera stands to the right"""
    sky,pond=d['sky']; r=np.random.default_rng(3); sz=np.zeros((H,W)); sx=sz.copy(); X=XW+cam*U; Z=ZW; img=NONE
    for w in('tower','town','ground','row'): img=slide(img,*d[w][:2],cam)
    a,b=d['others'],d['folk']; img=slide(img,np.where(a[1]<.9,a[0],-1),a[1],cam); img=slide(slide(img,*b[:2],cam),np.where(a[1]>=.9,a[0],-1),a[1],cam); wet=(img<0)&POOL
    for lam in(92,66,47,34,25,18,13,9.5):
        for _ in range(2):
            th=.18+r.normal(0,.34); ph=r.random()*6.283; n=1 if lam>24 else int(r.integers(1,3)); kz,kx=math.cos(th)*6.283/lam,math.sin(th)*6.283/lam*.5; w=np.cos(kx*X+kz*Z+ph+6.283*n*t)*np.exp(-(2.2*STEP/lam)**2)*(lam/40)**.15; sz+=w; sx+=w*math.sin(th)*2
    calm=.55+.75*fbm(X*.012+5,Z*.02,3); sz=sz*.088*calm; sx=sx*.06; row=YY-HOR; K=3.+row*.12; dy=sz*K*1.7; dx=sx*K; bob,mob=round(math.sin(6.283*t)*.8),round(math.sin(6.283*t+2.)*.8)
    lift=lambda f:{bob:f>.85,mob:f<=.85} if bob!=mob else {bob:True}; sw,be=(slide(NONE,i,f,cam,lift(f)) for i,f,_ in(d['swans'],d['mswans'])); mi=NONE
    for w in('mtower','mtown','mbank'): mi=slide(mi,*d[w][:2],cam)
    yy=np.clip(np.round(YY+dy),0,H-1).astype(int); xx=np.clip(np.round(XX+dx),0,W-1).astype(int); h=np.clip(np.round(row*1.02+dy*1.5),0,174).astype(int)
    a=pond[h,xx]; m=mi[yy,xx]; a=np.where(m>=0,darker(m),a); b=be[yy,xx]; a=np.where(b>=0,darker(b),a); a=np.where(sz>.25,np.where(row<34,POND[7],POND[5]),a); a=np.where(sz<-.28,np.where(m>=0,darker(darker(m)),POND[2]),a)
    top=wet&~sh(wet,0,1); a=np.where(top,POND[0],np.where(wet&sh(top,0,1),darker(a),a))
    for _ in range(3): l,q=sh(a,1,0),sh(a,-1,0); a=np.where((l==q)&(a!=l),l,a)                      # waves lie in long flat dashes
    for _ in range(2): same=sum((sh(a,i,0)==a).astype(int) for i in(-1,1)); a=np.where(same==0,sh(a,1,0),a)
    o=np.where(img>=0,img,sky[np.clip(np.round(HOR-YY),0,174).astype(int),XX]); o=np.where(wet,a,o); o=np.where((sw>=0)&wet,sw,o)
    x,y=d['others'][2]; x-=int(np.round(cam*FAR/(FAR-PLACE['angler']))); wood=[KEY('WOOD',k) for k in range(6)]; e=x+14; r=y+int(np.nonzero(np.isin(o[y:y+12,e],wood))[0][0])
    for q in range(x-1,e): o[y+round((r-y)*(q-x+1)/(e-x+1)),q]=KEY('WOOD',DEEP)                    # the thin end of the rod, up to where the model shows it whole
    foot=y+44+round(math.sin(6.283*t+1))                                            # the line, and the ring where it enters the water
    for j in range(y+1,foot): o[j,x-1]=KEY('LIME',LIGHT) if wet[j,x-1] else KEY('LIME',SHADE)
    ring=2+int(t*2%1*5)
    if wet[foot,x-1]: o[foot,x-1-ring:x+ring]=np.where(np.abs(np.arange(-ring,ring+1))>ring-3,POND[6],o[foot,x-1-ring:x+ring])
    i,f=d['front']; return fringe(slide(o,i,f,cam),t,-int(np.round(cam*PACE['front'])))[0:261,CROP:CROP+464]
RGB=np.array(PAL,int).astype(np.uint8)
def crumbs(i):
    """dots that match none of their eight neighbours take the colour most of them have (hand-laid ones, eyes, stay)"""
    c=np.pad(RGB[i].astype(int)@[65536,256,1],1,constant_values=-1); lone=np.ones(c.shape,bool); h,w=i.shape
    for a,b in _N8: lone&=sh(c,a,b)!=c
    lone=lone[1:-1,1:-1]&(i!=INKC); i=i.copy()
    for y,x in zip(*np.nonzero(lone)): q=[i[y+b,x+a] for a,b in((1,0),(-1,0),(0,1),(0,-1)) if 0<=y+b<h and 0<=x+a<w]; i[y,x]=max(q,key=q.count)
    return i,int(lone.sum())
def done(a):
    i,n=crumbs(a); m=n
    for _ in range(8):
        if m: i,m=crumbs(i)
    return i,m
WAVES,MS=32,110; STILL='still' in sys.argv; N=WAVES if STILL else WAVES*3; REACH=0 if STILL else 11      # the camera goes there and back once while the water turns round three times
D=None
def picture(k): return done(frame(D,k/WAVES%1,REACH*math.sin(6.2832*k/N)))
if __name__=='__main__':
    import multiprocessing; t0=time.time(); D=painted(); t1=time.time()
    with multiprocessing.get_context('fork').Pool(4) as P: got=P.map(picture,range(N),4)
    t2=time.time(); st=np.stack([i for i,_ in got]); used=np.unique(st); to=np.zeros(len(PAL),np.uint8); to[used]=np.arange(len(used)); pal=RGB[used].reshape(-1).tolist(); L=[]
    for i,_ in got: im=Image.fromarray(to[i].repeat(3,0).repeat(3,1),'P'); im.putpalette(pal+[0]*(768-len(pal))); L.append(im)
    L[0].convert('RGB').save(os.path.join(HERE,'bruges.png')); L[0].save(os.path.join(HERE,'bruges.gif'),save_all=True,append_images=L[1:],duration=MS,loop=0,optimize=False,disposal=1)
    step=(st!=np.roll(st,1,0)).mean((1,2)); print('lone dots',sum(m for _,m in got),'| colours',len(used),'| dots that change from picture to picture: %.3f-%.3f, over the seam %.3f'%(step.min(),step.max(),step[0]),'| planes %.1f s, pictures %.1f s, files %.1f s'%(t1-t0,t2-t1,time.time()-t2))
