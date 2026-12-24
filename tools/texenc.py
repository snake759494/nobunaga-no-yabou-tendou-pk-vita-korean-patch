"""DXT5·8비트 팔레트 되쓰기"""
import numpy as np,struct,gt
from scipy.spatial import cKDTree as KD
def to565(c): c=np.clip(np.rint(c),0,255).astype(int); return (c[:,0]*31+127)//255<<11|(c[:,1]*63+127)//255<<5|(c[:,2]*31+127)//255
def dxt5(px):
    """px (n,16,4) → (n,16) 바이트"""
    n=len(px); p=px.astype(np.float64); a=p[:,:,3]; c=p[:,:,:3]; w=a+1e-3
    # 알파
    a0=a.max(1).astype(int); a1=a.min(1).astype(int); L=np.stack([a0,a1]+[((7-i)*a0+i*a1)//7 for i in range(1,7)],1)
    same=a0==a1; ai=np.abs(a[:,:,None]-L[:,None,:]).argmin(2); ai[same]=0
    # 양끝이 0/255이면 6단계식도 비교
    m=np.where((a>0)&(a<255),a,np.nan); lo=np.nan_to_num(np.fmin.reduce(m,1),nan=0).astype(int); hi=np.nan_to_num(np.fmax.reduce(m,1),nan=255).astype(int)
    L6=np.stack([lo,hi]+[((5-i)*lo+i*hi)//5 for i in range(1,5)]+[np.zeros(n,int),np.full(n,255)],1); a6=np.abs(a[:,:,None]-L6[:,None,:]).argmin(2)
    e8=((a-np.take_along_axis(L,ai,1))**2).sum(1); e6=((a-np.take_along_axis(L6,a6,1))**2).sum(1); u=(e6<e8)&(lo<=hi)
    A0=np.where(u,lo,a0); A1=np.where(u,hi,a1); ai=np.where(u[:,None],a6,ai)
    # 색: 가중 주성분 + 최소제곱 다듬기
    mu=(c*w[:,:,None]).sum(1)/w.sum(1)[:,None]; d=c-mu[:,None]; C=np.einsum('nk,nki,nkj->nij',w,d,d); ev=np.linalg.eigh(C)[1][:,:,2]; t=np.einsum('nki,ni->nk',d,ev)
    vis=a>8; tt=np.where(vis,t,np.nan); mx=np.nan_to_num(np.fmax.reduce(tt,1)); mn=np.nan_to_num(np.fmin.reduce(tt,1))
    E0=mu+ev*mx[:,None]; E1=mu+ev*mn[:,None]; best=None
    for it in range(4):
        q0,q1=to565(E0),to565(E1); sw=q0<q1; q0,q1=np.where(sw,q1,q0),np.where(sw,q0,q1); P0,P1=gt.c565(q0),gt.c565(q1)
        P=np.stack([P0,P1,(2*P0+P1)//3,(P0+2*P1)//3],1); D=((c[:,:,None]-P[:,None])**2).sum(3); ci=D.argmin(2); er=(np.take_along_axis(D,ci[:,:,None],2)[:,:,0]*w).sum(1)
        if best is None: best=[q0,q1,ci,er]
        else:
            b=er<best[3]; best=[np.where(b,q0,best[0]),np.where(b,q1,best[1]),np.where(b[:,None],ci,best[2]),np.where(b,er,best[3])]
        al=np.array([1,0,2/3,1/3])[ci]; be=1-al; aa=(w*al*al).sum(1); bb=(w*be*be).sum(1); ab=(w*al*be).sum(1); X=np.einsum('nk,nki->ni',w*al,c); Y=np.einsum('nk,nki->ni',w*be,c); de=aa*bb-ab*ab; ok=de>1e-6*(aa+bb)**2
        de=np.where(ok,de,1); E0=np.where(ok[:,None],(X*bb[:,None]-Y*ab[:,None])/de[:,None],P0); E1=np.where(ok[:,None],(Y*aa[:,None]-X*ab[:,None])/de[:,None],P1); E0=np.clip(E0,0,255);E1=np.clip(E1,0,255)
    q0,q1,ci,_=best; ci=np.where((q0==q1)[:,None],0,ci)
    o=np.zeros((n,16),np.uint8); o[:,0]=A0;o[:,1]=A1; ab=sum(ai[:,i].astype(np.int64)<<(3*i) for i in range(16))
    for i in range(6): o[:,2+i]=ab>>(8*i)&255
    o[:,8]=q0&255;o[:,9]=q0>>8;o[:,10]=q1&255;o[:,11]=q1>>8; cb=sum(ci[:,i].astype(np.int64)<<(2*i) for i in range(16))
    for i in range(4): o[:,12+i]=cb>>(8*i)&255
    return o
def put(T,i,new,old):
    """bytearray T(GT1G)의 i번 그림을 new로. old와 다른 블록만 새로 부호화"""
    p,q,ty,w,h,m,e=gt.tex(T)[i]
    if ty==0: T[q:q+w*h*4]=new.tobytes(); return
    if ty==0x32:
        from PIL import Image
        px=new.reshape(-1,4); u,inv,cnt=np.unique(px,axis=0,return_inverse=True,return_counts=True); inv=inv.ravel()
        if len(u)>256:
            import cv2; f=u.astype(np.float32); f[:,:3]*=f[:,3:]/255
            # 자주 쓰는 색에 무게를 두어 중앙값 분할 후 k평균
            box=[np.arange(len(u))]
            wt=np.sqrt(cnt)
            sc=lambda b:((f[b].max(0)-f[b].min(0)).max()*np.log1p(wt[b].sum())) if len(b)>1 else -1
            S=[sc(box[0])]
            while len(box)<255:
                k=int(np.argmax(S)); b=box.pop(k); S.pop(k); ax=int((f[b].max(0)-f[b].min(0)).argmax()); b=b[np.argsort(f[b][:,ax],kind='stable')]; cw=np.cumsum(wt[b]); j=int(np.clip(np.searchsorted(cw,cw[-1]/2),1,len(b)-1)); box+=[b[:j],b[j:]]; S+=[sc(b[:j]),sc(b[j:])]
            cen=np.stack([np.average(f[b],0,wt[b]) for b in box])
            for _ in range(4):
                lab=KD(cen).query(f)[1]; W=np.bincount(lab,wt,len(cen)); ok=W>0
                for k in range(4): cen[ok,k]=(np.bincount(lab,wt*f[:,k],len(cen))[ok]/W[ok])
            pal=np.zeros((256,4)); al=np.maximum(cen[:,3:],1e-3); pal[1:1+len(cen),:3]=np.clip(cen[:,:3]*255/al,0,255); pal[1:1+len(cen),3]=cen[:,3]; pal=np.rint(pal).astype(np.uint8); idx=np.where(u[:,3]==0,0,lab+1)[inv].astype(np.uint8)
        else: pal=np.zeros((256,4),np.uint8); pal[:len(u)]=u; idx=inv.astype(np.uint8)
        idx=idx.reshape(h,w).reshape(h//32,32,w//32,32).transpose(0,2,1,3); T[q:q+w*h]=idx.tobytes()
        sz=struct.unpack_from('<I',T,8)[0]; n=struct.unpack_from('<H',T,sz+12)[0]; o=sz+16+2*n+1024*i; T[o:o+1024]=pal.tobytes(); return
    assert ty==0x12
    bw,bh=w//4,h//4; f=lambda a:a.reshape(bh,4,bw,4,4).transpose(0,2,1,3,4).reshape(bh*bw,16,4); x,y=gt.order(bw,bh); N=f(new)[y*bw+x]; O=f(old)[y*bw+x]; ch=np.nonzero((N!=O).any((1,2)))[0]
    if len(ch): d=np.frombuffer(bytes(T[q:q+bw*bh*16]),np.uint8).reshape(-1,16).copy(); d[ch]=dxt5(N[ch]); T[q:q+bw*bh*16]=d.tobytes()
