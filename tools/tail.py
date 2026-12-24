"""번역으로 바뀐 자리 가운데를 가리키는 참조(꼬리 공유 문자열)를 찾음"""
import sys,struct,pickle,collections,numpy as np; sys.path.insert(0,'tools')
import strs,ebuild as e
O=open('eboot.elf','rb').read(); d=bytearray(O); e.patch(d); strs.apply(d); off=e.off
R=collections.defaultdict(list)
for x,y,r in pickle.load(open('movs.pkl','rb')): R[y].append(('mov',hex(x)))
for v,o,s in strs.SEG:
    w=np.frombuffer(O,'<u4',s//4,o); 
    for i in np.nonzero((w>=0x81800000)&(w<0x818C6720))[0]: R[int(w[i])].append(('ptr',hex(v+int(i)*4)))
z=lambda b,a: bytes(b[off(a):b.index(b'\0',off(a))])
n=0
for a in sorted(R):
    if not 0x81800000<=a<0x818C6720: continue
    p,q=z(O,a),z(d,a)
    if p==q: continue
    if O[off(a)-1]!=0 or all(c<0x80 for c in p):
        n+=1; print(hex(a),p.decode('cp932','replace')[:30],'→',q[:24],R[a][:3])
print(n)
