import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','tr')); import check
t=d=0; L=[]
for n in range(44):
    nn=f'{n:02d}'; I=sum(1 for _ in open(f'in_{nn}.txt',encoding='utf-8')); E=check.check(nn)
    m=I if E==['파일 없음'] else sum(x.endswith(' 누락') for x in E); e=0 if E==['파일 없음'] else len(E)-m; t+=I; d+=I-m
    if m or e: L.append(f'{nn}:누락{m}/오류{e}')
print('전체',t,'번역',d,' '.join(L))
