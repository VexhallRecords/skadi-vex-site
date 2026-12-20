// The static site remains silent unless a same-origin aggregate receiver is configured.
(async () => {
  const settings = document.getElementById('insight-settings');
  const config = await fetch('/content/analytics.json').then(r => r.ok ? r.json() : {}).catch(() => ({}));
  if (!config.endpoint || !/^\/[a-z0-9/_-]+$/i.test(config.endpoint)) return;
  if (navigator.globalPrivacyControl || navigator.doNotTrack==='1') return;
  const consentKey='skadi-measurement', visitKey='skadi-visited', sessionKey='skadi-session';
  function enabled(){try{return localStorage.getItem(consentKey)==='yes';}catch{return false;}}
  function send(type, detail=''){
    if(!enabled()) return;
    const payload=JSON.stringify({type,path:location.pathname,detail});
    navigator.sendBeacon?.(config.endpoint,new Blob([payload],{type:'text/plain'}));
  }
  function visit(){
    if(!enabled()) return;
    try{
      const ref=document.referrer ? new URL(document.referrer) : null;
      send('page',ref?.origin===location.origin ? ref.pathname : '');
      if(!sessionStorage.getItem(sessionKey)){
        send(localStorage.getItem(visitKey) ? 'return_visit' : 'first_visit');
        localStorage.setItem(visitKey,'1');sessionStorage.setItem(sessionKey,'1');
      }
    }catch{/* Storage can be disabled in private browsing. */}
  }
  if(settings){
    settings.hidden=false;
    const toggle=settings.querySelector('button');
    function render(){toggle.textContent=enabled()?'Turn measurement off':'Allow aggregate measurement';toggle.setAttribute('aria-pressed',String(enabled()));}
    toggle.addEventListener('click',()=>{
      try{
        if(enabled()){
          [visitKey,consentKey].forEach(k=>localStorage.removeItem(k));sessionStorage.removeItem(sessionKey);
        }else{localStorage.setItem(consentKey,'yes');visit();}
        render();
      }catch{settings.hidden=true;}
    });
    render();
  }
  visit();
  document.addEventListener('click',event=>{
    const link=event.target.closest('a[href]');if(!link)return;
    if(link.hasAttribute('download')) send('download',link.pathname);
    else{
      const platform={'open.spotify.com':'Spotify','music.apple.com':'Apple Music','youtu.be':'YouTube','youtube.com':'YouTube','www.youtube.com':'YouTube','elasticstage.com':'elasticStage'}[link.hostname];
      if(platform)send('outbound',platform);
      else if(location.pathname.startsWith('/codex/') && link.origin===location.origin && /^\/(music|lyrics|cinema)\//.test(link.pathname))send('discovery',link.pathname);
    }
  });
})();
