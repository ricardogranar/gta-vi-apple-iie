#!/bin/sh
cd "$(dirname "$0")/.."
printf 'run 560\nbtn 1 1\nrun 4\nbtn 1 0\nrun 60\njoy 255 127\nflips 30 300\njoy 127 127\nbtn 1 1\nflips 2 90\nbtn 1 0\njoy 127 0\nflips 50 900\nshot build/t/p.ppm\nregs\nprof\nflips 60 900\nregs\ndumpprof build/prof.txt\n' | build/emu build/golpe.po block > build/p.log
python3 - <<'P'
import re,bisect
top='main flip tables setup print putc laddr input pread random physics restore road rl fill fblk filltab copy cpblk fill2 f2blk lamp dirty turbohud getact drivelogic pcdraw pcline showmsg hudline objects drawobj building traffic player blit speedo dig'.split()
L=sorted((int(a,16),n) for a,n in re.findall(r'al ([0-9A-F]{6}) \.(\w+)',open('build/main.lbl').read()) if n in top)
K=[a for a,_ in L]; c={}
for l in open('build/prof.txt'):
    a,n=l.split(); i=bisect.bisect(K,int(a,16))-1
    if i>=0: c[L[i][1]]=c.get(L[i][1],0)+int(n)
t=sum(c.values()); q=[int(x) for x in re.findall(r'cyc=(\d+)',open('build/p.log').read())]; cy=(q[1]-q[0])/60
print('ciclos/fotograma %.0f = %.1f fps'%(cy,1015625/cy))
for k,v in sorted(c.items(),key=lambda x:-x[1])[:10]: print(f'{k:10s} {v/60:8.0f} instr/fotograma {100*v/t:5.1f}%')
P
