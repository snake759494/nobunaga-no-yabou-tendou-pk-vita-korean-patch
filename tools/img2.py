"""손으로 배치하는 그림: 도장·광고띠·로고 자막"""
import numpy as np,gt,texenc,img
from PIL import Image,ImageDraw,ImageFont
from scipy import ndimage as nd
K=4
def text(shape,s,wt,size,cx,cy,sx=1.0,anchor='mm'):
    h,w=shape; im=Image.new('L',(w*K,h*K)); F=img.FT(wt,int(size*K)); b=F.getbbox(s); t=Image.new('L',(b[2]-b[0]+8,b[3]-b[1]+8)); ImageDraw.Draw(t).text((4-b[0],4-b[1]),s,font=F,fill=255); t=t.resize((max(1,int(t.width*sx)),t.height),Image.LANCZOS)
    x=int(cx*K-t.width/2) if anchor[0]=='m' else int(cx*K); im.paste(t,(x,int(cy*K-t.height/2))); return np.asarray(im)>127
def over(a,m,col,al=1.0):
    """4배 가림(0~1)을 a 위에 얹기"""
    h,w=a.shape[:2]; c=np.asarray(m,float).reshape(h,K,w,K).mean((1,3))*al; p=a.astype(float); A=p[...,3]/255; O=c+A*(1-c); o=p.copy()
    col=np.asarray(col,float); col=np.broadcast_to(col,(h,w,3)); s=np.maximum(O,1e-6)
    o[...,:3]=(col*c[...,None]+p[...,:3]*(A*(1-c))[...,None])/s[...,None]; o[...,3]=O*255; o[O==0]=0; return np.rint(o.clip(0,255)).astype(np.uint8)
def caption(a,items,size,sx=1.0):
    """작은 자막: 옅은 흰빛 + 검은 테두리 + 금빛 글자"""
    h,w=a.shape[:2]
    for s,cx,cy in items:
        m=text((h,w),s,'EB',size,cx,cy,sx); d=nd.distance_transform_edt(~m); r=size/26
        a=over(a,np.clip(1-(d-K*2.5*r)/(K*4*r),0,1)*.55,(235,240,250)); a=over(a,d<=K*2.2*r,(10,8,6))
        y=np.nonzero(m.any(1))[0]; t=np.clip((np.arange(h)*K-y[0])/(y[-1]-y[0]),0,1)[:,None,None]; g=np.array([255,236,120])*(1-t)+np.array([240,160,30])*t; a=over(a,m,np.broadcast_to(g,(h,w,3)))
    return a
def extra(gi,b):
    if gi not in (11,15,17): return b
    E,S=gt.sub(b); o,s=E[0]; T=bytearray(b[o:o+s]); I=gt.Lazy(bytes(T)); new={}
    if gi==17:
        a=I[16].copy(); a[:492,:618]=caption(a[:492,:618],[('노부나가의 야망',513,196),('천도',513,226),('with 파워업키트',490,300)],24); new[16]=a
    if gi==11:
        a=I[2].copy(); a[:184,:356]=caption(a[:184,:356],[('노부나가의 야망',300,73),('천도',300,87),('with 파워업키트',293,109)],12.5); new[2]=a
    if gi==15:
        for t,(st,n) in {61:('제패',0),62:('제패',0),66:('달성',0)}.items():
            sp=[x for x in S if x[4]==t][0]; w,h=sp[2:4]; a=I[t].copy(); c=a[:h,:w].copy(); op=c[...,3]>128; r=np.nonzero(op.any(1))[0]; q=np.nonzero(op.any(0))[0]; y0,y1,x0,x1=r[0],r[-1]+1,q[0],q[-1]+1
            L=img.lum(c); red=c[op&(L<np.percentile(L[op],25))][:,:3].mean(0); wh=c[op&(L>np.percentile(L[op],85))][:,:3].mean(0)
            f=max(3,round((y1-y0)*.12)); c[y0+f:y1-f,x0+f:x1-f,:3]=wh; c[y0+f:y1-f,x0+f:x1-f,3]=255; H=(y1-y0-2*f); cx=(x0+x1)/2
            for k,ch in enumerate(st): c=over(c,text((h,w),ch,'EB',H*.56,cx,y0+f+H*(.25+.5*k),(x1-x0-2*f)/(H*.5)*.95),red)
            a[:h,:w]=c; new[t]=a
        a=I[69].copy(); c=a[:78,:1000].copy(); x0,x1=68,752; l=c[:,60:67].astype(float).mean(1); r=c[:,753:760].astype(float).mean(1); t=np.linspace(0,1,x1-x0)[None,:,None]; c[:,x0:x1]=np.rint(l[:,None]*(1-t)+r[:,None]*t).astype(np.uint8)
        m=text((78,1000),'「100만인의 노부나가의 야망」을 즐기고 호화 아이템을 받자!','EB',29,408,41); c=over(c,nd.distance_transform_edt(~m)<=K*2.4,(70,50,14)); c=over(c,m,(255,228,130)); a[:78,:1000]=c; new[69]=a
    for t in new: texenc.put(T,t,new[t],I[t])
    b=bytearray(b); b[o:o+s]=T; return b
