"""대사 모음 시험판: play.py 시작-끝[,..] 개수 [긴순|순서]  → 게임 폴더 JOINT를 시험용으로 바꿈 / play.py 복원
원본 빌드는 JOINT.keep 에 보관"""
import sys,os,re,struct,shutil; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
P=H+'/../v3kpref/ux0/app/PCSG00112/msg/JOINT.n13'; KEEP=H+'/../JOINT.keep'
if os.path.exists(KEEP): shutil.copyfile(KEEP,P)
if sys.argv[1]=='복원':
    os.path.exists(KEEP) and os.remove(KEEP); print('복원'); sys.exit()
shutil.copyfile(P,KEEP)
from scn import *
def boxes(n):
    """창 하나씩: (종류, ops)"""
    R=[];cur=None;kind=None
    for x in S[n][1]:
        if x in(b'(,Fnc013',b'(,Fnc016',b'(,Fnc012'): kind=x; cur=[]; continue
        if x==b'(,Fnc000':
            if cur: R.append((kind,cur))
            cur=None; continue
        if cur is None: continue
        if x[:2]==b'&,' or x==b'\x0f': cur.append(x)
        elif x[:1] in b'$#\x0e\x16\x19*+)\'': cur=None   # 분기 있는 창은 제외
    return [(k,c) for k,c in R if any(b'MSG' in y for y in c)]
def fixop(x,i):
    if b'MSG' in x: return x
    if re.match(rb'&,(spk|bp|up|sp)\d+\.',x): return re.sub(rb'&,\w+\.',b'&,spk%d.'%(i%2+1),x)
    return b'&,spk2.Fnc000'
def ln(c):
    t=''.join(K.get(int(re.search(rb'MSG(\d+)',x)[1]),'') if b'MSG' in x else '우에스기' for x in c if x[:2]==b'&,')
    p=t.split('\\n'); return max(len(q) for q in p)*2+len(p)*6
MARK=os.environ.get('MARK')
ids=[]
for r in sys.argv[1].split(','): a,b=(r.split('-')+[r])[:2]; ids+=[n for n in range(int(a),int(b)+1) if n in S and S[n][0]=='JOINT']
B=[(ln(c),n,k,c) for n in ids for k,c in boxes(n)]; tot=len(B); N=int(sys.argv[2])
if (sys.argv[3:] or ['긴순'])[0]=='긴순': B.sort(key=lambda t:-t[0])
seen=set(); Q=[]
for l,n,k,c in B:
    key=tuple(c)
    if MARK and not any(b'MSG' in x and re.match('<888',K.get(int(re.search(rb'MSG(\d+)',x)[1]),'')) for x in c): continue
    if key in seen: continue
    seen.add(key); Q.append((n,k,c))
    if len(Q)>=N: break
o=[]
for i,(n,k,c) in enumerate(Q):
    o+= [b'),0',b'(,Fnc016',b'\x0f'] if k==b'(,Fnc016' else [b',,spk%d'%(i%2+1),b'(,Fnc013',b'\x0f']
    for x in c:
        if x!=b'\x0f': o+=[fixop(x,i),b'\x0f']
    o+=[b'(,Fnc000',b'\x0f']
o+=[b'(,Fnc006',b'\x0f']
d=open(P,'rb').read(); sz,n,base,end=struct.unpack_from('<4I',d,4); off=list(struct.unpack_from('<%dI'%n,d,20)); body=d[20+4*n:sz]; ops=body.split(b',\n'); tail=ops[-1]==b''
if tail: ops.pop()
T=11190-base; a,b=off[T],off[T+1]; dl=len(o)-(b-a)
ref=lambda m: m[1]+b','+str(int(m[2])+dl).encode() if int(m[2])>=b else m[0]
new=ops[:a]+o+ops[b:]
new=[re.sub(rb'^([#\x16\x19]),(\d+)$',ref,x) for x in new]; off=[v+dl if v>=b else v for v in off]
body=b',\n'.join(new)+(b',\n' if tail else b''); s2=20+4*n+len(body)
open(P,'wb').write(d[:4]+struct.pack('<4I',s2,n,base,end)+struct.pack('<%dI'%n,*off)+body+d[sz:]); print('창',tot,'중',len(Q),'개',len(d),'->',s2+len(d)-sz)
