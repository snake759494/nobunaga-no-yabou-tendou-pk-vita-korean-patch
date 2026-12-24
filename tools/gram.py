"""받침과 어미·조사 어긋남 검사 (번역 입력 전체)"""
import re,glob,collections,sys,os
os.chdir(os.path.dirname(os.path.abspath(__file__))+'/..')
def jong(c): return (ord(c)-0xAC00)%28 if '가'<=c<='힣' else None
W=collections.Counter(); ex={}
def chk(t,src):
    t=t.replace('\\n',' ')
    for m in re.finditer(r"([가-힣]+)([가-힣])((?:[」』】）)']|\\c0)*)(였|이였|이예요|예요|를|을|는|은|와|과|로|으로|이나|나|가|이|이라고|라고|으로서|로서)(?=[ ,.!?…」』)】]|$|습|다|던|는|지|을)",t):
        a,b,q,e=m.groups(); j=jong(b); bad=None
        if e=='였' and j: bad='받침+였'
        elif e in('를',) and j: bad='받침+를'
        elif e=='을' and j==0 and len(a)>0: bad='무받침+을'
        elif e=='와' and j and (q or b not in '올나돌들찾'): bad='받침+와'
        elif e=='과' and j==0: bad='무받침+과'
        elif e=='으로' and (j==0 or j==8): bad='무받침+으로'
        elif e=='로' and j and j!=8: bad='받침+로'
        elif e=='나' and j and q: bad='받침+나'
        elif e=='가' and j and q: bad='받침+가'
        elif e in('이','이나') and j==0 and q: bad='무받침+이'
        elif e=='는' and j and q: bad='받침+는'
        elif e=='은' and j==0 and q: bad='무받침+은'
        if bad: k=(bad,a+b+q+e); W[k]+=1; ex.setdefault(k,(src,t[max(0,m.start()-8):m.end()+10]))
n=0
for f in sorted(glob.glob('tr/out_*.txt')+glob.glob('tr/*_ko.txt')+glob.glob('tr/exe_*.txt')):
    for i,l in enumerate(open(f,encoding='utf-8')): n+=1; chk(re.split(r'[|\t]',l.rstrip('\n'))[-1],f'{os.path.basename(f)}:{i+1}')
print(n,len(W)); by=collections.defaultdict(list)
for (b,w),c in W.most_common(): by[b].append(f'{w}×{c}({ex[(b,w)][0]})')
for b,v in by.items(): print('##',b,len(v),' '.join(v[:int(sys.argv[1]) if len(sys.argv)>1 else 60]))
