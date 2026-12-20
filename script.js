const menu=document.querySelector('.menu'),nav=document.querySelector('.nav');menu?.addEventListener('click',()=>{const open=nav.classList.toggle('open');menu.setAttribute('aria-expanded',String(open));menu.textContent=open?'✕':'☰'});nav?.querySelectorAll('a').forEach(a=>a.addEventListener('click',()=>{nav.classList.remove('open');menu.setAttribute('aria-expanded','false');menu.textContent='☰'}));document.getElementById('year').textContent=new Date().getFullYear();if(matchMedia('(prefers-reduced-motion: reduce)').matches)document.querySelector('.hero-video')?.pause();

const strip = document.querySelector('.release-strip');
if (strip) {
  const track = strip.querySelector('.release-track');
  const control = strip.querySelector('button');
  const duplicate = track.firstElementChild.cloneNode(true);
  duplicate.setAttribute('aria-hidden', 'true');
  track.append(duplicate);
  strip.classList.add('is-ready');
  control.hidden = false;
  control.addEventListener('click', () => {
    const paused = strip.classList.toggle('is-paused');
    control.textContent = paused ? '▶' : 'Ⅱ';
    control.setAttribute('aria-label', paused ? 'Resume scrolling titles' : 'Pause scrolling titles');
  });
}
