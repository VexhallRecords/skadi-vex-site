const query = document.querySelector('#query');
if (query) {
  const tracks = [...document.querySelectorAll('.track')];
  const normalize = value => value.toLowerCase().normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '').replaceAll('ð', 'd').trim();
  function filterTracks() {
    const term = normalize(query.value);
    for (const track of tracks) {
      track.hidden = !normalize(track.textContent + ' ' + track.dataset.album + ' SKAÐI VEX').includes(term);
    }
    for (const group of document.querySelectorAll('[data-album-group]')) {
      group.hidden = !group.querySelector('.track:not([hidden])');
    }
    document.querySelector('[role=status]').textContent = tracks.every(track => track.hidden)
      ? 'No match yet. Try another title or clear your search.' : '';
  }
  query.addEventListener('input', filterTracks);
  window.addEventListener('pageshow', filterTracks);
}

const words = document.querySelector('#words');
if (words) {
  const smaller = document.querySelector('#smaller');
  const larger = document.querySelector('#larger');
  const toggle = document.querySelector('#scroll');
  const speed = document.querySelector('#speed');
  const controls = document.querySelector('.controls');
  controls.hidden = false;
  let size = parseFloat(getComputedStyle(words).fontSize);
  let frame = null, previous, position;

  function pause() {
    cancelAnimationFrame(frame);
    frame = null;
    toggle.textContent = 'Auto-scroll';
    toggle.setAttribute('aria-pressed', 'false');
  }
  function resize(delta) {
    pause();
    size = Math.min(36, Math.max(16, size + delta));
    words.style.setProperty('--size', size + 'px');
    smaller.disabled = size <= 16;
    larger.disabled = size >= 36;
  }
  smaller.onclick = () => resize(-2);
  larger.onclick = () => resize(2);

  function step(time) {
    position += Math.min(100, time - previous) * 0.018 * Number(speed.value);
    previous = time;
    window.scrollTo(0, position);
    if (window.innerHeight + window.scrollY >= document.documentElement.scrollHeight - 1) {
      pause();
    } else {
      frame = requestAnimationFrame(step);
    }
  }
  toggle.onclick = () => {
    if (frame !== null) return pause();
    const top = words.getBoundingClientRect().top + window.scrollY - controls.offsetHeight;
    const atEnd = window.innerHeight + window.scrollY >= document.documentElement.scrollHeight - 1;
    position = atEnd ? top : Math.max(top, window.scrollY);
    toggle.textContent = 'Pause';
    toggle.setAttribute('aria-pressed', 'true');
    previous = performance.now();
    frame = requestAnimationFrame(step);
  };
  for (const event of ['wheel', 'touchmove', 'resize', 'pagehide']) {
    window.addEventListener(event, pause, {passive:true});
  }
  document.addEventListener('visibilitychange', pause);
  document.addEventListener('keydown', event => {
    if (['Escape','ArrowUp','ArrowDown','PageUp','PageDown','Home','End'].includes(event.key)) pause();
  });
  document.querySelector('footer a').onclick = pause;
}
