"""graphres_grp.bin = 글꼴 + 한글 그림(img/out/*.bin) → 게임 폴더"""
import sys,os,glob; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import link,font
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); OUT=R+'/v3kpref/ux0/app/PCSG00112/media/graphres_grp.bin'
from concurrent.futures import ThreadPoolExecutor
if __name__=='__main__':
    it={0:font.build()}
    for f in glob.glob(R+'/img/out/*.bin'): it[int(os.path.basename(f)[:-4])]=open(f,'rb').read()
    g=link.arc('grp'); z=link.put(g,it)
    for i,b in it.items(): assert link.get(z,i)==b and len(b)==link.ents(g)[i][2] or i==0
    open(OUT,'wb').write(z); print(sorted(it),len(g),'→',len(z))
