# Convierte en saltos largos las ramas que ca65 marca fuera de rango
import re,subprocess
for _ in range(8):
    e=subprocess.run('ca65 -g -I build -I src -o build/main.o src/main.s',shell=True,capture_output=True,text=True).stderr
    h=re.findall(r'(src/\w+\.s)\((\d+)\): Error: Range error',e)
    if not h: print(e or 'ramas OK'); break
    for f in {a for a,_ in h}:
        L=open(f).read().split('\n')
        for a,n in h:
            if a!=f: continue
            i=int(n)-1; q=re.sub(r'\bbra\b','jmp',L[i]); L[i]=q if q!=L[i] else re.sub(r'\bb(cc|cs|eq|ne|mi|pl)\b',r'j\1',L[i]); print(f,n,L[i].strip())
        open(f,'w').write('\n'.join(L))
