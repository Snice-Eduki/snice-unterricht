"""Redaktioneller Schluss-Schritt für den DE-Generator. Keine Netzwerk- oder Git-Zugriffe."""
import json,re,html
from pathlib import Path
from bs4 import BeautifulSoup
from urllib.parse import urljoin
E=html.escape
SITE="https://snice-unterricht.eu/"
PAGES={'index':'Unterrichtsmaterial für Klasse 1–10','ig':'Unterrichtsideen von Instagram','materialien':'Unterrichtsmaterial finden','materialpakete':'Materialpakete','kostenlos':'Kostenloses Unterrichtsmaterial'}
DESC={
'index':'Finde Arbeitsblätter, Lesespuren und Materialpakete für die Klassen 1 bis 10. Wähle dein Fach, entdecke Lehrplanthemen oder probiere kostenloses Material aus.',
'ig':'Hier findest du die Nachrichtenblätter, Gratis-Materialien und Unterrichtsideen von Snice auf Instagram.',
'materialien':'Suche Arbeitsblätter, Lesespuren und Unterrichtsideen nach Thema, Fach und Klasse. Speichere deine Auswahl als Link für deine nächste Stunde.',
'materialpakete':'Finde Materialpakete für eine ganze Unterrichtsreihe. Filtere nach Fach und Klasse und vergleiche Steckbriefe, Lesespuren und Übungsmaterial.',
'kostenlos':'Kostenlose Arbeitsblätter, Materialproben und Unterrichtsideen für Grundschule und Sekundarstufe. Mit Nachrichtenblättern und PDFs zur Demokratie.'}
# ID, Motiv, Titel, Fach, Klasse, Anzahl, Einstieg, Unterrichtsidee, Themenpfad
TIPPS={
'2380431':('meer','Meerestiere','Biologie','3–4',10,'Was unterscheidet einen Delfin von einem Weißen Hai?','Lass zwei Kinder je einen Steckbrief ausfüllen. Sie vergleichen die Felder zu Nachwuchs und Lebensweise. Zum Schluss erklären sie, warum der Delfin zu den Säugetieren gehört.','fische-und-meerestiere'),
'2375738':('formen','Geometrische Flächen','Mathematik','5–6',10,'Gleicher Umfang, gleicher Flächeninhalt?','Zeichne zwei Rechtecke mit 2 × 6 und 3 × 5 Kästchen an die Tafel. Beide haben einen Umfang von 16 Kästchenlängen, aber sie bedecken 12 und 15 Kästchen. Lass die Klasse den Unterschied mit den Formeln auf dem Steckbrief erklären.','geometrie'),
'2380781':('bauwerke','Bauwerke und Weltwunder','Erdkunde','5–6',12,'Wo liegen die Pyramiden von Gizeh und das Kolosseum?','Verteile die Bauwerke auf Kleingruppen. Jede Gruppe sucht ihr Bauwerk zusätzlich im Atlas, trägt Land und Kontinent ein und verrät zwei Details. Die übrige Klasse errät das Bauwerk.','kontinente-und-ozeane'),
'2379776':('voegel','Vögel im Winter','Biologie','3–4',10,'Wer sitzt da am Futterhaus?','Beginnt mit einer Beobachtung am Schulfenster. Die Kinder notieren Farben und auffällige Merkmale. Mit den Infokarten prüfen sie, ob sie eine Kohlmeise, eine Blaumeise oder einen anderen Vogel gesehen haben.','voegel')}
BY='https://www.lehrplanplus.bayern.de/fachlehrplan/'
BW='https://www.bildungsplaene-bw.de/'
PLAN={
'2375738':[
('Berlin und Brandenburg','Rahmenlehrplan Mathematik · 3.2 Größen und Messen · Niveaustufe D','Nutzen und Begründen eines Rechenverfahrens zur Bestimmung des Flächeninhalts von Rechtecken','Lass die Klasse im Karogitter erst Kästchen zählen und dann begründen, warum die Anzahl der Reihen mal der Anzahl der Kästchen pro Reihe dieselbe Fläche ergibt.','https://bildungsserver.berlin-brandenburg.de/rlp-online/c-faecher/mathematik/themen-und-inhalte/32-themenbereich-groessen-und-messen'),
('Nordrhein-Westfalen','Gymnasium · Mathematik · Erprobungsstufe · Geometrie (12)','berechnen den Umfang von Vierecken, den Flächeninhalt von Rechtecken und rechtwinkligen Dreiecken','Wähle die Aufgaben zu Rechteck und rechtwinkligem Dreieck. Die Kinder zeichnen die Höhe ein und erklären, warum die halbe Rechteckfläche zum Dreieck passt.','https://lehrplannavigator.nrw.de/system/files/media/document/file/g9_m_klp_3401_2019_06_23_0.pdf#page=26'),
('Bayern','Realschule · Mathematik 5 · M5, Lernbereich 5','Umfang und Flächeninhalt ebener Figuren','Wähle die Steckbriefe zu Rechteck und Quadrat. Die Klasse setzt Seitenlängen in die Formeln ein und unterscheidet Umfang und Fläche.',BY+'realschule/5/mathematik'),
('Baden-Württemberg','Gymnasium · Mathematik 5/6 · 3.1.2 Leitidee Messen','den Flächeninhalt von Quadrat, Rechteck, Parallelogramm, Trapez, Dreieck und Kreis berechnen','Die sechs genannten Formen findest du im Paket. Nutze das Formelplakat für den Vergleich der Rechenwege.',BW+'BP2016BW_ALLG_GYM_M.V2_IK_5-6_02')],
'2379776':[
('Bayern','Grundschule · Heimat- und Sachunterricht 3/4 · 3.1','beobachten und betrachten ausgewählte Tier- und Pflanzenarten und dokumentieren ihre Beobachtungen','Für den Teil zum Beobachten von Tieren ergänzt ihr die Vogelsteckbriefe um eure eigenen Beobachtungen im Freien.',BY+'grundschule/4/hsu'),
('Baden-Württemberg','Grundschule · Sachunterricht 3/4 · 3.2.2.2 (4)','die Angepasstheit von Tieren und Pflanzen an ihren jeweiligen Lebensraum zu unterschiedlichen jahreszeitlichen Bedingungen beschreiben','Für den Teil zu Tieren im Winter vergleicht ihr die Nahrung und das Zugverhalten der Vögel. Ergänzt den Vergleich mit Beobachtungen im Frühling.',BW+'%2CLde/BP2016BW_ALLG_GS_SU_IK_3-4_02_02.4')],
'2380431':[('Baden-Württemberg','Grundschule · Sachunterricht 3/4 · 3.2.2.2 (1)','Tiere und Pflanzen eines Lebensraums exemplarisch beschreiben, benennen und unterscheiden','Hier geht es um den Teil zu Tieren. Die Kinder ordnen Tiere im Lebensraum Meer anhand von Körpermerkmalen und Lebensweise ein.',BW+'%2CLde/BP2016BW_ALLG_GS_SU_IK_3-4_02_02.4')],
'2380781':[('Bayern','Realschule · Geographie 5 · Geo5, Lernbereich 3','Gestalt und Gliederung der Erde','Nutze das Feld für Land und Kontinent als Ausgangspunkt für die Orientierung auf der Weltkarte. Den Atlas stellst du zusätzlich bereit.',BY+'realschule/5/geographie')]}
FAST=[('Deutsch','deutsch'),('Mathematik','mathematik'),('Sachunterricht','sachunterricht'),('Biologie','biologie'),('Englisch','englisch'),('Kunst','kunst'),('Geschichte','geschichte'),('Erdkunde','erdkunde')]
def link(path,text,cls=''):
    return f'<a class="{cls}" href="{E(path)}">{E(text)}</a>'
def classes():
    return '<nav class="classes" aria-label="Nach Klassenstufe"><b>Deine Klasse</b>'+''.join(f'<a href="klasse-{i}.html" aria-label="Klasse {i}">{i}</a>' for i in range(1,11))+'</nav>'
def newsletter():
    return '''<section class="post" id="newsletter"><div><small>Post von Snice</small><h2>Ideen für deine nächste Stunde</h2><p>Etwa alle zwei Wochen bekommst du Unterrichtsideen und Gratis-Material. Zur Begrüßung gibt es einen persönlichen 50-%-Gutschein für meine Materialien auf eduki. Wenn du mir deine Fächer und Klassen nennst, bekommst du auch ein Wunschmaterial gratis.</p></div><div><a class="action" href="newsletter.html">Zum Newsletter →</a><p>Jederzeit abbestellbar</p></div></section>'''
def search():
    return '''<form class="search" role="search" action="materialien.html"><input type="search" aria-label="Material suchen" placeholder="Thema, Fach oder Stichwort" name="q" maxlength="160"><button>Suchen <span>→</span></button></form>'''
def render(out):
    out=Path(out)
    def read(f): return (out/f).read_text(encoding="utf-8")
    def parse(f): return BeautifulSoup(read(f),'html.parser')
    def require(test,note):
        if not test: raise ValueError('Portal – '+note)
    def load(f): return {str(x['id']):x for x in json.loads(read(f+'.json'))}
    catalog=load('search-index')
    free=load('kostenlos')
    package=parse('materialpakete.html')
    groups={}
    for a in package.select('#grid a.card'):
        key=re.search(r'material/(\d+)',a['href'])[1]
        groups[key]=catalog.get(key) or dict(id=key,title=a.h3.get_text(strip=True),url=a['href'],cover=a.img['src'] if a.img else '',fach=a['data-fach'],kl=list(map(int,re.findall(r'\d+',a['data-kl']))),meta=a.select_one('.card-meta').get_text(strip=True))
    require(len(groups)>0 and len(free)>0 and len(catalog)>0,'Katalog unvollständig')
    groups={k:catalog[k] for k in TIPPS}|groups|{k:x for k,x in catalog.items() if re.search(r'\bMaterialpaket\b',x['title'],re.I) and not re.search('probe|auszug',x['title'],re.I)}
    allrows=groups|free|catalog
    paths={k:catalog[k]['url'] for k in TIPPS}
    modes={'materialien':allrows,'materialpakete':groups,'kostenlos':free}
    packlinks=''.join(str(p) for p in package.select('body > p.more'))
    links=''.join(link('fach-'+p+'.html',n) for n,p in FAST)
    directory='<div class="directory"><div><h2>Fächer</h2>'+links+link('materialien.html','Alle Fächer →')+'</div><div><h2>Unterricht planen</h2>'
    for slug,name in [('lehrplan-themen','Lehrplanthemen'),('lesespurgeschichten','Lesespuren'),('lesespaziergaenge','Lesespaziergänge'),('rechenwelten','Rechenwelten'),('bastelvorlagen','Basteln'),('pruefungstraining','Prüfungstraining'),('neu','Neu erschienen'),('blog','Blog'),('advent-winter','Advent & Winter')]:
        directory+=link(slug+'.html',name)
    directory+='</div><div><h2>Für Lehrkräfte</h2>'
    for slug,name in [('tagesaktuell.html','Nachrichtenblätter'),('lehrerzimmer/','Lehrerzimmer'),('noten.html','Notenrechner'),('pruefungsuhr.html','Prüfungsuhr'),('baukasten.html','Baukasten'),('newsletter.html','Newsletter'),('material-in-anderen-sprachen.html','Andere Sprachen'),('ueber-mich.html','Über mich'),('https://eduki.com/de/shop/400839','Snice auf eduki'),('https://www.teacherspayteachers.com/store/snice','Teachers Pay Teachers')]:
        directory+=link(slug,name)
    directory+='</div></div>'
    pending={}
    def page(slug,body,items,heading='',desc='',pic='',addon=None):
        path=paths.get(slug,slug+'.html')
        root='../' if slug in TIPPS else ''
        raw=read(path)
        require('<!-- SnicePortal -->' not in raw and '<<<<<<<' not in raw,'Rohseite erwartet '+path)
        head=raw.split('</head>')[0]
        canon=re.search(r'<link rel="canonical" href="([^"]+)"',head)[1]
        title=(heading or PAGES[slug])+' | Snice Unterricht'
        desc=desc or DESC[slug]
        head=re.sub(r'<title>.*?</title>',lambda m:'<title>'+E(title)+'</title>',head,flags=re.S)
        head=re.sub(r'<script type="application/ld\+json">.*?</script>|<link rel="stylesheet"[^>]*>|<meta (?:name="description"|property="og:(?:title|description|image)")[^>]*>', '',head,flags=re.S)
        cover=SITE+'assets/snice-'+(pic or 'klasse')+'.webp'
        head+=f'''<meta name="description" content="{E(desc)}"><meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><meta property="og:image" content="{cover}">
<link rel="preload" href="{root}assets/fonts/nunito.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{root}assets/portal.css"><script defer src="{root}assets/langmenu.js?v=1"></script><script defer src="{root}assets/portal.js"></script>'''
        blocks=[{'@type':'WebPage' if slug not in modes else 'CollectionPage','url':canon,'inLanguage':'de','name':title,'description':desc}]
        if slug=='index':
            blocks.append({'@type':'WebSite','url':SITE,'name':'Snice Unterricht','inLanguage':'de'})
        if items:
            blocks.append({'@type':'ItemList','itemListElement':[{'@type':'ListItem','position':i,'url':urljoin(SITE,x['url']),'name':x['title']} for i,x in enumerate(items,1)]})
        if addon: blocks.append(addon)
        if slug!='index':
            trail=[('Snice',SITE)]+([('Materialpakete',SITE+'materialpakete.html')] if root else [])+[(heading or PAGES[slug],canon)]
            blocks.append({'@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':i,'name':n,'item':u} for i,(n,u) in enumerate(trail,1)]})
        for b in blocks:
            head+='\n<script type="application/ld+json">'+json.dumps({'@context':'https://schema.org',**b},ensure_ascii=False).replace('<',r'\u003c')+'</script>'
        brand='<a class="brand" href="index.html"><img alt="" src="assets/avatar.webp" width="50" height="50">Snice<span>Unterricht</span></a>'
        nav=''.join(link(name+'.html',label,'current' if name==slug else '') for name,label in [('materialien','Materialien'),('materialpakete','Pakete'),('kostenlos','Kostenlos'),('lehrplan-themen','Lehrplanthemen')])
        header=f'''<a href="#inhalt" class="skip">Zum Inhalt</a><header id="topnav" class="wrap">{brand}<nav aria-label="Hauptmenü" class="mainnav">{nav}</nav>
<a href="materialien.html?liste=1" class="saved" aria-label="Merkliste"><span aria-hidden="true">☆</span> <b>Merkliste</b><em></em></a>
<details class="menu"><summary>Menü</summary><nav aria-label="Weitere Seiten">{nav}<a href="tagesaktuell.html">Nachrichtenblätter</a><a href="newsletter.html">Newsletter</a><a href="lehrerzimmer/">Lehrerzimmer</a><a href="#wege">Alle Bereiche ↓</a></nav></details></header>'''
        footer=f'''<footer id="wege"><div class="wrap">{directory}<div class="legal"><b>© Snice Unterricht</b><a href="kontakt.html">Kontakt</a><a href="impressum.html">Impressum</a><a href="datenschutz.html">Datenschutz</a></div></div></footer>'''
        def rel(s): return re.sub(r'((?:href|src)=")(?!https?:|/|#)',r'\g<1>'+root,s) if root else s
        pending[path]=head+f'\n</head><body data-page="{slug}"><!-- SnicePortal -->'+rel(header+'<main id="inhalt">'+body+'</main>'+footer)+'</body></html>'
    def feature(ids):
        cards=''
        for k in ids:
            pic,title,subject,grade,n,question,idea,topic=TIPPS[k]
            cards+=f'''<article class="feature"><a href="{paths[k]}"><img loading="lazy" src="assets/snice-{pic}.webp" width="360" height="208" alt=""><div><small>{subject} · Klasse {grade}</small><h3>{title}</h3><span>{n} Steckbriefe mit Lösungen</span><strong>Paket ansehen →</strong></div></a><button type="button" class="star" data-key="{k}" aria-label="{title} merken" hidden>☆</button></article>'''
        return '<div class="features">'+cards+'</div>'
    front=[catalog[k] for k in TIPPS]
    news='<a class="news" id="tablock" href="tagesaktuell.html"><b>Gratis</b> Arbeitsblätter zu den Nachrichten <span>Zur aktuellen Ausgabe →</span></a>'
    topics='<section class="topic"><h2>Was steht im Lehrplan?</h2><p>Starte mit einem Thema. Bei ausgewählten Paketen findest du auch die genaue Stelle im Lehrplan und eine Idee für den Unterricht.</p><div>'+''.join(link('lehrplan-'+p+'.html',t) for p,t in [('geometrie','Geometrie'),('voegel','Vögel'),('fische-und-meerestiere','Meerestiere'),('kontinente-und-ozeane','Kontinente und Ozeane'),('wortarten','Wortarten'),('themen','Alle Themen →')])+'</div></section>'
    stats=f'{len(allrows):,}'.replace(',','.')
    home=f'''<div class="hero"><div class="wrap stage"><div><small>Von einem Lehrer für Lehrkräfte</small>
<h1>Unterrichtsmaterial<br><i>für deine Klasse.</i></h1>
<p>Finde Arbeitsblätter, Lesespuren und ganze Unterrichtsreihen für die Klassen 1 bis 10.</p>
{search()}<div class="sample">Direkt zu <a href="lesespurgeschichten.html">Lesespuren</a><a href="pruefungstraining.html">Prüfungstraining</a><a href="kostenlos.html">Gratis-Material</a></div></div>
<img src="assets/snice-klasse.webp" alt="" width="1080" height="720" fetchpriority="high"></div></div>
<div class="wrap">{classes()}<section class="selection"><div class="line"><h2>Materialpakete zum Entdecken</h2><a href="materialpakete.html">Alle Pakete →</a></div>{feature(TIPPS)}</section>
{news}{topics}<section class="browse"><h2>Was unterrichtest du?</h2><div>{links}</div><a href="materialien.html">Alle {stats} Materialien durchsuchen →</a></section>
{newsletter()}<a class="lounge" href="lehrerzimmer/"><img src="assets/lehrerzimmer-banner.webp" width="360" height="202" alt="" loading="lazy"><div><small>Pause für dich</small><h2>Ab ins Lehrerzimmer</h2><p>Vom Konferenz-Bingo bis zum Klassenzimmer-Simulator. Hier spielst du selbst.</p><strong>Spiele entdecken →</strong></div></a>
<a class="plain" id="aktionen" href="kostenlos.html#aktionen">Demokratie und Vielfalt · Zu den kostenlosen Arbeitsblättern →</a></div>'''
    page('index',home,front)
    page('ig',f'''<div class="wrap social"><small>Snice auf Instagram</small><h1>Was möchtest du mitnehmen?</h1>{news}
<div class="shortcuts"><a href="kostenlos.html">Kostenloses Material →</a><a href="materialpakete.html">Materialpakete →</a><a href="newsletter.html">Gutschein & Wunschmaterial →</a><a href="neu.html">Neu erschienen →</a></div>
{search()}{classes()}<h2>Ideen für deine nächste Stunde</h2>{feature(TIPPS)}{newsletter()}</div>''',front)
    for k,data in TIPPS.items():
        pic,title,subject,grade,n,q,idea,topic=data
        old=parse(paths[k])
        dest=old.select_one('.buy a')['href']
        require(f'/material/{k}/' in dest and dest.startswith('https://eduki.com/') and f'{n} Steckbriefe' in old.select_one('.desc').get_text(' ',strip=True) and subject==catalog[k]['fach'] and all(int(v) in catalog[k]['kl'] for v in grade.split('–')),k)
        align=[]; reps=''
        for land,school,cite,how,source in PLAN[k]:
            align.append({'@type':'AlignmentObject','alignmentType':'teaches','educationalFramework':land+' · '+school,'targetName':cite,'targetUrl':source})
            reps+=f'<article><h3>{land}</h3><b>{school}</b><blockquote>„{cite}“</blockquote><p>{how}</p><a href="{E(source)}">Original im Lehrplan öffnen ↗</a></article>'
        detail=f'''<div class="wrap detail"><nav class="crumb"><a href="index.html">Start</a> / <a href="materialpakete.html">Materialpakete</a> / {title}</nav>
<section class="product"><img src="assets/snice-{pic}.webp" width="560" height="410" alt=""><div><small>{subject} · Klasse {grade}</small><h1>{title}</h1>
<p>{n} Steckbriefe zum Ausfüllen, {n} Infokarten und ausgefüllte Lösungen zur Selbstkontrolle. Dazu gibt es ein Plakat und eine Rätselseite.</p>
<p>Für mehr Unterstützung gibst du die Infokarten aus. Fortgeschrittene recherchieren selbst.</p><div class="buttons"><a class="action" href="{E(dest)}" rel="noopener">Vorschau & Preis auf eduki ↗</a><button class="mark" data-key="{k}" hidden>☆ Merken</button></div><a class="plain" href="#lehrplan">Zum Lehrplanbezug ↓</a></div></section>
<section class="idea"><small>So kannst du einsteigen</small><h2>{q}</h2><p>{idea}</p></section><section id="lehrplan"><h2>Lehrplanbezug</h2><div class="plans">{reps}</div>
<a href="lehrplan-{topic}.html">Mehr zum Thema →</a></section><h2>Weitere Steckbriefpakete</h2>{feature([i for i in TIPPS if i!=k])}{newsletter()}</div>'''
        page(k,detail,[],f'{title} – Steckbriefe Klasse {grade}',f'{n} Steckbriefe zum Thema {title} mit Infokarten, Rätseln und Lösungen für Klasse {grade}. {q}',pic,{'@type':'LearningResource','name':title,'inLanguage':'de','learningResourceType':'Steckbriefe','educationalLevel':'Klasse '+grade,'educationalAlignment':align,'url':SITE+paths[k],'image':SITE+'assets/snice-'+pic+'.webp'})
    for mode,rows in modes.items():
        top=list(rows.values())[:24]
        if mode!='kostenlos': top=front+[x for x in top if str(x['id']) not in TIPPS][:20]
        intro={'materialien':'Suche nach einem Thema oder kombiniere Fach und Klasse.','materialpakete':'Plane mehrere Stunden zu einem Thema. Hier findest du Pakete mit zusammengehörigen Materialien.','kostenlos':'Probiere einzelne Arbeitsblätter und Auszüge aus größeren Paketen aus. Dafür brauchst du keinen Newsletter.'}[mode]
        static=''.join('<li>'+link(x['url'],x['title'])+'</li>' for x in top)
        tail=''
        if mode=='kostenlos':
            actions=parse('kostenlos.html').select_one('#aktionen')
            require(actions and len(actions.select('a'))>=19,'Gratisaktionen fehlen')
            actions.h2.string='Demokratie und Vielfalt'
            tail=str(actions)
        if mode=='materialpakete': tail='<details class="more"><summary>Pakete nach Fach und Klasse</summary>'+packlinks+'</details>'
        tabs=''.join(link(k+'.html',t,'active' if k==mode else '') for k,t in [('materialien','Alle'),('materialpakete','Pakete'),('kostenlos','Kostenlos')])
        options=''.join(f'<option>{E(s)}</option>' for s in sorted({x['fach'] for x in rows.values() if x['fach']}))
        grades=''.join(f'<option value="{i}">Klasse {i}</option>' for i in sorted({i for x in rows.values() for i in x['kl'] if 1<=i<=13}))
        page(mode,f'''<div class="wrap finder"><h1>{PAGES[mode]}</h1><p id="intro">{intro}</p>
<nav class="tabs">{tabs}</nav><form class="filters" role="search" action="{mode}.html"><input aria-label="Suchbegriff" type="search" name="q" maxlength="160" placeholder="Thema oder Lehrplanbegriff"><select name="fach" aria-label="Fach"><option value="">Alle Fächer</option>{options}</select><select name="klasse" aria-label="Klasse"><option value="">Alle Klassen</option>{grades}</select><button>Suchen</button></form>
<div id="spare"><p>Eine Auswahl aus dem Katalog. Für die Volltextsuche aktiviere JavaScript.</p><ul>{static}</ul></div>
<div id="live" hidden><div class="line"><b id="count" role="status"></b><button id="reset">Filter löschen</button></div>
<div id="share" hidden><p>Deine Auswahl steht im Link. Kopiere ihn oder setze ein Lesezeichen, um die Liste später wieder zu öffnen.</p><button id="copy">Link kopieren</button><input id="url" aria-label="Link zur Merkliste" readonly hidden></div>
<div id="results"></div><button id="more" class="action" hidden>Mehr anzeigen</button></div>
{(news+'<a class="plain" href="#aktionen">Direkt zu den Demokratie-PDFs ↓</a>') if mode=='kostenlos' else ''}{tail}{topics}{newsletter()}</div>''',top)
    compact=[]
    for key,x in allrows.items():
        require(re.fullmatch('[0-9]+',key) and re.match(r'^(?:material/|https://eduki\.com/de/material/)',x['url']),'Ziel '+key)
        plan=' '.join(' '.join(t[:3]) for t in PLAN.get(key,[]))
        grades=x['kl']
        if key in groups:
            span=re.search(r'\bKlasse\s+(\d{1,2})\s*[–-]\s*(\d{1,2})\b',x['title'])
            if span and [int(n) for n in span.groups()]==grades and grades[0]<grades[1]<=13:
                grades=list(range(grades[0],grades[1]+1))
        compact.append([key,x['title'],x['fach'],grades,x['url'],1+(2 if key in groups else 0)+(4 if key in free else 0),plan])
    pending['assets/portal-katalog.json']=json.dumps(compact,ensure_ascii=False,separators=(',',':'))
    for f,s in pending.items(): (out/f).write_text(s,encoding='utf-8',newline='\n')
    return len(pending)-1
