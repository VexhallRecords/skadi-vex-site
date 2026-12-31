"""Regenerate the static site with Python 3. Run from any directory."""
from pathlib import Path
from datetime import date
from html import escape, unescape
import json, re, unicodedata, os
from urllib.parse import urljoin

os.chdir(Path(__file__).resolve().parents[1])
BASE='https://skadivex.com'
SP='https://open.spotify.com/artist/59zVCg7xNOBQo0zveTarJ4'
AP='https://music.apple.com/au/artist/ska%C3%B0i-vex/6809312377'
YT='https://www.youtube.com/@SKA%C3%90IVEX'
SOCIAL={'YouTube':YT,'Instagram':'https://www.instagram.com/skadivex/','Facebook':'https://www.facebook.com/skadivex','TikTok':'https://www.tiktok.com/@skadi.vex'}
ARTIST={'@type':'MusicGroup','@id':BASE+'/#artist','name':'SKAÐI VEX','alternateName':'SKADI VEX','url':BASE+'/','sameAs':[SP,AP,*SOCIAL.values()]}
LABEL={'@type':'Organization','@id':BASE+'/#label','name':'VEXHALL RECORDS','url':BASE+'/press/'}
E=escape
def read(name):return json.loads(Path('content',name+'.json').read_text())
def slug(s):
    text=unicodedata.normalize('NFKD',s.lower().replace('ð','d').replace('þ','th').replace('ø','o').replace('æ','ae').replace('’',''))
    return re.sub('[^a-z0-9]+','-',text.encode('ascii','ignore').decode()).strip('-')
def fmt(d):return date.fromisoformat(d).strftime('%d %B %Y').lstrip('0')
def save(path,s):
    p=Path(path);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(s)
def a(url,label,attrs=''):
    return f'<a href="{E(url)}" {attrs}>{E(label)}</a>'
def links(pairs):return '<div class="north-links">'+''.join(a(url,label) for label,url in pairs if url)+'</div>'
def img(src,alt,lazy=True):return f'<img src="{E(src)}" alt="{E(alt)}"'+(' loading="lazy"' if lazy else '')+' decoding="async">'
def schema(d):return '<script type="application/ld+json">'+json.dumps({'@context':'https://schema.org',**d},ensure_ascii=False).replace('<','\\u003c')+'</script>'
nav=[('Home','/'),('Music','/music/'),('Sing along','/lyrics/'),('Cinema','/cinema/'),('Nordic Codex','/codex/'),('Global Pack','/pack/'),('Shop','/#shop'),('Listen','/#listen')]
extras=[('The SKAÐI Saga','/saga/'),('Media & press','/press/')]
def navlist(items):return ''.join(a(url,name.upper()) for name,url in items)
def dropdown(label,items):return f'<details><summary>{label}</summary><div class="drop">{navlist(items)}</div></details>'
def header(home=False):
    return '<header class="north-head'+(' home-north' if home else '')+'"><a class="wordmark" href="/">SKAÐI <b>VEX</b></a><nav aria-label="Main" class="widenav">'+navlist(nav[:4])+dropdown('EXPLORE',nav[4:6]+extras+[('Wolf Run performance','/#films'),('The North','/#world')])+navlist(nav[6:])+'</nav><nav aria-label="Mobile main" class="smallnav">'+dropdown('MENU',nav+extras)+'</nav></header>'
FOOT='<footer class="north-foot"><span>SKAÐI VEX · VEXHALL RECORDS</span><nav aria-label="Footer">'+navlist(extras+[('Official Physical Music Store','https://elasticstage.com/skadivex'),('Privacy','/privacy/')])+'</nav></footer>'
UI='<link rel="stylesheet" href="/ui/north.css"><script defer src="/ui/north.js"></script><script defer src="/ui/insights.js"></script>'
def meta(url,title,desc,art,kind='website'):
    return ''.join(f'<meta property="og:{key}" content="{E(value)}">' for key,value in [('type',kind),('url',BASE+url),('site_name','SKAÐI VEX'),('title',title),('description',desc),('image',urljoin(BASE,art))])+'<meta name="twitter:card" content="summary_large_image">'
def page(url,title,desc,body,art='/assets/skadi-volcanic-banner.webp',data=None):
    name=title+' | SKAÐI VEX'
    head=f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="theme-color" content="#0a1726"><title>{E(name)}</title><meta name="description" content="{E(desc)}"><link rel="canonical" href="{BASE+url}"><link rel="icon" href="/assets/favicon.png">'
    save(url.strip('/')+'/index.html',head+meta(url,name,desc,art,'article' if data and data.get('@type')=='Article' else 'website')+schema(data or {'@type':'WebPage','name':title,'url':BASE+url})+UI+'</head><body class="north-page"><a class="north-skip" href="#main">Skip to content</a>'+header()+'<main class="north-wrap" id="main">'+body+'</main>'+FOOT+'</body></html>\n')
def hero(title,kicker,desc,art,alt):
    return '<div class="north-hero"><div><span class="aurora-rune" aria-hidden="true">ᚷ</span><span class="north-k">'+E(kicker)+'</span><h1>'+E(title)+'</h1><p class="north-intro">'+E(desc)+'</p></div>'+img(art,alt,False)+'</div>'
def card(url,title,category,art,desc='',search=None,cover=False):
    attrs='' if search is None else f' data-search="{E(search)}" data-category="{E(category)}"'
    return f'<article class="north-card{" cover" if cover else ""}"{attrs}><a href="{E(url)}" aria-label="{E(title)}" tabindex="-1">{img(art,"")}</a><p class="north-k">{E(category)}</p><h3>{a(url,title)}</h3>'+('<p>'+E(desc)+'</p>' if desc else '')+'</article>'
def grid(items):return '<div class="north-grid">'+''.join(items)+'</div>'
def search(label,cats):
    return '<div class="north-filter" data-filter hidden><label>'+E(label)+'<input type="search"></label><label>Category<select><option value="">All categories</option>'+''.join('<option>'+E(x)+'</option>' for x in sorted(set(cats)))+'</select></label><output aria-live="polite"></output></div>'
def records(file):return [l.split('|') for l in Path('content',file).read_text().splitlines() if l and not l.startswith('#')]
A=read('releases'); albums={x['id']:x for x in A}
songs={}
for album in sorted(A,key=lambda x:x['type']=='Album'):
    for t in album['tracks']:
        if t['lyrics']:songs[t['lyrics']]=(album,t)
C=read('collections'); F=read('cinema'); D=records('codex.txt')
MUSIC='/music/'; COD='/codex/'
def albumurl(b):return MUSIC+b['id']+'/'
def cdurl(d):return COD+slug(d[1])+'/'
def filmurl(f):return '/cinema/'+f['id']+'/'
def songurl(k):return '/lyrics/'+k+'/'
def streaming(t):return [(n,t.get(k)) for n,k in [('Spotify','spotify'),('Apple Music','apple'),('Buy on iTunes','itunes'),('YouTube','youtube')]]
def songlist(keys):
    out=''
    for k in keys:
        album,t=songs[k];out+='<li><div><strong>'+a(songurl(k),t['name'])+'</strong><br><small>'+a(albumurl(album),album['name'])+'</small></div>'+links(streaming(t))+'</li>'
    return '<ul class="north-list">'+out+'</ul>'
def albumcard(b,filtered=False):
    return card(albumurl(b),b['name'],b['type'],b['art'],fmt(b['date']),(' '.join([b['name']]+[t['name'] for t in b['tracks']])) if filtered else None,True)
# Music pages and hand-curated listening sequences
for b in A:
    trackrows=''
    for i,t in enumerate(b['tracks'],1):
        refs=[('Lyrics',songurl(t['lyrics']))] if t['lyrics'] else []
        trackrows+='<li><strong>'+str(i)+'. '+E(t['name'])+'</strong>'+links(refs+streaming(t))+'</li>'
    body=hero(b['name'],b['type']+' · '+fmt(b['date']),b['description'],b['art'],b['name']+' official cover')
    release_links=streaming(b)
    if b['id']=='when-the-gods-fall-silent':
        release_links.append(('View the physical CD','/#when-the-gods-fall-silent-cd'))
    body+=links(release_links)+ '<h2>Track listing</h2><ol class="north-list">'+trackrows+'</ol>'
    films=[f for f in F if any(f['song']==t['lyrics'] for t in b['tracks'])]
    if films:body+='<h2>Watch</h2>'+links([(f['name'],filmurl(f)) for f in films])
    kin=[x for x in A if x!=b and any(any(t['lyrics'] in c[3] for t in x['tracks']) and any(t['lyrics'] in c[3] for t in b['tracks']) for c in C)]
    related=(kin+[x for x in A if x!=b and x not in kin])[:2]
    body+='<h2>Continue listening</h2>'+grid(albumcard(x) for x in related)+links([('All releases',MUSIC)])
    page(albumurl(b),b['name']+' — '+b['type'],b['description'],body,b['art'],{'@type':'MusicAlbum','name':b['name'],'datePublished':b['date'],'byArtist':ARTIST,'image':urljoin(BASE,b['art']),'numTracks':len(b['tracks']),'sameAs':[u for _,u in streaming(b) if u],'track':[{'@type':'MusicRecording','name':t['name'],'url':t['apple']} for t in b['tracks']]})
for name,desc,art,keys in C:
    url=MUSIC+'discover/'+slug(name)+'/'
    body=hero(name,'Discover your SKAÐI',desc,'/assets/'+art,name+' campaign artwork')+songlist(keys)+links([('All collections',MUSIC+'#collections')])
    page(url,name+' — listening collection',desc,body,'/assets/'+art)
body=hero('Discover your SKAÐI','Music discovery','Explore SKAÐI VEX’s Nordic Folk Fusion by mood, from songs of the Norse gods to Viking workout music. Search the catalogue by release or track.','/assets/seawolf/seawolf-single-cover.webp','Official SEAWOLF single cover')
body+='<section id="collections"><h2>Choose a listening path</h2>'+grid(card(MUSIC+'discover/'+slug(n)+'/',n,'Collection','/assets/'+art,d) for n,d,art,_ in C)+'</section>'
body+='<section id="catalogue"><h2>Released catalogue</h2>'+search('Find a release or track',[b['type'] for b in A])+grid(albumcard(b,True) for b in sorted(A,key=lambda b:b['date'],reverse=True))+'</section>'
body+='<h2>On the horizon</h2>'+links([('Run With the Wolves · 5 March 2027','/#music'),('Catalogue artwork and announcements','/#music')])
page(MUSIC,'Music and listening collections','Explore the official SKAÐI VEX discography, search tracks and find Nordic Folk Fusion by mood.',body)
# Codex and source notes
POET='https://sacred-texts.com/book/the-poetic-edda'
PROSE='https://myndir.uvic.ca/pdfs/DIS-Notes-Prose-Edda-Contents-Guide.pdf'
HIST='https://www.vikingeskibsmuseet.dk/en/professions/education/archaeology-and-history/written-sources-for-the-viking-age'
RUN='https://nors.ku.dk/english/research/runes/'
def codex_art(title):
    return '/assets/codex/'+slug(title)+'.webp'

guides={row[0]:row[1:] for row in records('codex-readings.txt')}
POEMS={'Grímnismál':'grimnismol','Völuspá':'voluspo','Vafþrúðnismál':'vafthruthnismol'}
PROSE_TEXT='https://www.gutenberg.org/cache/epub/18947/pg18947-images.html'
CHAPTERS={'Skaði':'brage_III','Baldr':'gylfe_XV','Frigg':'gylfe_XV','Hel':'gylfe_XV','The road to Hel':'gylfe_XV','Sleipnir':'gylfe_XIII','Asgard':'gylfe_XIII','Fenrir':'gylfe_IX','Tyr':'gylfe_IX','Dwarfs and the underground':'gylfe_IX','Ragnarök':'gylfe_XVI','Muspell':'gylfe_IV','Niflheim':'gylfe_IV','Midgard':'gylfe_V','Valhalla':'gylfe_XII'}

def codex_crumb(title):
    items=[('Home','/'),('Nordic Codex',COD),(title,COD+slug(title)+'/')]
    visible='<nav class="codex-trail" aria-label="Breadcrumb">'+a('/','Home')+' / '+a(COD,'Nordic Codex')+' / <span aria-current="page">'+E(title)+'</span></nav>'
    return visible+schema({'@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':i,'name':n,'item':BASE+url} for i,(n,url) in enumerate(items,1)]})

def codex_hero(title,category,description,illustration):
    large=codex_art(illustration)
    small=large.replace('.webp','-small.webp')
    alt=guides[illustration][4]
    return f'<section class="codex-lead"><span class="north-k">{E(category)}</span><h1>{E(title)}</h1><p class="north-intro">{E(description)}</p><figure><img width="1280" height="720" decoding="async" fetchpriority="high" src="{large}" srcset="{small} 400w, {large} 1280w" sizes="(max-width: 75rem) 90vw, 68rem" alt="{E(alt)}"><figcaption>Modern illustration by VEXHALL RECORDS.</figcaption></figure></section>'

def codex_article(title,category,refs):
    heading,desc,*_=guides[title]
    url=BASE+COD+slug(title)+'/'
    return {'@type':'Article','@id':url+'#article','mainEntityOfPage':url,'headline':heading,'description':desc,'articleSection':category,'inLanguage':'en','image':BASE+codex_art(title),'citation':[u for _,u in refs],'publisher':LABEL}

RUNEART=codex_art('Elder Futhark')
for cat,title,k,reading,copy in D:
    heading,intro,question,answer,alt,related=guides[title]
    refs=[('Poetic Edda · poems in translation',POET),('Prose Edda · English translation',PROSE_TEXT),('University of Victoria · prose reading guide',PROSE)]
    if title in CHAPTERS:
        refs[1]=('Prose Edda · read the relevant chapter',PROSE_TEXT+'#'+CHAPTERS[title])
    refs.extend((poem+' · Bellows translation',POET+'/'+path) for poem,path in POEMS.items() if poem in reading)
    if title=='Reading the Viking Age':
        refs=[('Viking Ship Museum · written sources',HIST),('National Museum of Denmark · religion and ritual','https://en.natmus.dk/historical-knowledge/denmark/prehistoric-period-until-1050-ad/the-viking-age/religion-magic-death-and-rituals/')]
    body=codex_crumb(title)+codex_hero(heading,cat,intro,title)
    body+='<article class="north-prose"><h2>'+E(reading)+'</h2><p>'+E(copy)+'</p><h2>'+E(question)+'</h2><p>'+E(answer)+'</p></article>'
    body+='<h2>Read the sources</h2>'+links(refs)
    body+='<h2>Related entries</h2>'+links([(n,COD+slug(n)+'/') for n in related.split(';')])
    body+='<h2>In SKAÐI’s music</h2>'+songlist([k])
    films=[(f['name']+' · Cinema',filmurl(f)) for f in F if f['song']==k]
    if films:body+=links(films)
    page(COD+slug(title)+'/',heading,intro,body,codex_art(title),codex_article(title,cat,refs))
rdesc='Read the 24 letters of the Elder Futhark, their conventional reconstructed names and the limits of what later rune poems tell us.'
rtitle,rdesc,question,answer,_,_=guides['Elder Futhark']
body=codex_crumb('Elder Futhark')+codex_hero(rtitle,'The runes',rdesc,'Elder Futhark')
body+='<h2>'+E(question)+'</h2><p class="north-prose">'+E(answer)+'</p><h2>Reading the 24 runes</h2>'
body+='<div class="north-prose"><p>The earliest inscriptions preserve letters. Their names are reconstructed from later Germanic evidence, including rune poems. The asterisk marks a reconstruction. Transliteration represents the letters in Latin script. Some signs have variant forms and uncertain sound values.</p><p>Viking Age Scandinavian inscriptions chiefly use the sixteen-letter Younger Futhark. Icelandic magical staves belong to later manuscript traditions. Modern divinatory readings are another layer of interpretation.</p></div><div class="north-runes">'
for glyph,name,sound,gloss,note in records('runes.txt'):
    body+=f'<article id="{slug(name)}"><strong>{glyph}</strong><h3>*{E(name)}</h3><p>{E(sound)} · {E(gloss)}</p><small>{E(note)}</small></article>'
body+='</div><h2>Sources</h2>'+links([('University of Copenhagen · runology',RUN),('Runes and reconstructed names · Oxford Academic','https://academic.oup.com/book/61598/chapter/538746296'),('Reasons for runes · table 9.1','https://www.diva-portal.org/smash/get/diva2%3A46857/FULLTEXT01.pdf'),('Icelandic magical staves · Gripla','https://gripla.arnastofnun.is/gripla/en/article/view/585')])+'<h2>Music companion</h2>'+songlist(['odins-vex'])+links([('Odin',COD+'odin/'),('Nordic Codex',COD)])
body+=links([('Reading the Viking Age',COD+'reading-the-viking-age/'),('Fate and destiny',COD+'fate-and-destiny/')])
page(COD+'elder-futhark/',rtitle,rdesc,body,RUNEART,codex_article('Elder Futhark','Runes',[('Runology',RUN)]))
desc='Explore Norse gods and goddesses, wolves, the Nine Realms and runes through medieval texts, historical evidence and original Nordic illustrations.'
body=('<section class="codex-opening"><div><p class="north-k">The Old Stories of the North</p>'
      '<h1>Norse mythology: gods, wolves and worlds</h1>'
      '<p class="north-intro">Meet the gods, wolves and worlds of Norse mythology, then hear the music they inspired.</p>'
      '<a class="btn gold" href="#codex-entries">Explore the Codex <span aria-hidden="true">↓</span></a></div>'
      '<figure><img src="/assets/codex/the-nine-realms.webp" srcset="/assets/codex/the-nine-realms-small.webp 400w, /assets/codex/the-nine-realms.webp 1280w" sizes="(max-width: 720px) 90vw, 48vw" width="1280" height="720" fetchpriority="high" alt="'
      +E(guides['The Nine Realms'][4])+'"><figcaption>The Nine Realms · VEXHALL RECORDS illustration</figcaption></figure></section>')
body+='<section id="codex-entries"><h2>Reading Norse mythology</h2><p class="north-prose">New to the Eddas? Start with '+a(COD+'thor/','Thor and his hammer')+' for a story, '+a(COD+'the-nine-realms/','the Nine Realms')+' for a map of the names, or '+a(COD+'reading-the-viking-age/','the evidence for Viking life')+' for a historian’s approach.</p><p class="north-prose">The Eddas preserve medieval accounts that sometimes disagree. The historical notes identify their sources. The illustrations are original VEXHALL RECORDS interpretations.</p>'+search('Search the Codex',[d[0] for d in D]+['The runes'])
body+=grid([card(cdurl(d),d[1],d[0],codex_art(d[1]).replace('.webp','-small.webp'),d[3],' '.join([*d,*guides[d[1]][:2]])) for d in D]+[card(COD+'elder-futhark/','Elder Futhark','The runes',RUNEART.replace('.webp','-small.webp'),'24 letters in three groups of eight.','Elder Futhark runes '+' '.join(row[1] for row in records('runes.txt')))])
body+='</section>'
page(COD,'Norse mythology: gods, wolves, runes and the Nine Realms',desc,body,codex_art('The Nine Realms'))
# Cinema: embeds are constructed only after the visitor starts playback.
for f in F:
    b,t=songs[f['song']]
    source='data-video="'+E(f['file'])+'"' if f['file'] else 'data-youtube="'+E(f['youtube'])+'"'
    title=f['name'];desc=f'{title} from the official SKAÐI VEX cinema collection. Listen to {b["name"]} and follow the lyrics.'
    body='<span class="north-k">'+E(f['category'])+'</span><h1>'+E(title)+'</h1><div class="north-player"><button type="button" '+source+' aria-label="Play '+E(title)+'">'+img(f['art'],title+' video poster',False)+'<span>▶ Play film</span></button></div>'
    direct=f['file'] or 'https://www.youtube.com/watch?v='+f['youtube']
    body+=links([('Open video' if f['file'] else 'Watch on YouTube',direct),('Official lyrics',songurl(f['song'])),(b['name']+' · release',albumurl(b)),*streaming(t)])
    kin=sorted([v for v in F if v!=f],key=lambda v:(v['song']==f['song'],v['category']==f['category']),reverse=True)[:2]
    body+='<h2>Watch next</h2>'+grid(card(filmurl(v),v['name'],v['category'],v['art']) for v in kin)+links([('All films','/cinema/')])
    data={'@type':'VideoObject','name':title,'description':desc,'thumbnailUrl':urljoin(BASE,f['art']),'byArtist':ARTIST}
    data.update(uploadDate=f['uploadDate'], duration=f['duration'])
    data['contentUrl' if f['file'] else 'embedUrl']=urljoin(BASE,f['file']) if f['file'] else 'https://www.youtube-nocookie.com/embed/'+f['youtube']
    page(filmurl(f),title+' — Cinema',desc,body,f['art'],data)
desc='Watch official music videos, Wolf Run performances and Nordic short films. Every screening leads back to its recording.'
body=hero('SKAÐI Cinema','Film & performance',desc,'/assets/skadi-stage-close.webp','SKAÐI singing under purple and gold stage lights')+'<h2>Featured premiere</h2>'+links([(F[0]['name']+' · official Icelandic music video',filmurl(F[0]))])+search('Find a film',[f['category'] for f in F])+grid(card(filmurl(f),f['name'],f['category'],f['art'],search=f['name']+' '+f['song']+' '+f['category']) for f in F)
page('/cinema/','SKAÐI Cinema — official films and performances',desc,body,'/assets/skadi-stage-close.webp')
# Park the public library while preserving its source catalogue and old bookmarks.
save('vault/index.html', '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="robots" content="noindex"><meta http-equiv="refresh" content="0;url=/"><title>SKAÐI VEX</title></head><body><a href="/">Continue to SKAÐI VEX</a></body></html>\n')
body=hero('The SKAÐI Saga','Original artistic mythology','A voice rises where the pines give way to open snow. A wolf stops at the tree line. For a moment, both are listening.','/assets/skadi-aurora-portrait.webp','SKAÐI beneath the blue light of the North')
chapters=[
 ('Thunder in the Blood','The first drumbeat travels through the ground. One voice calls for a gathering, and another answers. By the time The Ones We Carry closes the record, the weight belongs to everyone who made the journey.','thunder-in-the-blood'),
 ('The old gods','In The Gods Within, a root takes hold and a temple waits to be reclaimed. When the Gods Fall Silent asks a harder question. When the answer from the heights falls quiet, whose voice will carry you home?','when-the-gods-fall-silent'),
 ('The call of the wolves','The wolf looks back once. Beyond it lies the open country of Wolf Run. For SKAÐI, freedom begins with a step away from shelter. The pack means there will be other tracks beside hers in the morning.','wolf-run-single'),
 ('A third path','At the bridge there are chains no hand can see. Heimdall keeps his watch as the traveller pauses between old obligations and the next step. The Third Path gives that crossing seven songs.','the-third-path'),
 ('Heart of the Gods','The road reaches salt water. A voice asks the old gods for courage, and the answer grows into the sound of a village. By Wolf Gods Roar, the solitary traveller has a chorus at her back.','heart-of-the-gods')]
for title,copy,k in chapters:
    body+='<section class="north-prose"><h2>'+E(title)+'</h2><p>'+E(copy)+'</p>'+a(albumurl(albums[k]),'Listen to '+albums[k]['name'])+'</section>'
body+='<h2>Release chronology</h2><ul class="north-list">'+''.join('<li><time datetime="'+b['date']+'">'+fmt(b['date'])+'</time>'+a(albumurl(b),b['name']+' · '+b['type'])+'</li>' for b in sorted(A,key=lambda b:b['date']))+'</ul>'+links([('International milestones','/pack/'),('VEXHALL RECORDS · artist biography','/press/')])
page('/saga/','The SKAÐI Saga — wolves, gods and musical eras','The original artistic mythology of SKAÐI VEX, from Thunder in the Blood to Wolf Run and Heart of the Gods.',body)
pack=read('pack');world=read('world');countries={c['code']:c for c in pack['countries']}
def country_note(c):
    return ' · '.join([c['achievement'],fmt(c['date']),c['source']]+c.get('cities',[])+c.get('charts',[]))
dates=[m['date'] for m in pack['milestones']]+[c['date'] for c in pack['countries']]
body=hero('The North Knows No Borders','The Global Pack','Follow the audience milestones across the SKAÐI VEX community. Figures are dated label snapshots.','/assets/skadi-stage-wide.webp','The crowd gathers around SKAÐI on the runway')
body+='<h2>Audience milestones</h2><p>Last verified figures · '+fmt(max(dates))+'</p>'+grid('<article class="north-panel"><span class="north-k">'+E(m['label'])+'</span><h3>'+E(m['value'])+'</h3><p>'+fmt(m['date'])+'<br>'+E(m['source'])+'</p></article>' for m in pack['milestones'])
body+='<h2>Explore the atlas</h2><p>Gold marks countries with label-confirmed audience records. The base map shows geography only.</p><label for="pack-country">Explore a country</label> <select id="pack-country"><option value="">Choose a country</option>'+''.join(f'<option value="{E(code)}">{E(name)}</option>' for name,code,_ in sorted(world))+'</select><svg class="north-map" viewBox="0 0 360 176" role="img" aria-label="World map with the country selector above">'
for name,code,path in world:
    att=' data-confirmed="'+E(country_note(countries[code]))+'"' if code in countries else ''
    body+=f'<path data-code="{E(code)}"{att} d="{E(path)}"><title>{E(name)}</title></path>'
body+='</svg><p id="pack-result" aria-live="polite"></p><p class="north-meta">Base map · '+a('https://www.naturalearthdata.com/','Natural Earth, 1:110m')+'</p>'
for c in countries.values():body+='<p>'+E(country_note(c))+'</p>'
page('/pack/','The Global Pack — international audience atlas','Explore the SKAÐI VEX world map and dated, label-confirmed community milestones.',body)
bio='SKAÐI VEX is a virtual Nordic music artist released by VEXHALL RECORDS. Nordic Folk Fusion. Ancient voices. Modern rhythms. One Pack. One World. Her catalogue brings Nordic folk vocals, modern rhythms and cinematic storytelling to songs about wolves, freedom and the old gods. Wolf Run places the call of the pack at its centre. Heart of the Gods follows that solitary call into the collective voices of Viking Clans and Spirit of the Village.'
body=hero('Media & press','VEXHALL RECORDS','Official biography, campaign artwork and listening links for editors, curators and collaborators.','/assets/skadi-press-portrait.webp','Official SKAÐI VEX artist portrait')+'<h2>Artist biography</h2><p class="north-prose">'+bio+'</p><h2>Press assets</h2>'+links([('Artist portrait · WebP','/assets/skadi-press-portrait.webp'),('Heart of the Gods · album cover','/assets/heart-of-the-gods-album.webp'),('Wolf Run · single cover','/assets/wolf-run.webp')])+'<h2>Music and official profiles</h2>'+links([('Spotify',SP),('Apple Music',AP),*SOCIAL.items()])+links([('Verified audience milestones','/pack/'),('Music catalogue','/music/')])
page('/press/','Official SKAÐI VEX media and press','VEXHALL RECORDS artist biography, promotional portraits, album artwork and official profiles.',body,'/assets/skadi-press-portrait.webp')
# Announced projects retain the label's dates and artwork without speculative release links.
announced=[
 ('run-with-the-wolves','Run With the Wolves','5 March 2027 · announced album','run-with-wolves.webp','Wolf Run leads the seven-song album. The published campaign track list follows.',['The SKAÐI Army','Gjallarhorn','The North Answers','Run With the Wolves','Wolf Run','Hail the Wolves','Hear SKAÐI Roar']),
 ('shields-in-the-salt','Shields in the Salt','Catalogue · album','shields-in-salt.webp','Storms, sea and the northern oath give this record its place in the catalogue.',[]),
 ('gods-of-the-war-machine','Gods of the War Machine','Catalogue · three-track EP','war-machine.webp','The cover places the warrior and the wolves before a burning northern sky. Explore its companion listening collection, The Battlefield.',[])]
for id,title,status,art,desc,tracks in announced:
    body=hero(title,status,desc,'/assets/'+art,title+' official artwork')
    if tracks:body+='<h2>Announced track list</h2><ol>'+''.join('<li>'+E(t)+'</li>' for t in tracks)+'</ol>'+links([('Wolf Run single',albumurl(albums['wolf-run-single']))])
    body+=links([('The Battlefield',MUSIC+'discover/the-battlefield/'),('Explore released music',MUSIC)])
    page(MUSIC+id+'/',title+' — catalogue',desc,body,'/assets/'+art)
mp=Path('music/index.html');s=mp.read_text();s=s.replace('<h2>On the horizon</h2>','<h2>Campaigns and catalogue artwork</h2>'+grid(card(MUSIC+id+'/',title,status,'/assets/'+art,cover=True) for id,title,status,art,_,_ in announced));mp.write_text(s)
# Preserve original song text and reading controls; only regenerate the marked enrichment.
notes=dict(records('song-notes.txt'))
def marked(text):return '<!-- north:start -->'+text+'<!-- north:end -->'
def clean(s):return re.sub(r'<!-- north:start -->.*?<!-- north:end -->','',s,flags=re.S)
for path in sorted(Path('lyrics').rglob('index.html')):
    s=clean(path.read_text());title=unescape(re.search(r'<title>(.*?)</title>',s).group(1))
    desc=unescape(re.search(r'<meta name="description" content="([^"]+)"',s).group(1))
    url='/'+path.parent.as_posix()+'/';key=path.parent.name
    art='/assets/wolf-run.webp';data={'@type':'CollectionPage','name':title}
    s=re.sub(r'<meta property="og:[^>]+>','',s)
    s=re.sub(r'<header\b.*?</header>',header(),s,count=1,flags=re.S)
    s=s.replace('<body>','<body id="top">').replace('<main>','<main id="main">')
    s=s.replace('</header>','</header>'+marked('<a class="north-skip" href="#main">Skip to content</a>'),1)
    if key in notes:
        entry=songs.get(key)
        ar,t=entry if entry else (None,None)
        refs=[]
        if ar:
            art=ar['art'];refs=[(ar['name']+' · '+ar['type'],albumurl(ar)),*streaming(t)]
            # Add the original approved cover where the legacy page used a type-only layout.
            if '<img' not in s.split('<aside>',1)[1].split('</aside>',1)[0]:
                s=s.replace('<aside>','<aside>'+marked(img(art,ar['name']+' official release cover')))
        films=[f for f in F if f['song']==key]
        refs += [(f['name']+' · cinema',filmurl(f)) for f in films]
        refs += [('Official YouTube video','https://www.youtube.com/watch?v='+f['youtube']) for f in films if f['youtube']]
        cod=[d for d in D if d[2]==key]
        group=next((c for c in C if key in c[3]),None)
        similar=[k for k in (group[3] if group else []) if k!=key]
        if ar:similar.extend(v['lyrics'] for v in ar['tracks'] if v['lyrics'] and v['lyrics']!=key and v['lyrics'] not in similar)
        if not similar:similar=['heart-of-the-gods','wolf-run']
        if not cod:
            lookup={'the-wound':'Hel','blod-rite':'Reading the Viking Age','vopnid':'Tyr','winter-nights-vetrnaetr':'Reading the Viking Age','take-back-the-temple':'Asgard','the-shame-was-never-yours':'Frigg','the-connection':'Fate and destiny','reidi':'Thor','bridge-beneath-my-feet':'Heimdall','the-offering':'Tyr','we-believe-in-you':'Freyr'}
            target=lookup.get(key,'Fate and destiny');cod=[d for d in D if d[1]==target]
        extra='<section class="north-extras"><h2>Behind the song</h2><p>'+E(notes[key])+'</p>'+links(refs)+'<h3>Explore the mythology</h3>'+links([(d[1],cdurl(d)) for d in cod[:2]])+'<h3>Sing next</h3>'+links([(songs[k][1]['name'],songurl(k)) for k in similar[:2]]+[('Full songbook','/lyrics/')])+'</section>'
        s=s.replace('</main>',marked(extra)+'</main>')
        data={'@type':'MusicRecording','name':title.split(' Lyrics')[0],'byArtist':ARTIST,'url':BASE+url}
        if ar:data['inAlbum']={'@type':'MusicAlbum','name':ar['name'],'url':BASE+albumurl(ar)}
    else:s=s.replace('</main>',marked(links([('Explore music collections',MUSIC),('Nordic Codex',COD)]))+'</main>')
    s=s.replace('</head>',marked(meta(url,title,desc,art)+schema(data)+UI)+'</head>')
    path.write_text(s)
h=Path('tools/templates/home.html').read_text()
heart=albums['heart-of-the-gods']
hb='<div class="buttons">'+''.join(a(url,label,'class="btn '+('gold' if i==0 else 'ghost')+'"') for i,(label,url) in enumerate(streaming(heart)) if url)+a(albumurl(heart),'Track listing','class="btn ghost"')+'</div>'
h=h.replace('{{NAV}}',header(True)).replace('{{ALBUM_BUTTONS}}',hb).replace('{{DISCOVER_BUTTONS}}',links([('Discover your SKAÐI',MUSIC),('Spotify',SP),('Apple Music',AP),('YouTube channel',YT)]))
h=h.replace('{{HEAD}}',UI+meta('/','SKAÐI VEX — official music and Nordic mythology','SEAWOLF is out now. Explore Nordic Folk Fusion, the official songbook and the Nordic Codex.','/assets/seawolf/seawolf-single-cover.webp')+schema({'@graph':[ARTIST,LABEL,{'@type':'WebSite','@id':BASE+'/#website','url':BASE+'/','name':'SKAÐI VEX','publisher':{'@id':LABEL['@id']},'about':{'@id':ARTIST['@id']}}]})).replace('{{FOOT_LINKS}}',navlist(extras+[('Nordic Codex',COD),('Privacy','/privacy/')]))
for id,title,*_ in announced:
    h=h.replace('<h3>'+title.upper()+'</h3>','<h3>'+a(MUSIC+id+'/',title.upper())+'</h3>')
for id,old in [('when-the-gods-fall-silent','When the Gods Fall Silent'),('the-hard-part-single','The Hard Part'),('thunder-in-the-blood','Thunder in the Blood'),('fenrir-unbound-single','Fenrir Unbound')]:
    h=h.replace('<h3>'+old+'</h3>','<h3>'+a(albumurl(albums[id]),old)+'</h3>')
cfg=read('verification')
for service,key in [('google','google-site-verification'),('bing','msvalidate.01')]:
    if cfg.get(service):h=h.replace('</head>','<meta name="'+key+'" content="'+E(cfg[service])+'"></head>')
save('index.html',h)
body='<h1>Privacy &amp; listening insights</h1><div class="north-prose"><p>The site can count page visits, journeys between pages, artwork downloads, the move from a mythology entry to music, and clicks to streaming platforms or the physical store when aggregate measurement is enabled and you opt in. An outbound click measures interest in a recording. Playback takes place on the streaming service.</p><p>With your permission, local browser flags distinguish a returning visit from a first visit. The aggregate counter stores day, page, referring site path or action category, and count. It does not request a name or precise location. Use the control below to withdraw consent whenever measurement is available.</p><p>Embedded YouTube players connect after you press play. Album covers hosted by Apple Music and video thumbnails hosted by YouTube are fetched when displayed. The hosting and streaming services process requests under their own policies.</p></div><p id="insight-settings" hidden><button class="north-action" type="button">Allow aggregate measurement</button></p>'
page('/privacy/','Privacy and listening insights','How anonymous listening-discovery measurements and optional browser storage work on the SKAÐI VEX website.',body)
urls=sorted('/'+str(p.parent).strip('.')+('/' if p.parent!=Path('.') else '') for p in Path('.').rglob('index.html') if p.parent != Path('vault') and not any(x.startswith('.') or x=='tools' for x in p.parts))
def sitemap_entry(url):
    illustration = ''
    if url.startswith(COD) and url != COD:
        artwork = '/assets/codex/'+url.strip('/').split('/')[-1]+'.webp'
        illustration = '<image:image><image:loc>'+BASE+artwork+'</image:loc></image:image>'
    if url == '/seawolf/':
        illustration = ''.join('<image:image><image:loc>'+BASE+'/assets/seawolf/'+name+'</image:loc></image:image>' for name in ['coastal-wolf-shore.webp', 'coastal-wolf-salmon.webp', 'coastal-wolf-family.webp', 'seawolf-single-cover.webp'])
    return '<url><loc>'+BASE+url+'</loc>'+illustration+'</url>'

save('sitemap.xml','<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">'+''.join(sitemap_entry(u) for u in urls)+'</urlset>\n')
save('robots.txt','User-agent: *\nAllow: /\nDisallow: /tools/\nDisallow: /content/\nAllow: /content/analytics.json\nSitemap: '+BASE+'/sitemap.xml\n')
