const fold = text => text.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'').replaceAll('ð','d').replaceAll('þ','th').replaceAll('ø','o').replaceAll('æ','ae');
document.querySelectorAll('[data-filter]').forEach(form => {
  const input = form.querySelector('input'), category = form.querySelector('select');
  const items = Array.from(document.querySelectorAll('[data-search]'));
  const update = () => {
    const term = fold(input.value.trim());
    let count = 0;
    items.forEach(item => {
      item.hidden = !fold(item.dataset.search).includes(term) || (category.value && item.dataset.category !== category.value);
      if (!item.hidden) count++;
    });
    form.querySelector('output').textContent = count ? count+' results' : 'No matches. Try another title or category.';
  };
  form.hidden = false;
  form.addEventListener('input', update);
  form.addEventListener('change', update);
  window.addEventListener('pageshow', update);
});
document.querySelectorAll('.north-head details').forEach(menu => {
  document.addEventListener('click', event => { if (!menu.contains(event.target)) menu.open=false; });
  menu.addEventListener('keydown', event => { if(event.key==='Escape'){menu.open=false;menu.querySelector('summary').focus();} });
});
document.querySelectorAll('.north-player button').forEach(button => {
  button.addEventListener('click', () => {
    const player = document.createElement(button.dataset.video ? 'video' : 'iframe');
    if (button.dataset.video) {
      player.controls=true; player.playsInline=true; player.src=button.dataset.video;
    } else {
      player.title=button.getAttribute('aria-label'); player.allow='autoplay; fullscreen; picture-in-picture';
      player.allowFullscreen=true;
      player.src='https://www.youtube-nocookie.com/embed/'+button.dataset.youtube+'?autoplay=1';
    }
    button.replaceWith(player);
    if (player.tagName==='VIDEO') player.play().catch(()=>{});
    player.focus();
  });
});
const atlas = document.querySelector('.north-map');
if(atlas){
  const select=document.querySelector('#pack-country'), result=document.querySelector('#pack-result');
  function selectCountry(code){
    const region=Array.from(atlas.querySelectorAll('path')).find(path=>path.dataset.code===code);
    atlas.querySelector('.selected')?.classList.remove('selected');
    if(!region){result.textContent='';return;}
    region.classList.add('selected');select.value=code;
    result.textContent=region.querySelector('title').textContent+' · '+(region.dataset.confirmed || 'No audience figure published for this country.');
  }
  atlas.addEventListener('click',event=>{if(event.target.dataset.code) selectCountry(event.target.dataset.code);});
  select.addEventListener('change',()=>selectCountry(select.value));
}
