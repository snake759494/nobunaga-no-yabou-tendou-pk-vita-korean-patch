"""LWC 압축기/해제기 (numba)"""
import numpy as np,struct,numba as nb
@nb.njit(cache=True)
def _dec(d,p,n):
    T=d[p:p+256]; p+=256; out=np.zeros(n+4096,np.uint8); o=0; bits=0;nbit=0; md=0;ml=0
    while o<n:
        for ph in range(2):
            a=0;l=0
            while True:
                if nbit==0: bits=d[p];p+=1;nbit=8
                nbit-=1;b=(bits>>nbit)&1;a=a*2+b;l+=1
                if b==0:break
            c=0
            for _ in range(l):
                if nbit==0: bits=d[p];p+=1;nbit=8
                nbit-=1;c=c*2+((bits>>nbit)&1)
            v=a+c
            if ph==0:
                if v<256: out[o]=T[v];o+=1;break
                ds=v-256
            else:
                L=v+3; md=max(md,ds);ml=max(ml,L)
                for _ in range(L): out[o]=out[o-ds];o+=1
    return out[:n],p,md,ml
def dec(d,o=0):
    n,cn=struct.unpack_from('<II',d,o+4); a=np.frombuffer(d,np.uint8)[o:]
    r,p,md,ml=_dec(a,12,n); return r.tobytes(),p,md,ml
@nb.njit(cache=True)
def _lg(v):
    l=0
    while v>1: v>>=1;l+=1
    return l
@nb.njit(cache=True)
def _parse(s,rank,W,ML,CH):
    n=len(s); H=np.full(1<<16,-1,np.int64); prev=np.full(n,-1,np.int64)
    INF=1<<60; cost=np.full(n+1,INF,np.int64); cost[0]=0; fl=np.zeros(n+1,np.int32); fd=np.zeros(n+1,np.int32)
    skip=0
    for i in range(n):
        c=cost[i]
        x=c+2*_lg(rank[s[i]]+2)
        if x<cost[i+1]: cost[i+1]=x;fl[i+1]=1;fd[i+1]=0
        if i+2<n:
            h=(s[i]*2654435761 ^ s[i+1]*40503 ^ s[i+2]*7919)&0xffff
            if i>=skip:
                j=H[h];k=0;best=2;mx=min(ML,n-i)
                while j>=0 and i-j<=W and k<CH:
                    if best>=mx: break
                    if s[j+best]==s[i+best]:
                        L=0
                        while L<mx and s[j+L]==s[i+L]:L+=1
                        if L>best:
                            dc=c+2*_lg(258+i-j)
                            for q in range(best+1,L+1):
                                y=dc+2*_lg(q-1)
                                if y<cost[i+q]: cost[i+q]=y;fl[i+q]=q;fd[i+q]=i-j
                            best=L
                    j=prev[j];k+=1
                if best>=256: skip=i+best-8
            prev[i]=H[h];H[h]=i
    ol=np.zeros(n,np.int32);od=np.zeros(n,np.int32);m=0;p=n
    while p>0: ol[m]=fl[p];od[m]=fd[p];m+=1;p-=fl[p]
    return ol[:m][::-1].copy(),od[:m][::-1].copy(),cost[n]
@nb.njit(cache=True)
def _emit(s,rank,ol,od,nb_):
    out=np.zeros(nb_//8+2,np.uint8);p=0;o=0
    for t in range(len(ol)):
        for ph in range(2):
            if od[t]==0:
                if ph: break
                v=rank[s[o]]
            else: v=256+od[t] if ph==0 else ol[t]-3
            l=0;x=v+2
            while x>1:x>>=1;l+=1
            pre=((1<<l)-2); w=(pre<<l)|(v-pre)
            for q in range(2*l-1,-1,-1):
                if (w>>q)&1: out[p>>3]|=0x80>>(p&7)
                p+=1
        o+=ol[t]
    return out[:(p+7)//8]
def enc(b,W=8190,ML=512,CH=48,it=2):
    s=np.frombuffer(b,np.uint8); f=np.bincount(s,minlength=256)
    for _ in range(it):
        T=np.argsort(-f,kind='stable').astype(np.uint8); rank=np.zeros(256,np.int64); rank[T]=np.arange(256)
        ol,od,c=_parse(s,rank,W,ML,CH)
        pos=np.cumsum(ol)-ol; f=np.bincount(s[pos[od==0]],minlength=256)
    r=_emit(s,rank,ol,od,int(c))
    body=T.tobytes()+r.tobytes()
    return b'LWC\x1a'+struct.pack('<II',len(b),len(r))+body
