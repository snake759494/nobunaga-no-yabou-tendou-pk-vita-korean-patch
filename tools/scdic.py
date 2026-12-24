"""시나리오 이름칸 번역 결정"""
import sys,os,re,json
H=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); sys.path.insert(0,H+'/tools')
import kana,mbuild,kr
MAN={}
for l in open(H+'/tr/sc_man.txt',encoding='utf-8'):
    for w in l.split():
        a,b=w.rsplit('=',1); MAN[a]=b.replace('_',' ')
UI=dict(l.rstrip('\n').split('\t') for l in open(H+'/tr/ui_ko.txt',encoding='utf-8'))
T=mbuild.trans()
blen=lambda s:len(kr.enc(s))
R=lambda y:kana.name(y).replace(' ','')
def fit(c,n):
    for s in c:
        if blen(s)<n: return s
    return None
def name(t,y,n):
    if t in MAN: c=[MAN[t]]
    elif t.endswith('家') and len(t)>1:
        b=R(y) if y and 'ア'>y[0] else UI.get(t[:-1],t); c=[b+' 가문',b+'가문',b+'가']
    elif t.endswith('城') and y.endswith('じょう'): c=[R(y[:-3])+'성']
    elif t.endswith('館') and y.endswith('やかた') and len(t)>1: c=[R(y[:-3])+'관']
    elif t.endswith('御所'): c=[R(y[:-3])+' 고쇼',R(y[:-3])+'고쇼']
    elif t.endswith('御坊'): c=[R(y[:-3])+'고보']
    elif t.endswith('守護'): c=[R(y[:-3])+' 슈고',R(y[:-3])+'슈고']
    elif t in UI: c=[UI[t],UI[t].replace(' ','')]
    elif re.search('[守頭介佐助正尉丞輔督将卿夫弼佑亮言官弐尹帥議従忠監進首膳]$',t) and n>=15 or not y: c=[R(y)] if y else [t]
    elif t in T: c=[T[t],T[t].replace(' ','')]
    else:
        c=[R(y)]
        if re.search('海峡$',t): c=[R(y[:-5])+' 해협',R(y[:-5])+'해협']
        if re.search('灘$',t): c=[R(y[:-2])+'나다']
    return fit(c,n) or '!'+c[-1]
