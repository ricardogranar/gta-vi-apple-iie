# Decodifica el formato estandar de la ROM (770 Hz + sync + bits) y busca el juego dentro
import wave,sys
w=wave.open(sys.argv[1]); n=w.getnframes(); sw=w.getsampwidth(); sr=w.getframerate(); c=w.getnchannels(); d=w.readframes(n)
s=[x-128 for x in d[::c]] if sw==1 else [int.from_bytes(d[i:i+2],'little',signed=True) for i in range(0,len(d),2*c)]
print('duracion %.1f s, %d Hz, %d bits'%(n/sr,sr,sw*8))
if len(sys.argv)<3: sys.exit()
z=[];p=0
for i in range(1,len(s)):
    if (s[i]>=0)!=(s[i-1]>=0): z.append((i-p)/sr*1e6);p=i
want=open(sys.argv[2],'rb').read(); i=0;k=0;found=False
while i<len(z):
    h=0
    while i<len(z) and 550<z[i]<800:i+=1;h+=1
    if h>200:
        i+=2; out=bytearray();b=0;q=0
        while i+1<len(z):
            t=z[i]+z[i+1]
            if t>1250 or t<250:break
            b=b*2+(t>750);q+=1;i+=2
            if q==8:out.append(b);b=q=0
        at=bytes(out).find(want); ok=at>=0; found|=ok; k+=1
        x=0xFF
        for v in out[:at+len(want)] if ok else b'':x^=v
        good=False
        if ok:  # c2t puede anadir ceros de relleno antes del checksum
            j=at+len(want)
            while j<len(out) and out[j]==0 and x!=0: j+=1
            good=j<len(out) and out[j]==x
        print('registro',k,len(out),'bytes','| contiene el juego exacto, checksum '+('OK' if good else 'MAL') if ok else '')
    else:i+=1
print('VERIFICADO' if found else 'NO ENCONTRADO')
