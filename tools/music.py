# Notas de las tres canciones. Suenan en la portada con el motor por sucesos de 2 voces de pulsos + bateria (src/portada_musica.s,
#  segmento TONO) y durante el juego como musica de fondo a una voz (src/musica.s).
#  Notas comprobadas con las grabaciones completas (26-12-2026), por tres analisis independientes.
#  Track 0: "Flower in a Hurricane" (Justice, GTA VI): estribillo, 64 corcheas (8 compases), 126 BPM, disco 4/4.
#  Track 1: "Amanece" (Anuel AA & Haze): estribillo, 64 semicorcheas (4 compases), 94 BPM, dembow.
#  Track 2: "EoO" (Bad Bunny): riff de entrada, 8 corcheas (1 compas en bucle), 102 BPM, dembow.
# '.' = mantener nota (indice 0, la envolvente sigue cayendo).
# '-' = silencio real (indice 1).
LEAD='''- F#4 G#4 G#4 G#4 F#4 F#4 F#4|F#4 E4 E4 . . . - -
- F#4 G#4 G#4 G#4 F#4 D#4 E4|D#4 C#4 D#4 E4 . C#4 . -
- F#4 G#4 G#4 G#4 F#4 F#4 F#4|F#4 E4 E4 . - G#3 G#3 B3
C#4 D#4 . D#4 . D#4 D#4 E4|D#4 C#4 C#4 . . . - -'''
BASS='''C#2 . C#2 . C#2 . C#2 .|C#2 . C#2 . C#2 B1 . B1
C#2 . C#2 . C#2 . C#2 .|C#2 . C#2 . C#2 B1 . B1
C#2 . C#2 . C#2 . C#2 .|C#2 . C#2 . C#2 B1 . B1
A1 . A1 B1 . B1 F#2 .|F#2 . F#2 . F#2 . F#2 .'''

# en semicorcheas: la melodia es sincopada
AMANECE_LEAD='''E4 . D#4 C#4 . B3 B3 B3|G#3 . C#4 C#4 . C#4 B3 -
B3 C#4 B3 . - - - G#3|G#3 . D#4 D#4 . D#4 C#4 .
D#4 . C#4 . B3 . - -|D#4 . D#4 D#4 . D#4 D#4 -
D#4 . D#4 . C#4 . - -|C#4 . C#4 . B3 - B3 D#4'''
AMANECE_BASS='''F#1 . . . C#2 . . .|C#2 . . . G#1 . . .
C#2 . . . G#1 . . .|E1 . . . B1 . . .
E1 . . . B1 . . .|G#1 . . . D#2 . . .
G#1 . . . D#2 . . .|F#1 . . . C#2 . . .'''

EOO_LEAD='E4 - E4 B4 F4 - F4 G4'
EOO_BASS='C2 - C2 G2 C#2 - C#2 D#2'

# (melodia, bajo, BPM, bateria: 0=disco, 1=dembow en corcheas, 2=dembow en semicorcheas, ticks por paso: 16=corchea, 8=semicorchea)
TRACKS=[
 (LEAD, BASS, 126, 0, 16),
 (AMANECE_LEAD, AMANECE_BASS, 94, 2, 8),
 (EOO_LEAD, EOO_BASS, 102, 1, 16),
]
OCTAVA=1        # el bajo suena una octava por encima de lo escrito: por debajo de 80 Hz el altavoz del Apple solo da un traqueteo

# Musica de fondo: campos de pantalla (1/50,08 s) por paso, vueltas seguidas y pasos de descanso despues
CAMPOS=[12,8,14.75]     # 125,2 BPM, 93,9 BPM y 101,9 BPM
VUELTAS=[2,3,8]
PAUSA=[16,32,8]         # (en el descanso suena el bajo solo, desde ese numero de pasos antes del final)
FRASE=[12,12,8]         # sin bucle, una frase por sitio: acaba en el primer silencio de la melodia desde ese paso (de 2,4 a 4,3 s; las calcula frases())
CLIC=46                 # ciclos que tarda clic (src/musica.s) y que el reloj no ve
CLICB=60                # lo mismo por cada mitad de semiperiodo del bajo, que suena una octava por encima de lo escrito
N=['C','C#','D','D#','E','F','F#','G','G#','A','A#','B']
hz=lambda n:440*2**((N.index(n[:-1])+12*(int(n[-1])+1)-69)/12) if n!='-' else 0
CLK=1015625

def _toks(txt):
    return txt.replace('|',' ').split()

def data():
    # Compatible con tools/render_intro.py (estribillo de portada)
    lead=_toks(LEAD); bass=_toks(BASS)
    assert len(lead)==len(bass)==64,(len(lead),len(bass))
    notes=['.']+sorted({n for n in lead+bass if n!='.'},key=hz)
    assert notes[1]=='-' and notes[0]=='.',notes
    return lead,bass,notes

# --- instrumentos: anchos de pulso en ciclos, uno por tick (1/16 de corchea) ---
# Por el altavoz pequeno el ancho cambia sobre todo el timbre: entre 250 y 450 ciclos suena igual de fuerte que mas ancho,
# y cuanto mas estrecho, menos se pisan las dos voces.
EL0=171; KM=124; DB=34; MARG=73; RUTA=6      # duraciones exactas del motor de foot.s (las comprueba tools/tempo.py)
import math
def cae(a,b,n,k=3.0): return [b+(a-b)*(math.exp(-k*i/n)-math.exp(-k))/(1-math.exp(-k)) for i in range(n)]
SOST=12                                       # las notas largas de melodia repiten sus ultimos 12 ticks (vibrato de 5,6 Hz a 126 BPM)
onda=lambda i:math.sin(2*math.pi*(i+1)/SOST)
MELODIA=cae(480,380,16)+[380+40*onda(i) for i in range(SOST)]
BAJO=cae(480,300,16)
VC=16; VIB=[VC]*16+[round(VC*(1+onda(i))) for i in range(SOST)]     # vibrato, en ciclos de periodo, a la par de MELODIA
BOMBO,CAJA,CHARLES=1,6,11
GOLPES=[('mbombo',4,700,3),('mruido',2,210,4),('mruido',1,210,1)]   # rutina, periodo/256 al empezar, ancho, ticks
# bateria: 8 pasos y, donde el paso es una corchea, lo que suena a mitad de cada uno
K,S,H=BOMBO,CAJA,CHARLES
RITMO=[K,H,S,H,K,H,S,H]+[0]*8  +  [K,0,K,S,K,0,K,S]+[0,S,0,0,0,S,0,0]  +  [K,0,0,S,K,0,S,0]

def frases(k):
    "donde acaba cada frase de la cancion k y cuantos pasos suenan, igual que mpart (src/musica.s): hasta que se repite"
    l=_toks(TRACKS[k][0]); s=0; r=[]
    while 1:
        n=1; i=s
        while n<FRASE[k] or l[i]!='-':
            i=(i+1)%len(l); n+=1
            assert n<=2*len(l),'la melodia no tiene donde respirar'
        if (s,i,n-1) in r: return r
        r.append((s,i,n-1)); s=i

def emit(by, out=None):
    sube=lambda x:x if x in '.-' else x[:-1]+str(int(x[-1])+OCTAVA)
    parsed=[(_toks(t[0]),[sube(x) for x in _toks(t[1])]) for t in TRACKS]
    for i,(l,b) in enumerate(parsed): assert len(l)==len(b),(i,len(l),len(b))
    notes=['.','-']+sorted({t for l,b in parsed for t in l+b if t not in '.-'},key=hz)
    for i,(l,b) in enumerate(parsed):        # seguidas: el puntero del bajo sale del de la melodia
        by(f'mlead{i}',[notes.index(x) for x in l]); by(f'mbass{i}',[notes.index(x) for x in b])
    by('trst',[128//t[4] for t in TRACKS])   # pasos de un compas
    # --- musica de fondo (src/musica.s): por nota, 256 - semiperiodo en unidades de 16 ciclos, descontando lo que tarda clic
    mel=min((notes.index(x) for l,_ in parsed for x in l if x not in '.-'))   # las notas graves solo las toca el bajo
    assert all(notes.index(x)<mel for _,b in parsed for x in b)
    u=[128 if i<2 else 256-(CLK/hz(x)/2-CLIC)/16 if i>=mel else 256-(CLK/hz(x)/8*2**OCTAVA-CLICB)/16 for i,x in enumerate(notes)]
    assert all(1<x<255 for x in u); u=[round(x*256) for x in u]
    by('nti',[x>>8 for x in u]); by('ntf',[x&255 for x in u])
    by('tfci',[int(f) for *_,f in [(0,x) for x in CAMPOS]]); by('tfcf',[round(f%1*256) for f in CAMPOS])
    by('tvue',VUELTAS); by('tmin',FRASE); by('tini',[len(p[0])-k for p,k in zip(parsed,PAUSA)])
    by('flen',[len(l) for l,_ in parsed]); out.write(f'NMEL={mel}\n'+''.join(f'fl{v}{c}: .byte '+','.join(f'{d}m{n}{i}' for i in range(len(parsed)))+'\n' for v,n in (('m','lead'),('b','bass')) for c,d in (('l','<'),('h','>'))))
    out.write('.segment "TONO"\n')           # estas tablas no pueden cruzar pagina: costaria un ciclo
    def tab(name,b,sitio=0):
        out.write(f'.if ((*-mpag0) .mod 256)+{max(len(b),sitio)}>256\n .res 256-((*-mpag0) .mod 256),0\n.endif\n'); by(name,b)
    per=[0,0]+[round(CLK/hz(x)) for x in notes[2:]]
    tab('nlo',[i&255 for i in per]); tab('nhi',[i>>8 for i in per])
    ev=MELODIA+BAJO; assert min(ev)>=EL0 and len(VIB)==len(MELODIA)
    a,b=len(MELODIA),len(ev)
    tab('menvt',[min(255,round((w+MARG)/4)) for w in ev]); tab('mini',[0,a-1,a,b-1]); out.write('mifi=mini+1\n')
    tab('mbu',[a-SOST-1,0,b-2]); tab('mvtab',VIB); out.write(f'MVC={VC}\nMNF={RUTA}\n')
    el=[EL0+MARG+KM*i for i in range(RUTA)]+[EL0+MARG+DB+KM*i for i in range(RUTA)]
    tab('melo',[i&255 for i in el]); tab('mehi',[i>>8 for i in el]); tab('mh5',[32*i for i in range(8)])
    tk=[round(CLK*60/t[2]/32) for t in TRACKS]; tab('mtkl',[i&255 for i in tk]); tab('mtkh',[i>>8 for i in tk])
    tab('trlen',[len(l) for l,_ in parsed]); tab('trdrm',[t[3]*16 for t in TRACKS]); tab('trsub',[t[4]-1 for t in TRACKS])
    n=len(parsed)
    tab('dpat',RITMO,len(RITMO)+5*len(GOLPES)); out.write('mdpar:\n')
    for r,p,w,t in GOLPES: assert w>=EL0+DB and w+MARG<=p*256+64*(r=='mruido'),(r,w); out.write(f' .byte <{r},{p},<{w+MARG},>{w+MARG},{t}\n')
    out.write(f'.if ((*-mpag0) .mod 256)+{2*n}>256\n .res 256-((*-mpag0) .mod 256),0\n.endif\n')
    for c,d in (('lo','<'),('hi','>')): out.write(f'trl{c}: .byte '+','.join(f'{d}mlead{i}' for i in range(n))+'\n')
    out.write('.assert >mont=>mbombo .and >mont=>mruido,error,"motor: mont, mbombo y mruido en la misma pagina"\n')
    out.write('.code\n')
