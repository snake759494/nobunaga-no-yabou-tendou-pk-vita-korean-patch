"""그림 글자 한글화: tr/img.txt → graphres_grp 하위 묶음. python tools/img.py [번호…] (인수 없으면 전부+저장)"""
import sys,os,numpy as np; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import link,gt,texenc
from PIL import Image,ImageFont,ImageDraw
from scipy import ndimage as nd
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); K=4
FN={w:os.path.join(R,'..',f'SeoulHangang{w}.ttf') for w in ('L','M','B','EB')}
import functools
FT=functools.lru_cache(None)(lambda w,z:ImageFont.truetype(FN[w],z))
def table():
    D={}
    for l in open(R+'/tr/img.txt',encoding='utf-8'):
        l=l.rstrip('\n')
        if not l or l[0]=='#': continue
        k,t=l.split('\t'); g,ix=k.split(':'); ix=[int(x) for x in ix.split(',')]; t=t.split('/')
        if len(ix)>1:
            for j in ix: D[int(g),j]=t[0]
        else:
            for n,s in enumerate(t): D[int(g),ix[0]+n]=s
    D[1,195]='예';D[1,196]='완'; return D
STY={(1,t):134 for t in (134,135,139,140,141,142,143,146,151,152,153,155,158,159,160,161,162,164,188)}
STY.update({(1,t):174 for t in (167,170,173,174,175,176,177,178)}); STY.update({(1,t):168 for t in (168,172,179)})
STY.update({(13,t):15+(t-15)%3 for t in range(15,45)}); STY[13,231]=223
def plate(g,j): return g in (2,12,18) or (g,j)==(1,131) or (g==13 and 84<=j<=103)
def left(g,j): return (g==15 and 78<=j<=161) or (g==16 and j>=17)
lum=lambda a:a[...,:3].astype(float)@[.3,.59,.11]
def otsu(v):
    h,e=np.histogram(v,64); c=(e[1:]+e[:-1])/2; w=np.cumsum(h); m=np.cumsum(h*c); W=w[-1]; s=np.where((w>0)&(w<W),(m[-1]*w/W-m)**2/np.maximum(w*(W-w),1),0); return c[s.argmax()]
def up(a): 
    p=a.astype(np.float32); p[...,:3]*=p[...,3:]/255
    return np.stack([np.asarray(Image.fromarray(p[...,k]).resize((a.shape[1]*K,a.shape[0]*K),Image.BICUBIC)) for k in range(4)],-1).clip(0,255)
def core_t(a):
    """투명 바탕 글자: 4배 확대본과 글자 몸 마스크"""
    U=up(a); al=U[...,3]; op=al>200
    if op.sum()<50: op=al>al.max()*.6
    L=lum(U)/np.maximum(al,1)*255; t=otsu(L[op]); A=op&(L>t); B=op&(L<=t); d=nd.distance_transform_edt(al>100); 
    ed=lambda m: d[m].mean() if m.any() else 0
    M=None
    for X,Y in ((A,B),(B,A)):
        # 바깥 빛무리와 이어진 부분을 뺀 안쪽 덩어리
        lb,_=nd.label((al<=200)|X); e=np.unique(np.r_[lb[0],lb[-1],lb[:,0],lb[:,-1]]); In=X&~np.isin(lb,e)
        if X is A and In.sum()>.3*X.sum() and nd.binary_dilation(In,iterations=K*2).sum()>.35*op.sum(): M=In; break
    if M is None: M=A if ed(A)>=ed(B)*.93 else B
    return U,nd.binary_opening(M,iterations=1)|(M&nd.binary_erosion(M))
def bbox(m,mi=2):
    c=np.nonzero(m.sum(0)>=mi)[0]; r=np.nonzero(m.sum(1)>=mi)[0]; return [c[0],r[0],c[-1]+1,r[-1]+1]
def stroke(m): 
    d=nd.distance_transform_edt(m); r=(d==nd.maximum_filter(d,5))&(d>.8); return d[r].mean() if r.any() else 1
def rtext(s,H,wt,maxw,sp=0,want=0):
    """높이 H(4배 px)에 맞춘 글자 마스크. 폭이 넘치면 좁힘"""
    s=s.replace('　','  '); F=FT(wt,200); bb=F.getbbox('한글를',anchor='ls'); sz=200*H/(bb[3]-bb[1]); F=FT(wt,max(8,round(sz))); b=F.getbbox('한글를',anchor='ls')
    w=sum(F.getlength(c)+sp for c in s)-sp; im=Image.new('L',(int(w)+40,int(H*1.6)+8)); D=ImageDraw.Draw(im); x=20; y0=int(H*.3)+4-b[1]
    for c in s: D.text((x,y0),c,font=F,fill=255,anchor='ls'); x+=F.getlength(c)+sp
    top=int(H*.3)+4; c=np.nonzero(np.asarray(im).max(0)>90)[0]; im=im.crop((c[0],0,c[-1]+1,im.height)); f=1.0
    if want>im.width*1.03 and im.width<maxw:
        n=len(s); gw=im.width; st=min(1.14,want/gw,maxw/gw); lft=min(want,maxw)-gw*st; e=min(lft/max(n-1,1),H*.12) if n>1 else 0
        if e>1 and not sp: return rtext(s,H,wt,maxw,e/st,want)
        im=im.resize((round(gw*st),im.height),Image.LANCZOS)
    if im.width>maxw:
        f=maxw/im.width; v=max(f,.8) if f<.8 else 1; v=f/.8 if f<.8 else 1  # 0.8까지는 폭만, 그 아래는 높이도 줄임
        nh=round(im.height*v); im2=im.resize((int(maxw),nh),Image.LANCZOS); im=Image.new('L',(int(maxw),im.height)); im.paste(im2,(0,round((top+H/2)*(1-v))))
    return np.asarray(im)>127,top,f
def place(shape,m,top,x,yc,H):
    o=np.zeros(shape,bool); y=int(round(yc-H/2))-top; x=int(round(x)); y0=max(0,y);x0=max(0,x); y1=min(shape[0],y+m.shape[0]);x1=min(shape[1],x+m.shape[1]); o[y0:y1,x0:x1]=m[y0-y:y1-y,x0-x:x1-x]; return o
def down(U):
    h,w=U.shape[:2]; a=U.reshape(h//K,K,w//K,K,4).mean((1,3)); al=np.maximum(a[...,3:],1e-3); r=np.concatenate([np.clip(a[...,:3]*255/al,0,255),a[...,3:]],-1); r=np.rint(r).astype(np.uint8); r[r[...,3]==0]=0; return r
def sdist(m): return np.where(m,-nd.distance_transform_edt(m)+.5,nd.distance_transform_edt(~m)-.5)
def paint(U,M,N,yy=None,deep=False,D=K*9):
    """원본 U·글자몸 M에서 거리별 색을 재어 새 글자몸 N에 입힘"""
    d=sdist(M); n=sdist(N); lo=-K*30 if deep else -K; E=np.arange(lo,D+1); out=np.zeros((*N.shape,4),np.float32)
    b=np.clip(np.rint(d),lo,D).astype(int)-lo; cnt=np.bincount(b.ravel(),minlength=len(E)); P=np.stack([np.bincount(b.ravel(),U[...,k].ravel(),len(E)) for k in range(4)],1); ok=cnt>5; 
    P=np.stack([np.interp(E,E[ok],P[ok,k]/cnt[ok]) for k in range(4)],1); P[-1]=0
    q=np.interp(np.arange(len(E)),[len(E)-1-K*2,len(E)-1],[1,0]); P*=q[:,None]
    nb=np.clip(np.rint(n),lo,D).astype(int)-lo; out[:]=P[nb]
    if not deep:
        # 글자 몸 안: 행별 색(세로 물들임)
        In=d<-.5*stroke(M)-.3; In=In if In.sum()>200 else M; rc=In.sum(1); rows=np.nonzero(rc>=6)[0]; C=np.stack([np.interp(np.arange(U.shape[0]),rows,nd.uniform_filter1d((U[...,k]*In).sum(1)[rows]/rc[rows],K*2,mode='nearest')) for k in range(4)],1)
        inn=n<-.5; out[inn]=C[np.nonzero(inn)[0]]
    return out
def weight(M,s,H):
    t=stroke(M); best=min(FN,key=lambda w:abs(stroke(rtext(s,H,w,1e9)[0])-t) if w in ('B','EB') else 1e9); return best
def cleanplates(X):
    """같은 명패 여러 장 → (글자 없는 명패, 글자 구역). 구역 안은 낮은 값 테두리(가로 최솟값→흐림)로 채움"""
    A=np.stack(X).astype(float)[...,:4]; L=lum(A); n,h,w=L.shape; r=np.median(A,0); mn=A.min(0)
    if n>=2:
        LS=np.sort(L,0); c=n//25; dv=LS[-1-c]-LS[c]; m=dv>40; m[:7]=0; m[-6:]=0; m=nd.binary_opening(m,np.ones((2,2)))
    else: m=np.zeros((h,w),bool); m[9:-9,int(w*.22):int(w*.78)]=L[0][9:-9,int(w*.22):int(w*.78)]>60
    x0,y0,x1,y1=bbox(m,1); x0=max(x0-5,4);x1=min(x1+5,w-4);y0=max(y0-3,6);y1=min(y1+3,h-5)
    Z=mn[y0:y1,x0:x1,:3]; Z=nd.uniform_filter1d(nd.minimum_filter1d(Z,21,axis=1,mode='nearest'),31,axis=1,mode='nearest'); Z=nd.uniform_filter1d(Z,3,axis=0,mode='nearest'); 
    keep=(dv<25)&(L.min(0)>60) if n>=8 else np.zeros((h,w),bool); keep=nd.binary_dilation(keep,iterations=1); keep[:,42:w-50]=0; keep=keep[y0:y1,x0:x1]
    q=r[y0:y1,x0:x1,:3]; r[y0:y1,x0:x1,:3]=np.where(keep[...,None],q,Z); return r,(x0,y0,x1,y1)
@functools.lru_cache(2)
def sub_(gi): return link.get(link.arc('grp'),gi)
def work(a): 
    gi,part=a
    D=table(); b=bytearray(sub_(gi)); E,S=gt.sub(b); o0,s0=E[0]; T=bytearray(b[o0:o0+s0]); I=gt.Lazy(bytes(T)); TX=gt.tex(T); Rk={}
    for x,y,w,h,t in S:
        if (gi,t) in D: Rk.setdefault(t,[]).append((x,y,w,h))
    grp={}; info={}
    for t,L in Rk.items():
        L=list(dict.fromkeys(L)); Rk[t]=L
        for x,y,w,h in L: grp.setdefault((plate(gi,t),w,h,13 if gi==13 and 15<=t<=44 and (t-15)%3 else 0 , (t-15)%3 if gi==13 and 15<=t<=44 else 0, 1 if (gi,t) in ((15,53),(15,54)) else 0),[]).append((t,x,y))
    G2={}
    for k,L in grp.items():
        if not k[0]: G2[k]=L; continue
        cl=[]
        for t,x,y in L:
            a=I[t][y:y+k[2],x:x+k[1]].astype(float); a[...,:3]*=a[...,3:]/255; f=np.concatenate([a[:6].ravel(),a[-6:].ravel(),a[:,:10].ravel(),a[:,-40:].ravel()])
            for c in cl:
                if np.abs(c[0]-f).mean()<5: c[1].append((t,x,y)); break
            else: cl.append((f,[(t,x,y)]))
        for n,c in enumerate(cl): G2[(*k,n)]=c[1]
    grp=G2
    if not grp: return []
    if part is None: return [(gi,(k,n,min(n+1,1))) for k,L in grp.items() for n in range(0,len(L),12)]
    key,n0,_=part; ALL=grp[key]; SEL={x[0] for x in ALL[n0:n0+12]}; first=lambda t:next(i for i,x in enumerate(ALL) if x[0]==t)//12*12==n0; SEL={t for t in SEL if first(t)}
    new={t:I[t].copy() for t in SEL}; log=[]
    for (pl,w,h,*_),L in [(key,ALL)]:
        SM=set(np.linspace(0,len(L)-1,min(len(L),14)).astype(int).tolist()) if not pl else set(range(len(L))); L=[v for i,v in enumerate(L) if i in SM or v[0] in SEL]; smp=[i for i,v in enumerate(L) if ALL.index(v) in SM]; cut=[I[t][y:y+h,x:x+w] for t,x,y in L]; bg,zn=cleanplates([a for a,o in zip(cut,L) if o in L]) if pl else (None,None); ms=[]
        for (t,x,y),a in zip(L,cut):
            arrow=gi==1 and 165<=t<=179; 
            if pl:
                df=a.astype(np.float32).copy(); dd=np.abs(a.astype(float)-bg)[...,:3].sum(2); U=up(a); B=up(np.rint(bg).astype(np.uint8)); L1=lum(U)-lum(B); 
                Q=np.zeros(L1.shape,bool); Q[max(zn[1],9)*K:min(zn[3],h-9)*K,zn[0]*K:zn[2]*K]=1; L1[~Q]=0; v=L1[L1>25]; th=otsu(v) if len(v)>50 else 60; M=L1>max(40,th*.8); ms.append((U,M,B))
            else:
                if a[...,:3].std()<1 and a[...,3].std()<1: ms.append((None,np.zeros((h*K,w*K),bool),None)); continue
                U,M=core_t(a); B=None
                if gi==15 and t>=162:
                    ln=(U[...,0]-U[...,2])>8; ln=nd.binary_closing(ln,iterations=2); lb,_=nd.label(~ln); M=lb!=lb[2,2]; M=nd.binary_opening(M,iterations=3)
                if arrow:
                    c=np.nonzero((a[...,3]>60).sum(0)==0)[0]; ca=(a[...,3]>40).sum(0); nz=np.nonzero(ca>1)[0]; xs=range(4,12); lx=nz[0]+min(xs,key=lambda k:(ca[nz[0]+k],k)); rx=nz[-1]-min(xs,key=lambda k:(ca[nz[-1]-k],k)); M=M.copy(); M[:,:(lx+1)*K]=0; M[:,rx*K:]=0; U=U.copy(); U[:,:(lx+1)*K]=0; U[:,rx*K:]=0; B=(lx,rx)
                ms.append((U,M,B))
        smp=[i for i in smp if ms[i][0] is not None]; bbs=[bbox(m[1],3) if m[1].any() else [0,0,w*K,h*K] for m in ms]; H=np.median([bbs[i][3]-bbs[i][1] for i in smp]); yc=np.median([(bbs[i][1]+bbs[i][3])/2 for i in smp]); ux0=min(q[0] for q in bbs); ux1=max(q[2] for q in bbs)
        if len(L)<4: H=max(q[3]-q[1] for q in bbs)
        if pl: H=min(H,25.5*K); yc=min(max(yc,(h/2-2)*K),(h/2+1)*K)
        H=H*.96
        qs={}
        for (t,_,_),m,q in zip(L,ms,bbs):
            if m[0] is not None: qs.setdefault(t,[]).append(q)
        bbs=[[float(np.median([z[0] for z in qs[t]])),q[1],float(np.median([z[2] for z in qs[t]])),q[3]] if t in qs else q for (t,_,_),q in zip(L,bbs)]
        def src(t,U,M):
            z=STY.get((gi,t))
            if z is None or z==t: return U,M
            x,y,w0,h0=Rk[z][0]; a=I[z][y:y+h0,x:x+w0]; u,m=core_t(a)
            if gi==1 and z>=165: u=u.copy(); m=m.copy(); u[:,:12*K]=0;u[:,-12*K:]=0;m[:,:12*K]=0;m[:,-12*K:]=0
            return u,m
        for (t,x,y),a,(U,M,B),q in zip(L,cut,ms,bbs):
            if t not in SEL: continue
            s=D[gi,t]
            if U is None: continue
            if not M.any(): log.append((t,'글자 못 찾음')); continue
            deep=gi==15 and t>=162; arrow=gi==1 and 165<=t<=179; HH=H; yy=yc
            if pl: maxw=(max(ux1-ux0,0)+K*4) if len(L)>=4 else w*K*.6; mg=0
            elif arrow: maxw=(B[1]-B[0]-3)*K
            else:
                # 바깥 빛무리 폭
                al=U[...,3]; dm=sdist(M); e=[k for k in range(1,K*9) if (np.abs(dm-k)<.6).any() and al[np.abs(dm-k)<.6].mean()>70]; mg=(max(e) if e else K)+2; maxw=w*K-2*min(mg,K*4)
            if deep: HH=(q[3]-q[1])*.86; yy=(q[1]+q[3])/2
            wt='EB' if deep else weight(M,s,HH); m,top,f=rtext(s,HH,wt,maxw,want=0 if left(gi,t) else q[2]-q[0])
            if left(gi,t): xx=q[0]; xx=min(xx,w*K-min(mg,K*4)-m.shape[1])
            else: 
                xc=(q[0]+q[2])/2
                if pl and len(L)==1: xc=w*K/2
                xx=xc-m.shape[1]/2
                if pl and len(L)>=4: xx=min(max(xx,ux0-K*2),ux1+K*2-m.shape[1])
                elif arrow: xx=(B[0]+B[1]+1)*K/2-m.shape[1]/2
                elif not pl: xx=min(max(xx,min(mg,K*4)),w*K-min(mg,K*4)-m.shape[1])
            N=place(M.shape,m,top,xx,yy,HH)
            if f<.7: log.append((t,s,f'폭 {f:.2f}'))
            if pl:
                d=sdist(M); n=sdist(N); G=K*5; df=(U-B); Z=B.copy(); e=np.arange(0,G+1); bb=np.clip(np.rint(d),-1,G+1).astype(int); ing=np.zeros(M.shape,bool); ing[K*7:-K*6]=1
                for k in range(3): 
                    pr=np.array([df[...,k][(bb==v)&ing].mean() if ((bb==v)&ing).any() else 0 for v in e]); pr=np.interp(e,[0,G*.6,G],[1,1,0])*pr; Z[...,k]+=np.where(n>0,np.interp(n,e,pr,right=0),0)
                In=d<-.5*stroke(M); rc=In.sum(1); rows=np.nonzero(rc>=6)[0]
                C=np.stack([np.interp(np.arange(h*K),rows,nd.uniform_filter1d((U[...,k]*In).sum(1)[rows]/rc[rows],K*2,mode='nearest')) for k in range(3)],1)
                il=n<=0; e0=np.stack([U[...,k][np.abs(d)<.8].mean()*np.ones(h*K) for k in range(3)],1); wgt=np.clip(-n/1.6,0,1)[...,None]; mix=C[:,None]*wgt+e0[:,None]*(1-wgt); Z[...,:3]=np.where(il[...,None],mix,Z[...,:3]).clip(0,255); Z[...,3]=np.maximum(Z[...,3],0)
                r=down(Z); base=np.rint(bg).astype(np.uint8); far=down(np.repeat((n>K*5.5)[...,None],4,2)*255.)[...,3]==255; r[far]=base[far]; r[...,3]=a[...,3] if len(L)<8 else base[...,3]
            else:
                u,mm=src(t,U,M); r=down(paint(u,mm,N,deep=deep,D=K*4 if arrow else K*9))
                if arrow: r[:,:B[0]]=a[:,:B[0]]; r[:,B[1]+1:]=a[:,B[1]+1:]
            new[t][y:y+h,x:x+w]=r
    for t in new: texenc.put(T,t,new[t],I[t])
    R2=gt.Lazy(bytes(T)); sz=int.from_bytes(T[8:12],'little'); Z=[]
    for t in new:
        p,q,ty,_,_,_,e=TX[t]; Z.append((o0+q,bytes(T[q:e])))
        if ty==0x32: o=sz+16+2*int.from_bytes(T[sz+12:sz+14],'little')+1024*t; Z.append((o0+o,bytes(T[o:o+1024])))
    return gi,Z,log,[(t,np.concatenate([I[t],R2[t]],0)) for t in new]
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    a=[int(x) for x in sys.argv[1:]] or [1,2,11,12,13,15,16,17,18]; import collections
    with ProcessPoolExecutor(8) as ex:
        J=[x for r in ex.map(work,[(i,None) for i in a]) for x in r]; Q=list(ex.map(work,J)); print('작업',len(J))
    import img2; g=link.arc('grp'); os.makedirs(R+'/img/out',exist_ok=True)
    for gi in a:
        b=bytearray(link.get(g,gi)); P=[]; lg=[]
        for i,Z,log,p in Q:
            if i==gi:
                lg+=log; P+=p
                for o,d in Z: b[o:o+len(d)]=d
        b=img2.extra(gi,b)
        open(f'{R}/img/out/{gi}.bin','wb').write(b); P.sort(key=lambda x:x[0]); print(gi,len(P),lg)
        for q in range(0,len(P),84): gt.sheet([(str(t),x) for t,x in P[q:q+84]],f'{R}/img/n{gi}_{q//84}.png',W=1560,mx=1100)
