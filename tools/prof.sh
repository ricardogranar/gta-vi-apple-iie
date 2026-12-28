#!/bin/sh
cd "$(dirname "$0")/.."
printf 'run 560\nbtn 1 1\nrun 4\nbtn 1 0\nrun 60\njoy 255 127\nflips 30 300\njoy 127 127\nbtn 1 1\nflips 2 90\nbtn 1 0\njoy 127 0\nflips 50 900\nshot build/t/p.ppm\nregs\nprof\nflips 60 900\nregs\ndumpprof build/prof.txt\n' | build/emu build/golpe.po block > build/p.log
python3 - <<'P'
import re,bisect
top='main swap tables driveinit print putc laddr input pread random physics objmov restore bordes punt borra zv0 zv1 plano cielo viejo skcol cieloz setup genlc genax road mark zanot tapai tapa cochv ccoche rayac raya toca ajeno player jug pcline objects lamp building bdw vpd rul0 traffic anota tcline blit pcdraw tc2_d tc3_d tc4_d pista turbohud speedo dig getact drivelogic showmsg hudline skgo clic'.split()
L=sorted((int(a,16),n) for a,n in re.findall(r'al ([0-9A-F]{6}) \.(\w+)',open('build/main.lbl').read()) if n in top)
# la memoria auxiliar y el banco 1 tienen su propio codigo (src/motor.s)
L=sorted(L+[(0,'x:relleno'),(0xB00,'x:carretera'),(0x1000,'x:relleno'),(0xD000,'pintores'),(0xDC00,'copia cielo')])
K=[a for a,_ in L]; c={}
for l in open('build/prof.txt'):
    a,n=l.split(); i=bisect.bisect(K,int(a,16))-1
    if i>=0: c[L[i][1]]=c.get(L[i][1],0)+int(n)
t=sum(c.values()); q=[int(x) for x in re.findall(r'cyc=(\d+)',open('build/p.log').read())]; cy=(q[1]-q[0])/60
print('ciclos/fotograma %.0f = %.1f fps'%(cy,1015625/cy))
for k,v in sorted(c.items(),key=lambda x:-x[1])[:10]: print(f'{k:10s} {v/60:8.0f} instr/fotograma {100*v/t:5.1f}%')
P
