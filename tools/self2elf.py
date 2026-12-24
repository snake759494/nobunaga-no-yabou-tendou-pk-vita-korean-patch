"""NPDRM SELF -> ELF (자기 덤프의 work.bin 사용)"""
import struct,re,zlib,itertools,sys
import os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'pylib'))
from Crypto.Cipher import AES
def cbc(k,iv,d): return AES.new(k,AES.MODE_CBC,iv).decrypt(d[:len(d)//16*16])
def ctr(k,iv,d): return AES.new(k,AES.MODE_CTR,nonce=b'',initial_value=iv).decrypt(d)
def keys():
    d=open('tools/vita3k/Vita3K.exe','rb').read(); i=d.index(b'7A7FB1560DCD121CEA5E11B90124B132'); 
    s=[m.group().decode() for m in re.finditer(rb'[0-9A-F]{32,64}(?=\0)',d[i-20000:i+20000])]
    return [bytes.fromhex(x) for x in s]
def conv(p,rif):
    d=open(p,'rb').read(); klic=open(rif,'rb').read()[0x50:0x60]
    _,ver,_,rev,typ,mo=struct.unpack_from('<4sIBBHI',d); hl=struct.unpack_from('<Q',d,0x10)[0]
    enc=d[mo+48:hl]; S=keys(); print(len(S),'mo',hex(mo),'hl',hex(hl)); z=b'\0'*16; hit=None
    near=lambda n:[(S[i],S[j]) for i in range(len(S)) if len(S[i])==n for j in range(max(0,i-3),min(len(S),i+4)) if i!=j and len(S[j])==16]
    pre=[(a,b,cbc(cbc(a,b,klic),z,enc[:64])) for a,b in near(16)]+[(None,None,enc[:64])]; kk=near(32); print(len(pre),len(kk))
    kc_=[(AES.new(k,AES.MODE_ECB),iv) for k,iv in kk]
    for a,b,e in pre:
        for c,iv in kc_:
            y=c.decrypt(e[16:32])   # CBC 2번째 블록만 먼저 검사
            if y==e[:16]:
                k=kk[[q[0] for q in kc_].index(c)][0]
                for iv2 in [iv]:
                    x=cbc(k,iv2,e); 
                    if x[48:64]==z: hit=(e,x); P=(a,b); break
            if hit: break
        if hit: break
    if not hit: raise SystemExit('키 조합 실패')
    e,x=hit
    for iv in [q for q in S if len(q)==16]:
        x=cbc(k,iv,e); r=cbc(x[:16],x[32:48],enc[64:])
        sl,st,sc,kc,oh,_=struct.unpack_from('<Q4IQ',r)
        if sc<20 and kc<200: break
    else: raise SystemExit('IV 실패')
    print('sections',sc,'keys',kc)
    vault=[r[32+48*sc+16*i:][:16] for i in range(kc)]
    eo,po=struct.unpack_from('<QQ',d,0x40); so=struct.unpack_from('<Q',d,0x58)[0]
    ph=[struct.unpack_from('<8I',d,po+32*i) for i in range(struct.unpack_from('<H',d,eo+44)[0])]
    out=bytearray(d[eo:eo+52]); struct.pack_into('<I',out,28,52)
    out+=b''.join(struct.pack('<8I',*q) for q in ph)
    for i in range(sc):
        o,s,t,seg,ht,hi,en,ki,ii,co=struct.unpack_from('<2Q8I',r,32+48*i)
        print(hex(o),hex(s),t,seg,en,co)
        if t!=2: continue
        b=d[o:o+s]
        if en==3: b=ctr(vault[ki],vault[ii],b)
        if co==2: b=zlib.decompress(b)
        q=ph[seg]; assert len(b)==q[4],(len(b),q)
        out=out.ljust(q[1],b'\0'); out[q[1]:q[1]+len(b)]=b
    return bytes(out)
if __name__=='__main__':
    o=conv(sys.argv[1],sys.argv[2]); open(sys.argv[3],'wb').write(o); print(len(o))
