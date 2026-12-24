"""번역문(out_*.txt, auto.json)을 N13F 3개 파일에 되넣는다"""
import sys,os,re,struct,json,glob,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import msg,kr
H=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
def trans():
    src={int(k):v for k,v in json.load(open(H+'/tr/src.json',encoding='utf-8')).items()}; T={}
    for i,v in json.load(open(H+'/tr/auto.json',encoding='utf-8')).items(): T[src[int(i)]]=v
    for f in sorted(glob.glob(H+'/tr/out_??.txt')):
        for l in open(f,encoding='utf-8-sig'):
            a,_,b=l.rstrip('\n').partition('|')
            if _ and a.strip().isdigit() and int(a) in src: T[src[int(a)]]=b
    fx=H+'/tr/fix.txt'
    if os.path.exists(fx):
        for l in open(fx,encoding='utf-8'):
            a,_,b=l.rstrip('\n').partition('|')
            if _ and a.strip().isdigit(): T[src[int(a)]]=b
    return T
def elems(o):
    """스크립트 → 화면 목록 [(시작,끝,[(종류,시작,끝,값)])]. pages.pages()와 같은 규칙"""
    P=[];cur=[];prev=b'';i=0
    def flush():
        nonlocal cur
        if any(k in 'TPL' and not v.startswith('{@') for k,_,_,v in cur): P.append(cur)
        cur=[]
    while i<len(o):
        x=o[i]; e=i+1; q=e<len(o) and o[e]==b'\x0f'
        if x[:2]==b'&,':
            a=x[2:].decode(); cur.append(('T',i,e+q,a[3:]) if a.startswith('MSG') else ('P',i,e+q,'{'+a.replace('Fnc','')+'}'))
            i=e+q; prev=x; continue
        if x==b'(,Fnc004' and prev[:2]==b'*,': cur.append(('P',i-1,e+q,'{@%s}'%prev[2:].decode())); i=e+q; prev=x; continue
        if x==b'(,Fnc013' and prev[:2]==b',,': flush()
        elif x==b'(,Fnc000': flush()
        elif x==b'(,Fnc012' and cur and prev[:2]==b'*,': cur.append(('K',i-1,e+q,prev[2:].decode())); i=e+q; prev=x; continue
        elif x[:2] in(b'\x19,',b'\x16,') and cur: cur.append(('B',i,e,'<분기>'))
        prev=x; i=e
    flush(); return P
def main(out,verify=False,T=None):
    T=trans() if T is None else T; M={}; F={}
    for f in msg.FILES:
        _,b,s,_,_=msg.load(f); F[f]=(b,s)
        for i,x in enumerate(s): M[b+i]=x
    dec=lambda i:M[int(i)].decode('cp932','replace')
    txt=lambda p:''.join(dec(v) if k=='T' else '' if k=='K' else v for k,_,_,v in p)
    S={}
    for f in msg.FILES:
        d=open(f'{msg.D}/{f}.n13','rb').read(); sz,n,base,end=struct.unpack_from('<4I',d,4); of=list(struct.unpack_from('<%dI'%n,d,20))
        ops=d[20+4*n:sz].split(b',\n'); S[f]=(d,sz,n,base,end,of,ops)
    # 링크 번호 → 번역 용어 다수결
    vote=collections.defaultdict(collections.Counter); C5=re.compile(r'\\c[1-9].*?\\c0')
    allp=[]
    for f,(d,sz,n,base,end,of,ops) in S.items():
        lim=len(ops)-1
        for i in range(n):
            a=of[i]; b=of[i+1] if i+1<n else lim
            for p in elems(ops[a:b]): allp.append((f,a,p))
    for f,a,p in allp:
        t=T.get(txt(p)); 
        if not t: continue
        L=[p[j+1][3] for j in range(len(p)-1) if p[j+1][0]=='K']
        if not L: continue
        for l in L:
            for w in set(C5.findall(t)): vote[l][w]+=1/len(L)
    st=collections.Counter(); bad=collections.Counter(); free=collections.defaultdict(list); new={}; rep=collections.defaultdict(list); warn=[]
    plan=[]
    for f,a,p in allp:
        src=txt(p); t=T.get(src); st['화면']+=1
        if t is None or t==src: st['미번역' if t is None else '무변경']+=1; continue
        if '<분기>' in src and t.count('<분기>')!=src.count('<분기>'): st['분기불일치']+=1; continue
        plan.append((f,a,p,t)); free[f]+=[int(v) for k,_,_,v in p if k=='T']
    for f in free: free[f].sort(reverse=True)
    for f,a,p,t in plan:
        ops=S[f][6]; parts=t.split('<분기>'); segs=[[]]
        for e in p:
            if e[0]=='B': segs.append([])
            else: segs[-1].append(e)
        if len(segs)!=len(parts): st['구간불일치']+=1; warn.append(t); parts=[t.replace('<분기>','')]+['']*(len(segs)-1)
        # 구간별 출력 만들기
        def mk(s):
            n=free[f].pop() if free[f] else None
            if n is None: raise SystemExit('문자열 번호 부족 '+f)
            new[n]=kr.enc(s,B); return [b'&,MSG%d'%n,b'\x0f']
        for s,x in zip(segs,parts):
            B=[]; o=[]; ph=collections.defaultdict(list)
            for e in s:
                if e[0]=='P': ph[e[3]].append(ops[a+e[1]:a+e[2]])
            K=[e for e in s if e[0]=='K']; toks=re.split(r'(\{.*?\})',x)
            # 색 낱말에 링크 배정
            asg={}
            if K:
                W=[(m.group(),q,m.start()) for q,tk in enumerate(toks) if not tk.startswith('{') for m in C5.finditer(tk)]; 
                used=set()
                for r,e in enumerate(K):
                    c=[j for j in range(len(W)) if j not in used]
                    if not c: st['링크누락']+=1; continue
                    j=max(c,key=lambda j:(vote[e[3]][W[j][0]]/(1+sum(1 for z in K if vote[z[3]][W[j][0]]>vote[e[3]][W[j][0]])),-abs(j-r))); used.add(j); asg[(W[j][1],W[j][2])]=(W[j][0],e)
            for q,tk in enumerate(toks):
                if not tk: continue
                if tk.startswith('{'):
                    if ph[tk]: o+=ph[tk].pop(0)
                    elif re.fullmatch(r'\{[a-z]+\d+\.\d+\}',tk): o+=[b'&,'+tk[1:-1].replace('.','.Fnc').encode(),b'\x0f']; st['자리표시자 새로']+=1  # 원문에 없던 것(같은 대상의 다른 이름)
                    else: st['자리표시자 여분']+=1
                    continue
                c=0
                for (qq,pos),(w,e) in sorted((k,v) for k,v in asg.items() if k[0]==q):
                    if pos>c: o+=mk(tk[c:pos])
                    o+=mk(w)+ops[a+e[1]:a+e[2]]; c=pos+len(w)
                if c<len(tk): o+=mk(tk[c:])
            if any(ph.values()): st['자리표시자 누락']+=sum(map(len,ph.values())); warn.append((t[:60],x[:60],[k for k,v in ph.items() if v]))
            bad.update(B)
            if s:
                # 구간 안의 다른 명령은 앞에 보존
                keep=[];q=s[0][1]
                for e in s: keep+=ops[a+q:a+e[1]]; q=e[2]
                rep[f].append((a+s[0][1],a+s[-1][2],keep+o))
            elif x.strip(): st['빈 구간에 글']+=1
        st['번역']+=1
    for n in [n for f in free for n in free[f]]: new[n]=b''
    os.makedirs(out,exist_ok=True)
    for f,(d,sz,n,base,end,of,ops) in S.items():
        R=sorted(rep[f]); N=[]; mp=[0]*(len(ops)+1); pos=0
        for s,e,o in R:
            assert s>=pos,(f,s,pos)
            for i in range(pos,s): mp[i]=len(N); N.append(ops[i])
            for i in range(s,e): mp[i]=len(N)
            N+=o; pos=e
        for i in range(pos,len(ops)): mp[i]=len(N); N.append(ops[i])
        mp[len(ops)]=len(N)
        for i,x in enumerate(N):
            if x[:2] in(b'#,',b'\x16,',b'\x19,'):
                v=x[2:]; sp=v[:len(v)-len(v.lstrip())]; N[i]=x[:2]+sp+b'%d'%mp[int(v)]
        body=b',\n'.join(N); hd=struct.pack('<4sIIII',b'N13F',20+4*n+len(body),n,base,end)+struct.pack('<%dI'%n,*[mp[v] for v in of])+body
        b,s=F[f]; s2=[new.get(b+i,x) for i,x in enumerate(s)]
        r=msg.build(hd,b,s2); r+=d[len(msg.build(d[:sz],b,s)):]
        if verify: print(f,'동일',r==d)
        open(f'{out}/{f}.n13','wb').write(r)
    print(dict(st),'부호화 불가',bad.most_common(30)); return warn
if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='v': main('/tmp' if 0 else 'tmp_v',True,{})
    else:
        w=main('v3kpref/ux0/app/PCSG00112/msg'); print(w[:10])
