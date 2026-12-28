// Los botones de reproducir de web/es y web/en. El idioma, el de la pagina (<html lang>)
const T=document.documentElement.lang==='en'?{play:'Play',stop:'Stop',boot:'Reading the boot part: the Apple will beep once or twice.',load:'Loading: watch the progress bar on the Apple.',write:'Loading and writing: do not open the drive.',
  end:'End of the audio. If the Apple asks for it again, press Play again.',endw:'End of the audio. Wait until the Apple says it is done.',err:'Could not open the audio file ',stopped:'Stopped. To try again, always start from the beginning.',blocked:'The browser blocked the audio. Press the button again.'}
 :{play:'Reproducir',stop:'Parar',boot:'Leyendo el arranque: oirás uno o dos pitidos del Apple.',load:'Cargando: mira la barra de progreso en el Apple.',write:'Cargando y grabando: no abras la unidad.',
  end:'Fin del audio. Si el Apple pide repetir, pulsa Reproducir otra vez.',endw:'Fin del audio. Espera a que el Apple diga que ha terminado.',err:'No se ha podido abrir el audio ',stopped:'Parado. Para repetir, empieza siempre desde el principio.',blocked:'El navegador no ha dejado sonar el audio. Pulsa otra vez.'};
// Un reproductor sencillo: volumen siempre al maximo, un solo audio a la vez y aviso de lo que toca ver en el Apple
const min=s=>Math.floor(s/60)+':'+String(Math.floor(s%60)).padStart(2,'0');
let activo=null;
document.querySelectorAll('.cinta').forEach(c=>{
  const a=new Audio();a.preload='metadata';a.src=c.dataset.src;
  const f=document.createElement('div');f.className='fila';
  f.innerHTML='<button type="button">'+T.play+'</button><div class="barra"><i></i></div><span class="t"></span>';
  const q=document.createElement('p');q.className='que mu';q.setAttribute('role','status');c.append(f,q);
  const b=f.querySelector('button'),i=f.querySelector('i'),t=f.querySelector('.t');
  const pinta=()=>{const d=a.duration||0,p=a.currentTime;i.style.width=(d?100*p/d:0)+'%';t.textContent=min(p)+' / '+min(d);
    if(!a.paused)q.textContent=p<11?T.boot:c.hasAttribute('data-juego')?T.load:T.write};
  const para=(texto)=>{a.pause();a.currentTime=0;b.textContent=T.play;b.classList.remove('on');pinta();q.textContent=texto||'';if(activo===para)activo=null};
  a.addEventListener('loadedmetadata',pinta);a.addEventListener('timeupdate',pinta);
  a.addEventListener('ended',()=>para(c.hasAttribute('data-juego')?T.end:T.endw));
  a.addEventListener('error',()=>{q.textContent=T.err+c.dataset.src+'.'});
  b.addEventListener('click',()=>{if(!a.paused)return para(T.stopped);
    if(activo)activo('');activo=para;a.volume=1;a.muted=false;a.currentTime=0;
    a.play().then(()=>{b.textContent=T.stop;b.classList.add('on');pinta()}).catch(()=>{q.textContent=T.blocked})});
});
