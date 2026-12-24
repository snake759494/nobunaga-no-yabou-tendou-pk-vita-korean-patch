"""사용: go.py 출력.png 키 키*3 w2 ... | boot 로 재시작"""
import sys,os,time; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('V3K_ICD','')
import emu
out=sys.argv[1]
for k in sys.argv[2:]:
    if k=='boot': emu.kill(); emu.launch('PCSG00112'); continue
    if k[0]=='w' and k[1:].replace('.','').isdigit(): time.sleep(float(k[1:])); continue
    n,c=(k.split('*')+['1'])[:2]
    for _ in range(int(c)): emu.key(n,hold=0.1,gap=0.2)
    time.sleep(.4)
if out!='-': emu.shot(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..',out))
