# Motor polifonico de 2 voces PWM + bateria ($C030, Apple IIe de serie) en CODE:
#  Track 0: "Flower in a Hurricane" (Justice feat. Tame Impala, SZA y King Gizzard,
#           GTA VI) — estribillo real, 64 corcheas (8 compases), 126 BPM, disco 4/4.
#  Track 1: "Amanece" (Anuel AA & Haze) — gancho del 00:20 ("Siempre te llamo de
#           madruga..."), G#m, 32 corcheas (4 compases), 95 BPM, dembow regueton.
#  Track 2: "EoO" (Bad Bunny) — riff intro 00:00-00:08 (acordes C->G->C#->D# a
#           dos voces), 8 corcheas (1 compas en bucle), 102 BPM, dembow regueton.
# '.' = mantener nota (indice 0, la envolvente sigue cayendo).
# '-' = silencio real (indice 1, incremento 0, fasor reiniciado a 0).
LEAD='''- F#4 G#4 G#4 . F#4 F#4 F#4|F#4 E4 . . . . - -
- F#4 G#4 G#4 . F#4 F#4 E4|D#4 E4 . . . C#4 - -
- F#4 G#4 G#4 . F#4 F#4 F#4|F#4 E4 . . . - G#4 B4
C#5 D#5 D#5 . D#5 D#5 D#5 E5|D#5 C#5 . . . . - -'''
BASS='''C#2 . C#2 . C#2 . C#2 .|C#2 . C#2 . B1 . B1 .
C#2 . C#2 . C#2 . C#2 .|C#2 . C#2 . B1 . B1 .
C#2 . C#2 . C#2 . C#2 .|C#2 . C#2 . B1 . B1 .
A1 . A1 . B1 . F#2 .|F#2 . F#2 . F#2 . F#2 .'''

AMANECE_LEAD='''C#4 E4 E4 E4 D#4 C#4 B3 .|C#4 D#4 C#4 . D#4 C#4 B3 -
B3 B3 B3 . B3 C#4 D#4 B3|B3 . C#4 B3 A#3 . G#3 -'''
AMANECE_BASS='''C#2 . C#2 . C#2 . C#2 .|C#2 . C#2 . B1 . B1 .
B1 . B1 . G#1 . G#1 .|G#1 . G#1 . F#1 . F#1 .'''

EOO_LEAD='E4 - E4 B4 F4 - F4 G4'
EOO_BASS='C2 - C2 G2 C#2 - C#2 D#2'

# (lead, bass, tone_x, drum_mode: 0=disco 4/4, 1=dembow regueton)
TRACKS=[
 (LEAD, BASS, 189, 0),
 (AMANECE_LEAD, AMANECE_BASS, 255, 1),
 (EOO_LEAD, EOO_BASS, 237, 1),
]

N=['C','C#','D','D#','E','F','F#','G','G#','A','A#','B']
hz=lambda n:440*2**((N.index(n[:-1])+12*(int(n[-1])+1)-69)/12) if n!='-' else 0
CY=80; CLK=1015625

def _toks(txt):
    return txt.replace('|',' ').split()

def data():
    # Compatible con tools/render_intro.py (estribillo de portada)
    lead=_toks(LEAD); bass=_toks(BASS)
    assert len(lead)==len(bass)==64,(len(lead),len(bass))
    notes=['.']+sorted({n for n in lead+bass if n!='.'},key=hz)
    assert notes[1]=='-' and notes[0]=='.',notes
    return lead,bass,notes

def emit(by, out=None):
    parsed=[(_toks(l),_toks(b),spd,drm) for l,b,spd,drm in TRACKS]
    for i,(l,b,_,_) in enumerate(parsed):
        assert len(l)==len(b),(i,len(l),len(b))
    all_toks=[t for l,b,_,_ in parsed for t in l+b if t!='.']
    notes=['.']+sorted(set(all_toks),key=hz)
    assert notes[0]=='.' and notes[1]=='-',notes
    inc=[0]+[round(hz(x)*65536*CY/CLK) for x in notes[1:]]
    assert inc[1]==0
    for i,(l,b,_,_) in enumerate(parsed):
        by(f'mlead{i}',[notes.index(x) for x in l])
        by(f'mbass{i}',[notes.index(x) for x in b])
    by('nlo',[i&255 for i in inc]); by('nhi',[i>>8 for i in inc])
    by('env1',[max(10,int(112*.93**i)) for i in range(48)])
    by('env2',[max(6,int(80*.90**i)) for i in range(48)])
    by('trlen',[len(l) for l,_,_,_ in parsed])
    by('trspd',[spd for _,_,spd,_ in parsed])
    by('trdrm',[drm for _,_,_,drm in parsed])
    if out is not None:
        n=len(parsed)
        out.write('trllo: .byte '+','.join(f'<mlead{i}' for i in range(n))+'\n')
        out.write('trlhi: .byte '+','.join(f'>mlead{i}' for i in range(n))+'\n')
        out.write('trblo: .byte '+','.join(f'<mbass{i}' for i in range(n))+'\n')
        out.write('trbhi: .byte '+','.join(f'>mbass{i}' for i in range(n))+'\n')
