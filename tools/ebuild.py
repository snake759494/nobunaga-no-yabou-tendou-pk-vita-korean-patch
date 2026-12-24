"""eboot: 변환표·조사 훅·문자열 → fSELF"""
import sys,os,struct
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import kr,hook,mkself
G='v3kpref/ux0/app/PCSG00112/'
HOOK=0x818C6740
ERA=(('明応','메이오'),('文亀','분키'),('永正','에이쇼'),('大永','다이에이'),('享禄','교로쿠'),('天文','덴분'),('弘治','고지'),('永禄','에이로쿠'),('元亀','겐키'),('天正','덴쇼'))
def off(a): return a-0x81000000+0x1000 if a<0x818C7000 else a-0x818C7000+0x8c8000
def patch(d):
    ph=struct.unpack_from('<I',d,28)[0]
    for i in range(2):
        q=ph+32*i
        if struct.unpack_from('<I',d,q+8)[0]==0x81000000: struct.pack_into('<2I',d,q+16,0x8C7000,0x8C7000)
    for base in(0x8182a224,0x818449a4):
        for c,k in kr.ENC.items(): struct.pack_into('<H',d,off(base)+2*kr.uni(k),ord(c))
        for j,k in kr.JC.items(): struct.pack_into('<H',d,off(base)+2*kr.uni(k),ord(j[1] if j[0]=='(' else j[0]))
    # libc mbtowc 표(94×94)
    for c,k in kr.ENC.items():
        u=kr.uni(k); 
        if u<94*94: struct.pack_into('<H',d,off(0x81834768)+2*u,ord(c))
    t=hook.table(); c=hook.code(HOOK,HOOK+0x200,0x8182a224); assert len(c)<0x200
    d[off(HOOK):off(HOOK)+len(c)]=c; d[off(HOOK+0x200):off(HOOK+0x200)+len(t)]=t
    assert d[off(0x810c9954):off(0x810c9954)+2]==bytes.fromhex('5046'),d[off(0x810c9954):off(0x810c9954)+6].hex()
    d[off(0x810c9956):off(0x810c995a)]=hook.bl(0x810c9956,HOOK)
    for a in (0x81809e7c,0x8180b978):  # 성+이름 사이 띄어쓰기
        assert d[off(a):off(a)+8]==b'%s%s\0\0\0\0'; d[off(a):off(a)+5]=b'%s %s'
    for a in (0x81815cb8,0x818160f4):   # 무장 편집 연표 '연도 시나리오': 칸이 좁아 '년'과 전각 띄어쓰기를 뺌
        assert d[off(a):off(a)+16]==b'%4d%s%s%-12s\0\0\0\0'; d[off(a):off(a)+16]=b'%4d%.0s%.0s %s\0\0'
    a=0x818C6FF0; assert not any(d[off(a):off(a)+8]); d[off(a):off(a)+4]=b''.join(kr.ENC[c].to_bytes(2,'big') for c in '보병'); [struct.pack_into('<I',d,off(x),a) for x in (0x818facbc,0x818fb464)]   # 기술 표 분류 칸은 세 글자까지라 '아시가루' 대신
    P=HOOK+0x22c; w=hook.pre(P,HOOK); assert len(t)<=0x2c and len(w)<=0x14 and not any(d[off(P):off(P)+len(w)]); d[off(P):off(P)+len(w)]=w
    assert bytes(d[off(0x810c8d60):off(0x810c8d64)]).hex()=='95f90000'; d[off(0x810c8d60):off(0x810c8d64)]=hook.bl(0x810c8d60,P)
    F=HOOK+0x340; w=hook.fit(F); assert len(w)<0x100 and not any(d[off(F):off(F)+len(w)]); d[off(F):off(F)+len(w)]=w
    Q=HOOK+0x440; w=hook.squeeze(Q); assert len(w)<=0x80 and not any(d[off(Q):off(Q)+len(w)]); d[off(Q):off(Q)+len(w)]=w
    for a in (0x8100c176,0x8102ee38):
        assert bytes(d[off(a):off(a)+4]).hex()=='281c70bd'; d[off(a):off(a)+4]=hook.bw(a,Q)
    assert bytes(d[off(0x812a14b0):off(0x812a14b8)]).hex()=='10b50168c9698847'; d[off(0x812a14b0):off(0x812a14b4)]=hook.bw(0x812a14b0,F)
    V=0x818C6D00; w=hook.rev(V); assert not any(d[off(V):off(V)+len(w)]) and bytes(d[off(0x8159d2e4):off(0x8159d2e8)]).hex()=='10b543f6'
    d[off(V):off(V)+len(w)]=w; d[off(0x8159d2e4):off(0x8159d2e8)]=hook.bw(0x8159d2e4,V)
    w=hook.wrap(HOOK+0x240); assert len(w)<=0x100 and not any(d[off(HOOK+0x240):off(HOOK+0x240)+len(w)]); d[off(HOOK+0x240):off(HOOK+0x240)+len(w)]=w
    for a in (0x813e7690,0x8145a3c8):
        assert bytes(d[off(a):off(a)+4])==hook.bl(a,0x813e82b8); d[off(a):off(a)+4]=hook.bl(a,HOOK+0x240)
    for A,w,a,old in ((0x818C6E40,hook.shrink(0x818C6E40),0x810c99ec,'4046a047'),(0x818C6F80,hook.scalex(0x818C6F80),0x810c9a5e,'80ed070a')):  # 칸을 넘는 글을 가로로 줄임
        assert len(w)<=(0x140 if A==0x818C6E40 else 0x70) and not any(d[off(A):off(A)+len(w)]),(hex(A),len(w)); assert bytes(d[off(a):off(a)+4]).hex()==old,bytes(d[off(a):off(a)+4]).hex()
        d[off(A):off(A)+len(w)]=w; d[off(a):off(a)+4]=hook.bl(a,A)
    # 연표(통일 결말에서 흘러가는 기록): 이름 세 칸을 이어 쓰기, 가문 이름 끝 떼기
    A=0x818C6860; w=hook.pool(A); N=A+len(w); w+=bytes.fromhex('2c30012201e02c300222')+hook.nth(N+10); N0=(N,N+6); K=A+len(w); w+=hook.clan(K); print('연표 훅',len(w)); assert len(w)<=0xE0 and not any(d[off(A):off(A)+len(w)]); d[off(A):off(A)+len(w)]=w
    def put(a,old,new):
        assert bytes(d[off(a):off(a)+len(old)//2]).hex()==old and len(new)==len(old)//2,(hex(a),bytes(d[off(a):off(a)+len(old)//2]).hex(),len(new)); d[off(a):off(a)+len(new)]=new
    def blx(a,t):  # Thumb→ARM(꾸러미 함수)
        o=(t-((a+4)&~3)); S=(o>>24)&1; i1=(o>>23)&1; i2=(o>>22)&1; return struct.pack('<HH',0xF000|S<<10|(o>>12)&0x3ff,0xC000|(1^i1^S)<<13|(1^i2^S)<<11|(o>>1)&0x7fe)
    a=0x813bb13a; assert bytes(d[off(a):off(a)+4])==blx(a,0x81743a78); d[off(a):off(a)+8]=hook.bl(a,A)+hook.bw(a+4,0x813bb156)
    for a in (0x810278e6,0x810278f2,0x810278fe):  # 13바이트를 그대로 복사(strncpy → memcpy)
        assert bytes(d[off(a):off(a)+4])==blx(a,0x81743a78); d[off(a):off(a)+4]=blx(a,0x817439c8)
    for a,n in ((0x81473580,1),(0x8147358c,2)):  # 둘째·셋째 이름 읽기
        t=0x81027832 if n==1 else 0x81027836; assert bytes(d[off(a):off(a)+4])==hook.bl(a,t); g=N0[n-1]; d[off(a):off(a)+4]=hook.bl(a,g)
    a=0x81473a1a; d[off(a):off(a)+4]=hook.bl(a,K); d[off(a)+4:off(a)+8]=hook.bw(a+4,0x81473a3c)
def main():
    d=bytearray(open('eboot.elf','rb').read()); patch(d)
    try: import strs; strs.apply(d)
    except ModuleNotFoundError: pass
    for l in open('tr/cols.txt',encoding='utf-8'):  # 목록 칸 너비(movs r2,#폭)
        a,w,n,_=l.split('\t'); a=off(int(a,16)); assert bytes(d[a:a+2])==bytes([int(w),0x22]); d[a]=int(n)
    # 연호(표의 포인터를 새 자리로), 자투리 문자열
    q=0x818C6C00
    for i,(j,t) in enumerate(ERA):
        a=0x81826670+16*i; v=struct.unpack_from('<I',d,off(a))[0]
        assert bytes(d[off(v):off(v)+4])==j.encode('cp932'); e=kr.enc(t,[])+b' \0'; assert not any(d[off(q):off(q)+len(e)])
        d[off(q):off(q)+len(e)]=e; struct.pack_into('<I',d,off(a),q); q+=len(e)
    assert q<0x818C7000
    for a,j,t in ((0x818272e4,'日','일'),(0x81827300,'-名','-명'),(0x81824ac8,'曲','곡'),(0x81824acc,'きょく','교쿠')):
        n=len(j.encode('cp932')); assert bytes(d[off(a):off(a)+n+1])==j.encode('cp932')+b'\0'; e=kr.enc(t,[]); assert len(e)<=n; d[off(a):off(a)+n]=e.ljust(n,b'\0')
    for t in filter(None,os.environ.get('TESTP','').split(',')):  # 시험용 덮어쓰기 주소=hex (배포 빌드에서는 쓰지 않음)
        a,h=t.split('='); h=bytes.fromhex(h); d[off(int(a,16)):off(int(a,16))+len(h)]=h; print('시험 패치',t)
    o=mkself.make(bytes(d),open('base/eboot.bin','rb').read()); open(G+'eboot.bin','wb').write(o); print('eboot',len(o))
if __name__=='__main__': main()
