# Lo que ocupa cada segmento y sus etiquetas mas grandes: sizes.py [SEGMENTO [minimo]]
import re,sys
D={}
for l in open('build/main.dbg'):
    k,_,r=l.rstrip('\n').partition('\t'); d=dict((a,b.strip('"')) for a,b in re.findall(r'(\w+)=("[^"]*"|[^,]*)',r)); D.setdefault(k,[]).append(d)
seg={s['id']:s for s in D['seg']}
if len(sys.argv)<2:
    for s in sorted(seg.values(),key=lambda s:int(s['start'],16)):
        if int(s['size'],16): print(f"  {s['name']:9s} {s['start'][-4:]}-{int(s['start'],16)+int(s['size'],16)-1:04X} {int(s['size'],16):6d}")
else:
    i,s=[(i,s) for i,s in seg.items() if s['name']==sys.argv[1]][0]; m=int(sys.argv[2]) if len(sys.argv)>2 else 24
    A=sorted({(int(x['val'],16),x['name']) for x in D['sym'] if x.get('seg')==i and x['type']=='lab' and x['name'][0] not in '@L_'})+[(int(s['start'],16)+int(s['size'],16),'')]
    print(' '.join(f'{n}@{a:X}:{b-a}' for (a,n),(b,_) in zip(A,A[1:]) if b-a>=m))
