import struct,sys,os,re,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import msg
def allscr():
    """(파일,스크립트번호,[op바이트])"""
    S={}
    for f in msg.FILES:
        d=open(f'{msg.D}/{f}.n13','rb').read(); sz,n,base,end=struct.unpack_from('<4I',d,4)
        off=struct.unpack_from('<%dI'%n,d,20); ops=d[20+4*n:sz].split(b',\n')
        if ops and ops[-1]==b'': ops.pop()
        off=list(off)+[len(ops)]
        for i in range(n): S[base+i]=(f,ops[off[i]:off[i+1]])
    return S
def strings():
    M={}
    for f in msg.FILES:
        _,b,s,_,_=msg.load(f)
        for i,x in enumerate(s): M[b+i]=x
    return M
if __name__=='__main__':
    S=allscr(); M=strings(); c=collections.Counter(); fn=collections.Counter()
    for k,(f,o) in S.items():
        for x in o: c[x[:1]]+=1
        for a,b in zip(o,o[1:]):
            if b==b'\x0f': fn[re.sub(rb'MSG\d+',b'MSG#',a)]+=1
    print(len(S),c); print(len(fn),fn.most_common(70))
    for k in (0,1,40,2777,2778,3000,3500,6000,9000,11000): print(k,S[k][0],b' '.join(S[k][1])[:900])
