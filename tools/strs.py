"""eboot 문자열 한글화: UI 표·개별 문자열·자동생성 이름"""
import pickle,struct,json,re,os,sys,collections,numpy as np
import kr,kana
H=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
off=lambda a:a-0x81000000+0x1000 if a<0x818C7000 else a-0x818C7000+0x8c8000
SEG=[(0x81000000,0x1000,0x8C6720),(0x818C7000,0x8c8000,0x43e7c)]
UN=lambda s:s.replace('<n>','\n').replace('<t>','\t')
KANA=re.compile(r'^[ぁ-んァ-ヶー]+$'); HAN=re.compile(r'^[\u3400-\u9fff々ぁ-んァ-ヶー┌]+$')
def apply(d,log=None):
    O=bytes(d); log=log if log is not None else []; bad=[]
    def z(a): p=off(a); return O[p:O.index(b'\0',p)]
    def S(a):
        try: return z(a).decode('cp932')
        except UnicodeDecodeError: return None
    PT=collections.defaultdict(list)
    for v,o,s in SEG:
        w=np.frombuffer(O,'<u4',s//4,o)
        for i in np.nonzero((w>=0x81800000)&(w<0x818C6720))[0]: PT[int(w[i])].append(v+int(i)*4)
    def enc(k):
        b=[]; e=kr.enc(UN(k),b); bad.extend(b); return e
    slack=[]   # (여유, 주소)
    done={}
    def slot(a): # 0 채움 포함 칸 크기
        p=off(a); e=O.index(b'\0',p); n=e
        while O[n]==0 and (n-p)%4!=0 or n==e: n+=1
        return n-p
    def place(a,k,movw):
        if a in done: return
        e=enc(k); n=slot(a); p=off(a)
        if len(e)<n:
            d[p:p+n]=e.ljust(n,b'\0'); done[a]=k
            if n-len(e)-1>=4: slack.append([n-len(e)-1,a+len(e)+1])
        elif movw and MV.get(a): late.append((a,e,k))
        elif movw or not PT[a]: log.append(('넘침',hex(a),S(a),k,n-1,len(e)))
        else: late.append((a,e,k))
    late=[]; MV=collections.defaultdict(list)
    for x,y,r in pickle.load(open(H+'/movs.pkl','rb')): MV[y].append((x,r))
    ref={int(l.split('|')[0],16):int(l.split('|')[2]) for l in open(H+'/tr/exe_other.txt',encoding='utf-8')}
    # 자동생성 이름: (한자,읽기) 포인터 쌍 → 이름 구역을 한글만으로 다시 채우고 남는 자리를 여유로
    I=json.load(open(H+'/tr/ui_idx.json',encoding='utf-8')); uis={struct.unpack_from('<I',O,off(0x818f9c90+4*x))[0] for v in I.values() for x in v}
    pairs=[]; v,o,sz=SEG[0]; w=np.frombuffer(O,'<u4',sz//4,o); i=(0x8181d000-v)//4
    while i<(0x81828000-v)//4:
        p,q=int(w[i]),int(w[i+1])
        if 0x8181cc00<=p<0x81822188 and 0x8181cc00<=q<0x81822188:
            P,Q=S(p),S(q)
            if P and Q and KANA.match(Q) and HAN.match(P): pairs.append((o+4*i,p,q)); i+=2; continue
        i+=1
    pw=collections.Counter()
    for at,p,q in pairs: pw[p]+=1; pw[q]+=1
    free=[]
    for x in sorted(pw):
        if len(PT[x])==pw[x] and x not in ref and x not in uis: free.append((x,x+slot(x)))
    ext=[]
    for x,y in free:
        if ext and ext[-1][1]==x: ext[-1][1]=y
        else: ext.append([x,y])
    for x,y in ext: d[off(x):off(y)]=bytes(y-x)
    names={}
    for at,p,q in sorted(pairs,key=lambda r:-len(enc(kana.name(S(r[2]))))):
        e=enc(kana.name(S(q)))
        if e not in names:
            c=[x for x in ext if x[1]-x[0]>len(e)]; x=min(c,key=lambda x:(x[0]>=0x81820000,x[1]-x[0])); names[e]=x[0]; d[off(x[0]):off(x[0])+len(e)]=e; x[0]+=len(e)+1
        struct.pack_into('<2I',d,at,names[e],names[e])
    slack+=[[y-x-1,x] for x,y in ext if y-x>8]
    log.append(('이름쌍',len(pairs),'이름',len(names),'여유',sum(x[0] for x in slack),'0x8182쪽',sum(x[0] for x in slack if x[1]>=0x81820000)))
    # UI 표
    K=dict(l.rstrip('\n').split('\t') for l in open(H+'/tr/ui_ko.txt',encoding='utf-8'))
    for s,v in I.items():
        k=K[s.replace('\n','<n>').replace('\t','<t>')]
        for a in sorted({struct.unpack_from('<I',O,off(0x818f9c90+4*x))[0] for x in v}): place(a,k,0)
    # 개별 문자열
    E={}
    for l in open(H+'/tr/exe_ko.txt',encoding='utf-8'):
        if l.strip(): x,y=l.rstrip('\n').split('\t'); E[UN(x)]=y
    ev=open(H+'/tr/exe_ev.txt',encoding='utf-8').read().strip().split('/'); hdr={}
    HK=[l.split('|')[0] for l in open(H+'/tr/sc_hdr_ko.txt',encoding='utf-8')]
    for i in range(27):
        h=open(f'{H}/sc/{i:02}.hdr','rb').read(); hdr[h[453:h.index(0,453)].decode('cp932')]=HK[i]
    for a in sorted(ref):
        if a<0x81809000 or a in done or a>=0x81839000: continue
        s=S(a); 
        if s is None: continue
        m=re.match(r'^(\d+)\t',s)
        if m and 0x81826a00<a<0x81826ee0: k=m.group(1)+'\t'+ev[int(m.group(1))-1]
        elif s in E:
            k=E[s]
            if s.endswith('家') and 0x81828100<a<0x81828c00: k=k.removesuffix('가문').removesuffix('가').strip()   # 문장 이름표는 성만
        elif s in hdr: k=hdr[s]
        elif s.endswith('家') and 0x81828100<a<0x81828c00:
            y=NM.get(s[:-1]); k=y
            if y is None: log.append(('가문',s)); continue
        else: log.append(('미번역',hex(a),s)); continue
        if len(enc(k))>=slot(a) and ref[a]: k=k.replace(' ','')
        place(a,k,ref[a])
    # 넘친 것: 여유 자리로 옮기고 포인터 고침
    slack.append([0x118,0x818C6720+0x20-0x20]) if 0 else None
    late.sort(key=lambda x:-len(x[1])); used={}
    for a,e,k in late:
        mv=MV.get(a,[]) if ref.get(a) else []; key=(e,a>>16 if mv else 0)
        if key in used: t=used[key]
        else:
            c=[x for x in slack if x[0]>=len(e)+1 and (not mv or x[1]>>16==a>>16)]
            if not c: log.append(('자리없음',hex(a),k,len(e))); continue
            x=min(c,key=lambda x:(x[1]>=0x81820000,x[0])); t=x[1]; d[off(t):off(t)+len(e)+1]=e+b'\0'; x[0]-=len(e)+1; x[1]+=len(e)+1; used[key]=t
        for at,r in mv:
            h1,h2=struct.unpack_from('<2H',d,off(at)); assert h1&0xFBF0==0xF240,hex(at)
            v=t&0xffff; assert t>>16==a>>16; h1=h1&0xFBF0|v>>12|(v>>11&1)<<10; h2=h2&0x8F00|(v>>8&7)<<12|v&0xff; struct.pack_into('<2H',d,off(at),h1,h2)
        for r in PT[a]: struct.pack_into('<I',d,off(r),t)
    log.append(('옮김',len(late))); 
    if bad: log.append(('음절',bad))
    return log
N=json.load(open(H+'/tr/names.json',encoding='utf-8')); NM={k:v[0] if isinstance(v,list) else v for k,v in N[1].items()}
NM.update({'斯波':'시바','葛西':'가사이','土岐':'도키','木曾':'기소','椎名':'시이나','関':'세키','伊藤':'이토'})
if __name__=='__main__':
    d=bytearray(open('eboot.elf','rb').read())
    for x in apply(d): print(x)
