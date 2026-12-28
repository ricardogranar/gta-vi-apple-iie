# Prueba src/mtexto.s en el emulador: descomprime con el todos los textos del mundo y los compara con tools/mundo.py.
import os,re,subprocess,sys
AQUI=os.path.dirname(os.path.abspath(__file__)); RAIZ=os.path.dirname(AQUI); sys.path.insert(0,AQUI)
import mundo as m, font
b=m.compila(); m.escribe(b); T=RAIZ+'/build/t'; os.makedirs(T,exist_ok=True)
open(T+'/mt.s','w').write(''' .setcpu "65C02"
.zeropage
mp: .res 2
mpg: .res 2
orden: .res 1
.code
 jmp ini
.include "mundo.inc"
ini: sei
 cld
 ldx #$FF
 txs
@w: lda orden
 beq @w
 bmi @s
 jsr mtexto
 stz orden
 bra @w
@s: jsr msalta
 stz orden
 bra @w
cod: .include "mtexto.s"
codz:
mtn: .res 1
mtc: .res 1
mtk: .res 1
mtq: .res 1
mbuf: .res 80
''')
open(T+'/mt.cfg','w').write('MEMORY{ZP:start=$10,size=$20;M:start=$2000,size=$4000,fill=no;}SEGMENTS{ZEROPAGE:load=ZP,type=zp;CODE:load=M,type=rw;}')
subprocess.run(['ca65','-g','-I',RAIZ+'/src','-I',RAIZ+'/build','-o',T+'/mt.o',T+'/mt.s'],check=True); subprocess.run(['ld65','-C',T+'/mt.cfg','-Ln',T+'/mt.lbl','-o',T+'/mt.bin',T+'/mt.o'],check=True)
if not os.path.exists(RAIZ+'/build/emu'): subprocess.run(['clang','-O2','-w','-o',RAIZ+'/build/emu',RAIZ+'/tools/emu.c'],check=True)
L={n:int(a,16) for a,n in re.findall(r'al ([0-9A-F]{6}) \.(\w+)',open(T+'/mt.lbl').read())}; prog=open(T+'/mt.bin','rb').read()
open(T+'/mt.po','wb').write((bytes([1,0x4C,0,0x20])+bytes(143360))[:143360])      # el arranque solo salta a $2000
p=subprocess.Popen([RAIZ+'/build/emu',T+'/mt.po','block'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
def c(*a): p.stdin.write('\n'.join(a)+'\n'); p.stdin.flush()
def pk(a,k): c(f'peek {a:x} {k}'); return [int(x,16) for x in p.stdout.readline().split()]
def po(a,*v): c(*(f'poke {a+i:x} {x:x}' for i,x in enumerate(v)))
po(0x2000,*prog); po(L['orden'],0); c('run 20')
sitios=[]; assert L['mguionz']-L['mpl']==b.total,('tamano',L['mguionz']-L['mpl'],b.total)
for n,t,g in b.grupos:
    at=L[n]
    for x in g: sitios.append((at,x)); at+=len(b.cod[x])
for at,k,q in b.lista:
    if q.texto is not None: sitios.append((L['mguion']+at+1+m.NARG[q.op]+(q.t is not None),q.texto))
peor=0; n=0
def espera():
    for i in range(400):
        c('cyc 200')
        if not pk(L['orden'],1)[0]: return (i+1)*200
    c('regs'); raise SystemExit('no acaba: '+p.stdout.readline())
for i,(at,x) in enumerate(sitios):
    s,f,k=i%33,i%100,i%5; po(L['mp'],at&255,at>>8); po(L['mtn'],s); po(L['mtc'],f); po(L['mtk'],k); po(L['mbuf'],*[0xEE]*80); po(L['orden'],1); ciclos=espera(); peor=max(peor,ciclos)
    r=pk(L['mbuf'],80); r=''.join(font.ORDER[v] for v in r[:r.index(255)]); y=x.replace('_',m.NOMBRE[m.IDS[s]]).replace('#',str(f)).replace('*',m.TIPOS[k]); z=pk(L['mp'],2); z=z[0]+256*z[1]
    assert r==y,(r,y); assert z==at+len(b.cod[x]),('mp mal',x); po(L['mp'],at&255,at>>8); po(L['orden'],128); espera(); z=pk(L['mp'],2); assert z[0]+256*z[1]==at+len(b.cod[x]),('msalta mal',x); n+=1
p.kill(); print(f'src/mtexto.s: {n} textos iguales a los de tools/mundo.py; el mas lento, {peor} ciclos; {L["codz"]-L["cod"]} bytes de codigo')
