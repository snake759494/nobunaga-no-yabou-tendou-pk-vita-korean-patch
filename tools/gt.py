"""GT1G 텍스처 묶음(Vita): tex(b)->[(머리오프셋,자료오프셋,형식,w,h,밉,끝)]"""
import struct,sys,os,collections,numpy as np
def tex(b):
    assert b[:4]==b'GT1G'; sz,hd,n,pl=struct.unpack_from('<4I',b,8)[0:4]
    o=struct.unpack_from('<%dI'%n,b,hd); R=[]
    for i in range(n):
        p=hd+o[i]; e=hd+o[i+1] if i+1<n else sz; m=b[p]>>4; ty=b[p+1]; w=1<<(b[p+2]&15); h=1<<(b[p+2]>>4); q=p+8
        if b[p+7]&0x10 or b[p+5]&0 : q+=struct.unpack_from('<I',b,q)[0]
        R.append((p,q,ty,w,h,m,e))
    return R
def sub(b):
    """grp 하위 LINK → ([(오프셋,크기)],[(x,y,w,h,tex)])"""
    n,_,m,so=struct.unpack_from('<4I',b,4); E=[struct.unpack_from('<2I',b,32+8*i) for i in range(n)]
    S=[struct.unpack_from('<4HI',b,so+12*i) for i in range(m)]; return E,S
def order(bw,bh):
    idx=np.arange(bw*bh); x=np.zeros_like(idx); y=np.zeros_like(idx); k=int(np.log2(min(bw,bh)))
    for b in range(k): y|=((idx>>(2*b))&1)<<b; x|=((idx>>(2*b+1))&1)<<b
    r=idx>>(2*k)
    if bw>bh: x|=r<<k
    else: y|=r<<k
    return x,y
def c565(c): r,g,b=c>>11&31,c>>5&63,c&31; return np.stack([r<<3|r>>2,g<<2|g>>4,b<<3|b>>2],-1).astype(np.int32)
def dec(d,ty,w,h):
    if ty==0:
        return np.frombuffer(d,np.uint8,w*h*4).reshape(h,w,4)
    bw,bh=max(1,w//4),max(1,h//4); n=bw*bh; bs=16 if ty==0x12 else 8; k=np.frombuffer(d,np.uint8,n*bs).reshape(n,bs); c=k[:,-8:]
    c0=c[:,0].astype(int)|c[:,1].astype(int)<<8; c1=c[:,2].astype(int)|c[:,3].astype(int)<<8; bits=c[:,4].astype(np.int64)|c[:,5].astype(np.int64)<<8|c[:,6].astype(np.int64)<<16|c[:,7].astype(np.int64)<<24
    A,B=c565(c0),c565(c1); P=np.stack([A,B,(2*A+B)//3,(A+2*B)//3],1); al=np.full((n,16),255)
    if bs==8:
        t=(c0<=c1); P[t,2]=(A[t]+B[t])//2; P[t,3]=0
    ci=np.stack([bits>>(2*i)&3 for i in range(16)],1); col=np.take_along_axis(P,ci[:,:,None].repeat(3,2),1)
    if bs==8: al=np.where((c0<=c1)[:,None]&(ci==3),0,255)
    else:
        a0,a1=k[:,0].astype(int),k[:,1].astype(int); ab=sum(k[:,2+i].astype(np.int64)<<(8*i) for i in range(6)); L=np.zeros((n,8),int); L[:,0]=a0;L[:,1]=a1; g=a0>a1
        for i in range(1,7): L[:,1+i]=((7-i)*a0+i*a1)//7
        for i in range(1,5): L[~g,1+i]=(((5-i)*a0+i*a1)//5)[~g]
        L[~g,6]=0; L[~g,7]=255; al=np.take_along_axis(L,np.stack([ab>>(3*i)&7 for i in range(16)],1),1)
    px=np.concatenate([col,al[:,:,None]],2).astype(np.uint8).reshape(n,4,4,4); o=np.zeros((bh,bw,4,4,4),np.uint8); x,y=order(bw,bh); o[y,x]=px
    return o.transpose(0,2,1,3,4).reshape(bh*4,bw*4,4)
def pals(b):
    sz=struct.unpack_from('<I',b,8)[0]; t=b[sz:]
    if t[:4]!=b'LT1G': return None
    n=struct.unpack_from('<H',t,12)[0]; return np.frombuffer(t,np.uint8,n*1024,16+2*n).reshape(n,256,4)
def one(b,i,TX=None,P=None):
    p,q,ty,w,h,m,e=(TX or tex(b))[i]
    if ty==0x32:
        P=pals(b) if P is None else P; a=np.frombuffer(b,np.uint8,w*h,q)
        return P[i][a.reshape(h//32,w//32,32,32).transpose(0,2,1,3).reshape(h,w)]
    return dec(b[q:e],ty,w,h)
def imgs(b):
    T=tex(b); P=pals(b); return [one(b,i,T,P) for i in range(len(T))]
class Lazy(dict):
    """필요한 그림만 해독"""
    def __init__(s,b): s.b=b; s.T=tex(b); s.P=pals(b)
    def __missing__(s,i): s[i]=one(s.b,i,s.T,s.P); return s[i]
def sheet(L,out,W=1500,mx=420,bg=(70,90,70)):
    """[(이름,배열)] 한 장에"""
    from PIL import Image,ImageDraw
    x=y=rh=0; P=[]
    for t,a in L:
        im=Image.fromarray(a,'RGBA'); s=min(1,mx/max(im.size)); im=im.resize((max(1,int(im.width*s)),max(1,int(im.height*s))),Image.LANCZOS)
        if x+im.width>W: x=0;y+=rh+14;rh=0
        P.append((x,y,t,im)); x+=max(im.width,50)+4; rh=max(rh,im.height)
    S=Image.new('RGB',(W,y+rh+14),bg); D=ImageDraw.Draw(S)
    for x,y,t,im in P: S.paste(im,(x,y+12),im); D.text((x,y),t,fill=(255,255,0))
    S.save(out); print(out,S.size,len(L))
