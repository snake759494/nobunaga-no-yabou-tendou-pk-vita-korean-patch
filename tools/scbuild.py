"""시나리오 48개 한글화 → graphres_scenario.bin"""
import sys,os,struct,pickle,json,re
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import kr,kana,scdic,scx,link
N,_,_=[json.load(open('tr/names.json',encoding='utf-8'))[i] for i in range(3)]
HK=[l.split('|') for l in open('tr/sc_hdr_ko.txt',encoding='utf-8').read().split('\n')[:-1]]
MP={('Ｆ.','ザビエル'):('F.','자비에르'),('戸次','┌千代'):('벳키','긴치요'),('立花','┌千代'):('다치바나','긴치요'),('津軽','信牧'):('쓰가루','노부히라'),('氏家','光氏'):('우지이에','미쓰우지'),('立花','誾千代'):('다치바나','긴치요'),('愛州','宗通'):('아이스','무네미치')}
SH={'이즈미노카미':'이즈미','이즈모노카미':'이즈모','다쓰와카마루':'다쓰와카'}
bad=set()
GEO='海辺=해변 荒地=황무지 林=숲 森=삼림 丘=언덕 山=산 高山=고산 近海=근해 遠海=원해 沿岸=연안 川=강 渡し=나루 浅瀬=여울 湖=호수 集落=취락 入口=입구 川辺=강변 十三湖=주산호 小川原湖=오가와라 十和田湖=도와다호 八郎潟=하치로호 田沢湖=다자와호 松島=마쓰시마 猪苗代湖=이나와호 中禅寺湖=주젠지호 霞ヶ浦=가스미호 北浦=기타우라 印旛沼=인바늪 野尻湖=노지리호 浅間山=아사마산 諏訪湖=스와호 富士山=후지산 本栖湖=모토스호 精進湖=쇼지호 西湖=사이호 河口湖=가와구치 山中湖=야마나카 立山=다테야마 浜名湖=하마나호 琵琶湖=비와호 中海=나카우미 宍道湖=신지호 石鎚山=이시즈치 阿蘇山=아소산 桜島=사쿠라섬 池田湖=이케다호 袋田の滝=후쿠로다 華厳の滝=게곤폭포 東尋坊=도진보 那智の滝=나치폭포 天橋立=천교립 高千穂峡=다카치호'
def E(s):
    b=[]; r=kr.enc(s,b); r=r if isinstance(r,bytes) else r.encode('cp932')
    if b: bad.add(('음절',s,str(b)))
    return r
def wrap(s,w=60):
    o=[]
    for ln in s.split('\\n'):
        c=''
        for t in ln.split(' '):
            n=(c+' '+t) if c else t
            if len(E(n))>w and c: o.append(c); c=t
            else: c=n
        o.append(c)
    return '\\n'.join(o)
def put(o,a,n,s,tag):
    """n바이트 칸(끝 0 포함)"""
    b=E(s)
    if len(b)>=n: bad.add((tag,s,n)); b=b[:(n-1)//2*2] if all(x>=0x80 for x in b[::2]) else b[:n-1]
    e=max(n,o.index(0,a)-a); o[a:a+e]=b.ljust(e,b'\0')
def putd(o,a,s):
    b=E(s); n=o.index(0,a)-a; m=max(n,len(b)); lim=36 if a<0x1f00 else 38 if 0x1a000<a<0x25000 else 40
    if any(o[a+n:a+m+1]) or m>lim: bad.add(('설명칸',s,hex(a)))
    o[a:a+m]=b.ljust(m,b'\0')
def desc():
    AL=pickle.load(open('sc/parse.pkl','rb')); D={}
    for f in sorted(AL):
        for a,n,k,t,y in AL[f]:
            if k=='D' and len(t)>=4: D.setdefault(t,a)
    return dict(zip(sorted(D,key=D.get),open('tr/sc_desc_ko.txt',encoding='utf-8').read().split('\n')))
def hdr(i,h):
    h=bytearray(h); t,d=HK[i]; w=E(wrap(d)); 
    if len(w)>424 or w.count(b'\\n')>8: bad.add(('설명',i,len(w),w.count(b'\\n')))
    h[28:453]=w.ljust(425,b'\0'); T=E(t)
    if len(T)>22: bad.add(('제목',t))
    h[453:476]=T.ljust(23,b'\0'); return bytes(h)
def one(i):
    o0=open(f'sc/{i:02}.bin','rb').read(); h=open(f'sc/{i:02}.hdr','rb').read(); o=bytearray(o0); D=desc(); cur=None
    for a,n,k,t,y in scx.parse(o0):
        if k=='S': cur=(a,t)
        elif k=='G':
            s=cur[1]; v=N.get(s+t); ys=y
            if (s,t) in MP: A,B=MP[(s,t)]
            elif v: A,B=v[0],v[1]
            else:
                q=a+11; Y1=o0[q:o0.index(0,q)].decode('cp932'); Y2=o0[q+19:o0.index(0,q+19)].decode('cp932'); A,B=kana.name(Y1),kana.name(Y2); bad.add(('사전에 없음',s+t,A+' '+B))
            A0,B0=A,B; A,B=SH.get(A,A),SH.get(B,B)
            put(o,a-11,11,A,'성'); put(o,a,11,B,'이름'); put(o,a+11,19,A0,'읽기'); put(o,a+30,19,B0,'읽기')
        elif k=='N':
            nm=scdic.name(t,y,n)
            if nm[0]=='!': bad.add(('이름칸',t,nm)); continue
            put(o,a,n,nm,'이름')
        elif k=='D' and t in D: putd(o,a,D[t])
        elif k=='R':
            yy=kana.name(y); b=E(yy); L=len(y.encode('cp932'))
            if len(b)<=max(L,n-1 if n else 0): o[a:a+max(L,len(b))]=b.ljust(max(L,len(b)),b'\0')
    for ja,ko in (('説明','설명'),('平地','평지'),('木材','목재'),('皮布','피포'),('蝦夷','에조'),('陸奥','무쓰'),('出羽','데와'),('関東','간토'),('甲信','고신'),('東海','도카'),('近畿','긴키'),('山陽','산요'),('山陰','산인'),('九州','규슈')):
        o=bytearray(bytes(o).replace(b'\0'+ja.encode('cp932')+b'\0',b'\0'+E(ko)+b'\0'))
    # 지형·명소(앞에 분류 바이트가 붙은 10바이트 칸), 자원·병과, 남은 가나 읽기
    G0=o0.find('海辺'.encode('cp932'))
    for w in GEO.split():
        ja,ko=w.split('='); x=ja.encode('cp932'); p=o.find(x+b'\0',G0,G0+0x210)
        if p<0: bad.add(('지형',ja)); continue
        e=E(ko); assert len(e)<=8,ko; o[p:p+9]=e.ljust(9,b'\0')
    for ja,ko,z in (('鉄','철',4),('馬','말',4),('侍','무사',20),('女','여',20),('北陸','북륙',1),('四国','시코쿠',1)):
        x=ja.encode('cp932'); e=E(ko); z=max(z,1)
        o=bytearray(re.sub(rb'(?<=\0)'+re.escape(x)+rb'\0{%d}'%max(z,len(e)-len(x)+1),lambda m:e.ljust(len(m[0]),b'\0'),bytes(o)))
    def yomi(m):
        t=m[1].decode('cp932'); e=E(kana.name(t))
        if len(e)>len(m[1]): bad.add(('읽기',t)); return m[0]
        return e.ljust(len(m[1]),b'\0')
    o=bytearray(re.sub(rb'(?<=[\0\x08])((?:\x82[\x9f-\xf1]|\x83[\x40-\x7e\x80-\x96]|\x81\x5b){2,})(?=\0)',yomi,bytes(o)))
    # 제목·설명 사본
    d0=h[28:h.index(0,28)]; t0=h[453:h.index(0,453)]; H=hdr(i,h)
    for src,dst,cap in((d0,H[28:453],425),(t0,H[453:476],23)):
        p=o0.find(b'\0'+src+b'\0'); 
        if p>=0: o[p+1:p+1+cap]=dst
    import lwcenc; z=lwcenc.enc(bytes(o)); assert lwcenc.dec(z)[0]==bytes(o)
    return i,H+z,len(o),bad
def main():
    from concurrent.futures import ProcessPoolExecutor
    d=link.arc('scenario'); it={}; B=set()
    with ProcessPoolExecutor(6) as ex:
        for i,b,n,x in ex.map(one,range(48)): it[i]=b; B|=x
    r=link.put(d,it); os.makedirs('v3kpref/ux0/app/PCSG00112/media',exist_ok=True)
    print(len(d),'->',len(r)); 
    for x in sorted(map(str,B)): print(x)
    return r
if __name__=='__main__':
    r=main(); p=[os.path.join(a,'graphres_scenario.bin') for a,_,c in os.walk('v3kpref/ux0/app/PCSG00112') if 'graphres_scenario.bin' in c][0]; open(p,'wb').write(r); print(p)
