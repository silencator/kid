"""All sculpted parts (heads, hair, shirts, hands, shoes, boot, ball) as distance fields -> assets/models.bin + models.json.
Model space: x right, y back (face looks to -y), z up. Saved for three.js as (x, z, -y).
python models.py [only,names]   Q=1.6 for fast drafts"""
import sys,os,json,math,numpy as np
from skimage.measure import marching_cubes
from fast_simplification import simplify
from concurrent.futures import ProcessPoolExecutor
Q=float(os.environ.get('Q','1')); ROOT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','assets'); os.makedirs(ROOT,exist_ok=True)
A=lambda *a:np.array(a,np.float32)
def ln(p): return np.sqrt((p*p).sum(-1))
def ell(p,c,r): r=A(*r);q=p-A(*c);k0=ln(q/r);k1=ln(q/(r*r));return k0*(k0-1)/np.maximum(k1,1e-6)
def sph(p,c,r): return ln(p-A(*c))-r
def cap(p,a,b,ra,rb=None):
    rb=ra if rb is None else rb;a=A(*a);b=A(*b);d=b-a;h=np.clip(((p-a)@d)/max(d@d,1e-9),0,1);return ln(p-a-h[...,None]*d)-(ra+(rb-ra)*h)
def box(p,c,h,r): q=np.abs(p-A(*c))-(A(*h)-r);return ln(np.maximum(q,0))+np.minimum(q.max(-1),0)-r
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1);return b+(a-b)*h-k*h*(1-h)
def smax(a,b,k): return -smin(-a,-b,k)
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def mix(a,b,t): return a+(b-a)*np.asarray(t)[...,None]
def grid(f,lo,hi,res):
    ax=[np.arange(lo[i],hi[i]+res,res,dtype=np.float32) for i in range(3)];vol=np.empty([len(a) for a in ax],np.float32)
    for i in range(0,len(ax[0]),16): vol[i:i+16]=f(np.stack(np.meshgrid(ax[0][i:i+16],ax[1],ax[2],indexing='ij'),-1))
    return vol
def build(f,lo,hi,res,keep=.45,col=None,ao=(.012,.03,.07),aok=1.):
    res*=Q;vol=grid(f,lo,hi,res);v,t,_,_=marching_cubes(vol,0);v=(v*res+A(*lo)).astype(np.float32);t=t[:,::-1].astype(np.int32)
    if keep<1: v,t=simplify(v,t,target_reduction=1-keep); v=v.astype(np.float32)
    e=.0015;n=np.stack([f(v+A(*(e*np.eye(3)[i])))-f(v-A(*(e*np.eye(3)[i]))) for i in range(3)],-1);n/=ln(n)[:,None]+1e-9
    o=np.zeros(len(v),np.float32)
    for d in ao: o+=np.clip(1-f(v+n*d)/d,0,1.4)/len(ao)
    c=np.ones((len(v),3),np.float32) if col is None else np.asarray(col(v),np.float32)
    return v,n,t,c,np.clip(1-.62*aok*o,.18,1)
def tri_check(v,n,t):                                          # winding must agree with the normals
    fn=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]);s=(fn*n[t[:,0]]).sum(-1)
    return t if (s>0).mean()>.5 else t[:,::-1]
# ------------------------------------------------------------ the cast
SKIN=dict(nino=(.80,.575,.445),cap=(.86,.60,.46),keep=(.80,.55,.40),glas=(.36,.20,.125),tiny=(.62,.38,.24),boss=(.83,.58,.45),buzz=(.50,.29,.18),long=(.76,.52,.39),old=(.74,.50,.385),gk=(.70,.46,.33),str=(.80,.555,.43),gpa=(.72,.485,.37),sct=(.78,.55,.43))
CH=dict( # sk skull w,d,h | ck cheek w,d,h,z | ch chin z,w | ns nose w,d,h,z,out,red | er ear size,out,z | ex eye x,z | hair colour, style
 nino=dict(sk=(.168,.166,.150),ck=(.180,.156,.100,.925),ch=(.838,.075),ns=(.035,.036,.029,.988,.036,.85),er=(1.10,.0,.975),ey=(.083,1.026),fr=26,hc=(.012,.011,.013),st='mop'),
 cap =dict(sk=(.150,.160,.150),ck=(.142,.140,.095,.925),ch=(.815,.055),ns=(.022,.032,.024,.985,.034,.35),er=(.80,-.01,.98),ey=(.072,1.026),fr=0,hc=(.52,.30,.075),st='swept'),
 keep=dict(sk=(.140,.158,.165),ck=(.128,.135,.110,.915),ch=(.790,.045),ns=(.020,.050,.026,.975,.044,.45),er=(1.05,.004,.98),ey=(.070,1.030),fr=12,hc=(.16,.055,.022),st='curls'),
 glas=dict(sk=(.152,.160,.150),ck=(.136,.146,.100,.930),ch=(.825,.060),ns=(.036,.030,.023,.980,.028,.15),er=(.85,-.006,.98),ey=(.076,1.026),fr=0,hc=(.014,.011,.010),st='afro'),
 tiny=dict(sk=(.156,.158,.145),ck=(.158,.146,.098,.930),ch=(.835,.060),ns=(.020,.022,.018,.985,.024,.4),er=(.95,.0,.975),ey=(.076,1.026),fr=18,hc=(.045,.022,.012),st='bowl'),
 boss=dict(sk=(.148,.158,.142),ck=(.143,.144,.110,.900),ch=(.782,.092),ns=(.036,.046,.034,.970,.040,.5),er=(.90,.0,.965),ey=(.068,1.020),fr=0,hc=(.26,.085,.022),st='flat'),
 buzz=dict(sk=(.146,.158,.150),ck=(.146,.142,.100,.910),ch=(.790,.075),ns=(.032,.036,.026,.970,.032,.2),er=(.85,-.004,.97),ey=(.068,1.022),fr=0,hc=(.016,.012,.011),st='buzz'),
 long=dict(sk=(.142,.158,.160),ck=(.128,.136,.110,.905),ch=(.770,.050),ns=(.022,.050,.040,.965,.040,.4),er=(.80,-.01,.97),ey=(.066,1.026),fr=0,hc=(.10,.055,.028),st='fringe'),
 gk  =dict(sk=(.150,.156,.144),ck=(.150,.144,.112,.898),ch=(.776,.088),ns=(.030,.040,.030,.968,.036,.3),er=(.95,.0,.965),ey=(.068,1.020),fr=0,hc=(.020,.014,.011),st='swept'),
 str =dict(sk=(.144,.158,.156),ck=(.134,.140,.106,.918),ch=(.800,.054),ns=(.021,.034,.025,.980,.034,.35),er=(.92,-.004,.975),ey=(.073,1.026),fr=14,hc=(.030,.020,.018),st='fringe'),
 gpa =dict(sk=(.144,.156,.152),ck=(.132,.142,.112,.900),ch=(.768,.062),ns=(.030,.054,.034,.962,.050,.6),er=(1.10,.0,.962),ey=(.067,1.016),fr=0,hc=(.60,.59,.57),st='old',old=1.1),
 sct =dict(sk=(.144,.158,.150),ck=(.134,.142,.112,.898),ch=(.762,.066),ns=(.024,.046,.030,.968,.042,.3),er=(.90,.0,.965),ey=(.067,1.020),fr=0,hc=(.20,.17,.15),st='flat',old=.6),
 old =dict(sk=(.142,.156,.154),ck=(.136,.144,.116,.898),ch=(.764,.066),ns=(.032,.056,.036,.960,.052,.75),er=(1.12,.0,.960),ey=(.066,1.014),fr=0,hc=(.66,.65,.63),st='old',old=1.25))
ER=.047
def headf(c):
    sk,ck,ch,ns,er,(EX,EZ)=c['sk'],c['ck'],c['ch'],c['ns'],c['er'],c['ey'];old=c.get('old',0)
    def skull(p):
        d=ell(p,(0,-.006,1.032),sk);d=smin(d,ell(p,(0,-.026,ck[3]),ck[:3]),.09)
        return smin(d,ell(p,(0,-.095,ch[0]+.03),(ch[1],.062,.036)),.055)
    def sy(x,z,f=skull):
        y=np.linspace(-.30,.05,1100,dtype=np.float32);q=np.stack([np.full_like(y,x),y,np.full_like(y,z)],-1);m=f(q)<0;return float(y[np.argmax(m)]) if m.any() else .05
    ny=sy(0,ns[3]);EY=sy(EX,EZ)+ER*.77
    def f(p):
        d=skull(p)
        for s in(-1,1):
            d=smin(d,sph(p,(s*EX,EY,EZ),ER*1.10),.020)
            cx=s*(max(sk[0],ck[0]*.97)+.004+er[1]);a=-math.radians(38)*s;q=p-A(cx,.012,er[2]);q=np.stack([q[...,0]*math.cos(a)-q[...,1]*math.sin(a),q[...,0]*math.sin(a)+q[...,1]*math.cos(a),q[...,2]],-1)/er[0]
            e=ell(q,(s*.022,0,0),(.045,.018,.056));e=smax(e,-ell(q,(s*.026,-.017,.004),(.032,.021,.042)),.010);e=smin(e,ell(q,(s*.012,-.006,-.004),(.013,.010,.018)),.010)
            d=smin(d,e*er[0],.016)
        d=smin(d,cap(p,(0,ny+.004,ns[3]+.055),(0,ny-.006,ns[3]+.01),.010,.016),.022)
        d=smin(d,ell(p,(0,ny-ns[4]+.012,ns[3]),(ns[0],ns[1],ns[2])),.014)
        for s in(-1,1): d=smin(d,ell(p,(s*ns[0]*.74,ny-.010,ns[3]-ns[2]*.32),(ns[0]*.50,.019,ns[2]*.52)),.009)
        for s in(-1,1): d=smax(d,-ell(p,(s*ns[0]*.36,ny-ns[4]*.72,ns[3]-ns[2]*1.05),(.0060,.0095,.0070)),.004)
        for s in(-1,1):
            x=p[...,0]-s*EX;z=p[...,2]-EZ;o=(np.sqrt((x/.0385)**2+(z/.0325)**2)-1)*.034;d=smax(d,-np.maximum(o,p[...,1]-(EY+.004)),.005)
        if old:
            for s in(-1,1):
                bz=EZ-ER*1.12;d=smin(d,ell(p,(s*EX*1.02,sy(EX,bz)+.006,bz),(.030,.012,.0085)),.007)      # bags under the eyes
                pts=[(s*x,z) for x,z in((ns[0]*1.02,ns[3]-.004),(ns[0]*1.45,ns[3]-.030),(ns[0]*1.75,ns[3]-.062))];q=[(x,sy(x,z)-.001,z) for x,z in pts]
                for a_,b_ in zip(q,q[1:]): d=smax(d,-cap(p,a_,b_,.0030*old),.008)
            for z in(1.082,1.098):
                q=[(x,sy(x,z+.004*math.cos(x*40))-.0005,z+.004*math.cos(x*40)) for x in np.linspace(-.052,.052,9)]
                for a_,b_ in zip(q,q[1:]): d=smax(d,-cap(p,a_,b_,.0018*old),.005)
        return smin(d,cap(p,(0,.012,.90),(0,.018,.76),.060,.062),.03)
    return f,skull,sy,EY,ny
def head(name):
    c=CH[name];f,skull,sy,EY,ny=headf(c);ns=c['ns'];sk0=A(*SKIN[name]);EX,EZ=c['ey'];rng=np.random.default_rng(len(name)*7+3);warm=sk0*A(1.02,.60,.52);fk=[]
    while len(fk)<c['fr']:
        x=rng.normal(0,.075);z=.985-.12*abs(x)+rng.normal(0,.013)
        if .040<abs(x)<.135: fk.append((x,sy(x,z),z,rng.uniform(.0018,.0034)))
    def col(v):
        k=np.tile(sk0,(len(v),1))
        for s in(-1,1): k=mix(k,warm,.72*np.exp(-(ln((v-A(s*(c['ck'][0]*.66),sy(c['ck'][0]*.66,.955),.952))/A(.050,.07,.036))**2)))
        k=mix(k,warm*A(1,.92,.9),ns[5]*np.exp(-(ln((v-A(0,ny-ns[4]+.010,ns[3]))/(np.array(ns[:3])*1.35))**4)));k=mix(k,warm,.62*ss(max(c['sk'][0],c['ck'][0])+.012,max(c['sk'][0],c['ck'][0])+.05,np.abs(v[:,0])))
        for x,y,z,r in fk: k=mix(k,sk0*A(.62,.42,.32),.55*(1-ss(r*.5,r*1.4,ln(v-A(x,y,z)))))
        for s in(-1,1): k=mix(k,sk0*A(.93,.74,.68),.45*np.exp(-((ln((v-A(s*EX,EY-ER,EZ))/A(.052,.08,.047))-.95)/.16)**2))
        return k
    lo,hi=(-.29,-.26 if name not in('old','gpa') else -.31,.70),(.29,.20,1.21);m=build(f,lo,hi,.0030 if name in('nino','old','gpa','str') else .0036,.40,col,aok=.8)
    # height map of the face (for mouth and brows): y at (x,z)
    gx=np.linspace(-.17,.17,69);gz=np.linspace(.80,1.16,73);y=np.linspace(-.30,.02,321,dtype=np.float32)
    P=np.stack(np.meshgrid(gx,y,gz,indexing='ij'),-1).astype(np.float32);D=skull(P);i=np.argmax(D<0,1);i0=np.maximum(i-1,0)
    a=np.take_along_axis(D,i0[:,None],1)[:,0];b=np.take_along_axis(D,i[:,None],1)[:,0];yy=y[i0]+(y[i]-y[i0])*np.clip(a/(a-b+1e-9),0,1);yy[~(D<0).any(1)]=0
    return m,dict(eye=[EX,EZ,-EY],er=ER,face=dict(x0=-.17,x1=.17,nx=69,z0=.80,z1=1.16,nz=73,d=[round(float(-q),4) for q in yy.ravel()]),skin=list(SKIN[name]),hc=list(c['hc']),chin=c['ch'][0])
# ------------------------------------------------------------ hair: thick clay locks laid over the skull
def hair(name):
    c=CH[name];f,skull,sy,_,_=headf(c);st=c['st'];rng=np.random.default_rng(5);C0=A(0,.0,1.02);V=[];N=[];T=[];AO=[];n0=0
    def surf(phi,th):                                          # phi 0 = front, + = his left; th 0 = top
        d=A(math.sin(th)*math.sin(phi),-math.sin(th)*math.cos(phi),math.cos(th));r=np.linspace(.05,.32,220,dtype=np.float32);q=C0+r[:,None]*d;m=skull(q)<0;return C0+d*float(r[len(r)-1-np.argmax(m[::-1])]),d
    def line(phi):                                             # height where the hair ends
        a=abs((phi+math.pi)%(2*math.pi)-math.pi);F={'old':(1.168,1.03,.875),'mop':(1.120,1.01,.905),'bowl':(1.112,1.0,.90),'swept':(1.135,1.03,.915),'fringe':(1.100,.94,.80),'flat':(1.145,1.03,.93)}[st];
        w1,w2=ss(.75,1.35,a),ss(1.75,2.4,a);h=F[0]+(F[1]-F[0])*w1+(F[2]-F[1])*w2
        if 1.32<a<1.86: h=max(h,1.045 if st!='fringe' else .95)        # free the ears
        return h
    def lock(path,w,th,twist=0,seed=0):
        nonlocal n0;path=np.array(path);k=len(path);M=10;tn=np.gradient(path,axis=0);tn/=ln(tn)[:,None]+1e-9
        up=path-C0;up-=tn*(up*tn).sum(-1,keepdims=True);up/=ln(up)[:,None]+1e-9;sd=np.cross(tn,up);s=np.linspace(0,1,k);W=w*np.minimum(1,(s*5+.35))*(1-ss(.70,1.0,s)*.80);H=th*np.minimum(1,(s*4+.4))*(1-ss(.74,1.0,s)*.70)
        for i in range(k):
            for j in range(M):
                a=2*math.pi*j/M;gr=1+.13*math.cos(a*5+seed);V.append(path[i]+sd[i]*math.cos(a)*W[i]*gr+up[i]*math.sin(a)*H[i]*gr);n=sd[i]*math.cos(a)/max(W[i],1e-4)+up[i]*math.sin(a)/max(H[i],1e-4);N.append(n/(ln(n)+1e-9));AO.append((.45+.55*max(0,math.sin(a)*.5+.5))*(.72+.28*s[i]))
        for i in range(k-1):
            for j in range(M): a=n0+i*M+j;b=n0+i*M+(j+1)%M;T.append((a,a+M,b));T.append((b,a+M,b+M))
        for e,sg in((0,1),(k-1,-1)):
            V.append(path[e]);N.append(tn[e]*(-sg));AO.append(.7);q=n0+k*M+(0 if e==0 else 1)
            for j in range(M): a=n0+e*M+j;b=n0+e*M+(j+1)%M;T.append((q,b,a) if sg<0 else (q,a,b))
        n0+=k*M+2
    def fall(phi,t0,over,drift,off,lift,w,th,seed):            # one lock from the crown down to the hairline
        cr=(.45,.30);zl=line(phi+drift)+over;pts=[]
        # find angle where the surface reaches zl
        ths=np.linspace(.15,2.6,60);zs=np.array([surf(phi+drift,t)[0][2] for t in ths]);te=ths[np.argmax(zs<zl)] if (zs<zl).any() else 2.4
        for s in np.linspace(0,1,9):
            p,d=surf(phi+drift*s,t0+(te-t0)*s);pts.append(p+d*(off+(lift+.005)*ss(.6,1,s)+.008*math.sin(s*3.1)))
        lock(pts,w,th,seed=seed)
    if st in('old','mop','bowl','swept','fringe','flat'):
        for lay,(cnt,over,off,w) in enumerate([(30,0,.010,.036),(25,.026,.019,.037),(18,.066,.027,.038)]):
            for i in range(cnt):
                phi=2*math.pi*(i+.5*(lay%2))/cnt+rng.normal(0,.05);dr={'old':.42,'mop':.30,'bowl':.05,'swept':.75,'fringe':.35,'flat':.12}[st]*(1 if st!='mop' else (1 if math.cos(phi)>-.3 else .4));over2=over+(rng.uniform(-.014,.016) if st!='bowl' else rng.uniform(-.003,.004))
                fall(phi,.05+.10*lay*rng.uniform(.6,1),over2,dr,off,rng.uniform(.002,.014) if st!='bowl' else .002,w*rng.uniform(.85,1.15),.0150,rng.uniform(0,6))
        if st=='mop':                                          # the tuft that never lies down
            for a,b,l in((.6,.5,.055),(.9,.75,.05),(1.25,.45,.045),(.2,.6,.04)):
                p,d=surf(math.pi-.35+a*.2,.40);e=A(.55*b+.35,.55,.75)*l*1.45;lock([p+d*.022+e*s+A(0,0,-.018)*s*s for s in np.linspace(0,1,7)],.012,.009,seed=a)
        if st=='swept':
            for i in range(9):
                x=-.10+.025*i;p,d=surf(math.atan2(x,.09),.62);e=A(.07,-.02,.055-.002*i);lock([p+d*.012+e*s*1.1+A(.03,.02,-.035)*s*s for s in np.linspace(0,1,8)],.026,.015,seed=i)
        if st=='flat':
            for i in range(60):
                a=i*2.4;r=.105*math.sqrt(i/60);p=C0+A(r*math.sin(a),r*math.cos(a)*1.05,.13-r*r*2.);e=A(rng.normal(0,.01),rng.normal(0,.01)-.006,.050);lock([p+e*s for s in np.linspace(0,1,5)],.018,.018,seed=i)
        if st=='fringe':
            for i in range(9):
                p,d=surf(-.75+.19*i,.45);q,d2=surf(-.60+.17*i,1.16+.05*math.sin(i*2));lock([p+(q-p)*s+(d+(d2-d)*s)*(.02+.022*math.sin(s*3.14)) for s in np.linspace(0,1,8)],.024,.012,seed=i)
        # a dark skin cap below, so no scalp shows
        def cp(p):
            d=skull(p)-.008;ph=np.arctan2(p[...,0],-p[...,1]);a=np.abs(ph);F={'old':(1.185,1.045,.895),'mop':(1.142,1.03,.925),'bowl':(1.127,1.015,.92),'swept':(1.150,1.045,.935),'fringe':(1.12,1.0,.83),'flat':(1.16,1.045,.95)}[st];h=F[0]+(F[1]-F[0])*ss(.75,1.35,a)+(F[2]-F[1])*ss(1.75,2.4,a);h=np.where((a>1.2)&(a<1.95),np.maximum(h,1.055),h);return smax(d,h-p[...,2],.01)
        v,n,t,_,o=build(cp,(-.22,-.22,.78),(.22,.20,1.23),.006,.4);V+=list(v);N+=list(n);T+=[tuple(q+n0) for q in tri_check(v,n,t)];AO+=list(o*.6);n0+=len(v)
        V=np.array(V,np.float32);N=np.array(N,np.float32);T=np.array(T,np.int32);AO=np.array(AO,np.float32)
        # every lock closed and facing out
        fn=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]);bad=(fn*N[T].mean(1)).sum(-1)<0;T[bad]=T[bad][:,::-1]
    else:
        def base(p,g):
            d=skull(p)-g;ph=np.abs(np.arctan2(p[...,0],-p[...,1]));F=(1.115,1.04,.92);h=F[0]+(F[1]-F[0])*ss(.75,1.35,ph)+(F[2]-F[1])*ss(1.75,2.4,ph);h=np.where((ph>1.2)&(ph<1.95),np.maximum(h,1.05),h);return smax(d,h-p[...,2],.012)
        if st=='buzz': fn=lambda p:base(p,.007)+.0012*np.sin(p[...,0]*420)*np.sin(p[...,1]*430)*np.sin(p[...,2]*410)
        else:
            B=[];n=70 if st=='curls' else 120;R=.030 if st=='curls' else .024;off=.018 if st=='curls' else .012
            for i in range(n*3):
                z=1-2*(i+.5)/(n*3);ph=i*2.39996;th=math.acos(z);p,d=surf(ph,th);a=abs((ph+math.pi)%(2*math.pi)-math.pi);h=1.112+(1.05-1.112)*ss(.75,1.35,a)+(.945-1.05)*ss(1.75,2.4,a)
                if p[2]>h and not(1.25<a<1.9 and p[2]<1.06): B.append((p+d*off*rng.uniform(.6,1.4),R*rng.uniform(.8,1.2)))
            def fn(p):
                d=base(p,.012)
                for q,r in B: d=smin(d,ln(p-A(*q))-r,.006)
                if st=='curls': d=d+.0022*np.sin(p[...,2]*300+p[...,0]*160)
                return d
        V,N,T,_,AO=build(fn,(-.25,-.25,.80),(.25,.24,1.27),.0050,.45,ao=(.01,.025))
    return (V,N,T,np.ones((len(V),3),np.float32),AO),{}
# ------------------------------------------------------------ bodies. Origin = middle of the hips
BD=dict( # bw belly half width, bf belly front, bb back, hem front, hem side, sh shoulder x, sz shoulder z, legs
 nino=dict(bw=.222,bf=.198,bb=.165,hem=.084,sh=.158,sz=.410,hip=.105,HH=.36,sr=.082,lr=.060,hw=.214,hf=.155,hb=.150,sl=.265,scale=1.,hd=1.),
 cap =dict(bw=.126,bf=.090,bb=.090,hem=.005,sh=.142,sz=.430,hip=.066,HH=.49,sr=.056,lr=.043,hw=.1,hf=.1,hb=.1,sl=.36,scale=1.04,hd=.93),
 keep=dict(bw=.112,bf=.082,bb=.084,hem=.000,sh=.126,sz=.440,hip=.060,HH=.53,sr=.050,lr=.037,hw=.1,hf=.1,hb=.1,sl=.40,scale=1.05,hd=.93),
 glas=dict(bw=.124,bf=.090,bb=.090,hem=.005,sh=.134,sz=.420,hip=.064,HH=.46,sr=.055,lr=.042,hw=.1,hf=.1,hb=.1,sl=.32,scale=1.0,hd=.95),
 tiny=dict(bw=.116,bf=.084,bb=.084,hem=.000,sh=.118,sz=.400,hip=.060,HH=.40,sr=.052,lr=.040,hw=.1,hf=.1,hb=.1,sl=.29,scale=.90,hd=1.02),
 boss=dict(bw=.148,bf=.104,bb=.106,hem=.005,sh=.188,sz=.470,hip=.078,HH=.55,sr=.074,lr=.058,hw=.1,hf=.1,hb=.1,sl=.40,scale=1.28,hd=.83),
 buzz=dict(bw=.134,bf=.094,bb=.098,hem=.000,sh=.164,sz=.470,hip=.070,HH=.56,sr=.064,lr=.050,hw=.1,hf=.1,hb=.1,sl=.42,scale=1.24,hd=.83),
 long=dict(bw=.118,bf=.084,bb=.088,hem=-.005,sh=.144,sz=.480,hip=.062,HH=.59,sr=.054,lr=.043,hw=.1,hf=.1,hb=.1,sl=.45,scale=1.26,hd=.83),
 gk  =dict(bw=.140,bf=.100,bb=.100,hem=.000,sh=.172,sz=.465,hip=.074,HH=.54,sr=.068,lr=.052,hw=.1,hf=.1,hb=.1,sl=.40,scale=1.25,hd=.84),
 old =dict(bw=.140,bf=.116,bb=.104,hem=-.045,sh=.146,sz=.465,hip=.070,HH=.57,sr=.060,lr=.044,hw=.1,hf=.1,hb=.1,sl=.9,scale=1.27,hd=.85),
 str =dict(bw=.124,bf=.092,bb=.092,hem=-.030,sh=.138,sz=.440,hip=.064,HH=.52,sr=.058,lr=.042,hw=.1,hf=.1,hb=.1,sl=.9,scale=1.10,hd=.90))
def torsof(b,o=0.):
    zb=.20 if b['bf']>.16 else .22
    def f(p):
        z=p[...,2];zz=np.where(z<zb,zb-(zb-z)*.32,z);y=p[...,1];bf=np.where(y<0,b['bf'],b['bb'])+o;q=np.stack([p[...,0]/(b['bw']+o),y/bf,(zz-zb)/(.225+o)],-1);m=b['bw']*.8;d=(ln(q)-1)*m
        s=b['sh'];d2=ell(p,(0,.006,b['sz']-.012),(s+.018+o,max(.080,b['bf']*.60)+o,.076+o));d=smin(d,d2,.11)
        return smin(d,cap(p,(-s*.72,.008,b['sz']+.004),(s*.72,.008,b['sz']+.004),.056+o,.056+o),.04)
    return f
def shirt(name):
    b=BD[name];T0=torsof(b);T1=torsof(b,-.007);zb=b['sz']
    def fold(p):
        x,y,z=p[...,0],p[...,1],p[...,2];an=np.arctan2(x,-y);low=ss(.24,.02,z);k=.55
        return k*(.0055*low*np.sin(an*6+np.sin(z*16)*1.2)+.0026*low*np.sin(an*11+z*26))+.0032*np.sin((z*1.+np.abs(x)*1.6)*62+np.sin(an*3))*np.exp(-((np.abs(x)-b['sh']*.8)/.045)**2)*ss(zb+.02,zb-.10,z)*ss(zb-.26,zb-.14,z)+.0016*np.sin(z*70+x*30+np.sin(y*30)*1.5)*np.exp(-((z-.16)/.07)**2)
    def f(p):
        o=fold(p);d=smax(T0(p)+o,-(T1(p)+o),.002);an=np.arctan2(p[...,0],-p[...,1])
        d=smax(d,(b['hem']+(.030*np.sin(np.abs(an))**2 if name=='nino' else 0)+.007*np.sin(an*3+1))-p[...,2],.004)
        q=p-A(0,-.006,zb+.075);d=smax(d,-(np.sqrt((q[...,0]/.082)**2+(q[...,1]/.078)**2+(q[...,2]/.060)**2)-1)*.058,.004)
        an2=np.arctan2(q[...,0]/.080,q[...,1]/.076);c=np.stack([.079*np.sin(an2),.075*np.cos(an2),-.018+.020*np.cos(an2)],-1);return smin(d,ln(q-c)-.0070,.005)
    def col(v):
        n=.5+.5*np.sin(v[:,0]*31+np.sin(v[:,2]*27)*2)*np.sin(v[:,2]*23+v[:,1]*20);k=np.ones((len(v),3),np.float32)*(1-.10*n)[:,None];hemd=v[:,2]-b['hem'];return mix(k,A(.62,.52,.42),.42*ss(.09,.0,hemd)*(.5+.5*np.sin(v[:,0]*40+v[:,1]*23)))
    w=b['bw']+.05;return build(f,(-w,-b['bf']-.05,min(b['hem'],0)-.03),(w,b['bb']+.05,zb+.12),.0034,.42,col,ao=(.01,.03)),dict(BD[name])
def shorts(name):
    b=dict(BD[name]);nn=name=='nino';b['hw']=b['bw']-.010 if nn else b['bw']*.94-.014;b['hf']=b['bf']-.013 if nn else b['bf']*.94-.014;b['hb']=b['bb']-.010 if nn else b['bb']*.94-.012
    def f(p):
        def g(o):
            y=p[...,1];z=p[...,2];tp=1-.34*ss(.035,-.075,z);zz=np.where(z>.02,.02+(z-.02)*.12,z);bf=np.where(y<0,b['hf']*tp,b['hb']*(1-(1-tp)*.5))+o;d=(np.sqrt((p[...,0]/(b['hw']+o))**2+(y/bf)**2+((zz-.01)/(.095+o))**2)-1)*b['hw']*.8;return d
        an=np.arctan2(p[...,0],-p[...,1]);w=.0025*np.sin(an*9+p[...,2]*20);d=smax(g(0)+w,-(g(-.008)+w),.002);return smax(d,p[...,2]-((.112-.050*np.exp(-(an/.95)**2)) if nn else b['hem']+.045),.004)
    return build(f,(-b['hw']-.03,-b['hf']-.03,-.13),(b['hw']+.03,b['hb']+.03,.13),.0040,.4,None,ao=(.01,.03)),{}
def belly(name):
    b=BD[name];T=torsof(b,-.021);f=lambda p:smax(smax(T(p),p[...,2]-.20,.004),.040-p[...,2],.004)
    return build(f,(-.24,-.22,-.04),(.24,.19,.28),.006,.4,lambda v:np.tile(A(*SKIN[name]),(len(v),1)),ao=(.02,.05)),{}
# ------------------------------------------------------------ hands: wrist at 0, fingers along +z, palm to -y, thumb to +x (right hand seen from the back)
def hand(pose):
    C={'relax':(.42,.10,.0),'fist':(1.75,.06,.0),'flat':(.10,.0,1.),'grip':(1.12,.05,.35),'point':(1.75,0,0)}[pose]
    def f(p):
        o=box(p,(0,0,.036),(.0335,.0165,.032),.0155);o=smin(o,cap(p,(0,0,-.02),(0,0,.02),.0250,.0235),.016)
        for i,(x,l) in enumerate([(.0225,.043),(.0078,.050),(-.0074,.047),(-.0218,.036)]):
            a=C[0]+C[1]*i
            if pose=='point' and i==0: a=.06
            sp=C[2]*(x*.55);k=(x*1.04,0,.062);u=(x*1.10+sp*.6,-l*.52*math.sin(a),.062+l*.52*math.cos(a));e=(x*1.10+sp*1.25,u[1]-l*.56*math.sin(a*1.95),u[2]+l*.56*math.cos(a*1.95))
            o=smin(o,smin(cap(p,k,u,.0128,.0122),cap(p,u,e,.0122,.0108),.004),.0050)
        th={'relax':((.045,-.012,.046),(.049,-.020,.066)),'fist':((.040,-.026,.046),(.020,-.040,.056)),'point':((.040,-.026,.046),(.020,-.040,.056)),'flat':((.056,-.004,.040),(.072,-.006,.058)),'grip':((.044,-.026,.044),(.042,-.046,.058))}[pose]
        o=smin(o,smin(cap(p,(.022,-.003,.016),th[0],.0145,.0132),cap(p,th[0],th[1],.0132,.0112),.004),.010);return o
    return build(f,(-.055,-.075,-.05),(.095,.035,.135),.0021,.40,lambda v:mix(np.ones((len(v),3)),A(.98,.80,.74),.55*ss(.085,.12,v[:,2])),ao=(.006,.014)),{}
# ------------------------------------------------------------ shoes: ankle joint at 0,0,.066; sole on 0; toe to -y
def shoe(kind):
    worn=kind=='bootw';kind='boot' if worn else kind;hole=kind=='hole';kind='dark' if hole else kind;boot=kind=='boot';S=(1.45,1.27,1.27) if not boot else (1.42,1.36,1.36);pal=dict(dark=((.045,.040,.038),(.20,.17,.14),(.17,.075,.045),(.62,.56,.44)),white=((.62,.60,.55),(.12,.22,.42),(.62,.60,.55),(.70,.68,.62)),red=((.42,.05,.035),(.70,.67,.60),(.42,.05,.035),(.68,.64,.55)),black=((.022,.022,.026),(.55,.53,.50),(.022,.022,.026),(.09,.09,.09)),boot=((.150,.045,.020),(.25,.095,.045),(.080,.026,.013),(.035,.018,.011)),wrk=((.10,.13,.07),(.55,.50,.40),(.10,.13,.07),(.60,.55,.45)))[kind];oy=.030;t=.018
    Sm=min(S);q_=lambda p:(p-A(0,oy,0))/A(*S)
    def up(q):
        d=ell(q,(0,-.070,.030),(.040,.058,.034));d=smin(d,ell(q,(0,.018,.036),(.034,.040,.040)),.03);d=smin(d,cap(q,(0,.016,.04),(0,.020,.074 if not boot else .084),.032,.034),.02);d=smax(d,-cap(q,(0,.018,.060),(0,.024,.13),.0265,.029),.004);return smax(d,.010-q[...,2],.004)
    def f(p):
        q=q_(p);d=up(q);
        # panels as grooves
        for yy,sl in(((-.088),0),((-.052),.35)): d=smax(d,-(np.abs(q[...,1]-yy+sl*np.abs(q[...,0]))-.0010),.0012)
        r=smin((np.sqrt((q[...,0]/.0435)**2+((q[...,1]+.068)/.0645)**2)-1)*.0435,(np.sqrt((q[...,0]/.0365)**2+((q[...,1]-.018)/.0435)**2)-1)*.0365,.025);s=smax(r,np.abs(q[...,2]-t/2)-t/2,.004);d=np.minimum(d,s)
        if hole: w=ell(q,(-.010,-.118,.046),(.0165,.022,.0165));d=smax(d,-(w+.0022*np.sin(q[...,0]*520+1)*np.sin(q[...,1]*430+q[...,2]*500)),.0015)
        if worn: d=smax(d,-(ell(q,(-.0615,-.066,.016),(.0215,.046,.030))+.0012*np.sin(q[...,1]*310+q[...,2]*200)*np.sin(q[...,2]*390+1)),.003)
        if boot:
            for x,y in((-.022,-.100),(.022,-.100),(-.026,-.058),(.026,-.058),(-.018,.03),(.018,.03)): d=np.minimum(d,smax(ln(q[...,:2]-A(x,y))-.0072,np.abs(q[...,2]+.003)-.007,.002))
        return d*Sm
    def col(v):
        q=q_(v);k=np.tile(A(*pal[0]),(len(v),1));hh=ell(q,(-.010,-.118,.046),(.0175,.023,.0175)) if hole else None;k=np.where((q[:,1]<-.052-.35*np.abs(q[:,0]))[:,None]&(q[:,1]>-.088)[:,None],A(*pal[2]),k);w=ss(.35,.8,.5+.5*np.sin(q[:,0]*140+np.sin(q[:,1]*90)*2)*np.sin(q[:,1]*75+q[:,2]*60));k=mix(k,A(*pal[1]) if boot or kind=='dark' else k*.8,(.55 if boot else .35)*w)
        if not boot: st=np.abs(q[:,1]+.030-(q[:,2]-.04)*.45)<.0062;k=np.where((st&(np.abs(q[:,0])>.018)&(q[:,2]>.018))[:,None],A(*pal[1]),k)
        k=np.where((q[:,2]<t+.0005)[:,None]&(up(q)>.0006)[:,None],A(*pal[3])*(1-.35*w[:,None]),k);k=mix(k,A(.30,.22,.15),(.30 if not boot else .25)*ss(.030,.0,q[:,2]));
        if worn:
            x,y,z=q[:,0],q[:,1],q[:,2];n1=.5+.5*np.sin(y*170+np.sin(z*210)*2)*np.sin(z*260+y*60);n2=.5+.5*np.sin(y*620+z*300)*np.sin(z*820-y*200)
            fr=ss(-.078,-.094,y)*ss(t-.001,t+.002,z);k=mix(k,A(.215,.062,.024)*(1+.06*n1)[:,None],.92*fr)                                 # the front: almost new
            e=np.sqrt(((y+.064)/.056)**2+((z-.026)/.026)**2)+.30*(n1-.5);m=ss(1.12,.72,e)*ss(-.012,-.024,x);k=mix(k,A(.50,.335,.20)*(1-.35*n2)[:,None],.95*m)   # the outside: bare leather
            e2=np.sqrt(((y+.066)/.034)**2+((z-.018)/.016)**2)+.35*(n2-.5);m2=ss(1.05,.7,e2)*ss(-.014,-.026,x);k=mix(k,A(.66,.52,.37)*(1-.25*n1)[:,None],.9*m2)
            sc=np.exp(-((np.sin(y*240+z*130+n1*1.5))/.10)**2)*ss(1.5,.9,e)*ss(-.010,-.022,x);k=mix(k,A(.10,.045,.022),.55*sc)
        return mix(k,A(.010,.007,.006),ss(.001,-.002,hh)) if hole else k
    m1=build(f,(-.075,-.20,-.02),(.075,.12,.17),.0027,.42,col,ao=(.008,.02))
    def lac(p):
        q=q_(p);d=np.full(q.shape[:-1],9,np.float32);yl=(-.044,-.030,-.017,-.005) if not boot else (-.054,-.041,-.029,-.018);z=np.linspace(.13,.02,300,dtype=np.float32)
        for i,y in enumerate(yl):
            P=[]
            for x in(-.019,-.0095,0,.0095,.019): l=np.stack([np.full_like(z,x),np.full_like(z,y+.006*(x/.02)*(1 if i%2 else -1)),z],-1);P.append(l[np.argmax(up(l)<0)]+A(0,0,.0018))
            for a,b in zip(P,P[1:]): d=np.minimum(d,cap(q,a,b,.0031))
        k=P[2]+A(0,-.004,.005);d=np.minimum(d,ell(q,k,(.0065,.0055,.0055)))
        for s in(-1,1):
            for L,r in(([k,k+A(s*.018,-.006,.010),k+A(s*.030,-.010,.001),k+A(s*.018,-.012,-.006),k],.0027),([k,k+A(s*.014,-.016,-.006),k+A(s*.034,-.022,-.022)]+([k+A(s*.040,-.034,-.045)] if boot else []),.0026)):
                for a,b in zip(L,L[1:]): d=np.minimum(d,cap(q,a,b,r))
        return d*Sm
    m2=build(lac,(-.075,-.15,.03),(.075,.06,.175),.0021,.45,lambda v:np.tile(A(.70,.62,.47) if boot or kind in('dark','wrk') else A(.80,.78,.72),(len(v),1)),ao=(.005,.012))
    n=len(m1[0]);return (np.vstack([m1[0],m2[0]]),np.vstack([m1[1],m2[1]]),np.vstack([m1[2],m2[2]+n]),np.vstack([m1[3],m2[3]]),np.concatenate([m1[4],m2[4]])),{}
def sockfoot(_):                                                # a foot in the thickest sock
    S=(1.40,1.28,1.25)
    def f(p):
        q=(p-A(0,.030,0))/A(*S);d=ell(q,(0,-.062,.030),(.037,.058,.029));d=smin(d,ell(q,(0,.016,.034),(.032,.038,.034)),.03);d=smin(d,cap(q,(0,.016,.04),(0,.020,.085),.031,.033),.02)
        d=smin(d,ell(q,(.012,-.104,.029),(.021,.022,.023)),.012);d=smax(d,.004-q[...,2],.006);z=q[...,2];y=q[...,1]
        return (d+.0016*np.sin((z*.9+y*.55)*210+np.sin(q[...,0]*60))*ss(.0,.05,z)*ss(-.03,.03,y)+.0005*np.sin(q[...,0]*900))*min(S)
    def col(v):
        q=(v-A(0,.030,0))/A(*S);B=A(.085,.155,.290);k=np.tile(B,(len(v),1));k=mix(k,A(.60,.53,.41),ss(-.086,-.090,q[:,1]+.004*np.sin(q[:,0]*200)));k=mix(k,A(.60,.53,.41),(1-ss(.026,.029,ln(q-A(0,.052,.020)))));e=np.maximum(np.abs(q[:,0]-.010)-.012,np.abs(q[:,1]+.066)-.011);k=mix(k,A(.50,.085,.055),(e<0)*(q[:,2]>.03)*1.);return mix(k,A(.30,.22,.15),.35*ss(.02,.0,q[:,2]))
    return build(f,(-.075,-.19,-.01),(.075,.12,.165),.0027,.42,col,ao=(.008,.02)),{}
def beard(_):                                                   # the old man's short white beard
    c=CH['old'];f0,skull,sy,_,_=headf(c);ch=c['ch'][0]
    def f(p):
        x,y,z=p[...,0],p[...,1],p[...,2];ph=np.abs(np.arctan2(x,-y+.03));n=.0045*np.sin(ph*38*np.sign(x)+np.sin(z*60)*1.5)*np.sin(z*95+x*30)+.0022*np.sin(x*260+z*120)
        g=.014+.018*ss(.90,.79,z)*ss(1.0,.2,ph);h=ch+.052+.155*ss(.42,1.10,ph);d=skull(p)-g+n;d=smax(d,z-h,.014);return smax(d,(ph-1.42)*.12,.01)
    def col(v): n=.5+.5*np.sin(v[:,0]*190+np.sin(v[:,2]*120)*2);return np.ones((len(v),3))*(.84+.16*n)[:,None]
    return build(f,(-.20,-.26,.66),(.20,.06,1.03),.0036,.5,col,ao=(.006,.016)),{}
def hood(_):                                                    # the stranger: a hood with only dark inside
    def sh(p,o): d=ell(p,(0,.012,1.00),(.178+o,.182+o,.200+o));d=smin(d,ell(p,(0,.06,1.12),(.06+o,.09+o,.08+o)),.07);return smin(d,cap(p,(0,.03,.86),(0,.03,.77),.125+o,.150+o),.06)
    def f(p):
        d=smax(sh(p,0),-sh(p,-.014),.004);a=ell(p,(0,-.20,.985),(.118,.135,.150));d=smax(d,-a,.012);an=np.arctan2(p[...,0],p[...,2]-.985);return d+.0008*np.sin(an*9+p[...,1]*20)
    return build(f,(-.26,-.26,.66),(.26,.27,1.27),.0046,.4,None,ao=(.01,.03)),{}
def barefoot(_):                                                # Nino's right foot, no shoe, no sock. Big toe on his left side (+x)
    S=1.36;TO=[(.0235,-.117,.0150,.0155,.0205),(.0060,-.1215,.0118,.0108,.0165),(-.0085,-.1165,.0112,.0102,.0150),(-.0210,-.1080,.0106,.0096,.0138),(-.0325,-.0960,.0104,.0094,.0128)]
    def f(p):
        q=(p-A(0,.030,0))/S;x,y,z=q[...,0],q[...,1],q[...,2]
        d=ell(q,(.002,-.064,.020),(.0385,.046,.0215));d=smin(d,ell(q,(-.002,-.020,.024),(.030,.050,.026)),.022);d=smin(d,ell(q,(0,.024,.025),(.0285,.031,.027)),.024)
        d=smin(d,cap(q,(0,-.050,.032),(0,.004,.058),.018,.026),.024);d=smin(d,cap(q,(0,.002,.045),(0,.0,.092),.0345,.0335),.022)
        for s in(-1,1): d=smin(d,sph(q,(s*.0315,.003,.052),.0095),.010)
        d=smax(d,-ell(q,(.036,-.022,.000),(.020,.034,.013)),.014)
        for i,(tx,ty,tz,r,l) in enumerate(TO):
            t=smin(cap(q,(tx*.90,ty+.034,tz+.003),(tx,ty+.006,tz+.001),r*.90,r*.93),ell(q,(tx,ty,tz),(r*1.06,r*1.20,r*.98)),.004);d=smin(d,t,.0032)
            n=ell(q,(tx,ty-r*.30,tz+r*.86),(r*.62,r*.66,r*.26));d=smax(d,-n,.0012)
        return smax(d,-z+.0005,.006)*S
    def col(v):
        q=(v-A(0,.030,0))/S;sk=A(*SKIN['nino']);k=np.tile(sk,(len(v),1));w=sk*A(1.0,.72,.66)
        for tx,ty,tz,r,l in TO:
            k=mix(k,w,.55*np.exp(-(ln((q-A(tx,ty-r*.3,tz))/(r*1.5))**4)));e=ln((q-A(tx,ty-r*.34,tz+r*.72))/A(r*.60,r*.64,r*.42));k=mix(k,A(.90,.70,.60),.95*(1-ss(.86,1.02,e)))
        k=mix(k,w,.35*np.exp(-(ln((q-A(0,.045,.022))/.022)**2)));n=.5+.5*np.sin(q[:,0]*190+np.sin(q[:,1]*120)*2)*np.sin(q[:,1]*150+q[:,2]*130)
        k=mix(k,A(.30,.24,.12),.42*ss(.020,.002,q[:,2])*(.5+.5*n));k=mix(k,A(.20,.26,.07),.30*ss(.014,.002,q[:,2])*n)
        pl=np.maximum(np.abs(q[:,0]+.0150)-.0155,np.abs(q[:,1]+.066-.35*(q[:,0]+.015))-.0085);return np.where(((pl<0)&(q[:,2]>.022))[:,None],A(.78,.58,.40),k)
    return build(f,(-.085,-.20,-.01),(.085,.12,.155),.0021,.42,col,ao=(.006,.016)),{}
def hooddown(_):                                                # the same hood, lying on his back and shoulders
    def f(p):
        an=np.arctan2(p[...,0],p[...,1]-.0);a=np.abs(an);k=ss(2.9,.7,a);R=.100+.034*k;r=.019+.030*k;c=np.stack([R*1.04*np.sin(an),.004+R*np.cos(an)*1.02,.782+.030*k-.020*ss(1.8,3.1,a)],-1);q=p-c
        d=np.sqrt((q[...,0]**2+q[...,1]**2)+(q[...,2]/1.05)**2)-r;d=smin(d,ell(p,(0,.158,.772),(.086,.050,.082)),.045);return (d+.0035*np.sin(an*7+p[...,2]*50)*k+.0016*np.sin(p[...,2]*140+np.sin(an*5)*2)*k)*.9
    return build(f,(-.24,-.18,.64),(.24,.25,.90),.0036,.4,None,ao=(.01,.03)),{}
def flatcap(_):                                                 # the other old man's flat cap
    f0,skull,sy,_a,_b=headf(CH['gpa'])
    def f(p):
        x,y,z=p[...,0],p[...,1],p[...,2];zl=1.108-.10*(y+.02)+.0*x;d=skull(p)-.030;t=ell(p,(0,-.022,1.164),(.204,.216,.080));d=smin(d,t,.03);d=smax(d,zl-z,.012);d=smax(d,-(skull(p)-.016),.004)
        b=ell(p,(0,-.150,1.118),(.112,.092,.020));b=smax(b,np.abs(z-(1.116+.25*(y+.15)+1.2*x*x*-1.))-.0065,.005);return smin(d,b,.012)
    def col(v): n=.5+.5*np.sin(v[:,0]*260)*np.sin(v[:,1]*260);return np.ones((len(v),3))*(.80+.20*n)[:,None]
    return build(f,(-.24,-.29,1.02),(.24,.22,1.26),.0038,.45,col,ao=(.006,.02)),{}
def moust(_):
    c=CH['gpa'];f0,skull,sy,EY,ny=headf(c);zc=c['ns'][3]-c['ns'][2]-.014
    def f(p):
        x,y,z=p[...,0],p[...,1],p[...,2];a=np.abs(x);zz=zc-.9*a*a/.07-.10*a;h=.0165*np.sqrt(np.clip(1-(a/.074)**2,0,1))+.0015;d=np.maximum(np.abs(z-zz)-h,a-.074);s=skull(p)-.0165-.004*np.cos(a*30)+.0016*np.sin(x*420+z*80);return smax(s,d,.006)
    return build(f,(-.10,-.26,.84),(.10,-.02,1.0),.0026,.5,lambda v:np.ones((len(v),3))*(.84+.16*np.sin(v[:,0]*300))[:,None],ao=(.004,.01)),{}
def ball():
    ph=(1+5**.5)/2;pe=[]
    for a in(-1,1):
        for b in(-ph,ph): pe+=[(0,a,b),(a,b,0),(b,0,a)]
    pe=np.array(pe);pe/=np.linalg.norm(pe[0]);hx=[]
    for i in range(12):
        for j in range(i):
            for k in range(j):
                if min(pe[i]@pe[j],pe[j]@pe[k],pe[i]@pe[k])>.4: h=pe[i]+pe[j]+pe[k];hx.append(h/np.linalg.norm(h))
    F=np.vstack([pe/2.327,np.array(hx)/2.267]).astype(np.float32);BR=.098;rg=np.random.default_rng(4);sh=1-.20*rg.random(32)
    def info(p): u=p@F.T;o=np.sort(u,-1);l=ln(p)+1e-6;return (o[...,-1]-o[...,-2])/l,u.argmax(-1)
    strips=[((.2,-.85,.5),(.9,.25,.2)),((.75,-.6,-.2),(-.3,.4,.85)),((-.6,-.75,.1),(.3,-.6,.75))]
    def tape(p):
        d=np.full(p.shape[:-1],9.,np.float32);u=p/(ln(p)[...,None]+1e-6)
        for c,x in strips: c=np.array(c)/np.linalg.norm(c);x=np.array(x)-c*np.dot(x,c);x/=np.linalg.norm(x);y=np.cross(c,x);a=u@x.astype(np.float32);b=u@y.astype(np.float32);d=np.minimum(d,np.where(u@c.astype(np.float32)>0,np.maximum(np.abs(a)-.62,np.abs(b)-.15),9))
        return d
    def f(p): s,_=info(p);return ln(p)-BR*(1-.028*np.exp(-(s/.012)**2)*(tape(p)>0))-.0012*(1-ss(-.02,.01,tape(p)))
    def col(v):
        s,i=info(v);k=np.where((i<12)[:,None],A(.055,.050,.050),A(.62,.55,.42))*sh[i][:,None];u=v/BR;w=.5+.5*np.sin(u[:,0]*9+np.sin(u[:,1]*11)*2)*np.sin(u[:,2]*8+u[:,1]*5);k=mix(k,A(.24,.16,.10),.45*ss(.5,1,w));k=mix(k,A(.04,.03,.025),.8*np.exp(-(s/.010)**2));return mix(k,A(.74,.71,.62),ss(.012,-.004,tape(v)))
    return build(f,(-.105,)*3,(.105,)*3,.0021,.6,col,ao=(.004,.01)),dict(r=BR)
JOBS={}
for n in CH:
    JOBS['head_'+n]=(head,n);JOBS['hair_'+n]=(hair,n)
    if n in BD: JOBS['shirt_'+n]=(shirt,n);JOBS['shorts_'+n]=(shorts,n)
JOBS['shirt_str']=(shirt,'str');JOBS['shorts_str']=(shorts,'str');JOBS['belly_nino']=(belly,'nino')
for h in('relax','fist','flat','grip','point'): JOBS['hand_'+h]=(hand,h)
JOBS['sockfoot']=(sockfoot,0);JOBS['beard']=(beard,0);JOBS['hood']=(hood,0);JOBS['barefoot']=(barefoot,0);JOBS['hooddown']=(hooddown,0);JOBS['flatcap']=(flatcap,0);JOBS['moust']=(moust,0)
for s in('dark','white','red','black','boot','wrk','hole','bootw'): JOBS['shoe_'+s]=(shoe,s)
def run(k):
    fn,a=JOBS.get(k,(None,None))
    m,meta=ball() if k=='ball' else fn(a);v,n,t,c,o=m;t=tri_check(v,n,t);np.savez(f'{ROOT}/{k}.npz',v=v,n=n,t=t,c=c,o=o,meta=json.dumps(meta));return k,len(v)
def pack(names):                                               # new or changed parts are added to episode 2's file
    B0=ROOT+'/../../shoe/assets';man=json.load(open(B0+'/models.json'));buf=[open(B0+'/models.bin','rb').read()];o=[len(buf[0])]
    def add(a): b=a.tobytes();b+=b'\0'*(-len(b)%4);q=o[0];buf.append(b);o[0]+=len(b);return q
    import glob
    for k in sorted(os.path.basename(f)[:-4] for f in glob.glob(ROOT+'/*.npz')):
        z=np.load(f'{ROOT}/{k}.npz');v,n=z['v'],z['n'];v3=np.stack([v[:,0],v[:,2],-v[:,1]],-1).astype('<f4');n3=(np.clip(np.stack([n[:,0],n[:,2],-n[:,1]],-1),-1,1)*127).astype('i1');n4=np.hstack([n3,np.zeros((len(n3),1),'i1')])
        c=np.clip(z['c'],0,1);c4=np.hstack([(np.sqrt(c)*255).astype('u1'),(z['o'][:,None]*255).astype('u1')]);man[k]=dict(nv=len(v),nt=len(z['t'])*3,p=add(v3),n=add(n4),c=add(c4),i=add(z['t'].astype('<u4')),meta=json.loads(str(z['meta'])))
    open(f'{ROOT}/models.bin','wb').write(b''.join(buf));json.dump(man,open(f'{ROOT}/models.json','w'));print('packed',o[0]//2**20,'MB')
if __name__=='__main__':
    want=[k for k in list(JOBS)+['ball'] if len(sys.argv)<2 or any(k.startswith(a) or k.endswith('_'+a) for a in sys.argv[1].split(','))]
    with ProcessPoolExecutor(4) as ex:
        for r in ex.map(run,want): print(*r,end='; ',flush=True)
    print();pack(want)
