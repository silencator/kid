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
SKIN=dict(leo=(.70,.415,.275),gran=(.74,.475,.345),coach=(.66,.395,.275),ma=(.40,.225,.135),mb=(.80,.55,.41),mc=(.68,.43,.29),ra=(.72,.47,.33),rb=(.33,.18,.11),rc=(.82,.58,.45),big=(.76,.50,.37),doc=(.78,.54,.42))
CH=dict( # sk skull w,d,h | ck cheek w,d,h,z | ch chin z,w | ns nose w,d,h,z,out,red | er ear size,out,z | ey eye x,z | ER eye size | hc hair colour, st style | old wrinkles
 leo =dict(sk=(.156,.162,.152),ck=(.150,.146,.098,.928),ch=(.838,.058),ns=(.021,.027,.021,.984,.027,.55),er=(1.16,.002,.972),ey=(.070,1.020),ER=.042,fr=9,hc=(.055,.026,.017),st='leo'),
 gran=dict(sk=(.146,.154,.150),ck=(.152,.146,.108,.912),ch=(.795,.082),ns=(.036,.048,.035,.966,.042,.60),er=(.80,-.004,.962),ey=(.060,1.016),ER=.0355,fr=0,hc=(.30,.30,.32),st='gran',old=1.),
 coach=dict(sk=(.142,.156,.150),ck=(.146,.148,.118,.892),ch=(.764,.086),ns=(.036,.056,.035,.960,.050,.85),er=(.88,.0,.962),ey=(.060,1.004),ER=.0355,fr=0,hc=(.17,.17,.18),st='ring',old=1.2,beard=1),
 ma  =dict(sk=(.150,.160,.152),ck=(.138,.146,.100,.925),ch=(.822,.058),ns=(.034,.032,.023,.980,.028,.12),er=(.84,-.004,.98),ey=(.072,1.024),ER=.045,fr=0,hc=(.013,.010,.010),st='curls'),
 mb  =dict(sk=(.146,.160,.150),ck=(.140,.140,.098,.925),ch=(.812,.052),ns=(.021,.034,.024,.982,.034,.40),er=(.98,.0,.975),ey=(.070,1.024),ER=.044,fr=22,hc=(.30,.115,.030),st='bowl'),
 mc  =dict(sk=(.150,.158,.146),ck=(.150,.146,.104,.920),ch=(.815,.072),ns=(.028,.036,.027,.976,.034,.45),er=(.88,.0,.972),ey=(.071,1.020),ER=.044,fr=0,hc=(.020,.014,.012),st='flat'),
 ra  =dict(sk=(.142,.160,.156),ck=(.130,.138,.106,.912),ch=(.785,.050),ns=(.022,.046,.034,.970,.040,.35),er=(.86,-.004,.972),ey=(.067,1.024),ER=.043,fr=0,hc=(.022,.015,.012),st='fringe'),
 rb  =dict(sk=(.146,.158,.150),ck=(.140,.142,.100,.915),ch=(.795,.066),ns=(.034,.036,.026,.972,.032,.12),er=(.86,-.004,.97),ey=(.069,1.022),ER=.044,fr=0,hc=(.012,.010,.010),st='buzz'),
 rc  =dict(sk=(.148,.160,.150),ck=(.146,.142,.100,.922),ch=(.810,.060),ns=(.024,.034,.026,.980,.034,.5),er=(1.02,.0,.975),ey=(.071,1.024),ER=.044,fr=20,hc=(.42,.24,.075),st='swept'),
 big =dict(sk=(.150,.160,.142),ck=(.158,.150,.118,.895),ch=(.772,.100),ns=(.038,.046,.034,.966,.040,.55),er=(.88,.0,.962),ey=(.066,1.014),ER=.040,fr=0,hc=(.050,.026,.016),st='flat'),
 doc =dict(sk=(.142,.158,.156),ck=(.134,.142,.112,.900),ch=(.768,.060),ns=(.026,.052,.036,.962,.046,.35),er=(.90,.0,.965),ey=(.062,1.014),ER=.037,fr=0,hc=(.10,.075,.060),st='swept',old=.7))
def headf(c):
    ER=c["ER"];old=c.get("old",0)
    sk,ck,ch,ns,er,(EX,EZ)=c['sk'],c['ck'],c['ch'],c['ns'],c['er'],c['ey']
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
                for k in(-1,0,1): x0=s*(EX+ER*1.12);x1=s*(EX+ER*1.75);z1=EZ-.004+k*.014;d=smax(d,-cap(p,(x0,sy(x0,EZ+k*.006),EZ+k*.006),(x1,sy(x1,z1),z1),.0016*old),.004)
            for z in(1.082,1.098):
                q=[(x,sy(x,z+.004*math.cos(x*40))-.0005,z+.004*math.cos(x*40)) for x in np.linspace(-.052,.052,9)]
                for a_,b_ in zip(q,q[1:]): d=smax(d,-cap(p,a_,b_,.0018*old),.005)
        return smin(d,cap(p,(0,.012,.90),(0,.018,.74),.056 if c['st']=='leo' else .066,.058 if c['st']=='leo' else .070),.03)
    return f,skull,sy,EY,ny
def head(name):
    c=CH[name];ER=c['ER'];f,skull,sy,EY,ny=headf(c);ns=c['ns'];sk0=A(*SKIN[name]);EX,EZ=c['ey'];rng=np.random.default_rng(len(name)*7+3);warm=sk0*A(1.02,.60,.52);fk=[]
    while len(fk)<c['fr']:
        x=rng.normal(0,.075);z=.985-.12*abs(x)+rng.normal(0,.013)
        if .040<abs(x)<.135: fk.append((x,sy(x,z),z,rng.uniform(.0018,.0034)))
    def col(v):
        k=np.tile(sk0,(len(v),1))
        for s in(-1,1): k=mix(k,warm,.72*np.exp(-(ln((v-A(s*(c['ck'][0]*.66),sy(c['ck'][0]*.66,.955),.952))/A(.050,.07,.036))**2)))
        k=mix(k,warm*A(1,.92,.9),ns[5]*np.exp(-(ln((v-A(0,ny-ns[4]+.010,ns[3]))/(np.array(ns[:3])*1.35))**4)));k=mix(k,warm,.62*ss(max(c['sk'][0],c['ck'][0])+.012,max(c['sk'][0],c['ck'][0])+.05,np.abs(v[:,0])))
        for x,y,z,r in fk: k=mix(k,sk0*A(.62,.42,.32),.55*(1-ss(r*.5,r*1.4,ln(v-A(x,y,z)))))
        for s in(-1,1): k=mix(k,sk0*A(.93,.74,.68),.45*np.exp(-((ln((v-A(s*EX,EY-ER,EZ))/A(.052,.08,.047))-.95)/.16)**2))
        if c.get('beard'): bw=(1-ss(.8,1.15,np.sqrt((v[:,0]/.042)**2+((v[:,2]-.800)/.030)**2)))*(v[:,1]<-.05);k=mix(k,A(.30,.29,.28),.75*bw*(.72+.28*np.sin(v[:,0]*900+v[:,2]*300)*np.sin(v[:,2]*760)))
        return k
    lo,hi=(-.29,-.31,.70),(.29,.20,1.21);m=build(f,lo,hi,.0029 if name in('leo','gran','coach') else .0036,.40,col,aok=.8)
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
        a=abs((phi+math.pi)%(2*math.pi)-math.pi);F={'leo':(1.098,1.005,.900),'ring':(1.2,.985,.885),'mop':(1.120,1.01,.905),'bowl':(1.112,1.0,.90),'swept':(1.135,1.03,.915),'fringe':(1.100,.94,.80),'flat':(1.145,1.03,.93)}[st];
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
    if st in('leo','ring','mop','bowl','swept','fringe','flat'):
        for lay,(cnt,over,off,w) in enumerate([(30,0,.010,.036),(25,.026,.019,.037),(18,.066,.027,.038)]):
            for i in range(cnt):
                phi=2*math.pi*(i+.5*(lay%2))/cnt+rng.normal(0,.05)
                if st=='ring':
                    pa=abs((phi+math.pi)%(2*math.pi)-math.pi)
                    if pa<1.12: continue
                    fall(phi,1.20,over*.6+rng.uniform(-.010,.012),.0,off*.8,rng.uniform(.004,.016),w*.62,.0125,rng.uniform(0,6));continue
                dr={'leo':.55,'mop':.30,'bowl':.05,'swept':.75,'fringe':.35,'flat':.12}[st]*(1 if st not in('mop','leo') else (1 if math.cos(phi)>-.3 else .35));over2=over+(rng.uniform(-.014,.016) if st!='bowl' else rng.uniform(-.003,.004))
                fall(phi,.05+.10*lay*rng.uniform(.6,1),over2,dr,off,rng.uniform(.002,.014) if st!='bowl' else .002,w*rng.uniform(.85,1.15),.0150,rng.uniform(0,6))
        if st=='leo':
            for a,b,l in((.6,.5,.050),(1.0,.8,.045),(.2,.55,.04)):
                p,d=surf(math.pi-.5+a*.3,.34);e=A(.55*b+.45,.35,.62)*l*1.4;lock([p+d*.024+e*s+A(0,0,-.020)*s*s for s in np.linspace(0,1,7)],.013,.010,seed=a)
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
            d=skull(p)-.008;ph=np.arctan2(p[...,0],-p[...,1]);a=np.abs(ph);F={'leo':(1.130,1.025,.922),'ring':(1.3,1.0,.905),'mop':(1.142,1.03,.925),'bowl':(1.127,1.015,.92),'swept':(1.150,1.045,.935),'fringe':(1.12,1.0,.83),'flat':(1.16,1.045,.95)}[st];h=F[0]+(F[1]-F[0])*ss(.75,1.35,a)+(F[2]-F[1])*ss(1.75,2.4,a);h=np.where((a>1.2)&(a<1.95),np.maximum(h,1.055),h);d=smax(d,h-p[...,2],.01);return smax(smax(d,p[...,2]-1.066,.004),(1.10-a)*.12,.01) if st=='ring' else d
        v,n,t,_,o=build(cp,(-.22,-.22,.78),(.22,.20,1.23),.006,.4);V+=list(v);N+=list(n);T+=[tuple(q+n0) for q in tri_check(v,n,t)];AO+=list(o*.6);n0+=len(v)
        V=np.array(V,np.float32);N=np.array(N,np.float32);T=np.array(T,np.int32);AO=np.array(AO,np.float32)
        # every lock closed and facing out
        fn=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]);bad=(fn*N[T].mean(1)).sum(-1)<0;T[bad]=T[bad][:,::-1]
    else:
        def base(p,g):
            d=skull(p)-g;ph=np.abs(np.arctan2(p[...,0],-p[...,1]));F=(1.115,1.04,.92);h=F[0]+(F[1]-F[0])*ss(.75,1.35,ph)+(F[2]-F[1])*ss(1.75,2.4,ph);h=np.where((ph>1.2)&(ph<1.95),np.maximum(h,1.05),h);return smax(d,h-p[...,2],.012)
        if st=='gran':
            B=[];R=.040
            for i in range(130):
                z=1-2*(i+.5)/130;ph=i*2.39996;th=math.acos(z);p,d=surf(ph,th);a=abs((ph+math.pi)%(2*math.pi)-math.pi);h=1.128+(1.00-1.128)*ss(.62,1.15,a)+(.865-1.00)*ss(1.45,2.1,a)
                if p[2]>h and ln((A(abs(p[0]),p[1],p[2])+A(0,0,0)-A(.165,-.004,.950))/A(.05,.062,.066))>1.0 and not(1.15<a<1.75 and p[2]<1.03): e1=np.cross(d,A(0,0,1)+.01);e1/=ln(e1);B.append((p+d*(.026+.012*ss(.9,1.6,a))*rng.uniform(.8,1.2),R*rng.uniform(.85,1.2),e1,np.cross(d,e1),1 if i%2 else -1,rng.uniform(0,6)))
            def fn(p):
                ph=np.abs(np.arctan2(p[...,0],-p[...,1]));h=1.118+(1.00-1.118)*ss(.62,1.15,ph)+(.880-1.00)*ss(1.45,2.1,ph);h=np.where((ph>1.2)&(ph<1.75),np.maximum(h,1.03),h);d=smax(skull(p)-.022,h-p[...,2],.012)
                for q,r,e1,e2,sg,f0 in B:
                    u=(p-A(*q))/r;k=ln(u);x=u@e1.astype(np.float32);y=u@e2.astype(np.float32);g=np.sin(sg*np.arctan2(y,x)*1+np.sqrt(x*x+y*y)*7.5+f0);d=smin(d,(k-1)*r+.0034*g*np.exp(-((k-1)/.35)**2),.0045)
                q=p*A(1,1,1);q=np.stack([np.abs(q[...,0]),q[...,1],q[...,2]],-1);return smax(d,-ell(q,(.190,-.004,.950),(.052,.052,.062)),.010)
        elif st=='buzz': fn=lambda p:base(p,.007)+.0012*np.sin(p[...,0]*420)*np.sin(p[...,1]*430)*np.sin(p[...,2]*410)
        else:
            B=[];n=70 if st=='curls' else 120;R=.030 if st=='curls' else .024;off=.018 if st=='curls' else .012
            for i in range(n*3):
                z=1-2*(i+.5)/(n*3);ph=i*2.39996;th=math.acos(z);p,d=surf(ph,th);a=abs((ph+math.pi)%(2*math.pi)-math.pi);h=1.112+(1.05-1.112)*ss(.75,1.35,a)+(.945-1.05)*ss(1.75,2.4,a)
                if p[2]>h and ln((A(abs(p[0]),p[1],p[2])+A(0,0,0)-A(.165,-.004,.950))/A(.05,.062,.066))>1.0 and not(1.25<a<1.9 and p[2]<1.06): B.append((p+d*off*rng.uniform(.6,1.4),R*rng.uniform(.8,1.2)))
            def fn(p):
                d=base(p,.012)
                for q,r in B: d=smin(d,ln(p-A(*q))-r,.006)
                if st=='curls': d=d+.0022*np.sin(p[...,2]*300+p[...,0]*160)
                return d
        V,N,T,_,AO=build(fn,(-.27,-.25,.78),(.27,.27,1.29),.0050 if st!='gran' else .0038,.45,ao=(.01,.025))
    return (V,N,T,np.ones((len(V),3),np.float32),AO),{}
# ------------------------------------------------------------ bodies. Origin = middle of the hips
BD=dict( # bw belly half width, bf belly front, bb back, hem, sh shoulder x, sz shoulder z, fl flare below the waist
 leo =dict(bw=.120,bf=.094,bb=.092,hem=-.165,sh=.112,sz=.375,hip=.056,HH=.345,sr=.057,lr=.040,fl=.75,scale=.76,hd=1.13),
 leo10=dict(bw=.108,bf=.080,bb=.080,hem=-.055,sh=.114,sz=.395,hip=.056,HH=.40,sr=.050,lr=.038,fl=.15,scale=.80,hd=1.02),
 gran=dict(bw=.168,bf=.152,bb=.142,hem=-.255,sh=.138,sz=.425,hip=.076,HH=.435,sr=.067,lr=.052,fl=.62,scale=1.13,hd=1.0),
 coach=dict(bw=.180,bf=.180,bb=.144,hem=-.010,sh=.176,sz=.500,hip=.086,HH=.60,sr=.067,lr=.060,fl=.0,scale=1.30,hd=.85),
 ma  =dict(bw=.122,bf=.090,bb=.090,hem=-.060,sh=.132,sz=.425,hip=.064,HH=.46,sr=.055,lr=.042,fl=.25,scale=1.02,hd=.95),
 mb  =dict(bw=.114,bf=.084,bb=.084,hem=-.060,sh=.124,sz=.430,hip=.061,HH=.50,sr=.051,lr=.039,fl=.25,scale=1.03,hd=.94),
 mc  =dict(bw=.142,bf=.112,bb=.102,hem=-.055,sh=.140,sz=.415,hip=.070,HH=.44,sr=.060,lr=.047,fl=.15,scale=1.02,hd=.96),
 ra  =dict(bw=.114,bf=.084,bb=.086,hem=-.060,sh=.130,sz=.445,hip=.061,HH=.54,sr=.051,lr=.040,fl=.25,scale=1.08,hd=.91),
 rb  =dict(bw=.124,bf=.092,bb=.092,hem=-.060,sh=.140,sz=.435,hip=.065,HH=.50,sr=.057,lr=.045,fl=.25,scale=1.08,hd=.92),
 rc  =dict(bw=.120,bf=.088,bb=.088,hem=-.060,sh=.132,sz=.425,hip=.063,HH=.47,sr=.054,lr=.042,fl=.25,scale=1.06,hd=.94),
 big =dict(bw=.166,bf=.134,bb=.122,hem=-.050,sh=.178,sz=.470,hip=.082,HH=.53,sr=.073,lr=.060,fl=.10,scale=1.28,hd=.86),
 doc =dict(bw=.138,bf=.110,bb=.104,hem=-.215,sh=.156,sz=.500,hip=.074,HH=.64,sr=.064,lr=.050,fl=.25,scale=1.30,hd=.84))
def torsof(b,o=0.):
    zb=.20 if b['bf']>.14 else .22
    def f(p):
        z=p[...,2];lo=np.maximum(zb-z,0);zz=np.where(z<zb,zb-lo*.10,z);fl=1+b['fl']*ss(0,.12,lo)*lo;y=p[...,1]/fl;bf=np.where(y<0,b['bf'],b['bb'])+o;q=np.stack([p[...,0]/fl/(b['bw']+o),y/bf,(zz-zb)/(.225+o)],-1);m=b['bw']*.8;d=(ln(q)-1)*m
        s=b['sh'];d2=ell(p,(0,.006,b['sz']-.012),(s+.018+o,max(.080,b['bf']*.60)+o,.076+o));d=smin(d,d2,.11)
        return smin(d,cap(p,(-s*.72,.008,b['sz']+.004),(s*.72,.008,b['sz']+.004),.056+o,.056+o),.04)
    return f
def neckd(p,zb): return (np.sqrt((p[...,0]/.082)**2+((p[...,1]+.006)/.078)**2)-1)*.080
def shirt(name,card=False):
    b=BD[name];T0=torsof(b,.013 if card else 0);T1=torsof(b,.005 if card else -.007);zb=b['sz'];hem=-.075 if card else b['hem'];jac=name=='coach';coat=name=='doc';coll=name in('leo','coach','doc')
    BT=[]
    if card:
        for zz in(.27,.19,.11,.03,-.045):
            bx=.050+.030*float(ss(.12,.40,np.float32(zz)))-.010*float(ss(.10,-.05,np.float32(zz)))+.018;ys=np.linspace(-.30,0,1200);q=np.stack([np.full(1200,bx),ys,np.full(1200,zz)],-1).astype(np.float32);i=int(np.argmax(T0(q)<0));BT.append(A(bx,float(ys[i])-.001,zz))
    def fold(p):
        x,y,z=p[...,0],p[...,1],p[...,2];an=np.arctan2(x,-y);low=ss(.24,.02,z);k=.55 if not jac else .8
        return k*(.0055*low*np.sin(an*6+np.sin(z*16)*1.2)*ss(np.pi,2.8,np.abs(an))+.0026*low*np.sin(an*11+z*26))+.0032*np.sin((z*1.+np.abs(x)*1.6)*62+np.sin(an*3))*np.exp(-((np.abs(x)-b['sh']*.8)/.045)**2)*ss(zb+.02,zb-.10,z)*ss(zb-.26,zb-.14,z)+.0016*np.sin(z*70+x*30+np.sin(y*30)*1.5)*np.exp(-((z-.16)/.07)**2)
    def vee(p): return .040*ss(zb-.075,zb+.03,p[...,2])*(p[...,1]<0)+(p[...,1]>=0)*0          # the open V at the neck
    def f(p):
        o=fold(p)*(.4 if card else 1);x,y,z=p[...,0],p[...,1],p[...,2];th=np.zeros_like(z)
        if jac: th=.007*ss(hem+.052,hem+.046,z)+.0022*np.sin(np.arctan2(x,-y)*85)*ss(hem+.050,hem+.044,z)
        if coll:
            e=neckd(p,zb);wd={'leo':.026,'coach':.040,'doc':.034}[name];th=th+(.0065 if not jac else .010)*ss(wd+.004,wd-.001,e)*ss(.0,.006,np.where(y<0,np.abs(x)-vee(p),1.))*(ss(zb-.11,zb-.09,z) if name=='leo' else ss(zb-.075+.0,zb-.060,z+.18*np.abs(x)))
        if card: th=.004*ss(hem+.032,hem+.028,z)
        d=smax(T0(p)+o-th,-(T1(p)+o),.002);an=np.arctan2(x,-y)
        d=smax(d,(hem+.004*np.sin(an*3+1)*(not jac))-z,.004)
        q=p-A(0,-.006,zb+.075);d=smax(d,-(np.sqrt((q[...,0]/.082)**2+(q[...,1]/.078)**2+(q[...,2]/.060)**2)-1)*.058,.004)
        if card:
            w=.050+.030*ss(.12,.40,z)-.010*ss(.10,-.05,z);d=smax(d,np.where(y<0,(w-np.abs(x)),-1.),.004)
            for q0 in BT: d=np.minimum(d,ell(p,q0,(.0105,.0065,.0105)))
            return d
        an2=np.arctan2(q[...,0]/.080,q[...,1]/.076);c=np.stack([.079*np.sin(an2),.075*np.cos(an2),-.018+.020*np.cos(an2)],-1);return smin(d,ln(q-c)-(.0070 if not jac else .0095),.005)
    def col(v):
        n=.5+.5*np.sin(v[:,0]*31+np.sin(v[:,2]*27)*2)*np.sin(v[:,2]*23+v[:,1]*20);k=np.ones((len(v),3),np.float32)*(1-.10*n)[:,None];hemd=v[:,2]-hem
        if name in('leo',): k=mix(k,A(.62,.52,.42),.30*ss(.05,.0,hemd)*(.5+.5*np.sin(v[:,0]*40+v[:,1]*23)))
        if card:
            bt=np.zeros(len(v))
            for q0 in BT: bt=np.maximum(bt,ss(.0135,.0115,ln(v-q0))*(v[:,1]<q0[1]-.001))
            k=mix(k,k*A(.60,.35,.38),bt)
        return k
    w=b['bw']+.05+b['fl']*.08;return build(f,(-w,-b['bf']-.055-b['fl']*.07,min(hem,0)-.03),(w,b['bb']+.055+b['fl']*.07,zb+.12),.0034,.42,col,ao=(.01,.03)),dict(BD[name],hem=hem)
def card(name): return shirt(name,True)
def shorts(name):
    b=dict(BD[name]);b['hw']=b['bw']*.94-.014;b['hf']=min(b['bf']*.94,.128)-.014;b['hb']=b['bb']*.94-.012
    def f(p):
        def g(o):
            y=p[...,1];z=p[...,2];tp=1-.34*ss(.035,-.075,z);zz=np.where(z>.02,.02+(z-.02)*.12,z);bf=np.where(y<0,b['hf']*tp,b['hb']*(1-(1-tp)*.5))+o;d=(np.sqrt((p[...,0]/(b['hw']+o))**2+(y/bf)**2+((zz-.01)/(.095+o))**2)-1)*b['hw']*.8;return d
        an=np.arctan2(p[...,0],-p[...,1]);w=.0025*np.sin(an*9+p[...,2]*20);d=smax(g(0)+w,-(g(-.008)+w),.002);return smax(d,p[...,2]-.05,.004)
    return build(f,(-b['hw']-.03,-b['hf']-.03,-.13),(b['hw']+.03,b['hb']+.03,.13),.0040,.4,None,ao=(.01,.03)),{}
# ------------------------------------------------------------ the coach's cap and moustache, grandma's bag
def hatc(name):
    c=CH[name]
    def f(p):
        x,y,z=p[...,0],p[...,1],p[...,2];an=np.arctan2(x,-y);d=ell(p,(0,.004,1.062),(.185,.197,.146));gr=np.abs(np.sin(an*3))*np.sqrt(x*x+y*y+1e-9)*.33;d=d+.0022*np.exp(-(gr/.0035)**2);d=smax(d,1.066-.10*y*0-z,.006)
        r=(np.sqrt((x/.128)**2+((y+.150)/.150)**2)-1)*.128;zz=z-(1.078-2.4*x*x+.10*(y+.17));br=smax(smax(r,np.abs(zz)-.0055,.005),y+.12,.004);d=smin(d,br,.008);d=smin(d,ell(p,(0,.004,1.205),(.014,.014,.009)),.004)
        bk=smax((np.sqrt((x/.050)**2+((z-1.075)/.045)**2)-1)*.045,-(y-.1),.004);return smax(d,-bk,.004)
    def col(v): n=.5+.5*np.sin(v[:,0]*60+np.sin(v[:,2]*50)*2)*np.sin(v[:,1]*45+v[:,2]*30);k=np.ones((len(v),3))*(1-.12*n)[:,None];return mix(k,A(2.6,2.0,1.35),.45*ss(.75,1,n)*ss(1.13,1.07,v[:,2]))
    return build(f,(-.20,-.33,1.03),(.20,.21,1.23),.0032,.4,col,ao=(.01,.025)),{}
def stache(name):
    c=CH[name];f0,skull,sy,_,ny=headf(c);ns=c['ns'];Z=ns[3]-ns[2]-.022
    def f(p):
        d=np.full(p.shape[:-1],9.,np.float32)
        for s in(-1,1):
            q=[(s*x,sy(x,z)-.007,z) for x,z in((.004,Z+.006),(.030,Z+.003),(.056,Z-.012),(.070,Z-.028))]
            for (a_,b_),(ra,rb) in zip(zip(q,q[1:]),((.0165,.0190),(.0190,.0140),(.0140,.0050))): d=smin(d,cap(p,a_,b_,ra,rb),.008)
        x=np.abs(p[...,0]);return d+.0022*np.sin((x*1.0-(p[...,2]-Z)*.55*ss(.0,.05,x))*560)
    return build(f,(-.10,-.26,Z-.06),(.10,-.02,Z+.05),.0022,.5,lambda v:np.ones((len(v),3))*(.85+.3*np.sin(v[:,0]*300))[:,None],ao=(.004,.01)),{}
def bag(_):
    def f(p):
        x,y,z=p[...,0],p[...,1],p[...,2];tp=1+.9*np.clip(-z-.10,0,.2);q=np.stack([x/tp,y/tp,z],-1);d=box(q,(0,0,-.165),(.072,.030,.060),.016);fl=smax(d-.0045,-(z+.175-1.5*x*x*4+.0),.004);fl=smax(fl,y-.004,.004);d=smin(d,fl,.002);d=np.minimum(d,box(p,(0,-.042,-.172),(.009,.006,.014),.004))
        a=np.sqrt((x/.066)**2+((z+.105)/.120)**2);h=np.where(z>-.112,np.sqrt(((a-1)*.066)**2+y*y)-.0070,9);return np.minimum(d,h)
    def col(v): n=.5+.5*np.sin(v[:,0]*50+np.sin(v[:,2]*40)*2)*np.sin(v[:,2]*35+v[:,1]*30);k=np.tile(A(.165,.052,.026),(len(v),1))*(1.1-.3*n)[:,None];return mix(k,A(.42,.33,.20),(np.abs(v[:,0])<.0105)*(np.abs(v[:,2]+.172)<.016)*(v[:,1]<-.036)*1.)
    return build(f,(-.10,-.065,-.25),(.10,.06,.04),.0024,.45,col,ao=(.006,.015)),{}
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
    hole=kind=='hole';kind='dark' if hole else kind;cl=kind=='cleat';kind='boot' if cl else kind;boot=kind=='boot';S=(1.45,1.27,1.27) if not boot else (1.42,1.36,1.36);pal=dict(dark=((.045,.040,.038),(.20,.17,.14),(.17,.075,.045),(.62,.56,.44)),white=((.62,.60,.55),(.12,.22,.42),(.62,.60,.55),(.70,.68,.62)),red=((.42,.05,.035),(.70,.67,.60),(.42,.05,.035),(.68,.64,.55)),black=((.022,.022,.026),(.55,.53,.50),(.022,.022,.026),(.09,.09,.09)),boot=((.150,.045,.020),(.25,.095,.045),(.080,.026,.013),(.035,.018,.011)),wrk=((.10,.13,.07),(.55,.50,.40),(.10,.13,.07),(.60,.55,.45)),cleat=((.022,.021,.022),(.075,.070,.066),(.022,.021,.022),(.016,.016,.016)),navy=((.030,.045,.085),(.62,.60,.54),(.030,.045,.085),(.66,.62,.52)),loaf=((.125,.085,.058),(.10,.066,.044),(.125,.085,.058),(.085,.060,.042)))['cleat' if cl else kind];oy=.030;t=.018
    Sm=min(S);q_=lambda p:(p-A(0,oy,0))/A(*S)
    def up(q):
        d=ell(q,(0,-.070,.030),(.040,.058,.034));d=smin(d,ell(q,(0,.018,.036),(.034,.040,.040)),.03);d=smin(d,cap(q,(0,.016,.04),(0,.020,.074 if not boot else .084),.032,.034),.02);d=smax(d,-cap(q,(0,.018,.060),(0,.024,.13),.0265,.029),.004);return smax(d,.010-q[...,2],.004)
    def f(p):
        q=q_(p);d=up(q);
        # panels as grooves
        for yy,sl in(((-.088),0),((-.052),.35)): d=smax(d,-(np.abs(q[...,1]-yy+sl*np.abs(q[...,0]))-.0010),.0012)
        r=smin((np.sqrt((q[...,0]/.0435)**2+((q[...,1]+.068)/.0645)**2)-1)*.0435,(np.sqrt((q[...,0]/.0365)**2+((q[...,1]-.018)/.0435)**2)-1)*.0365,.025);s=smax(r,np.abs(q[...,2]-t/2)-t/2,.004);d=np.minimum(d,s)
        if hole: w=ell(q,(-.010,-.118,.046),(.0165,.022,.0165));d=smax(d,-(w+.0022*np.sin(q[...,0]*520+1)*np.sin(q[...,1]*430+q[...,2]*500)),.0015)
        if boot:
            for x,y in((-.022,-.100),(.022,-.100),(-.026,-.058),(.026,-.058),(-.018,.03),(.018,.03)): d=np.minimum(d,smax(ln(q[...,:2]-A(x,y))-.0072,np.abs(q[...,2]+.003)-.007,.002))
        return d*Sm
    def col(v):
        q=q_(v);k=np.tile(A(*pal[0]),(len(v),1));hh=ell(q,(-.010,-.118,.046),(.0175,.023,.0175)) if hole else None;k=np.where((q[:,1]<-.052-.35*np.abs(q[:,0]))[:,None]&(q[:,1]>-.088)[:,None],A(*pal[2]),k);w=ss(.35,.8,.5+.5*np.sin(q[:,0]*140+np.sin(q[:,1]*90)*2)*np.sin(q[:,1]*75+q[:,2]*60));k=mix(k,A(*pal[1]) if boot or kind=='dark' else k*.8,(.55 if boot else .35)*w)
        if not boot: st=np.abs(q[:,1]+.030-(q[:,2]-.04)*.45)<.0062;k=np.where((st&(np.abs(q[:,0])>.018)&(q[:,2]>.018))[:,None],A(*pal[1]),k)
        k=np.where((q[:,2]<t+.0005)[:,None]&(up(q)>.0006)[:,None],A(*pal[3])*(1-.35*w[:,None]),k);k=mix(k,A(.30,.22,.15),(.30 if not boot else .25)*ss(.030,.0,q[:,2]));return mix(k,A(.010,.007,.006),ss(.001,-.002,hh)) if hole else k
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
    m2=build(lac,(-.075,-.15,.03),(.075,.06,.175),.0021,.45,lambda v:np.tile(A(.05,.048,.046) if cl else A(.70,.62,.47) if boot or kind in('dark','wrk') else A(.80,.78,.72),(len(v),1)),ao=(.005,.012))
    if kind=='loaf': return m1,{}
    n=len(m1[0]);return (np.vstack([m1[0],m2[0]]),np.vstack([m1[1],m2[1]]),np.vstack([m1[2],m2[2]+n]),np.vstack([m1[3],m2[3]]),np.concatenate([m1[4],m2[4]])),{}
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
for n in CH: JOBS['head_'+n]=(head,n);JOBS['hair_'+n]=(hair,n)
for n in BD: JOBS['shirt_'+n]=(shirt,n);JOBS['shorts_'+n]=(shorts,n)
JOBS.update(card_gran=(card,'gran'),cap_coach=(hatc,'coach'),stache_coach=(stache,'coach'),bag=(bag,0))
for h in('relax','fist','flat','grip','point'): JOBS['hand_'+h]=(hand,h)
for q in('cleat','navy','loaf','white','red','black'): JOBS['shoe_'+q]=(shoe,q)
def run(k):
    fn,a=JOBS.get(k,(None,None))
    m,meta=ball() if k=='ball' else fn(a);v,n,t,c,o=m;t=tri_check(v,n,t);np.savez(f'{ROOT}/{k}.npz',v=v,n=n,t=t,c=c,o=o,meta=json.dumps(meta));return k,len(v)
def pack():
    man={};off=0;buf=[]
    def add(a): nonlocal_['o']+=0;b=a.tobytes();b+=b'\0'*(-len(b)%4);o=nonlocal_['o'];buf.append(b);nonlocal_['o']+=len(b);return o
    nonlocal_={'o':0}
    for k in sorted(list(JOBS)+['ball']):
        z=np.load(f'{ROOT}/{k}.npz');v,n=z['v'],z['n'];v3=np.stack([v[:,0],v[:,2],-v[:,1]],-1).astype('<f4');n3=(np.clip(np.stack([n[:,0],n[:,2],-n[:,1]],-1),-1,1)*127).astype('i1');n4=np.hstack([n3,np.zeros((len(n3),1),'i1')])
        c=np.clip(z['c'],0,1);c4=np.hstack([(np.sqrt(c)*255).astype('u1'),(z['o'][:,None]*255).astype('u1')]);man[k]=dict(nv=len(v),nt=len(z['t'])*3,p=add(v3),n=add(n4),c=add(c4),i=add(z['t'].astype('<u4')),meta=json.loads(str(z['meta'])))
    open(f'{ROOT}/models.bin','wb').write(b''.join(buf));json.dump(man,open(f'{ROOT}/models.json','w'));print('packed',nonlocal_['o']//2**20,'MB',sum(m['nv'] for m in man.values()),'verts')
if __name__=='__main__':
    want=[k for k in list(JOBS)+['ball'] if len(sys.argv)<2 or any(k.startswith(a) or k.endswith('_'+a) for a in sys.argv[1].split(','))]
    with ProcessPoolExecutor(4) as ex:
        for r in ex.map(run,want): print(*r,end='; ',flush=True)
    print();pack()
