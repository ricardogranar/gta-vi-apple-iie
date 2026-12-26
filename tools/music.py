# Solo el estribillo de "Flower in a Hurricane" (Justice feat. Tame Impala, SZA y
# King Gizzard & The Lizard Wizard, GTA VI), en bucle: 8 compases de 8 corcheas
# (64 corcheas, ~15,2 s a 126 BPM). Sin intro ni verso inventados.
# LEAD: la melodia vocal en octava 4 (y octava 5 en los compases 7-8), en orden,
# con su ritmo natural y '-' como respiracion entre frases (frecuencia 0,
# silencio real).
# BASS: bajo disco/synth en octava 1-2 (sin doblaje de octava): ataque en cada
# negra (corcheas 0,2,4,6). Compases 1-6: C#2 -> B1 (segunda mitad del compas
# par); 7: A1 -> B1/F#2; 8: F#2.
# '.' = mantener la nota anterior (no reatacar, la envolvente sigue cayendo).
# La percusion en 4/4 (bombo en 0 y 4, caja en 2 y 6) la pone el motor en
# src/foot.s segun mst&3, sin tabla propia.
# Cada linea es un compas de 8 corcheas, separadas por '|'.
LEAD='''- F#4 G#4 G#4 . F#4 F#4 F#4|F#4 E4 . . . . - -
- F#4 G#4 G#4 . F#4 F#4 E4|D#4 E4 . . . C#4 - -
- F#4 G#4 G#4 . F#4 F#4 F#4|F#4 E4 . . . - G#4 B4
C#5 D#5 D#5 . D#5 D#5 D#5 E5|D#5 C#5 . . . . - -'''
BASS='''C#2 . C#2 . C#2 . C#2 .|C#2 . C#2 . B1 . B1 .
C#2 . C#2 . C#2 . C#2 .|C#2 . C#2 . B1 . B1 .
C#2 . C#2 . C#2 . C#2 .|C#2 . C#2 . B1 . B1 .
A1 . A1 . B1 . F#2 .|F#2 . F#2 . F#2 . F#2 .'''
N=['C','C#','D','D#','E','F','F#','G','G#','A','A#','B']
hz=lambda n:440*2**((N.index(n[:-1])+12*(int(n[-1])+1)-69)/12) if n!='-' else 0
CY=80; CLK=1015625
def data():
    lead=LEAD.replace('|',' ').split(); bass=BASS.replace('|',' ').split()
    assert len(lead)==len(bass)==64,(len(lead),len(bass))
    # '.' ocupa el indice 0 (mstep lo salta: mantiene la nota); '-' es una
    # entrada distinta con incremento 0 y mstep reinicia su fasor (silencio).
    notes=['.']+sorted({n for n in lead+bass if n!='.'},key=hz)
    assert notes[1]=='-' and notes[0]=='.',notes
    return lead,bass,notes
def emit(by):
    l,b,n=data(); inc=[0]+[round(hz(x)*65536*CY/CLK) for x in n[1:]]
    assert inc[n.index('-')]==0
    by('mlead',[n.index(x) for x in l]); by('mbass',[n.index(x) for x in b]); by('nlo',[i&255 for i in inc]); by('nhi',[i>>8 for i in inc])
    by('env1',[max(10,int(112*.93**i)) for i in range(48)]); by('env2',[max(6,int(80*.90**i)) for i in range(48)])
