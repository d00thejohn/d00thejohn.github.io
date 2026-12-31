"""The stained glass window of KM Church Translator, drawn by calculation: a cross in the light, hills, a river, a dove and roses of Sharon (mugunghwa)."""
# python3 window.py SCALE OUT.png        the window: 3000 x 1180 units, x from -500, y from -180
# python3 window.py SCALE OUT.png icon   the app icon: the middle of it, with fewer and larger pieces
import numpy as np, sys
from scipy import ndimage as nd
from PIL import Image, ImageDraw
K=float(sys.argv[1]) if len(sys.argv)>1 else 1.0          # picture points for one unit
ICON=len(sys.argv)>3; X0,Y0,UW,UH=(560,-50,880,880) if ICON else (-500,-180,3000,1180)
W,H=int(UW*K),int(UH*K); rng=np.random.default_rng(12)
Y,X=np.mgrid[0:H,0:W].astype(np.float32); X=X/K+X0; Y=Y/K+Y0
CX,CY=1000.,345.
lab=np.zeros((H,W),np.int32); col={}; bright={}; n=[0]
def hexc(h): return np.array([int(h[i:i+2],16) for i in (1,3,5)],float)/255
def poly(pts,smooth=0):
    im=Image.new('L',(W,H)); ImageDraw.Draw(im).polygon([((x-X0)*K,(y-Y0)*K) for x,y in pts],fill=255); return np.asarray(im)>127
def curve(P,k=24):               # closed Catmull-Rom
    P=np.array(P,float); out=[]; m=len(P)
    for i in range(m):
        a,b,c,d=P[i-1],P[i],P[(i+1)%m],P[(i+2)%m]
        for t in np.linspace(0,1,k,endpoint=False): out.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
    return [tuple(p) for p in out]
def put(mask,sub,colour,glow=1.0):
    """Lay glass over what is there. sub: integer field that cuts the area into pieces. colour(id, x, y) gives the colour of a piece."""
    ys,xs=np.nonzero(mask)
    if not len(ys): return
    s=sub[ys,xs] if isinstance(sub,np.ndarray) else np.zeros(len(ys),int)
    u,inv=np.unique(s,return_inverse=True); cnt=np.bincount(inv); mx=np.bincount(inv,xs)/cnt/K+X0; my=np.bincount(inv,ys)/cnt/K+Y0
    base=n[0]+1; n[0]+=len(u); lab[ys,xs]=base+inv
    for i,v in enumerate(u):
        c=np.array(colour(int(v),mx[i],my[i]),float); c=np.clip(c*(1+rng.normal(0,.07))+rng.normal(0,.018,3),0,1); col[base+i]=c; bright[base+i]=glow*(1+rng.normal(0,.08))
def mix(stops,t):
    t=np.clip(t,0,1)*(len(stops)-1); i=min(int(t),len(stops)-2); f=t-i; return hexc(stops[i])*(1-f)+hexc(stops[i+1])*f

# ---- sky: rays from the cross, crossed by rings; both a little irregular
R=np.hypot(X-CX,(Y-CY)); A=np.arctan2(Y-CY,X-CX)
rings=[0,150,232,262,352,462,590,740,920,1130,1360,1700]
wob=1+.006*np.sin(5*A+.6)
ring=np.digitize(R*wob,rings[1:])
if ICON: rings=[0,150,268,306,412,540,1300]+[2000+i for i in range(6)]
rays=[12,12,36,18,18,24]+[24]*6 if ICON else [24,24,72,24,24,48,48,48,48,48,48,48]; sub=np.zeros((H,W),np.int32)
for i in range(11):
    m=ring==i; k=rays[i]; tw=(0 if i<3 else .035*np.sin((R-262)/120.)+(i%2)*np.pi/k*(i>4))
    sub[m]=(i*1000+np.floor(((A+tw)%(2*np.pi))/(2*np.pi)*k)[m]).astype(int)
sky=['#ffae1f','#f57f1f','#ffb83a','#d42c4e','#7b2696','#2340bd','#1f5cc0','#174a9c','#174a9c','#174a9c'] if ICON else ['#fff3c4','#ffdc78','#ffb83a','#f58b3c','#e2574f','#b83a86','#6a3fb0','#3a49c4','#1f5cc0','#174a9c']
def skyc(v,x,y):
    i,k=divmod(v,1000); up=(CY-y)/600; t=min(i,9)/9; c=mix(sky,t+(.03 if ICON else .05)*((k*7)%5-2)/2)
    if i==2: return hexc(['#ffd45a','#c9243f','#ffd45a','#2f62c8'][k%4])
    if not ICON and i>=4 and (k*5+i*3)%9==0: c=mix([['#ffd27a','#ff9d6b','#ffe39a'],['#ff8f6b','#ffb765','#f2709a'],['#e0559a','#ff8f8f','#b45bd0'],['#8f6be0','#5fa8ee','#d06ac0'],['#5fb6ee','#7f7fe6','#47c4d8'],['#58c3e6','#4f8fe6','#7fd0d8']][min(i-4,5)],((k+i)%3)/2)
    if i>=6 and up<-.1: c=c*.6+hexc('#59b9d8')*.4
    return c
put(np.ones((H,W),bool),sub,skyc)

if not ICON:
    # ---- hills
    def ridge(pts): 
        xs,ys=zip(*pts); from scipy.interpolate import CubicSpline as CS; return CS(xs,ys)(X[0])
    def hill(pts,stops,cut,slope,seed):
        top=ridge(pts)[None,:]; m=Y>top; d=Y-top; s=np.floor(d/cut+.35*np.sin(X/140+seed)).astype(int)*100+np.floor((X+d*slope+22*np.sin(d/40+seed))/118).astype(int)+5000
        put(m,s,lambda v,x,y:mix(stops,(y-600)/400+rng.normal(0,.08)))
    hill([(-500,610),(-250,665),(0,640),(260,590),(560,668),(820,640),(1000,668),(1240,628),(1500,676),(1760,600),(2000,650),(2250,672),(2500,604)],['#5a8fd2','#4d6fc4','#4353a8'],62,.5,1)
    hill([(-500,742),(-230,700),(0,735),(300,690),(620,748),(1000,712),(1360,752),(1700,694),(2000,742),(2230,704),(2500,748)],['#35a79a','#1f8680','#176a72'],70,-.6,3)
    hill([(-500,806),(-240,842),(0,850),(340,800),(700,812),(1000,770),(1300,812),(1660,800),(2000,846),(2240,838),(2500,800)],['#9cc944','#4fa045','#23753f'],74,.7,5)

    # ---- river of light from the foot of the cross
    yy=np.clip((Y-742)/(1000-742),0,1); mid=1000+95*np.sin(yy*4.2)*yy; half=16+190*yy**1.5
    river=(Y>742)&(np.abs(X-mid)<half); s=(np.floor(yy**.8*7+.25*np.sin((X-mid)/half*2.2)).astype(int)*10+np.floor(((X-mid)/half+1)*1.5+.2*np.sin(yy*20)).astype(int))
    put(river,s,lambda v,x,y:mix(['#fff6cf','#c6f0f2','#6fc6ea','#3f8fdc'],(y-742)/250+((v%10)-1)*.09),1.12)

    # ---- roses of Sharon with leaves
    def flower(cx,cy,r,rot,tint):
        for a,l in ((rot+.3,1.75),(rot+2.4,1.7),(rot+4.1,1.65)):
            c,s_=np.cos(a),np.sin(a); L=r*l; leaf=[(0,0),(.35*L,-.2*L),(.72*L,-.17*L),(L,0),(.72*L,.17*L),(.35*L,.2*L)]
            P=[(cx+x*c-y*s_,cy+x*s_+y*c) for x,y in curve(leaf,10)]; side=((X-cx)*(-s_)+(Y-cy)*c>0).astype(int)
            put(poly(P),side,lambda v,x,y:hexc('#4fa35a') if v else hexc('#87c765'))
        for i in range(5):
            a=rot+i*2*np.pi/5; c,s_=np.cos(a),np.sin(a); pet=[(.06,-.05),(.34,-.34),(.74,-.46),(1.02,-.24),(.96,0),(1.03,.22),(.76,.44),(.36,.32),(.06,.05)]
            P=[(cx+r*(x*c-y*s_),cy+r*(x*s_+y*c)) for x,y in curve(pet,8)]; rr=np.hypot(X-cx,Y-cy)/r; rel=(np.arctan2(Y-cy,X-cx)-a+np.pi)%(2*np.pi)-np.pi; side=((X-cx)*(-s_)+(Y-cy)*c>.10*r*np.sin(rr*3)).astype(int)
            jag=.30+.22*np.exp(-(rel/.17)**2)
            put(poly(P),np.where(rr<jag,2,np.where(rr>.8+.1*np.cos(rel*3),3,0)),lambda v,x,y:hexc('#c0114a') if v==2 else mix(tint,.95 if v==3 else .30),1.55)
        a=rot+.5; put(np.hypot(X-cx,Y-cy)<.15*r,0,lambda v,x,y:hexc('#ffe27a'),1.25)
    pink=['#ffd9e6','#f9a3c4','#e8649c']; white=['#fffafc','#fbe6ef','#f2b3cf']; lil=['#ecd0ff','#c795ee','#9a5fd2']
    for f in ((410,846,118,.2,pink),(652,914,84,.9,white),(188,900,92,1.4,lil),(1590,846,118,.75,pink),(1348,914,84,.1,white),(1812,900,92,.5,lil),(40,800,70,.3,pink),(1960,800,70,.6,pink),(-110,905,104,.8,white),(-290,838,78,.3,pink),(-430,915,92,1.1,lil),(2110,905,104,.2,white),(2290,838,78,.9,pink),(2430,915,92,.4,lil)): flower(*f)

    # ---- the dove, coming down from the upper left
    def dove(ox,oy,s,flip=1):
        T=lambda P,k=12:poly([(ox+flip*s*x,oy+s*y) for x,y in curve(P,k)])
        far=[(-.05,-.02),(.10,-.42),(.02,-.86),(.30,-.62),(.44,-.30),(.34,.02)]
        put(T(far),(np.floor(((X-ox)*flip*.5+(Y-oy))/(.20*s))).astype(int),lambda v,x,y:hexc('#d6e6fb'),1.35)
        tail=[(-.35,.02),(-.72,-.10),(-1.0,-.02),(-.92,.10),(-1.02,.22),(-.74,.24),(-.35,.18)]
        put(T(tail),(np.floor((Y-oy)/(.12*s))).astype(int),lambda v,x,y:hexc('#eef4ff'),1.4)
        body=[(-.42,.10),(-.10,-.08),(.26,-.10),(.44,-.24),(.60,-.22),(.68,-.10),(.60,.02),(.42,.18),(.10,.30),(-.22,.26)]
        put(T(body),(np.floor(((X-ox)*flip+.4*(Y-oy))/(.36*s))).astype(int),lambda v,x,y:hexc('#ffffff'),1.45)
        put(T([(.66,-.15),(.80,-.08),(.66,-.04)],4),0,lambda v,x,y:hexc('#ffb84a'),1.1)
        near=[(.16,.06),(.02,-.34),(-.30,-.74),(-.74,-.96),(-.66,-.70),(-.78,-.62),(-.58,-.44),(-.62,-.32),(-.36,-.14),(-.22,.10)]
        q=(flip*(X-ox)*.80-(Y-oy)*.60)/s; put(T(near),(np.floor(q/.155)).astype(int),lambda v,x,y:hexc('#f7fbff'),1.45)
    dove(596,232,150,1)

# ---- the cross: clear glass in a golden frame
def cross(g,top=88 if ICON else 112,foot=690 if ICON else 790,arm=196 if ICON else 182,cw=48 if ICON else 34,ay=CY):
    if ICON: g=g*1.5
    f=lambda d:1+.38*np.clip((d-88)/104,0,1)**2                            # the ends open a little
    v=(np.abs(X-CX)<(cw+g)*f(np.where(Y>ay,(Y-ay)*.43,(ay-Y)*.80)))&(Y>top-g)&(Y<foot+g); h=(np.abs(Y-ay)<(cw+g)*f(np.abs(X-CX)))&(np.abs(X-CX)<arm+g); return v|h
arm=np.where(np.abs(Y-CY)<np.abs(X-CX),1,0)
if ICON:
    put(cross(17),0,lambda v,x,y:hexc('#ffc53d'),1.05); put(cross(0),0,lambda v,x,y:hexc('#fffaf0'),1.5)
else:
    put(cross(17),(np.floor((Y-60)/74).astype(int)*4+np.floor(X/61).astype(int)*400+(X>CX)*2+arm),lambda v,x,y:mix(['#ffcf5a','#f0a532','#ffdf86'],rng.random()),1.05)
    put(cross(0),(np.floor((Y-CY+37)/74).astype(int)+20)*40+np.floor((X-CX+37)/74).astype(int),lambda v,x,y:hexc('#fff9e4'),1.34)
d=np.abs(X-CX)+np.abs(Y-CY); put(d<33,0,lambda v,x,y:hexc('#ffd65c'),1.4) if not ICON else None

# ================= light, glass and lead
ids=np.arange(n[0]+1); C=np.zeros((n[0]+1,3)); B=np.ones(n[0]+1)
for i,c in col.items(): C[i]=c; B[i]=bright[i]
def noise(sig,seed):
    a=nd.gaussian_filter(np.random.default_rng(seed).standard_normal((H,W)).astype(np.float32),[s*K for s in sig],mode='wrap'); return a/a.std()
edge=np.zeros((H,W),bool); edge[:,1:]|=lab[:,1:]!=lab[:,:-1]; edge[1:]|=lab[1:]!=lab[:-1]
D=nd.distance_transform_edt(~edge).astype(np.float32)/K; D=nd.gaussian_filter(D,.6*K)
w=5.6 if ICON else 3.1
glass=C[lab]**2.0; pick=np.random.default_rng(5).integers(0,3,n[0]+1)[lab]
st=[noise((2,30),1),noise((30,2),2),noise((9,9),3)]; streak=np.choose(pick,st); cloud=noise((46,46),4); grain=noise((1.3,1.3),6)
tone=1+.13*streak+.11*cloud+.03*grain
light=.60+.62*np.exp(-(R/430)**2)+.26*np.exp(-(R/1000)**2)
fan=1+.10*np.clip(nd.gaussian_filter(np.sin(A*24+1.1)+.6*np.sin(A*37),3*K),-1,1)*np.exp(-(R/800)**2)
g=glass*(tone*light*fan*B[lab])[...,None]
hue=noise((60,60),7); g*=1+np.stack([.05*hue,0*hue,-.05*hue],-1)
g*=(.66+.34*np.clip((D-w)/11,0,1)**.7)[...,None]                            # old glass is darker along the lead
g+=(.10*np.exp(-((D-w-3)/1.7)**2)*np.clip(light-.5,0,1))[...,None]            # its cut edge catches the light
gy,gx=np.gradient(nd.gaussian_filter(D,1.0*K))
round_=np.sqrt(np.clip(1-(D/w)**2,0,1)); spec=np.clip((-gx*.5-gy*.85)*(D/w)*1.1+round_*.32,0,1)
lead=np.stack([.014+.10*spec,.015+.10*spec,.036+.15*spec],-1); a=np.clip((w-D)/1.1+.5,0,1)[...,None]
img=g*(1-a)+lead*a
hot=np.clip(img-.62,0,None); bloom=sum(nd.gaussian_filter(hot,[s*K,s*K,0])*q for s,q in (((6,.2),(26,.2),(90,.1)) if ICON else ((6,.30),(30,.36),(110,.24))))
halo=np.exp(-(R/210)**2)[...,None]*np.array([1,.90,.62])*.12
img=img+bloom+halo
img=1-np.exp(-img*1.55); img=np.clip(img/(.93),0,1)**(1/2.05)
l=img.mean(-1,keepdims=True); img=np.clip(l+(img-l)*1.22,0,1); img=np.clip(img*.82+.18*img*img*(3-2*img)-.012,0,1)
Image.fromarray((img*255+.5).astype(np.uint8)).save(sys.argv[2] if len(sys.argv)>2 else 'glass.png'); print(n[0],'pieces')
