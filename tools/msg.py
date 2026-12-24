"""N13F 메시지 파일 읽기/쓰기"""
import struct,sys,os,json
B=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
D=os.path.join(B,'base/msg')
FILES=('n13_root','BFILE','JOINT')
def load(f,D=D):
    d=open(f'{D}/{f}.n13','rb').read(); sz=struct.unpack_from('<I',d,4)[0]
    cnt,base=struct.unpack_from('<2I',d,sz); off=struct.unpack_from('<%dI'%(cnt+1),d,sz+8); raw=d[sz+12+4*cnt:]
    return d[:sz],base,[raw[a:e] for a,e in zip(off,off[1:])],off,raw
def build(head,base,strs):
    off=[0];b=bytearray()
    for s in strs: b+=s; off.append(len(b))
    return head+struct.pack('<2I',len(strs),base)+struct.pack('<%dI'%len(off),*off)+bytes(b)
def scripts(f):
    d=open(f'{D}/{f}.n13','rb').read(); sz,n,base,end=struct.unpack_from('<4I',d,4)
    off=struct.unpack_from('<%dI'%(n+1),d,20); return base,[l for l in d[24+4*n:sz].split(b',\n')],off
if __name__=='__main__':
    tot=0
    with open(B+'/tr/all.txt','w',encoding='utf-8') as o:
        for f in FILES:
            h,b,s,off,raw=load(f)
            orig=open(f'{D}/{f}.n13','rb').read()
            print(f,len(s),'base',b,'rebuild',build(h,b,s)==orig, 'chars',sum(map(len,s))//2)
            for i,x in enumerate(s): o.write(f"{b+i}\t{x.decode('cp932','backslashreplace').replace(chr(10),'<n>')}\n"); 
            tot+=len(s)
    print(tot)
