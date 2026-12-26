import wave,numpy as np,sys
sys.path.insert(0,'tools'); import music
from PIL import Image
w=wave.open('build/title.wav'); a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(float); sr=44100
print('segundos %.1f pico %d'%(len(a)/sr,abs(a).max()))
n=int(sr*8); f=np.abs(np.fft.rfft(a[:n]*np.hanning(n))); fr=np.fft.rfftfreq(n,1/sr)
for x in ('A2','A3','A4','C5','E5'):
    h=music.hz(x); k=(fr>h*.97)&(fr<h*1.03); print(x,'esperado %.1f medido %.1f'%(h,fr[k][f[k].argmax()]))
o=Image.new('RGB',(1128,384)); o.paste(Image.open('build/t/title.ppm'),(0,0)); o.paste(Image.open('build/t/start.ppm'),(568,0)); o.save('build/tt.png')
