# -*- coding: utf-8 -*-
"""build.py - Statischer Generator fuer snice-unterricht.eu.
Apple-inspirierte Startseite = Material-Finder (Sofortsuche + Fach/Klasse-Filter + Scroll-Reveal,
alles vanilla JS, progressiv: funktioniert auch ohne JS). Dazu 1012 SEO-Artikelseiten,
Sitemap, robots.txt, RSS, Impressum, Ueber-mich. Cover per eduki-Hotlink. Aufruf: python build.py"""
import datetime, os, re, json, glob, html, datetime, collections, hashlib
import markdown as md
import hub_texte

SITE = "https://snice-unterricht.eu"   # 16.10.: https via Cloudflare-Proxy aktiv
SITE_NAME = "Snice Unterricht"
TAGLINE = "Materialien, die den Unterricht leichter machen"
SHOP = "https://eduki.com/de/shop/400839"
# SEO 01.11.2026: Webmaster-Verifizierung. Google ist per Datei google4340d9074c6c83c3.html verifiziert (13.09.).
# Bing: Code aus Bing Webmaster Tools (Methode "Meta-Tag", nur der content-Wert) hier eintragen -> Meta-Tag auf allen Seiten
# + BingSiteAuth.xml. Leer = nichts wird ausgegeben. Einfacher: in Bing "Import aus Google Search Console" (kein Code noetig).
BING_VERIFY = ""
PINTEREST_VERIFY = "9bd7169f8862b63b559b8b36ab1058f4"   # 20.11.2026 Pinterest-Webseiten-Bestaetigung
SEO_REV = "|seo20261101"      # Template-Revision der Detailseiten: aendern -> lastmod aller Detailseiten einmalig = heute
SEO_REV_DATE = "2026-11-02"   # Blog-Fix (Code-Zaun) live ab dem naechsten Lauf
GOOGLE_VERIFY = ""   # optional zusaetzlich Meta-Methode (content-Wert)
BLOG = r"C:\Claude-Arbeitsblätter\Marketing\blog"
META = r"C:\Claude-Arbeitsblätter\Marketing\daten\blog_html"
OUT = os.environ.get("SNICE_OUT") or r"C:\Claude-Arbeitsblätter\snice-unterricht"   # 27.10.: Test-Build per SNICE_OUT
POSTS_DIR = os.path.join(OUT, "posts")
INHABER = "Matthias Ender - Snice"   # 18.11. Nutzer-Ja: Klarname nur im Impressum/Datenschutz (Pflicht § 5 DDG)
# 27.10.: Sprachversionen (i18n_build.py setzt diese Hooks in prepare())
I18N_HEAD = lambda url: ""
I18N_SWITCH = lambda url, root: ""
I18N_SITEMAP_ALT = lambda url: ""
I18N_FREE_HOME = lambda: ""   # 27.10. Nutzer: Klarname NIE veröffentlichen
EMAIL = "snice.lehrermarktplatz@gmail.com"
KONTAKT_MAIL = "kontakt@snice-unterricht.eu"
NEWSLETTER_MAIL = "newsletter@snice-unterricht.eu"   # 18.11.: Cloudflare Email Routing -> Snice-Postfach
ANSCHRIFT = "c/o Autorenglück #26054<br>Albert-Einstein-Straße 47<br>02977 Hoyerswerda"

STOP = set("und der die das ein eine einen im in für mit auf von zu den dem des als auch ist sind "
           "auch homeschooling material arbeitsblatt arbeitsblätter unterricht klasse thema mehr "
           "sowie oder aber wie was wer wann wo bei aus nach über unter durch dass sich".split())


def slugify(s):
    s = s.lower()
    for a, b in (("ä", "ae"), ("ö", "oe"), ("ü", "ue"), ("ß", "ss"), ("é", "e"), ("è", "e")):
        s = s.replace(a, b)
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")[:80] or "post"


def clean_title(raw, fallback=""):
    """SEO-ueberladene Titel saeubern: '(auch Homeschooling)' weg, doppelte Komma-Segmente
    und wiederholte Woerter entfernen. 'Ägypten, Hieroglyphen Ägypten, (auch Homeschooling) Ägypten'
    -> 'Ägypten, Hieroglyphen'."""
    t = (raw or fallback or "").strip()
    t = re.sub(r"\(?\s*auch\s+homeschooling\s*\)?", "", t, flags=re.I)
    segs, seen = [], set()
    for s in t.split(","):
        s = s.strip()
        if s and s.lower() not in seen:
            seen.add(s.lower()); segs.append(s)
    t = ", ".join(segs) if segs else t
    words, seenw, out = t.split(), set(), []
    for w in words:
        lw = re.sub(r"[^a-zäöüß0-9]", "", w.lower())
        if lw and lw in seenw:
            continue
        seenw.add(lw); out.append(w)
    t = " ".join(out).strip(" ,;-")
    return (t[:78].rstrip(" ,;-") if len(t) > 78 else t) or fallback


def first_para(text):
    """SEO 01.11.: erster echter Absatz (keine Code-Zaeune, keine Zwischenueberschriften wie '**Einleitung**'),
    auf <=155 Zeichen an Wortgrenze gekuerzt. Vorher lieferten 851 Posts die Description 'markdown'."""
    for line in text.split("\n"):
        t = line.strip()
        if not t or t.startswith(("#", "!", "---", "```", "|")):
            continue
        t = re.sub(r"\(https?://[^)]+\)", "", re.sub(r"[*_`>#\[\]]", "", t)).strip()
        if len(t) < 60 or not re.search(r"[.!?:]", t):
            continue
        return t if len(t) <= 157 else t[:155].rsplit(" ", 1)[0].rstrip(" ,;:–-") + " …"
    return TAGLINE


def strip_fence(raw):
    """756 Blog-Markdowns stecken komplett in ```markdown ... ``` -> wurden als <pre><code> gerendert."""
    raw = re.sub(r"^```[A-Za-z]*[ \t]*\r?\n", "", raw.strip())
    return re.sub(r"\r?\n```[ \t]*$", "", raw).strip()


_H1_TAIL = {"für", "die", "der", "das", "und", "mit", "in", "im", "den", "dem", "zum", "zur", "von", "klassen", "klasse", "ab", "bis", "&"}


def h1_title(t, maxlen=72):
    t = re.sub(r"[*_`#]", "", t).strip()
    if len(t) <= maxlen:
        return t
    w = t[:maxlen].rsplit(" ", 1)[0].rstrip(" ,;:–-").split()
    while len(w) > 3 and w[-1].lower().strip(",;:") in _H1_TAIL:
        w.pop()
    return " ".join(w).rstrip(" ,;:–-")


def tokens(p):
    ws = re.findall(r"[a-zäöüß]{4,}", (p["title"] + " " + p["fach"]).lower())
    return set(w for w in ws if w not in STOP)


def load_posts():
    posts = []
    for f in sorted(glob.glob(os.path.join(BLOG, "*.md"))):
        base = os.path.basename(f)[:-3]; pid = base.split("_", 1)[0]
        raw0 = open(f, encoding="utf-8", errors="replace").read()
        raw = strip_fence(raw0)
        gefixt = raw0.lstrip().startswith("```")   # SEO 01.11.: Seite aendert sich sichtbar -> lastmod einmalig auf den Fix-Tag
        if not raw:
            continue
        m = re.match(r"#\s+(.+)", raw)
        if m:
            title, body_md = m.group(1).strip(), raw[m.end():].strip()
        else:
            title, body_md = base.split("_", 1)[-1].replace("-", " ").title(), raw
        meta = {}
        mp = os.path.join(META, pid + ".json")
        if os.path.exists(mp):
            try:
                meta = json.load(open(mp, encoding="utf-8"))
            except Exception:
                pass
        thema = (meta.get("thema") or "").strip()
        disp = clean_title(meta.get("titel") or title, thema or title)
        h1 = disp
        if m and len(h1_title(title)) >= 25:   # SEO 01.11.: Artikel-H1 ("Apartheid im Unterricht: Materialien …") statt Kurzthema
            h1 = re.sub(r"[*_`#]", "", title).strip()
            mu = re.match(r"(.{3,45}?) im Unterricht\b", h1)
            # 1.011 Posts heissen "<Thema> im Unterricht: Materialien, Ideen und Arbeitsblätter für die Klassen …" -> Title kurz,
            # mit dem Suchbegriff "<Thema> Arbeitsblatt" (jeder Post stellt ein Arbeitsblatt vor und verlinkt es)
            disp = f"{mu.group(1)} im Unterricht – Arbeitsblatt & Materialien" if mu else h1_title(title)
        posts.append({
            "pid": pid, "title": disp, "h1": h1, "raw_title": meta.get("titel") or title, "body_md": body_md,
            "desc": first_para(body_md)[:157],
            "slug": slugify(meta.get("permalink") or base.split("_", 1)[-1] or title),
            "cover": meta.get("cover", ""), "eduki": meta.get("url", ""), "fach": meta.get("fach", ""),
            "klasse": meta.get("klasse", ""), "thema": thema, "labels": meta.get("labels", ""),
            "date": datetime.date.fromtimestamp(os.path.getmtime(f)).isoformat(),
            "lastmod": max(datetime.date.fromtimestamp(os.path.getmtime(f)).isoformat(), SEO_REV_DATE) if gefixt else None,
        })
    seen = {}
    for p in posts:
        s = p["slug"]
        if s in seen:
            seen[s] += 1; p["slug"] = f"{s}-{p['pid']}"
        else:
            seen[s] = 1
    tok = {p["pid"]: tokens(p) for p in posts}
    for p in posts:
        me = tok[p["pid"]]
        scored = []
        for q in posts:
            if q["pid"] == p["pid"]:
                continue
            s = len(me & tok[q["pid"]]) + (2 if p["fach"] and p["fach"] == q["fach"] else 0)
            if s:
                scored.append((s, q))
        scored.sort(key=lambda x: (-x[0], x[1]["title"]))
        p["related"] = [q for _, q in scored[:4]]
    return posts


def saison_aktuell(heute=None):
    """20.10.: datumsabhaengige Saison fuer Startseite/Navigation.
    Sep/Okt = Herbst (Halloween, St. Martin), ab 15.10. Advent & Winter als Vorschau (Lehrkraefte planen vor),
    1.-11.11. Advent & Winter + Herbst, ab 12.11. bis Feb Advent & Winter."""
    d = heute or datetime.date.today()
    if d.month == 10 and d.day >= 15:
        return ["herbst", "advent-winter"]
    if d.month in (9, 10):
        return ["herbst"]
    if d.month == 11 and d.day <= 11:
        return ["advent-winter", "herbst"]
    if d.month in (11, 12, 1, 2):
        return ["advent-winter"]
    return []


SAISON_NAV = {"herbst": "Herbst", "advent-winter": "Advent &amp; Winter", "st-martin": "St. Martin"}   # P2-STMARTIN


NL_BAND_AUS = ("newsletter", "newsletter-bestaetigt", "impressum", "datenschutz", "geschenk", "gutschein-blitz", "ig", "404")


def nl_band(root="", url=""):
    """20.11.: Newsletter-Band oben auf allen deutschen Seiten (nicht auf Newsletter-/Rechtsseiten)."""
    slug = (url or "").rstrip("/").rsplit("/", 1)[-1].replace(".html", "")
    if slug in NL_BAND_AUS:
        return ""
    return (f'<aside class="nlband" aria-label="Newsletter für Lehrkräfte"><div class="in">'
            f'<span><b>Newsletter für Lehrkräfte: 2 Geschenke zur Anmeldung</b><span class="nlb-rest"> – dein 50-%-Gutschein + ein Wunschmaterial gratis</span></span>'
            f'<a class="nlb-btn" href="{root}newsletter.html">Geschenke sichern</a></div></aside>')


def nl_block(root=""):
    """01.12.: Newsletter-Anmeldung direkt auf der Seite (E-Mail + Haken, Double-Opt-in ueber /api/newsletter)."""
    return f"""<section class="section nlblock" id="newsletter" aria-labelledby="nlb-h"><div class="nlb-box">
<div class="nlb-badge" aria-hidden="true"><span>Exklusive<br>Vorteile</span></div>
<h2 id="nlb-h">Der <span class="hw">Newsletter</span> für Lehrkräfte</h2>
<p class="nlb-lead">Etwa alle zwei Wochen eine fertige Idee für deinen Unterricht, die dir Vorbereitungszeit spart. Zur Begrüßung: dein persönlicher 50-%-Gutschein und ein Wunschmaterial gratis. Kostenlos und jederzeit abbestellbar.</p>
<form class="nlb-form" method="post" action="/api/newsletter">
<label for="nlb-mail">Deine E-Mail-Adresse</label>
<div class="nlb-row"><input type="email" id="nlb-mail" name="email" maxlength="200" required autocomplete="email" placeholder="name@schule.de">
<button class="btn" type="submit">Anmelden</button></div>
<div class="nlb-hp" aria-hidden="true"><label for="nlb-web">Bitte leer lassen</label><input type="text" id="nlb-web" name="website" tabindex="-1" autocomplete="off"></div>
<label class="nlb-ein"><input type="checkbox" name="einwilligung" value="1" required>
<span>Ja, ich möchte den Newsletter von {SITE_NAME} per E-Mail erhalten – mit Unterrichtsideen, Gratis-Material und Hinweisen auf neue Materialien und Angebote. Ich kann mich jederzeit über den Link in jeder Mail abmelden. Näheres in der <a href="{root}datenschutz.html">Datenschutzerklärung</a>.</span></label>
</form>
<p class="nlb-klein">Nach dem Absenden bekommst du eine Mail mit einem Bestätigungslink – erst nach deinem Klick bist du angemeldet. Alle Gratis-Materialien bleiben auch ohne Anmeldung frei. <a href="{root}newsletter.html">Mehr zum Newsletter</a></p>
</div></section>
"""


def topnav(root="", url=""):
    saison = "".join(f'<a href="{root}{s}.html">{SAISON_NAV[s]}</a>' for s in saison_aktuell()[:1])
    return (nl_band(root, url) + f'<header class="topnav" id="topnav">'
            f'<a class="brand" href="{root}index.html" aria-label="{SITE_NAME} – Startseite">'
            f'<img src="{root}assets/logo-h.png" alt="{SITE_NAME}" width="303" height="97"></a>'
            f'<input type="checkbox" id="mnu" class="mnu-cb" aria-label="Menü"><label for="mnu" class="menubtn"><span>Menü</span></label>'
            f'<nav class="links">'
            f'<a class="hl" href="{root}tagesaktuell.html">Gratis-News-Blätter</a>'
            f'<a href="{root}materialien.html">Materialien</a>'
            f'<a href="{root}materialpakete.html">Materialpakete</a>'
            f'<a href="{root}kostenlos.html">Kostenlos</a>'
            f'<a href="{root}lesespurgeschichten.html">Lesespurgeschichten</a>'
            f'<a href="{root}rechenwelten.html">Rechenwelten</a>'
            f'<a href="{root}lesespaziergaenge.html">Lesespaziergänge</a>'
            f'<a href="{root}bastelvorlagen.html">Basteln</a>'
            f'<a href="{root}pruefungstraining.html">Prüfungstraining</a>'
            f'{saison}'
            f'<a href="{root}blog.html">Blog</a>'
            f'<a href="{SHOP}" target="_blank" rel="noopener">eduki-Shop</a>'
            f'<a href="{root}material-in-anderen-sprachen.html">Andere Sprachen</a>'
            f'<a href="{root}ueber-mich.html">Über mich</a>'
            f'</nav>{I18N_SWITCH(url, root)}</header>')


ORG_LD = {"@type": "Organization", "name": SITE_NAME, "url": SITE + "/", "logo": SITE + "/assets/logo.png",
          "sameAs": [SHOP, "https://www.instagram.com/snice.eduki/", "https://www.pinterest.de/sniceeduki/",
                     "https://www.teacherspayteachers.com/store/snice"]}


def breadcrumb_ld(crumbs):
    """crumbs = [(Name, URL), ...] inkl. Startseite."""
    return {"@context": "https://schema.org", "@type": "BreadcrumbList",
            "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": u}
                                for i, (n, u) in enumerate(crumbs)]}


def itemlist_ld(name, mats, limit=50):
    return {"@context": "https://schema.org", "@type": "ItemList", "name": name,
            "numberOfItems": len(mats),
            "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": m["title"],
                                 "url": f'{EDUKI_MAT}/{m["id"]}/{m.get("slug","")}'}
                                for i, m in enumerate(mats[:limit])]}


def VERIFY_META():
    return ((f'<meta name="msvalidate.01" content="{BING_VERIFY}">' if BING_VERIFY else "")
            + (f'<meta name="p:domain_verify" content="{PINTEREST_VERIFY}">' if PINTEREST_VERIFY else "")
            + (f'<meta name="google-site-verification" content="{GOOGLE_VERIFY}">' if GOOGLE_VERIFY else ""))


HTTPS_JS = ("<script>if(location.protocol==='http:'&&/(^|\\.)snice-unterricht\\.eu$/.test(location.hostname))"
            "location.replace('https://snice-unterricht.eu'+location.pathname+location.search+location.hash);</script>")


def head(title, desc, url, cover, root="", date=None, article=False, extra_ld=None, title_raw=False, robots="index,follow,max-image-preview:large", og_type=None):
    desc = html.escape(desc.replace("\n", " ").strip()); t = html.escape(title)
    og_img = cover or f"{SITE}/assets/logo.png"
    jsonld = {"@context": "https://schema.org", "@type": "BlogPosting" if article else "WebPage",
              ("headline" if article else "name"): title, "description": desc, "url": url,
              "author": ORG_LD, "publisher": ORG_LD, "inLanguage": "de"}
    if article:
        jsonld["datePublished"] = date; jsonld["dateModified"] = date
        if cover:
            jsonld["image"] = cover
    lds = [jsonld] + list(extra_ld or [])
    ld_tags = "\n".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in lds)
    full_title = t if title_raw else f"{t} · {SITE_NAME}"
    return f"""<!doctype html>
<html lang="de"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
{HTTPS_JS}
<title>{full_title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
{I18N_HEAD(url)}{VERIFY_META()}
<meta name="robots" content="{robots}">
<meta property="og:type" content="{og_type or ('article' if article else 'website')}">
<meta property="og:title" content="{t}"><meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}"><meta property="og:image" content="{og_img}">
<meta property="og:locale" content="de_DE">
<meta property="og:site_name" content="{SITE_NAME}"><meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#fbfbfd" media="(prefers-color-scheme:light)">
<link rel="preconnect" href="https://eduki.com">
<link rel="alternate" type="application/rss+xml" title="{SITE_NAME}" href="{SITE}/feed.xml">
<link rel="icon" type="image/png" href="{root}assets/logo.png">
<link rel="apple-touch-icon" href="{root}assets/logo.png">
<link rel="stylesheet" href="{root}assets/style.css?v=20261208">
<script>document.documentElement.className+=' js';</script>
{ld_tags}
</head><body>
{topnav(root, url)}
"""


NAV_SCRIPT = """<script>
(function(){var t=document.getElementById('topnav');if(!t)return;
var on=function(){t.classList.toggle('scrolled',window.scrollY>8)};on();
addEventListener('scroll',on,{passive:true});})();
</script>
<script src="/assets/langmenu.js?v=1" defer></script>"""


FOOT_COLS = ""   # wird in main() mit Fach-/Klassen-/Materialart-Links gefuellt (interne Verlinkung)


def foot(root=""):
    cols = FOOT_COLS.replace('href="', f'href="{root}') if root else FOOT_COLS
    return f"""<footer class="site">
<p class="big">{SITE_NAME}</p>
<p>{TAGLINE}. Alle Materialien im <a href="{SHOP}" rel="noopener">Snice-Shop auf eduki</a> · English materials on <a href="https://www.teacherspayteachers.com/store/snice" rel="noopener">Teachers Pay Teachers</a>.</p>
{cols}
<p>Andere Sprachen: <a href="{root}en/" hreflang="en" lang="en">English</a> · <a href="{root}es/" hreflang="es" lang="es">Español</a> · <a href="{root}fr/" hreflang="fr" lang="fr">Français</a> · <a href="{root}it/" hreflang="it" lang="it">Italiano</a> · <a href="{root}material-in-anderen-sprachen.html">Übersicht</a></p>
<p><a href="{root}index.html">Startseite</a> · <a href="{root}materialien.html">Alle Materialien</a> · <a href="{root}kostenlos.html">Kostenloses Unterrichtsmaterial</a> · <a class="hl" href="{root}tagesaktuell.html">Gratis-News-Blätter</a> · <a href="{root}baukasten.html">Baukasten für Lehrkräfte</a> · <a href="{root}noten.html">Notenrechner</a> · <a href="{root}ueber-mich.html">Über mich</a> · <a href="{root}newsletter.html">Newsletter</a> · <a href="{root}impressum.html">Impressum</a> · <a href="{root}datenschutz.html">Datenschutz</a></p>
</footer>
{NAV_SCRIPT}
<script src="{root}assets/nl.js?v=5" defer></script>
</body></html>"""



_MAT_ID_RE = re.compile(r"/material/(\d+)")


def post_cta(p):
    """CTA eines Blogartikels: bevorzugt die interne Detailseite (interne Verlinkung, Nutzer bleibt auf der Seite),
    eduki als zweiter, kleinerer Link. Ohne Detailseite wie bisher direkt zu eduki."""
    eduki = p.get("eduki") or ""
    m = _MAT_ID_RE.search(eduki) or _MAT_ID_RE.search(p.get("body_md") or "")   # 17.11.: Material-ID auch aus dem Fließtext
    mid = m.group(1) if m else None
    if mid and mid in MAT_PAGES:
        return (f'<a class="btn" href="../{MAT_PAGES[mid]}">Material ansehen →</a>'
                f'<br><a class="more" href="{html.escape(eduki or f"{EDUKI_MAT}/{mid}/")}" rel="noopener">direkt auf eduki öffnen</a>')
    if mid and not eduki:
        eduki = f"{EDUKI_MAT}/{mid}/"
    return f'<a class="btn" href="{html.escape(eduki or SHOP)}" rel="noopener">Material auf eduki ansehen →</a>'

def render_post(p):
    url = f"{SITE}/posts/{p['slug']}.html"
    body_html = md.markdown(p["body_md"], extensions=["extra", "sane_lists", "nl2br"])
    cover = (f'<img class="cover" src="{html.escape(p["cover"])}" alt="{html.escape(p["title"])}" loading="lazy">'
             if p["cover"] else "")
    meta_line = " · ".join(x for x in (p["fach"], p["klasse"]) if x)
    rel = ""; rel_mat = ""
    if PASSEND:   # 17.11. (Nutzerauftrag): echte, thematisch passende Materialkarten statt immer gleicher Artikelliste
        pm = PASSEND.fuer_post(p, 12)
        karten = "".join(cat_card_html(x, root="../") for x in pm[:6])
        if karten:
            rel_mat = f'<section class="passend"><h2>Passende Materialien</h2><div class="grid">{karten}</div></section>'
        art = [POST_ZU_MAT[x["id"]] for x in pm if x["id"] in POST_ZU_MAT and POST_ZU_MAT[x["id"]] is not p][:4]
        if art:
            rel = ('<section class="related"><h2>Weitere Unterrichtsideen</h2><ul>' + "".join(
                f'<li><a href="{q["slug"]}.html">{html.escape(q["title"])}</a></li>' for q in art) + "</ul></section>")
    elif p["related"]:
        items = "".join(f'<li><a href="{q["slug"]}.html">{html.escape(q["title"])}</a></li>' for q in p["related"])
        rel = f'<section class="related"><h2>Passende Materialien</h2><ul>{items}</ul></section>'
    out = head(p["title"], p["desc"], url, p["cover"], "../", p["date"], True)
    out += f"""<main class="article-wrap"><article><h1>{html.escape(p.get('h1') or p['title'])}</h1>
{f'<p class="meta">{html.escape(meta_line)}</p>' if meta_line else ''}{cover}
{body_html}
<p class="cta">{post_cta(p)}</p>
</article>{rel}</main>{rel_mat}""" + foot("../")
    open(os.path.join(POSTS_DIR, p["slug"] + ".html"), "w", encoding="utf-8").write(out)
    return url


EDUKI_MAT = "https://eduki.com/de/material"


def as_list(v):
    """Katalogfelder liegen teils als String-Repr einer Liste vor ("['3. Klasse', ...]")."""
    if isinstance(v, str):
        try:
            import ast
            x = ast.literal_eval(v)
            return list(x) if isinstance(x, (list, tuple)) else [v]
        except Exception:
            return [v] if v else []
    return list(v or [])


def grade_nums(grades):
    ns = []
    for g in as_list(grades):
        m = re.match(r"(\d+)", str(g))
        if m:
            ns.append(int(m.group(1)))
    return sorted(set(ns))


def klasse_label(grades):
    ns = grade_nums(grades)
    if not ns:
        return ""
    return f"Kl. {ns[0]}" if len(ns) == 1 else f"Kl. {ns[0]}–{ns[-1]}"


MAT_PAGES = {}   # id -> "material/<id>-<slug>.html" (Detailseiten, 13.09.)
PASSEND = None; POST_ZU_MAT = {}   # 17.11.: thematisch passendes Material (passend.py), Material-ID -> Blogartikel
THUMB_DIR = os.path.join(OUT, "thumbs")   # 27.10.: WebP-Vorschauen (Skripte/_homepage_thumbs.py)
_THUMBS = None


def thumb_name(m):
    return f'{m["id"]}-{hashlib.sha1(m["cover"].encode("utf-8")).hexdigest()[:8]}.webp'


def img_src(m, root=""):
    """27.10.: eigene WebP-Vorschau (~40 KB) statt eduki-PNG (2-4 MB), sonst Fallback auf eduki."""
    global _THUMBS
    if _THUMBS is None:
        _THUMBS = set(os.listdir(THUMB_DIR)) if os.path.isdir(THUMB_DIR) else set()
    if m.get("cover") and thumb_name(m) in _THUMBS:
        return f"{root}thumbs/{thumb_name(m)}"
    return m.get("cover", "")


def cat_card_html(m, root=""):
    """Karte fuer ein Katalog-Material – Link zur Detailseite (sonst direkt zu eduki)."""
    t = html.escape(m["title"])
    fach = m.get("fach", "")
    schul = (as_list(m.get("school_types")) or [""])[0]
    kl = klasse_label(m.get("grades"))
    meta = " · ".join(x for x in (fach, kl) if x)
    nums = grade_nums(m.get("grades"))
    kdata = "," + ",".join(str(n) for n in nums) + "," if nums else ""
    search = html.escape(" ".join([m["title"], fach, schul, kl, (m.get("desc") or "")[:120]]).lower(), quote=True)
    if m["id"] in MAT_PAGES:
        url = root + MAT_PAGES[m["id"]]; tgt = ""
    else:
        url = f'{EDUKI_MAT}/{m["id"]}/{html.escape(m.get("slug",""), quote=True)}'; tgt = ' target="_blank" rel="noopener"'
    if m.get("cover"):
        img = (f'<div class="card-img"><img loading="lazy" decoding="async" src="{html.escape(img_src(m, root))}" '
               f'alt="{t}" width="400" height="524"></div>')
    else:
        img = f'<div class="card-img"><div class="ph">{t}</div></div>'
    badge = ''   # 20.10.: keine Gratis-Werbung mehr (keine Freebies)
    return (f'<a class="card reveal" href="{url}"{tgt} '
            f'data-fach="{html.escape(fach, quote=True)}" data-kl="{kdata}" data-s="{search}">'
            f'{img}{badge}<div class="card-body"><h3>{t}</h3>'
            f'{f"<p class=card-meta>{html.escape(meta)}</p>" if meta else ""}</div></a>')


INDEX_JS = """<script>
(function(){
 var q=document.getElementById('q'),grid=document.getElementById('grid'),
 cnt=document.getElementById('cnt'),nores=document.getElementById('nores');
 if(!grid)return;
 var cards=[].slice.call(grid.querySelectorAll('.card'));
 var f={fach:'',kl:''},term='';
 var qm=location.search.match(/[?&]q=([^&]+)/);
 if(qm&&q){try{q.value=decodeURIComponent(qm[1].replace(/\\+/g,' '));term=q.value.trim().toLowerCase();}catch(e){}}
 function apply(){
   var n=0;
   for(var i=0;i<cards.length;i++){var c=cards[i];
     var ok=(!f.fach||c.getAttribute('data-fach')===f.fach)
          &&(!f.kl||c.getAttribute('data-kl').indexOf(','+f.kl+',')>-1)
          &&(!term||c.getAttribute('data-s').indexOf(term)>-1);
     c.style.display=ok?'':'none';if(ok)n++;}
   if(cnt)cnt.textContent=n+(n===1?' Material':' Materialien');
   if(nores)nores.style.display=n?'none':'block';
 }
 var _t;
 if(q)q.addEventListener('input',function(e){var v=e.target.value.trim().toLowerCase();
   clearTimeout(_t);_t=setTimeout(function(){term=v;apply();},180);});
 [].forEach.call(document.querySelectorAll('.chip'),function(ch){
   ch.addEventListener('click',function(){
     var ty=ch.getAttribute('data-type'),val=ch.getAttribute('data-val');
     f[ty]=val;  // ty = 'fach' | 'kl'
     [].forEach.call(document.querySelectorAll('.chip[data-type="'+ty+'"]'),function(x){
       x.classList.toggle('on',x===ch);});
     apply();
   });
 });
 // Scroll-Reveal nur bei ueberschaubarer Menge (Performance bei tausenden Karten)
 if(cards.length<=400 && 'IntersectionObserver' in window){
   var io=new IntersectionObserver(function(es){es.forEach(function(e){
     if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target);}});},
     {rootMargin:'0px 0px -6% 0px'});
   cards.forEach(function(c,i){c.style.transitionDelay=(Math.min(i,10)*35)+'ms';io.observe(c);});
 } else {cards.forEach(function(c){c.classList.add('in');});}
 if(term)apply();
})();
</script>"""



FINDER_JS = """<script>
(function(){
 var q=document.getElementById('q'),grid=document.getElementById('grid'),
 cnt=document.getElementById('cnt'),nores=document.getElementById('nores'),
 more=document.getElementById('more');
 if(!grid)return;
 var SRC=grid.getAttribute('data-src'),PAGE=240;
 var all=null,view=null,shown=0,f={fach:'',kl:''},term='',loading=false,jsmode=false,
 BF=grid.getAttribute('data-bf')||'',BK=grid.getAttribute('data-bk')||'';
 var qm=location.search.match(/[?&]q=([^&]+)/);
 if(qm&&q){try{q.value=decodeURIComponent(qm[1].replace(/\\+/g,' '));term=q.value.trim().toLowerCase();}catch(e){}}
 function esc(t){return String(t).replace(/[&<>\"]/g,function(c){
   return {'&':'&amp;','<':'&lt;','>':'&gt;','\"':'&quot;'}[c];});}
 function card(m){
   var t=esc(m.title),img=m.cover?'<div class="card-img"><img loading="lazy" src="'+esc(m.cover)+'" alt="'+t+'"></div>'
        :'<div class="card-img"><div class="ph">'+t+'</div></div>';
   var ext=m.url.indexOf('http')===0?' target="_blank" rel="noopener"':'';
   return '<a class="card reveal in" href="'+esc(m.url)+'"'+ext+'>'+img+
          '<div class="card-body"><h3>'+t+'</h3>'+
          (m.meta?'<p class="card-meta">'+esc(m.meta)+'</p>':'')+'</div></a>';
 }
 function match(m){
   return (!BF||m.fach===BF)&&(!BK||(m.kl||[]).indexOf(+BK)>-1)
       &&(!f.fach||m.fach===f.fach)
       &&(!f.kl||(m.kl||[]).indexOf(+f.kl)>-1)
       &&(!term||(m.s||'').indexOf(term)>-1);
 }
 function render(reset){
   jsmode=true;
   if(reset){grid.innerHTML='';shown=0;view=all.filter(match);}
   var teil=view.slice(shown,shown+PAGE),h='';
   for(var i=0;i<teil.length;i++)h+=card(teil[i]);
   grid.insertAdjacentHTML('beforeend',h);shown+=teil.length;
   if(cnt)cnt.textContent=view.length+(view.length===1?' Material':' Materialien');
   if(nores)nores.style.display=view.length?'none':'block';
   if(more)more.style.display=shown<view.length?'':'none';
 }
 function load(cb){
   if(all){cb();return;}
   if(loading)return;loading=true;
   if(more)more.textContent='Wird geladen …';
   fetch(SRC).then(function(r){return r.json();}).then(function(d){
     all=d;loading=false;if(more)more.textContent='Mehr anzeigen';cb();
   }).catch(function(){loading=false;if(more)more.textContent='Mehr anzeigen';});
 }
 function apply(){load(function(){render(true);});}
 var _t;
 if(q)q.addEventListener('input',function(e){var v=e.target.value.trim().toLowerCase();
   clearTimeout(_t);_t=setTimeout(function(){term=v;apply();},200);});
 [].forEach.call(document.querySelectorAll('.chip[data-type]'),function(ch){
   ch.addEventListener('click',function(){
     var ty=ch.getAttribute('data-type');f[ty]=ch.getAttribute('data-val');
     [].forEach.call(document.querySelectorAll('.chip[data-type=\"'+ty+'\"]'),function(x){
       x.classList.toggle('on',x===ch);});
     apply();
   });
 });
 if(more)more.addEventListener('click',function(){load(function(){
   render(!jsmode);});});
 if(term)apply();
})();
</script>"""


FINDER_FIRST = 240
JUNK_TITLE = re.compile(r"^(unterrichtsmaterial|deckblatt\b.*|cover\b.*|material|arbeitsblatt)$", re.I)
EN_RE = re.compile(r"worksheet|cloze text|listening comprehension", re.I)
_KAT_CACHE = None


# 20.10.: neue Reihen. Rechenwelten = analoge Mathe-Rollenspiele Kl. 1-4 (Titel "<Welt> - Rollenspiel <Kompetenz>,
# 3-fach differenziert (Klasse N)"), Lesespaziergaenge Kl. 2-4 (Titel "Lesespaziergang: ...").
RW_RE = re.compile(r"(rechenwelt|rollenspiel\b(?!.*l(ü|ue)ckentext).*3-fach differenziert)", re.I)
# 26.10.: Bastelvorlagen mit Sachtext (Snice-Stil, Kl. 1-4), nur neue Reihe mit "3-fach differenziert"
BASTEL_RE = re.compile(r"bastel|klappkarte|faltkarte|pop-up-karte|ziehkarte|drehkarte|falten und schneiden|"
                       r"aus einem blatt|wackelbild", re.I)


def line_of(m):
    """Produktlinie: rechenwelt | lesespaziergang | lesespur | pt | lueckentext | sonst."""
    tt = m.get("title", "").lower()
    if "lesespaziergang" in tt:
        return "lesespaziergang"
    if RW_RE.search(m.get("title", "")):
        return "rechenwelt"
    if BASTEL_RE.search(tt) and "3-fach differenziert" in tt:
        return "basteln"
    t = (m.get("title", "") + " " + m.get("desc", "")[:80]).lower()
    if "lesespur" in t:
        return "lesespur"
    if "prüfungstraining" in t or "pruefungstraining" in t:
        return "pt"
    if "lückentext" in t or "lueckentext" in t or "wortspeicher" in t:
        return "lueckentext"
    return "sonst"


_FREE_TITLE_RE = re.compile(r"(?:[–\-]\s*(?:kostenlos|gratis)\b|\((?:gratis|kostenlos)\)|\bGRATIS-)", re.I)
_KL_RANGE_RE = re.compile(r"Klasse\s+(\d{1,2})\s*[–\-]\s*(\d{1,2})")


def _norm_free_grades(m):
    """09.11.: Titel ist fuehrend. 'kostenlos/GRATIS' im Titel -> Preis 0 (eduki liefert teils Standardpreis);
    'Klasse a-b' im Titel -> Klassenliste a..b (eduki erlaubt nur 2 Stufen), Schulart bei 1-10 'Alle Schularten'."""
    t = m.get("title", "")
    if _FREE_TITLE_RE.search(t) and not str(m.get("is_free")) in ("True", "true", "1"):
        m["is_free"] = True; m["price"] = 0
    r = _KL_RANGE_RE.search(t)
    if r:
        a, b = int(r.group(1)), int(r.group(2))
        if 1 <= a < b <= 10:
            m["grades"] = [f"{n}. Klasse" for n in range(a, b + 1)]
            if a <= 4 and b >= 5:
                m["school_types"] = ["Alle Schularten"] if (a, b) == (1, 10) else ["Grundschule", "Sek I Mittlere Schulform"]


def load_katalog():
    """Aktive Materialien, bereinigt (12.09.): Junk-Titel raus, Titel-Dubletten -> nur neueste ID,
    EN-Materialien markiert (m['en']) und Produktlinie (m['line'])."""
    global _KAT_CACHE
    if _KAT_CACHE is not None:
        return list(_KAT_CACHE)
    kp = os.path.join(OUT, "_katalog_live.json")
    if not os.path.exists(kp):
        return []
    kat = [m for m in json.load(open(kp, encoding="utf-8")) if m.get("active") and m.get("slug")]
    kat = [m for m in kat if not JUNK_TITLE.match(m.get("title", "").strip())]
    # 13.09.: Volltext-Beschreibungen (v1 materials API) einmischen, wenn vorhanden (_katalog_desc_pull.py)
    dp = os.path.join(OUT, "_katalog_desc.json")
    if os.path.exists(dp):
        full = json.load(open(dp, encoding="utf-8"))
        for m in kat:
            f = full.get(str(m["id"])) or {}
            txt = (f.get("description") or f.get("fullDescription") or "").strip()
            if len(txt) > len((m.get("desc") or "").strip()):
                m["desc_short"] = m.get("desc", "")
                m["desc"] = txt
    for m in kat:   # P1-UNESCAPE 27.10.: eduki liefert teils HTML-escaped Texte (&amp;) -> sonst &amp;amp; auf ~4.500 Seiten
        for _k in ("title", "desc", "desc_short"):
            if m.get(_k) and "&" in m[_k]:
                m[_k] = html.unescape(m[_k])
    for m in kat:
        _norm_free_grades(m)
    best = {}
    for m in kat:
        k = re.sub(r"\s+", " ", m["title"].strip().lower())
        if k not in best or int(m["id"]) > int(best[k]["id"]):
            best[k] = m
    kat = list(best.values())
    for m in kat:
        m["en"] = bool(EN_RE.search(m.get("title", "")))
        m["line"] = line_of(m)
    _KAT_CACHE = kat
    return list(kat)


def katalog_de():
    return [m for m in load_katalog() if not m["en"]]


LINE_ORDER = {"rechenwelt": 0, "lesespaziergang": 0, "basteln": 0, "lesespur": 0, "pt": 1, "lueckentext": 2, "sonst": 3}
LINE_META = {
    "basteln": ("Bastelvorlagen mit Sachtext", "bastelvorlagen.html",
                "Basteln und Lernen für Klasse 1–4: Bastelbogen mit Bauanleitung, dazu ein kurzer Sachtext mit Aufgaben – 3-fach differenziert, mit Lösungen."),
    "rechenwelt": ("Rechenwelten", "rechenwelten.html",
                   "Analoge Mathe-Rollenspiele für Klasse 1–4: Die Klasse spielt eine Welt nach und rechnet dabei – 3-fach differenziert, mit Lösungen."),
    "lesespaziergang": ("Lesespaziergänge", "lesespaziergaenge.html",
                        "Lesen in Bewegung für Klasse 2–4: zehn Bildkarten im Rundlauf, drei Lesestufen und ein Lösungswort zur Selbstkontrolle."),
    "lesespur": ("Lesespurgeschichten", "lesespurgeschichten.html",
                 "Differenzierte Lese-Abenteuer in drei Niveaustufen: Lageplan, Hörverstehen mit QR-Code, Rätselseite, Lösungswort."),
    "pt": ("Prüfungstraining", "pruefungstraining.html",
           "Kompakte Trainingspakete für Klasse 8–10: Zusammenfassung, Übungsaufgaben in Prüfungsform und Musterlösungen."),
    "lueckentext": ("Lückentexte mit Hörverstehen", "lueckentexte.html",
                    "Sachtext als Lückentext mit Wortspeicher, dazu Hörverstehen per QR-Code und Suchsel – mit Musterlösung, in Minuten einsetzbar."),
}


def nfmt(n):
    return f"{n:,}".replace(",", ".")


def sort_mats(mats):
    """Cover zuerst, dann Produktlinie (Lesespur > PT > Lueckentext), dann neueste zuerst."""
    return sorted(mats, key=lambda x: (0 if x.get("cover") else 1, LINE_ORDER.get(x.get("line"), 3), -int(x["id"])))


def chips_html(mats, with_fach=True, with_kl=True):
    fach_c = collections.Counter(m["fach"] for m in mats if m.get("fach"))
    kl_c = collections.Counter()
    for m in mats:
        for n in grade_nums(m.get("grades")):
            kl_c[n] += 1
    rows = ""
    if with_fach and len(fach_c) > 1:
        s = '<button class="chip on" data-type="fach" data-val="">Alle</button>'
        for val, n in sorted(fach_c.items(), key=lambda x: -x[1]):
            s += (f'<button class="chip" data-type="fach" data-val="{html.escape(val, quote=True)}">'
                  f'{html.escape(val)}<span class="n">{n}</span></button>')
        rows += f'<div class="row"><span class="flabel">Fach</span>{s}</div>'
    if with_kl and len(kl_c) > 1:
        s = '<button class="chip on" data-type="kl" data-val="">Alle</button>'
        for n in sorted(kl_c):
            s += f'<button class="chip" data-type="kl" data-val="{n}">{n}. Kl.<span class="n">{kl_c[n]}</span></button>'
        rows += f'<div class="row"><span class="flabel">Klasse</span>{s}</div>'
    return f'<div class="filters">{rows}</div>' if rows else ""


SEARCH_BOX = """<div class="searchwrap">
<svg viewBox="0 0 24 24" fill="none" stroke-width="2" stroke-linecap="round"><circle cx="11" cy="11" r="7"></circle><path d="M21 21l-4.3-4.3"></path></svg>
<input id="q" type="search" placeholder="Suchen: z. B. Ägypten, Vulkan, Photosynthese …" autocomplete="off" aria-label="Materialien durchsuchen">
</div>"""



def editorial_block(sections, faq=None):
    """Redaktioneller Seitenteil: h2-Struktur + optionaler FAQ-Bereich (Markup; LD separat)."""
    h = '<section class="editorial">'
    for titel, absaetze in sections:
        h += f"<h2>{html.escape(titel)}</h2>" + "".join(
            a if a.lstrip().startswith("<") else f"<p>{a}</p>" for a in absaetze)
    if faq:
        h += "<h2>Häufige Fragen</h2>"
        h += "".join(f"<details><summary>{html.escape(q)}</summary><p>{html.escape(a)}</p></details>"
                     for q, a in faq)
    return h + "</section>"


def faq_ld_of(faq):
    return {"@context": "https://schema.org", "@type": "FAQPage",
            "mainEntity": [{"@type": "Question", "name": q,
                            "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}


def grid_page(slug, title, h1, desc, intro, mats, crumbs, with_fach=True, with_kl=True, links_html="",
              itemlist_name=None, body_extra="", editorial="", faq=None, finder=False, sort=True, base_fach="", base_kl="",
              static_max=0):
    """SEO-Landingpage mit Suche + Filter-Chips + Karten-Grid (Direktlinks zu eduki)."""
    mats = sort_mats(mats) if sort else list(mats)
    url = f"{SITE}/{slug}.html"
    n = len(mats)
    # SEO 01.11.: klasse-6.html war 3,7 MB (alle Karten statisch); Googlebot liest nur die ersten 2 MB HTML.
    # Ab 400 Karten: erste 240 statisch, Rest per Finder-JS aus search-index.json (vorgefiltert auf Fach/Klasse).
    # 15.11. Hub-Seiten: static_max > 0 -> nur so viele Karten statisch (Linkmenge je Seite), der Rest per Finder
    # (Mehr anzeigen / Suche / Chips) aus search-index.json, vorgefiltert auf Fach/Klasse.
    base_attr = ""
    if not finder and (base_fach or base_kl) and (n > 400 or (static_max and n > static_max)):
        finder = True
        base_attr = f' data-bf="{html.escape(base_fach)}" data-bk="{base_kl}"'
    first = static_max if (finder and static_max) else FINDER_FIRST
    lds = [breadcrumb_ld([("Start", SITE + "/")] + crumbs + [(h1, url)])]
    if itemlist_name:
        lds.append(itemlist_ld(itemlist_name, mats))
    if faq:
        lds.append(faq_ld_of(faq))
    grid_attr = (' data-src="search-index.json"' + base_attr) if finder else ""
    more_btn = ('<p class="btnrow"><button class="btn ghost" id="more" type="button">Mehr anzeigen</button></p>'
                if finder and n > first else "")
    out = head(title, desc, url, mats[0].get("cover", "") if mats else "", extra_ld=lds)
    out += f"""<section class="hero small">
<nav class="crumbs" aria-label="Navigationspfad"><a href="index.html">Start</a>{"".join(f' › <a href="{u.replace(SITE + "/", "")}">{html.escape(nm)}</a>' for nm, u in crumbs)} › <span>{html.escape(h1)}</span></nav>
<h1>{html.escape(h1)}</h1>
<p class="sub">{html.escape(intro)}</p>
{SEARCH_BOX}
<p class="count"><span id="cnt">{nfmt(n)} Materialien</span> · Klick führt direkt zu eduki</p>
</section>
{links_html}
{chips_html(mats, with_fach, with_kl)}
<main>
{body_extra}
<div class="grid" id="grid"{grid_attr}>
{chr(10).join(cat_card_html(m) for m in (mats[:first] if finder else mats))}
</div>
{more_btn}
<p class="noresults" id="nores">Keine Materialien gefunden – versuch einen anderen Suchbegriff oder Filter.</p>
{editorial}
</main>
{FINDER_JS if finder else INDEX_JS}
""" + foot()
    open(os.path.join(OUT, slug + ".html"), "w", encoding="utf-8").write(out)
    EXTRA_URLS.append(url)
    return n


def render_finder():
    """Voll-Finder (alle deutschen Materialien) = materialien.html; Suche per ?q= verlinkbar."""
    mats = katalog_de()
    n = grid_page("materialien", "Alle Unterrichtsmaterialien durchsuchen",
                  "Alle Materialien",
                  f"{nfmt(len(mats))} Arbeitsblätter, Lesespurgeschichten, Prüfungstrainings und Lückentexte mit Lösungen – "
                  "durchsuchbar nach Thema, Fach und Klasse. Jeder Klick führt direkt zum Material auf eduki.",
                  "Such dein Thema oder filtere nach Fach und Klasse – alle Materialien sind sofort einsetzbar und enthalten Lösungen.",
                  mats, [], finder=True)
    open(os.path.join(OUT, "search-index.json"), "w", encoding="utf-8").write(
        json.dumps([idx_entry(m) for m in sort_mats(mats)], ensure_ascii=False))
    return n


def idx_entry(m):
    """Eintrag für search-index.json und die Teil-Indizes der Hub-Seiten (gleiches Format für den Finder)."""
    return {"id": m["id"], "title": m["title"], "fach": m.get("fach", ""),
            "kl": grade_nums(m.get("grades")), "cover": img_src(m),
            "meta": " · ".join(x for x in (m.get("fach", ""), klasse_label(m.get("grades"))) if x),
            "s": " ".join([m["title"], m.get("fach", ""), klasse_label(m.get("grades")),
                           (m.get("desc") or "")[:120]]).lower(),
            "url": (MAT_PAGES[m["id"]] if m["id"] in MAT_PAGES
                    else f'{EDUKI_MAT}/{m["id"]}/{m.get("slug","")}')}


def fach_slug(f):
    return "fach-" + slugify(f)


HUB_STATIC_MAX = 30   # 15.11.: statische Materialkarten je Fach-/Klassen-/Saison-Hub, Rest per Finder (Linkmenge)


def pl_m(n):
    """'1 Material' / '24 Materialien'."""
    return hub_texte.pl(n, "Material", "Materialien", nfmt)


def _bsp_titel(v, k=4):
    """Beispieltitel (Kerntitel vor dem ersten ' – ') für Rückfalltexte."""
    r, seen = [], set()
    for m in sort_mats(v):
        t = re.split(r"\s[–-]\s", html.unescape(m["title"]))[0].strip()
        if t and t.lower() not in seen:
            seen.add(t.lower()); r.append(t)
        if len(r) >= k:
            break
    return r


def render_fach_pages(min_n=10):
    mats = katalog_de()
    by = collections.defaultdict(list)
    for m in mats:
        if m.get("fach"):
            by[m["fach"]].append(m)
    faecher = [(f, v) for f, v in by.items() if len(v) >= min_n]
    for f, v in faecher:
        lines = collections.Counter(m["line"] for m in v)
        slug = fach_slug(f)
        teile = hub_texte.lines_text(lines, fmt=nfmt)
        what = ", ".join(teile) if teile else pl_m(len(v))
        t = hub_texte.get(slug, len(v), nfmt)
        if t:
            desc, intro, secs, faq = t["desc"], t["intro"], t["sections"], t["faq"]
        else:
            fb = hub_texte.fallback(f, hub_texte.fach_fuer(f), _bsp_titel(v), len(v), teile, nfmt)
            desc = (f"{what} {hub_texte.fach_fuer(f)}: sofort einsetzbar, differenziert, mit Musterlösungen – "
                    "nach Klasse filterbar, lehrplanorientiert für alle Bundesländer und Schularten.")
            intro = (f"Fertige Materialien {hub_texte.fach_fuer(f)}: {what}. Filtere nach Klasse oder such ein Thema – "
                     "jedes Material ist kopierfertig und enthält Lösungen.")
            secs, faq = fb["sections"], None
        grid_page(slug, f"Unterrichtsmaterial {f} – Arbeitsblätter mit Lösungen",
                  f"Unterrichtsmaterial {f}", desc, intro,
                  v, [("Alle Materialien", SITE + "/materialien.html")], with_fach=False,
                  links_html=fk_links_fuer_fach(f), editorial=editorial_block(secs, faq), faq=faq,
                  itemlist_name=f"Unterrichtsmaterial {f}", base_fach=f, static_max=HUB_STATIC_MAX)
    return sorted(faecher, key=lambda x: -len(x[1]))



FK_MIN = 8        # weniger Material -> keine eigene Seite (kein Thin Content)
FK_MAX_CARDS = 120  # Ladezeit: Rest über den Finder


def fk_slug(fach, n):
    return f"arbeitsblaetter-{slugify(fach)}-klasse-{n}"



_FK_CACHE = None


def _lp(fn, *a):
    """10.11.: Lehrplan-Themenseiten (lehrplan_seiten.py) - Verlinkung aus Hubs, Startseite und Material-Detailseiten."""
    import lehrplan_seiten
    return getattr(lehrplan_seiten, fn)(*a)


def fk_kombis():
    """{(Fach, Klasse): [Materialien]} für alle Kombinationen mit genug Material – von Fach-, Klassen-
    und Kombiseiten gemeinsam genutzt, damit alle dieselbe Verlinkung zeigen."""
    global _FK_CACHE
    if _FK_CACHE is not None:
        return _FK_CACHE
    by = collections.defaultdict(list)
    for m in katalog_de():
        f = m.get("fach")
        if not f:
            continue
        for n in grade_nums(as_list(m.get("grades"))):
            if 1 <= n <= 13:
                by[(f, n)].append(m)
    _FK_CACHE = {k: v for k, v in by.items() if len(v) >= FK_MIN}
    return _FK_CACHE


def fk_links_fuer_fach(f):
    ks = sorted(n for (ff, n) in fk_kombis() if ff == f)
    if not ks:
        return pk_links_fuer_fach(f) + _lp("links_fach", f)
    lk = " · ".join(f'<a href="{fk_slug(f, n)}.html">Klasse {n}</a>' for n in ks)
    return f'<p class="more"><strong>Direkt zur Jahrgangsstufe:</strong> {lk}</p>' + pk_links_fuer_fach(f) + _lp("links_fach", f)


def fk_links_fuer_klasse(n):
    fs = sorted(f for (f, nn) in fk_kombis() if nn == n)
    if not fs:
        return pk_links_fuer_klasse(n)
    lk = " · ".join(f'<a href="{fk_slug(f, n)}.html">{html.escape(f)}</a>' for f in fs)
    return f'<p class="more"><strong>Direkt zum Fach in Klasse {n}:</strong> {lk}</p>' + pk_links_fuer_klasse(n)

def render_fachklasse_pages():
    """Fach × Klasse: die Kombination, nach der Lehrkräfte tatsächlich suchen."""
    kombis = sorted(fk_kombis().items(), key=lambda x: (x[0][0], x[0][1]))
    vorhanden = {k for k, _ in kombis}
    for (f, n), v in kombis:
        v = sort_mats(v)
        gesamt = len(v)
        gezeigt = v[:FK_MAX_CARDS]
        lines = collections.Counter(m["line"] for m in v)
        parts = []
        def pl(k, one, many): return f"{k} {one if k == 1 else many}"
        if lines.get("lesespur"): parts.append(pl(lines["lesespur"], "Lesespurgeschichte", "Lesespurgeschichten"))
        if lines.get("pt"): parts.append(pl(lines["pt"], "Prüfungstraining", "Prüfungstrainings"))
        if lines.get("lueckentext"): parts.append(pl(lines["lueckentext"], "Lückentext mit Hörverstehen", "Lückentexte mit Hörverstehen"))
        what = ", ".join(parts) if parts else pl_m(gesamt)
        # interne Verlinkung: Nachbarklassen im selben Fach + Fachseite + Klassenseite
        nachbarn = [f'<a href="{fk_slug(f, k)}.html">Klasse {k}</a>' for k in range(1, 14)
                    if (f, k) in vorhanden and k != n]
        links = (f'<p class="more"><a href="{fach_slug(f)}.html">Alle Materialien {html.escape(f)}</a> · '
                 f'<a href="klasse-{n}.html">Alle Fächer Klasse {n}</a>'
                 + (" · " + " · ".join(nachbarn) if nachbarn else "") + "</p>")
        links += _lp("links_fk", f, n)
        rest = ""
        if gesamt > FK_MAX_CARDS:
            rest = (f'<p class="more">Hier sind die {FK_MAX_CARDS} neuesten von {nfmt(gesamt)} Materialien. '
                    f'<a href="materialien.html?q={html.escape(f)}">Alle im Material-Finder ansehen</a></p>')
        grid_page(fk_slug(f, n),
                  f"Arbeitsblätter {f} Klasse {n} – mit Lösungen, sofort einsetzbar",
                  f"Arbeitsblätter {f} Klasse {n}",
                  f"{what} für {f} in Klasse {n}: kopierfertig, differenziert und mit Musterlösungen – "
                  f"lehrplanorientiert für alle Bundesländer und Schularten.",
                  f"Fertige Arbeitsblätter für {f} in Klasse {n}: {what}. Jedes Material ist kopierfertig, "
                  "enthält Lösungen und lässt sich ohne Vorbereitung einsetzen.",
                  gezeigt, [("Alle Materialien", SITE + "/materialien.html"),
                            (f, SITE + f"/{fach_slug(f)}.html")],
                  with_fach=False, with_kl=False, links_html=links,
                  itemlist_name=f"Arbeitsblätter {f} Klasse {n}", body_extra=rest)
    return kombis

def render_klasse_pages():
    mats = katalog_de()
    by = collections.defaultdict(list)
    for m in mats:
        for n in grade_nums(m.get("grades")):
            by[n].append(m)
    ks = sorted(n for n in by if len(by[n]) >= 10)
    for n in ks:
        v = by[n]
        stufe = "Grundschule" if n <= 4 else ("Sekundarstufe I" if n <= 10 else "Sekundarstufe II")
        slug = f"klasse-{n}"
        lines = collections.Counter(m["line"] for m in v)
        teile = hub_texte.lines_text(lines, fmt=nfmt)
        t = hub_texte.get(slug, len(v), nfmt)
        if t:
            desc, intro, secs, faq = t["desc"], t["intro"], t["sections"], t["faq"]
        else:
            fb = hub_texte.fallback(f"Klasse {n}", f"für die {n}. Klasse", _bsp_titel(v), len(v), teile, nfmt)
            desc = (f"{nfmt(len(v))} Materialien für die {n}. Klasse ({stufe}): Arbeitsblätter, Lesespurgeschichten, "
                    "Lückentexte mit Hörverstehen und Prüfungstraining – alle Fächer, mit Lösungen, sofort einsetzbar.")
            intro = (f"Alles für die {n}. Jahrgangsstufe ({stufe}), sprachlich und inhaltlich auf das Alter abgestimmt. "
                     "Filtere nach Fach oder such dein Thema.")
            secs, faq = fb["sections"], None
        grid_page(slug, f"Arbeitsblätter Klasse {n} – Unterrichtsmaterial mit Lösungen",
                  f"Unterrichtsmaterial Klasse {n}", desc, intro,
                  v, [("Alle Materialien", SITE + "/materialien.html")], with_kl=False,
                  links_html=fk_links_fuer_klasse(n), editorial=editorial_block(secs, faq), faq=faq,
                  itemlist_name=f"Unterrichtsmaterial Klasse {n}", base_kl=n, static_max=HUB_STATIC_MAX)
    return [(n, len(by[n])) for n in ks]



LS_SECTIONS = [
    ("Was ist eine Lesespurgeschichte?", [
        "Eine Lesespurgeschichte ist ein Leseweg durch eine zusammenhängende Geschichte. Die Klasse liest einen "
        "kurzen Abschnitt, löst dazu eine Aufgabe und entscheidet anhand des Ergebnisses, welche Station als "
        "Nächstes an der Reihe ist. So entsteht eine Spur aus Stationen, die nur dann aufgeht, wenn wirklich "
        "verstanden wurde, was im Text steht.",
        "Genau das macht die Form für sinnentnehmendes Lesen so wertvoll: Wer einen Abschnitt nur überfliegt, "
        "landet in einer Sackgasse und merkt das sofort selbst. Die Rückmeldung kommt aus dem Material und nicht "
        "erst aus der Korrektur.",
    ]),
    ("So läuft eine Stunde damit ab", [
        "Zum Einstieg bekommt jedes Kind den Lageplan und die Stationsblätter. Nach einer kurzen Orientierung "
        "arbeiten alle selbstständig; für den Durchgang reichen erfahrungsgemäß 20 bis 30 Minuten. Die gesammelten "
        "Buchstaben ergeben am Ende ein Lösungswort, das die Kontrolle in wenigen Sekunden erledigt.",
        "Wer früher fertig ist, arbeitet an der Rätselseite weiter. Damit bleibt die Stunde ohne Leerlauf, auch wenn "
        "das Lesetempo in der Klasse weit auseinandergeht.",
    ]),
    ("Drei Niveaustufen für dieselbe Klasse", [
        "Jede Geschichte liegt in drei Fassungen vor. Sie unterscheiden sich in Textlänge, Satzbau und Anspruch der "
        "Aufgaben. Handlung, Stationen und Lösungswort bleiben identisch. Deshalb können alle drei Stufen "
        "gleichzeitig in einer Klasse laufen, ohne dass auffällt, wer welche Fassung bearbeitet.",
        "Für die Auswertung heißt das: eine Besprechung für alle, ein Lösungsblatt für alle. Die Differenzierung "
        "kostet keine zusätzliche Unterrichtszeit.",
    ]),
    ("Was in jedem Material enthalten ist", [
        "<ul><li>Lageplan der Stationen als Übersicht</li>"
        "<li>Stationstexte mit Aufgaben in drei Niveaustufen</li>"
        "<li>Hörfassung des Textes über einen QR-Code</li>"
        "<li>Rätselseite für schnelle Leserinnen und Leser</li>"
        "<li>Lösungsblatt mit Lösungswort</li>"
        "<li>Ausmalbild zum Thema</li>"
        "<li>das komplette Paket zusätzlich in Schwarz-Weiß zum Kopieren</li></ul>",
    ]),
]
LS_FAQ = [
    ("Für welche Klassenstufen eignen sich Lesespurgeschichten?",
     "Die Form funktioniert von der Grundschule bis in die Sekundarstufe. Entscheidend ist nicht das Alter, sondern "
     "die Passung von Textlänge und Aufgabenanspruch. Dafür gibt es die drei Niveaustufen; auf dieser Seite lässt "
     "sich zusätzlich nach Jahrgangsstufe filtern."),
    ("Wie viel Zeit muss ich einplanen?",
     "Für einen vollständigen Durchgang reichen in der Regel 20 bis 30 Minuten. Mit Einstieg, Besprechung und "
     "Rätselseite füllt eine Lesespurgeschichte eine Unterrichtsstunde gut aus."),
    ("Wie kontrollieren die Kinder ihre Ergebnisse?",
     "An jeder Station wird ein Buchstabe gesammelt. Nur ein durchgängig richtiger Weg ergibt am Ende ein sinnvolles "
     "Lösungswort. Ein Lösungsblatt für die Lehrkraft liegt jedem Material bei."),
    ("Brauche ich Technik für das Hörverstehen?",
     "Der QR-Code führt direkt zu einer Audiodatei, eine App ist nicht nötig. Die Hörfassung lässt sich ebenso gut "
     "über die Lautsprecher im Klassenzimmer abspielen, wenn keine Geräte zur Verfügung stehen."),
    ("Kann ich die Materialien schwarz-weiß kopieren?",
     "Ja. Jedes Paket enthält zusätzlich eine vollständige Schwarz-Weiß-Fassung, die auf dem Kopierer sauber "
     "herauskommt."),
    ("Eignen sich Lesespurgeschichten für Vertretungsstunden?",
     "Sie sind dafür besonders geeignet: Sie kommen ohne Vorbereitung aus, erklären sich selbst und die Kontrolle "
     "läuft über das Lösungswort."),
]
PT_SECTIONS = [
    ("Was ein Prüfungstraining enthält", [
        "Jedes Paket bündelt ein Lehrplanthema in drei Teilen: eine kompakte Zusammenfassung der Inhalte, "
        "Übungsaufgaben im Format der Abschlussprüfung und ausführliche Musterlösungen. Die Aufgabenstellungen "
        "greifen die Operatoren auf, die in Prüfungen tatsächlich verwendet werden.",
        "Die Zusammenfassung ist bewusst knapp gehalten. Sie ersetzt kein Schulbuch, sondern gibt der Klasse das "
        "Gerüst, an dem sie beim Wiederholen entlanggeht.",
    ]),
    ("Wie du damit arbeitest", [
        "Bewährt hat sich der Dreischritt: Zusammenfassung lesen lassen, Aufgaben in Einzelarbeit bearbeiten, "
        "anschließend mit der Musterlösung vergleichen. Weil die Lösungen den Weg und die Begründung zeigen, können "
        "Schülerinnen und Schüler ihre Fehler selbst einordnen.",
        "Für die Wochen vor einer Prüfung lässt sich jedes Paket auch als Hausaufgabenpaket ausgeben.",
    ]),
]
PT_FAQ = [
    ("Für welche Jahrgangsstufen sind die Trainings gedacht?",
     "Der Schwerpunkt liegt auf den Klassen 8 bis 10, also auf der Vorbereitung von Schulaufgaben, Klassenarbeiten "
     "und Abschlussprüfungen."),
    ("Sind Lösungen enthalten?",
     "Ja, zu jeder Aufgabe gibt es eine ausführliche Musterlösung mit Lösungsweg."),
    ("Passen die Materialien zum Lehrplan meines Bundeslandes?",
     "Die Themen orientieren sich an Inhalten, die in allen Bundesländern zum Kernbereich gehören. Formulierungen "
     "und Aufgabenformate sind bewusst bundeslandneutral gehalten."),
]
LT_SECTIONS = [
    ("Aufbau eines Lückentextes mit Wortspeicher", [
        "Im Zentrum steht ein kindgerechter Sachtext, aus dem die Fachbegriffe entfernt wurden. Der Wortspeicher "
        "listet die fehlenden Wörter auf, sodass es um Verstehen geht und nicht um Raten. Ein Suchsel greift "
        "dieselben Begriffe noch einmal auf und festigt die Schreibweise.",
        "Über einen QR-Code lässt sich der Text zusätzlich anhören. Das hilft schwächeren Leserinnen und Lesern und "
        "schafft nebenbei eine Übung im Hörverstehen.",
    ]),
    ("Einsatz im Unterricht", [
        "Die Blätter sind für Stationenarbeit, Wochenplan und Vertretungsstunden gedacht. Weil jedes Blatt eine "
        "Lösung mitbringt, lässt es sich auch ohne Einführung austeilen.",
        "In Klassen mit unterschiedlichem Sprachstand hat sich bewährt, zuerst die Hörfassung anzubieten und den "
        "Lückentext danach ausfüllen zu lassen.",
    ]),
]
LT_FAQ = [
    ("Ist der Wortspeicher immer dabei?",
     "Ja. Alle fehlenden Wörter stehen im Wortspeicher, damit der Schwerpunkt auf dem Textverständnis liegt."),
    ("Gibt es zu jedem Blatt eine Lösung?",
     "Ja, jedes Material enthält eine Musterlösung."),
    ("Wie funktioniert das Hörverstehen?",
     "Der QR-Code auf dem Blatt führt direkt zur Audiofassung des Sachtextes. Eine zusätzliche App wird nicht "
     "benötigt."),
]


def write_redirect(slug, ziel):
    """Ehemalige Seite ersetzen, ohne 404: noindex + canonical + Sofort-Weiterleitung."""
    out = (f'<!doctype html>\n<html lang="de"><head><meta charset="utf-8">'
           f'<meta name="viewport" content="width=device-width, initial-scale=1">'
           f'<title>Weiterleitung · {SITE_NAME}</title><meta name="robots" content="noindex,follow">'
           f'<link rel="canonical" href="{SITE}/{ziel}"><meta http-equiv="refresh" content="0; url={ziel}">'
           f'<style>body{{font:16px/1.5 system-ui,sans-serif;background:#fbfbfd;color:#1d1d1f;padding:40px 16px}}</style>'
           f'</head><body><p>Diese Seite wurde verschoben. Weiter zu <a href="{ziel}">allen Materialien</a>.</p>'
           f'<script>location.replace("{ziel}");</script></body></html>')
    open(os.path.join(OUT, slug + ".html"), "w", encoding="utf-8").write(out)


def render_line_pages():
    mats = katalog_de()
    pt = [m for m in mats if m["line"] == "pt"]
    lt = [m for m in mats if m["line"] == "lueckentext"]
    gratis = [m for m in load_katalog() if m.get("is_free")]
    en = [m for m in load_katalog() if m["en"]]
    grid_page("pruefungstraining", "Prüfungstraining Klasse 8–10 – Zusammenfassung, Aufgaben, Lösungen",
              "Prüfungstraining",
              f"{len(pt)} Prüfungstrainings für Klasse 8 bis 10: kompakte Zusammenfassung, Übungsaufgaben in Prüfungsform "
              "und Musterlösungen – Biologie, Chemie, Physik, Geschichte, Erdkunde, Politik und mehr.",
              "Jedes Paket bündelt das Wesentliche eines Lehrplanthemas: Zusammenfassung, Aufgaben in Prüfungsform, "
              "Lösungen. Ideal zur Vorbereitung auf Schulaufgaben, Klassenarbeiten und Abschlussprüfungen.",
              pt, [], itemlist_name="Prüfungstraining", links_html=pt_sub_links(pt),
              editorial=editorial_block(PT_SECTIONS, PT_FAQ), faq=PT_FAQ)
    render_pt_sub_pages(pt)   # SEO 02.11.: Prüfungsvorbereitung je Klasse/Fach
    grid_page("lueckentexte", "Lückentexte mit Wortspeicher, Hörverstehen und Suchsel",
              "Lückentexte mit Hörverstehen",
              f"{nfmt(len(lt))} Lückentexte mit Wortspeicher, Hörverstehen per QR-Code und Suchsel – mit Musterlösung, "
              "für alle Fächer und Klassen. Sachtexte kindgerecht, sofort einsetzbar.",
              "Ein Sachtext als Lückentext mit Wortspeicher, dazu die Hörversion per QR-Code und ein Suchsel zur Festigung – "
              "jedes Blatt mit Lösung. Perfekt für Vertretungsstunden, Stationenarbeit und Differenzierung.",
              lt, [], finder=True, itemlist_name="Lückentexte mit Hörverstehen",
              editorial=editorial_block(LT_SECTIONS, LT_FAQ), faq=LT_FAQ)
    write_redirect("gratis", "kostenlos.html")   # 20.10.: keine Freebies mehr -> neutrale Weiterleitung, nicht in Sitemap
    if en:
        grid_page("english-worksheets", "English Worksheets – cloze text, listening comprehension, word search",
                  "English Worksheets",
                  f"{len(en)} English worksheets: cloze text with word bank, listening comprehension via QR code and word "
                  "search – with answer key. Ready to use for English lessons and CLIL.",
                  "Ready-to-use worksheets for English lessons: cloze text, listening comprehension and word search, each with answer key.",
                  en, [], with_fach=False, itemlist_name="English Worksheets")
    return len(pt), len(lt), len(gratis), len(en)


# ---------------------------------------------------------------- SEO 02.11.: neue Linien-Hubs
PT_SUB_MIN = 8


def pt_sub_pages(pt):
    """Pruefungstraining je Klasse (>= 8) und je Fach (>= 10): 'Prüfungsvorbereitung Biologie', 'Prüfungstraining Klasse 9'."""
    by_kl = collections.defaultdict(list); by_f = collections.defaultdict(list)
    for m in pt:
        for n in grade_nums(as_list(m.get("grades"))):
            by_kl[n].append(m)
        if m.get("fach"):
            by_f[m["fach"]].append(m)
    kl = sorted(n for n, v in by_kl.items() if len(v) >= PT_SUB_MIN)
    fa = sorted((f for f, v in by_f.items() if len(v) >= 10), key=lambda f: -len(by_f[f]))
    return kl, fa, by_kl, by_f


def render_pt_sub_pages(pt):
    kl, fa, by_kl, by_f = pt_sub_pages(pt)
    crumbs = [("Prüfungstraining", SITE + "/pruefungstraining.html")]
    for n in kl:
        v = by_kl[n]; fs = sorted({m.get("fach") for m in v if m.get("fach")})
        grid_page(f"pruefungstraining-klasse-{n}", f"Prüfungstraining Klasse {n} – Prüfungsvorbereitung mit Lösungen (PDF)",
                  f"Prüfungstraining Klasse {n}",
                  f"{hub_texte.pl(len(v), 'Prüfungstraining', 'Prüfungstrainings')} für Klasse {n}: Zusammenfassung, Übungsaufgaben in Prüfungsform und Musterlösungen – "
                  f"{', '.join(fs[:6])}.",
                  f"Gezielte Prüfungsvorbereitung für die {n}. Klasse: Jedes Paket fasst ein Lehrplanthema kompakt zusammen, "
                  f"übt es mit Aufgaben im Stil von Schulaufgabe, Klassenarbeit und Abschlussprüfung und liefert die Lösungen mit. "
                  f"Fächer: {', '.join(fs)}.",
                  v, crumbs, with_kl=False, itemlist_name=f"Prüfungstraining Klasse {n}")
    for f in fa:
        v = by_f[f]; ns = sorted({n for m in v for n in grade_nums(as_list(m.get("grades")))})
        kls = f"Klasse {ns[0]}–{ns[-1]}" if len(ns) > 1 else (f"Klasse {ns[0]}" if ns else "")
        beisp = ", ".join(re.split(r" – ", m["title"])[0] for m in sort_mats(v)[:4])
        grid_page(f"pruefungsvorbereitung-{slugify(f)}", f"Prüfungsvorbereitung {f} {kls} – Prüfungstraining mit Lösungen",
                  f"Prüfungsvorbereitung {f}",
                  f"{hub_texte.pl(len(v), 'Prüfungstraining', 'Prüfungstrainings')} {f} ({kls}): Zusammenfassung, Aufgaben in Prüfungsform, Musterlösungen – z. B. {beisp}.",
                  f"Alle Prüfungstrainings für {f} an einem Ort – {kls}. Themen u. a.: {beisp}. Jedes Paket ist kopierfertig "
                  "und enthält ausführliche Lösungen zur Selbstkontrolle.",
                  v, crumbs, with_fach=False, itemlist_name=f"Prüfungsvorbereitung {f}")
    return kl, fa


def pt_sub_links(pt):
    kl, fa, _, _ = pt_sub_pages(pt)
    if not kl and not fa:
        return ""
    a = " · ".join(f'<a href="pruefungstraining-klasse-{n}.html">Klasse {n}</a>' for n in kl)
    b = " · ".join(f'<a href="pruefungsvorbereitung-{slugify(f)}.html">{html.escape(f)}</a>' for f in fa)
    return (f'<p class="more"><strong>Nach Klasse:</strong> {a}</p>' if a else "") + \
           (f'<p class="more"><strong>Nach Fach:</strong> {b}</p>' if b else "")


# Berufsschule (Lernpakete aus Skripte/_berufsschule_serie.py) + Lernvideos (YouTube, yt.json)
BS_ROOT = r"C:\Claude-Arbeitsblätter\Berufsschule"
BS_MIN_HUB = 3       # erst ab 3 live gegangenen Lernpaketen eine Berufsschul-Seite (kein Thin Content)
LV_MIN_HUB = 3       # erst ab 3 veroeffentlichten Lernvideos eine Lernvideo-Seite
_LP = None


def lernpakete():
    """Live-Lernpakete: spec.json + (eduki_meta.json mit eduki_id und/oder yt.json mit url)."""
    global _LP
    if _LP is not None:
        return _LP
    _LP = []
    for sp in glob.glob(os.path.join(BS_ROOT, "*", "*", "spec.json")):
        d = os.path.dirname(sp)
        try:
            S = json.load(open(sp, encoding="utf-8"))
        except Exception:
            continue
        def _j(n):
            try:
                return json.load(open(os.path.join(d, n), encoding="utf-8"))
            except Exception:
                return {}
        em, yt, ym = _j("eduki_meta.json"), _j("yt.json"), _j("yt_meta.json")
        eid = str(em.get("eduki_id") or "")
        if not eid and not yt.get("url"):
            continue
        _LP.append({"spec": S, "eduki_id": eid, "eduki_url": f"{EDUKI_MAT}/{eid}" if eid else "",
                    "yt_id": yt.get("id") or "", "yt_url": yt.get("url") or "",
                    "yt_titel": ym.get("titel") or yt.get("titel") or S.get("thema", ""),
                    "yt_desc": ym.get("beschreibung") or "", "datum": datetime.date.fromtimestamp(
                        os.path.getmtime(os.path.join(d, "yt.json" if yt else "eduki_meta.json"))).isoformat()})
    return _LP


def _lp_card(e):
    S = e["spec"]
    lf = f'Lernfeld {S.get("lernfeld_nr")}: {S.get("lernfeld_titel", "")}' if S.get("lernfeld_nr") else ""
    links = []
    if e["eduki_url"]:
        links.append(f'<a class="btn" href="{html.escape(e["eduki_url"])}" target="_blank" rel="noopener">Lernpaket auf eduki</a>')
    if e["yt_url"]:
        links.append(f'<a class="more" href="{html.escape(e["yt_url"])}" target="_blank" rel="noopener">Erklärvideo ansehen</a>')
    return (f'<article class="tile"><h3>{html.escape(S.get("thema", ""))}</h3>'
            f'<p class="card-meta">{html.escape(S.get("beruf_kurz") or S.get("beruf", ""))}{" · " + html.escape(lf) if lf else ""}'
            f'{" · " + html.escape(S.get("jahrgang", "")) if S.get("jahrgang") else ""}</p>'
            f'<p class="btnrow">{" ".join(links)}</p></article>')


# ---------------------------------------------------------------- 19.11.2026: Materialpakete (Paketordner -> Uebersicht, Fach-/Klassenseiten)
PK_ROOT = r"C:\Claude-Arbeitsblätter\Materialpakete"
PK_MIN_SUB = 2
_PK = None


def paket_liste():
    """Live-Materialpakete (eduki_meta.json mit eduki_id und status 'live'), als katalogartige Dicts. Deckblatt -> thumbs/<id>-<hash>.webp."""
    global _PK, _THUMBS
    if _PK is not None:
        return _PK
    _PK = []
    try:
        from PIL import Image
    except Exception:
        Image = None
    os.makedirs(THUMB_DIR, exist_ok=True)
    for mp in sorted(glob.glob(os.path.join(PK_ROOT, "*", "eduki_meta.json"))):
        d = os.path.dirname(mp)
        try:
            em = json.load(open(mp, encoding="utf-8"))
        except Exception:
            continue
        eid = str(em.get("eduki_id") or "")
        if not eid or not str(em.get("status", "")).startswith("live"):
            continue
        dk = em.get("deckblatt") or {}
        png = os.path.join(d, dk.get("png", "")) if isinstance(dk, dict) and dk.get("png") else ""
        if not (png and os.path.isfile(png)):
            continue
        m = {"id": eid, "title": em.get("title", ""), "slug": slugify(em.get("title", ""))[:90], "cover": "paket:" + eid + ":" + str(int(os.path.getmtime(png))),
             "desc": re.sub(r"<[^>]+>", " ", em.get("beschreibung_html", "")),
             "fach": em.get("fach", ""), "grades": [f"{n}. Klasse" for n in re.findall(r"\d+", str(em.get("klasse", "")))][:3],
             "price": em.get("preis_eur"), "line": "sonst", "active": True, "is_free": False, "school_types": [],
             "types": ["Materialpaket"]}
        th = os.path.join(THUMB_DIR, thumb_name(m))
        if Image and not os.path.isfile(th):
            try:
                im = Image.open(png).convert("RGB")
                im.thumbnail((400, 524))
                im.save(th, "WEBP", quality=80)
            except Exception as e:
                print("WARNUNG Paket-Thumb", eid, repr(e), flush=True)
        _PK.append(m)
    _THUMBS = None
    _PK.sort(key=lambda m: -int(m["id"]))
    return _PK


def pk_fach_slug(f):
    return "materialpakete-" + slugify(f)


def pk_klasse_slug(n):
    return f"materialpakete-klasse-{n}"


def pk_links_fuer_fach(f):
    n = len([m for m in paket_liste() if m["fach"] == f])
    if n < PK_MIN_SUB:
        return ""
    return f'<p class="more"><strong>Materialpakete zum halben Preis:</strong> <a href="{pk_fach_slug(f)}.html">{n} Pakete {html.escape(f)}</a></p>'


def pk_links_fuer_klasse(k):
    n = len([m for m in paket_liste() if k in grade_nums(m["grades"])])
    if n < PK_MIN_SUB:
        return ""
    return f'<p class="more"><strong>Materialpakete zum halben Preis:</strong> <a href="{pk_klasse_slug(k)}.html">{n} Pakete Klasse {k}</a></p>'


def render_materialpakete():
    pk = paket_liste()
    if not pk:
        return 0
    ps = [float(m["price"]) for m in pk if m.get("price")]
    ab = f"{min(ps):.2f}".replace(".", ",") if ps else ""
    sect = [("Was ist ein Materialpaket?",
             "Ein Paket bündelt mehrere zusammengehörige Materialien zu einem Thema, einem Fach und einer Jahrgangsstufe. "
             "Der Paketpreis beträgt die Hälfte der Summe aller Einzelpreise: Du sparst Geld und die Zeit, einzelne Blätter zusammenzusuchen."),
            ("Passend zum Lehrplan",
             "Jedes Paket nennt in der Beschreibung die Lernbereiche und Kompetenzen, die die enthaltenen Materialien abdecken. "
             "Die Materialien sind lehrplanorientiert für alle Bundesländer und Schularten gestaltet."),
            ("So kommst du zum Paket",
             "Ein Klick auf das Deckblatt führt direkt zur Paketseite auf eduki. Dort siehst du alle enthaltenen Materialien und die ausführliche Beschreibung.")]

    def seite(slug, title, h1, desc, intro, ms, crumbs, links=""):
        grid_page(slug, title, h1, desc, intro, ms, crumbs,
                  with_fach=len({m["fach"] for m in ms}) > 1, with_kl=len({n for m in ms for n in grade_nums(m["grades"])}) > 1,
                  itemlist_name=h1, links_html=links, editorial=editorial_block(sect, None),
                  static_max=HUB_STATIC_MAX if len(ms) > 60 else 0)

    fk = collections.Counter(m["fach"] for m in pk if m["fach"])
    kk = collections.Counter(n for m in pk for n in grade_nums(m["grades"]))
    links = ""
    if fk:
        links += '<p class="more"><strong>Nach Fach:</strong> ' + " · ".join(
            f'<a href="{pk_fach_slug(f)}.html">{html.escape(f)} ({c})</a>' for f, c in sorted(fk.items()) if c >= PK_MIN_SUB) + "</p>"
    if kk:
        links += '<p class="more"><strong>Nach Klasse:</strong> ' + " · ".join(
            f'<a href="{pk_klasse_slug(k)}.html">Klasse {k} ({c})</a>' for k, c in sorted(kk.items()) if c >= PK_MIN_SUB) + "</p>"
    seite("materialpakete", f"Materialpakete für Lehrkräfte – {len(pk)} Pakete zum halben Preis", "Materialpakete",
          f"{len(pk)} Materialpakete für Klasse {min(kk) if kk else 1} bis {max(kk) if kk else 10}: zusammengehörige Materialien zu einem Thema, lehrplanorientiert, zum halben Preis der Einzelmaterialien{(' – ab ' + ab + ' €') if ab else ''}.",
          "Zusammengehörige Materialien zu einem Thema, gebündelt für ein Fach und eine Jahrgangsstufe – zum halben Preis der Einzelmaterialien.",
          pk, [], links)
    for f, c in fk.items():
        if c >= PK_MIN_SUB:
            seite(pk_fach_slug(f), f"Materialpakete {f} – Pakete zum halben Preis", f"Materialpakete {f}",
                  f"{c} Materialpakete {f}: zusammengehörige, lehrplanorientierte Materialien zum halben Preis der Einzelmaterialien.",
                  f"Pakete mit mehreren zusammengehörigen Materialien {f}, nach Klasse filterbar.",
                  [m for m in pk if m["fach"] == f], [("Materialpakete", SITE + "/materialpakete.html")])
    for k, c in kk.items():
        if c >= PK_MIN_SUB:
            seite(pk_klasse_slug(k), f"Materialpakete Klasse {k} – Pakete zum halben Preis", f"Materialpakete Klasse {k}",
                  f"{c} Materialpakete für Klasse {k}: zusammengehörige, lehrplanorientierte Materialien zum halben Preis der Einzelmaterialien.",
                  f"Pakete für Klasse {k}, nach Fach filterbar.",
                  [m for m in pk if k in grade_nums(m["grades"])], [("Materialpakete", SITE + "/materialpakete.html")])
    return len(pk)


def render_berufsschule_lernvideos():
    lp = lernpakete(); urls = []
    if len(lp) >= BS_MIN_HUB:
        by_b = collections.defaultdict(list)
        for e in lp:
            by_b[e["spec"].get("beruf_kurz") or e["spec"].get("beruf") or "Weitere Berufe"].append(e)
        blinks = []
        for b, v in sorted(by_b.items()):
            sl = "berufsschule-" + slugify(b)
            if len(v) >= BS_MIN_HUB:
                blinks.append(f'<a href="{sl}.html">{html.escape(b)}</a>')
                lfs = collections.defaultdict(list)
                for e in v:
                    lfs[(str(e["spec"].get("lernfeld_nr") or ""), e["spec"].get("lernfeld_titel") or "")].append(e)
                sec = "".join(f'<h2>{html.escape(("Lernfeld " + nr + ": " if nr else "") + tit)}</h2><div class="tiles">'
                              + "".join(_lp_card(e) for e in es) + "</div>"
                              for (nr, tit), es in sorted(lfs.items(), key=lambda x: (len(x[0][0]), x[0][0])))
                url = f"{SITE}/{sl}.html"; h1 = f"Berufsschule {b}: Lernfelder mit Unterrichtsmaterial"
                out = head(f"{b} Berufsschule – Lernfeld-Material & Erklärvideos (PDF)",
                           f"Unterrichtsmaterial für {b} nach Lernfeldern: {hub_texte.pl(len(v), 'Lernpaket', 'Lernpakete')} mit Lernsituation, Arbeitsblättern, "
                           "Lösungen und Erklärvideo – handlungsorientiert für die Berufsschule.", url, "",
                           extra_ld=[breadcrumb_ld([("Start", SITE + "/"), ("Berufsschule", SITE + "/berufsschule.html"), (b, url)])])
                out += (f'<main class="article-wrap"><nav class="crumbs"><a href="index.html">Start</a> › <a href="berufsschule.html">Berufsschule</a> › '
                        f'<span>{html.escape(b)}</span></nav><h1>{html.escape(h1)}</h1>'
                        f'<p class="sub">Handlungsorientierte Lernpakete für {html.escape(b)}: jede Einheit folgt einer Lernsituation aus dem '
                        'Berufsalltag (informieren, planen, durchführen, bewerten), mit Arbeitsblättern, Lösungen und Erklärvideo.</p>'
                        f'{sec}</main>') + foot()
                open(os.path.join(OUT, sl + ".html"), "w", encoding="utf-8").write(out); urls.append(url)
        url = f"{SITE}/berufsschule.html"
        out = head("Berufsschule Unterrichtsmaterial nach Beruf & Lernfeld – Lernpakete mit Erklärvideo",
                   f"{len(lp)} Lernpakete für die Berufsschule nach Ausbildungsberuf und Lernfeld: Lernsituation, Arbeitsblätter, "
                   "Lösungen und Erklärvideo.", url, "", extra_ld=[breadcrumb_ld([("Start", SITE + "/"), ("Berufsschule", url)])])
        out += (f'<main class="article-wrap"><nav class="crumbs"><a href="index.html">Start</a> › <span>Berufsschule</span></nav>'
                f'<h1>Berufsschule: Unterrichtsmaterial nach Beruf und Lernfeld</h1>'
                f'<p class="sub">Lernpakete für die duale Ausbildung, sortiert nach Ausbildungsberuf und Lernfeld.</p>'
                + (f'<p class="more"><strong>Berufe:</strong> {" · ".join(blinks)}</p>' if blinks else "")
                + '<div class="tiles">' + "".join(_lp_card(e) for e in lp) + "</div></main>") + foot()
        open(os.path.join(OUT, "berufsschule.html"), "w", encoding="utf-8").write(out); urls.append(url)
    vids = [e for e in lp if e["yt_id"]]
    if len(vids) >= LV_MIN_HUB:
        url = f"{SITE}/lernvideos.html"
        vld = [{"@context": "https://schema.org", "@type": "VideoObject", "name": e["yt_titel"],
                "description": (e["yt_desc"] or e["spec"].get("thema", ""))[:300],
                "thumbnailUrl": f"https://i.ytimg.com/vi/{e['yt_id']}/hqdefault.jpg", "uploadDate": e["datum"],
                "contentUrl": f"https://www.youtube.com/watch?v={e['yt_id']}",
                "embedUrl": f"https://www.youtube-nocookie.com/embed/{e['yt_id']}", "inLanguage": "de",
                "publisher": ORG_LD} for e in vids]
        cards = "".join(f'<article class="tile"><a href="{html.escape(e["yt_url"])}" target="_blank" rel="noopener">'
                        f'<img loading="lazy" src="https://i.ytimg.com/vi/{html.escape(e["yt_id"])}/hqdefault.jpg" '
                        f'alt="{html.escape(e["yt_titel"])}" width="480" height="360"></a><h3>{html.escape(e["yt_titel"])}</h3>'
                        f'{_lp_card(e)}</article>' for e in vids)
        out = head("Lernvideos & Erklärvideos für den Unterricht – mit passendem Arbeitsblatt",
                   f"{len(vids)} Erklärvideos für Schule und Berufsschule, jeweils mit passendem Lernpaket (Arbeitsblätter, Lösungen).",
                   url, "", extra_ld=[breadcrumb_ld([("Start", SITE + "/"), ("Lernvideos", url)])] + vld)
        out += (f'<main class="article-wrap"><nav class="crumbs"><a href="index.html">Start</a> › <span>Lernvideos</span></nav>'
                f'<h1>Lernvideos mit passendem Arbeitsblatt</h1><p class="sub">Kurze Erklärvideos zu jedem Lernpaket – im Unterricht, '
                f'zur Wiederholung oder im Distanzlernen.</p><div class="tiles">{cards}</div></main>') + foot()
        open(os.path.join(OUT, "lernvideos.html"), "w", encoding="utf-8").write(out); urls.append(url)
    EXTRA_URLS.extend(urls)
    return len(lp), len(vids)


FAQ = [
    ("Für welche Klassen und Schularten sind die Materialien geeignet?",
     "Von der Grundschule bis zur 10. Klasse, für alle Schularten: Grundschule, Mittel-, Haupt-, Real-, Ober-, Gesamt- und "
     "Gemeinschaftsschule sowie Gymnasium. Auf den Materialien steht keine Klassenstufe – so passen sie zu jeder Lerngruppe."),
    ("Sind Lösungen enthalten?",
     "Ja. Jedes Material enthält eine Musterlösung bzw. ein Lösungsblatt. Lesespurgeschichten haben zusätzlich ein Lösungswort zur Selbstkontrolle."),
    ("Was ist eine Lesespurgeschichte?",
     "Ein differenziertes Lese- und Sachmaterial: Die Klasse liest eine Geschichte in drei Niveaustufen, folgt Hinweisen über einen "
     "Lageplan von Station zu Station und sammelt Buchstaben für ein Lösungswort. Dazu gehören Hörverstehen per QR-Code, Rätselseite, "
     "Ausmalbild und Lösungen – in Farbe und als Schwarz-Weiß-Kopiervorlage."),
    ("Was sind Rechenwelten und Lesespaziergänge?",
     "Zwei neue Reihen für die Grundschule. Rechenwelten sind analoge Mathe-Rollenspiele für Klasse 1–4: Die Klasse spielt "
     "zum Beispiel einen Marktstand nach und rechnet dabei. Lesespaziergänge sind für Klasse 2–4: Zehn Bildkarten hängen im "
     "Raum, die Kinder lesen kurze Abschnitte, suchen die passende Karte und sammeln Buchstaben für ein Lösungswort. Beide gibt es genau 3-fach differenziert (★/★★/★★★)."),
    ("Wie funktioniert das Hörverstehen mit QR-Code?",
     "Auf dem Arbeitsblatt ist ein QR-Code aufgedruckt. Die Lernenden scannen ihn mit Tablet oder Handy und hören den Text – "
     "ohne App, ohne Anmeldung. So üben sie Zuhören und Lesen zugleich."),
    ("In welchem Format kommen die Materialien?",
     "Als PDF zum Ausdrucken, in Farbe und kopierfreundlich in Schwarz-Weiß. Nach dem Kauf bei eduki stehen die Dateien sofort zum Download bereit."),
    ("Passen die Materialien zu meinem Lehrplan?",
     "Die Themen orientieren sich an den Lehrplänen aller Bundesländer (z. B. LehrplanPLUS, Bildungspläne, Rahmenlehrpläne) und decken die "
     "gängigen Kernthemen der Fächer ab. In der Beschreibung jedes Materials sind die Lehrplanbezüge genannt."),
]



# ---------------------------------------------------------------- 20.10.: Neue Reihen (Rechenwelten, Lesespaziergaenge)
REIHEN = {
    "rechenwelt": {
        "slug": "rechenwelten", "name": "Rechenwelten",
        "title": "Rechenwelten – analoge Mathe-Rollenspiele für Klasse 1–4",
        "h1": "Rechenwelten: Mathe-Rollenspiele für die Grundschule",
        "desc": "Rechenwelten sind analoge Mathe-Rollenspiele für Klasse 1–4: Die Klasse spielt einen Kürbisstand, eine "
                "Bäckerei oder ein Café nach und rechnet dabei – 3-fach differenziert (★/★★/★★★), mit Lösungen und Urkunde.",
        "intro": "In einer Rechenwelt spielt die Klasse einen Ort nach – einen Marktstand, eine Backstube, ein Café – und "
                 "rechnet dabei mit echten Aufgaben aus dem Mathematikunterricht. Ganz analog: mit Rollenkarten, Spielgeld "
                 "oder Messkarten, ohne Tablet und ohne PC.",
        "tiles": [("Analog und handelnd", "Die Kinder kaufen ein, wiegen ab, verteilen und bezahlen. Rechnen bekommt einen "
                                          "Anlass, und die Ergebnisse haben im Spiel eine Folge."),
                  ("3-fach differenziert", "Jede Rechenwelt gibt es in den Stufen ★, ★★ und ★★★: dieselben Bilder, andere Zahlen. "
                                           "So spielen alle am selben Tisch, jedes Kind auf seinem Niveau."),
                  ("Lehrplanorientiert", "Die Rechenwelten orientieren sich am LehrplanPLUS Grundschule Bayern. Für welche "
                                         "Klasse eine Welt gedacht ist, steht im Titel.")],
        "sections": [
            ("Was ist eine Rechenwelt?", [
                "Eine Rechenwelt ist ein Rollenspiel für den Mathematikunterricht. Die Klasse verwandelt sich in einen Ort, an "
                "dem gerechnet werden muss: Am Marktstand wird bezahlt und Wechselgeld herausgegeben, in der Backstube wird "
                "verdoppelt und halbiert, im Obstgarten wird gewogen. Die Aufgaben entstehen aus dem Spiel und nicht aus "
                "einer Liste.",
                "Weil jede Rolle etwas zu tun hat, rechnen alle Kinder mit. Wer verkauft, kontrolliert die Rechnung der Kundschaft, "
                "und wer einkauft, prüft das Wechselgeld. Fehler fallen im Spiel auf, und die Kinder besprechen sie miteinander.",
            ]),
            ("Was in jeder Rechenwelt enthalten ist", [
                "<ul><li>Hinweise für Lehrkräfte mit Stundenablauf, Kopierplan und ausgefülltem Beispiel</li>"
                "<li>Spielmaterial der Welt in den Stufen ★, ★★ und ★★★</li>"
                "<li>Rollenkarten und Satzstreifen, die auch Kindern mit Deutsch als Zweitsprache helfen</li>"
                "<li>Knobelseite, Ausmalbild und Malen nach Ergebnis für schnelle Kinder</li>"
                "<li>Lösungen zu allen Aufgaben</li>"
                "<li>Urkunde in Farbe und zum Ausmalen</li></ul>",
            ]),
            ("So setzt du eine Rechenwelt ein", [
                "Zu Beginn werden die Rollen verteilt und die Regeln geklärt. In der Spielphase arbeiten die Kinder in kleinen "
                "Gruppen, die Lehrkraft beobachtet und hilft dort, wo es hakt. Zum Abschluss werden Rechenwege verglichen. "
                "Der genaue Ablauf mit Zeitangaben steht in den Hinweisen für Lehrkräfte jeder Rechenwelt.",
            ]),
        ],
        "faq": [
            ("Für welche Klassen sind die Rechenwelten gedacht?",
             "Für die Grundschule, Klasse 1 bis 4. Jede Rechenwelt nennt im Titel die Klasse, für die sie gedacht ist."),
            ("Brauche ich Tablets oder einen PC?",
             "Nein. Rechenwelten sind komplett analog: Du druckst Karten, Spielgeld oder Messkarten aus, und die Klasse spielt."),
            ("Wie funktioniert die Differenzierung?",
             "Es gibt genau drei Stufen: ★, ★★ und ★★★. Sie nutzen dieselben Bilder und dieselben Spielregeln, nur die Zahlen "
             "und Aufgaben sind unterschiedlich anspruchsvoll. Deshalb können alle Stufen gleichzeitig an einem Tisch laufen."),
            ("Sind Lösungen enthalten?",
             "Ja, zu allen Aufgaben gibt es Lösungen, beim Malen nach Ergebnis zusätzlich farbige Lösungsbilder."),
        ],
        "soon": "Die ersten Rechenwelten werden gerade fertiggestellt und geprüft. Sobald sie auf eduki erhältlich sind, "
                "erscheinen sie hier automatisch.",
    },
    "lesespaziergang": {
        "slug": "lesespaziergaenge", "name": "Lesespaziergänge",
        "title": "Lesespaziergänge – Lesen in Bewegung für Klasse 2–4",
        "h1": "Lesespaziergänge: Lesen in Bewegung",
        "desc": "Lesespaziergänge für Klasse 2–4: zehn Bildkarten im Raum, drei Lesestufen (★/★★/★★★), Hörtext per QR-Code "
                "und ein Lösungswort zur Selbstkontrolle – mit Wortkarten, Zusatzmaterial, Lösungen und Urkunde.",
        "intro": "Bei einem Lesespaziergang hängen zehn Bildkarten im Klassenzimmer oder im Flur. Die Kinder lesen auf "
                 "ihrem Arbeitsblatt einen kurzen Abschnitt in ihrer Lesestufe, suchen die passende Bildkarte im Raum und "
                 "notieren deren Buchstaben. Aus allen zehn Buchstaben entsteht ein Lösungswort.",
        "tiles": [("Lesen und Bewegung", "Statt still am Platz zu sitzen, sind die Kinder unterwegs: Wer den Abschnitt "
                                         "verstanden hat, findet die richtige Karte. Das Abhaken zeigt den Fortschritt."),
                  ("Drei Lesestufen", "★ ist ein kurzer Satz, ★★ sind zwei einfache Sätze, ★★★ ist ein Rätseltext „Wer bin ich?“. "
                                      "Alle Stufen führen zum selben Lösungswort."),
                  ("Selbstkontrolle", "Die gesammelten Buchstaben ergeben am Ende ein Lösungswort. Ob alles stimmt, sehen die "
                                      "Kinder selbst, jede Stufe hat ein eigenes Lösungsblatt.")],
        "sections": [
            ("So funktioniert der Rundlauf", [
                "Fünf Startgruppen A bis E beginnen bei unterschiedlichen Abschnitten. Danach geht es immer mit dem nächsten "
                "Abschnitt weiter, nach Abschnitt 10 folgt Abschnitt 1. Fertig ist ein Kind, wenn alle zehn Abschnitte "
                "abgehakt sind. So verteilen sich die Kinder im Raum, und vor keiner Karte bildet sich eine Schlange.",
                "Das Lösungswort wird am Ende immer in der Reihenfolge der Abschnitte 1 bis 10 gelesen. Die Startgruppen sind "
                "keine Niveaugruppen: Welche Lesestufe ein Kind bearbeitet, entscheidest du unabhängig davon.",
            ]),
            ("Was in jedem Lesespaziergang enthalten ist", [
                "<ul><li>zehn Bildkarten im A4-Format</li>"
                "<li>Lehrerinformation mit Ablauf, Startgruppen, Sachinformation, Lehrplanbezug und Stundenverlauf</li>"
                "<li>Arbeitsblatt in den Lesestufen ★, ★★ und ★★★ mit Startabschnitt, Abhak-Kästchen und „Ich kann …“-Leiste</li>"
                "<li>Hörtext per QR-Code für die Stufen ★ und ★★</li>"
                "<li>Wortkarten in drei Fassungen: mit farbigem Artikel, mit Silbenbögen und ohne Artikel</li>"
                "<li>Regelplakat, Startgruppen-Kärtchen und Lernpass</li>"
                "<li>Zusatzmaterial in drei Stufen mit eigenen Lösungsblättern und ein Ausmalbild</li>"
                "<li>Lösungsblätter zu jeder Stufe und eine Urkunde in Farbe und zum Ausmalen</li></ul>",
            ]),
        ],
        "faq": [
            ("Für welche Klassen eignen sich Lesespaziergänge?",
             "Für Klasse 2 bis 4. Über die drei Lesestufen passt derselbe Lesespaziergang zu Kindern, die noch Satz für Satz "
             "lesen, und zu Kindern, die schon längere Rätseltexte schaffen."),
            ("Wie viel Platz brauche ich?",
             "Es reicht, die zehn Bildkarten im Klassenzimmer an Wänden, Fenstern oder Tischen zu verteilen. Wer mehr Platz "
             "hat, nutzt zusätzlich den Flur."),
            ("Funktioniert der Lesespaziergang auch ohne Geräte?",
             "Ja. Alle Texte stehen gedruckt auf dem Arbeitsblatt. Der Hörtext per QR-Code ist ein zusätzliches Angebot "
             "für die Stufen ★ und ★★."),
            ("Sind Lösungen enthalten?",
             "Ja, jede Lesestufe und jede Stufe des Zusatzmaterials hat ein eigenes Lösungsblatt."),
        ],
        "soon": "Die ersten Lesespaziergänge werden gerade fertiggestellt und geprüft. Sobald sie auf eduki erhältlich sind, "
                "erscheinen sie hier automatisch.",
    },
    "basteln": {
        "slug": "bastelvorlagen", "name": "Bastelvorlagen mit Sachtext",
        "title": "Bastelvorlagen mit Sachtext – Basteln und Lernen in Klasse 1–4",
        "h1": "Bastelvorlagen mit Sachtext: Basteln und Lernen",
        "desc": "Bastelvorlagen für die Grundschule: Klappkarten, bewegliche Figuren, Laternen und Pop-up-Karten mit "
                "Bauanleitung, Bastelbogen in Farbe und zum Ausmalen und einem Sachtext mit Aufgaben – 3-fach differenziert, mit Lösungen.",
        "intro": "Bei meinen Bastelvorlagen entsteht nicht nur etwas Schönes für das Fenster oder die Pinnwand: Zu jedem "
                 "Modell gehört ein kurzer Sachtext mit Aufgaben in drei Stufen. So wird aus der Bastelstunde eine Stunde, "
                 "in der gelesen, geschrieben, gerechnet oder geforscht wird – passend zur Jahreszeit.",
        "tiles": [("Basteln mit Inhalt", "Ob Igel im Laubnest, Wackel-Skelett oder Martinslaterne: Das Modell führt zu einem "
                                         "Sachthema, und der Sachtext liefert das Wissen dazu."),
                  ("3-fach differenziert", "Die Aufgaben gibt es in den Stufen ★, ★★ und ★★★ – zum Beispiel Richtig oder falsch, "
                                           "Lückentext mit Wortspeicher und offene Fragen mit Schreibauftrag."),
                  ("Sofort einsetzbar", "Bauanleitung mit Skizze, Bastelbogen in Farbe und zum Ausmalen sowie Hinweise für "
                                        "Lehrkräfte mit Ablauf und Kopierplan – ausdrucken und loslegen.")],
        "sections": [
            ("Was steckt in einer Bastelvorlage?", [
                "Jede Bastelvorlage verbindet ein Modell mit einem Lerninhalt. Der Kürbis wird zum Klapp-Kürbis, an dem die "
                "Kinder die Teile beschriften, das Skelett wird beweglich und zeigt die wichtigsten Knochen, die Armbanduhr "
                "aus Papier übt das Ablesen der Uhrzeit. Das Basteln ist der Anlass, der Sachtext und die Aufgaben sichern das Wissen.",
                "Welche Fächer eine Vorlage abdeckt, steht im Titel: Viele gehören zu Deutsch, Kunst oder Sachunterricht, "
                "einige zu Mathematik.",
            ]),
            ("Was in der Regel enthalten ist", [
                "<ul><li>Hinweise für Lehrkräfte mit Ablauf, Kopierplan, Lösungen und Lehrplanbezug</li>"
                "<li>Überblick mit Musterfoto des fertigen Modells</li>"
                "<li>Bauanleitung mit Skizze</li>"
                "<li>Bastelbogen in Farbe und zum Ausmalen</li>"
                "<li>Sachtext und Übungsblätter in den Stufen ★, ★★ und ★★★</li></ul>"
                "<p>Den genauen Umfang nennt die Beschreibung des jeweiligen Materials auf eduki.</p>",
            ]),
            ("So setzt du eine Bastelvorlage ein", [
                "Zum Einstieg zeigst du das fertige Modell oder das Musterfoto. Danach basteln die Kinder nach der "
                "Bauanleitung. Wer fertig ist, liest den Sachtext und bearbeitet die Aufgaben in seiner Stufe. Am Ende "
                "werden die Modelle ausgestellt, und die Kinder erklären, was sie über das Thema gelernt haben.",
            ]),
        ],
        "faq": [
            ("Für welche Klassen sind die Bastelvorlagen gedacht?",
             "Für die Grundschule. Jede Bastelvorlage nennt im Titel die Klassen, für die sie gedacht ist, meist zwei "
             "benachbarte Jahrgangsstufen."),
            ("Welches Material brauche ich?",
             "Meist reichen Drucker, Papier, Schere, Kleber und Stifte. Was ein Modell zusätzlich braucht, steht in den "
             "Hinweisen für Lehrkräfte."),
            ("Wie funktioniert die Differenzierung?",
             "Es gibt genau drei Stufen: ★, ★★ und ★★★. Alle Kinder basteln dasselbe Modell, die Aufgaben zum Sachtext "
             "sind unterschiedlich anspruchsvoll."),
            ("Sind Lösungen enthalten?",
             "Ja, die Lösungen zu den Aufgaben stehen in den Hinweisen für Lehrkräfte."),
        ],
        "soon": "Die ersten Bastelvorlagen werden gerade fertiggestellt und geprüft. Sobald sie auf eduki erhältlich sind, "
                "erscheinen sie hier automatisch.",
    },
}


def reihe_mats(key):
    """Live-Materialien einer Reihe (nur aktiv im Katalog), sortiert nach Klasse, dann neueste zuerst."""
    ms = [m for m in katalog_de() if m.get("line") == key]
    return sorted(ms, key=lambda m: ((grade_nums(m.get("grades")) or [99])[0], -int(m["id"])))


def saison_match(slug, m):
    sd = SAISON[slug]
    t = m["title"].lower()
    return bool(re.search(sd["kw"], t)) and not re.search(sd["block"], t)


def render_reihe_pages():
    """Landingpages der neuen Reihen. Ohne Live-Treffer: ehrliches 'erscheint in Kürze', fuellt sich automatisch."""
    res = {}
    for key, r in REIHEN.items():
        mats = reihe_mats(key)
        url = f"{SITE}/{r['slug']}.html"
        lds = [breadcrumb_ld([("Start", SITE + "/"), (r["name"], url)]), faq_ld_of(r["faq"])]
        if mats:
            lds.append(itemlist_ld(r["name"], mats))
        out = head(r["title"], r["desc"], url, mats[0].get("cover", "") if mats else "", extra_ld=lds)
        tiles = "".join(f'<div class="tile"><h3>{html.escape(h)}</h3><p>{html.escape(t)}</p></div>' for h, t in r["tiles"])
        n = len(mats)
        if mats:
            count = f'<p class="count"><span id="cnt">{n} {"Material" if n == 1 else "Materialien"}</span> · auf eduki erhältlich</p>'
            body = (chips_html(mats, with_fach=False, with_kl=True)
                    + '<div class="grid" id="grid">\n' + "\n".join(cat_card_html(m) for m in mats) + "\n</div>"
                    + '<p class="noresults" id="nores">Für diese Auswahl gibt es noch kein Material.</p>')
            js = INDEX_JS
        else:
            count = '<p class="count">Erscheint in Kürze</p>'
            body = (f'<div class="soon"><h2>Erscheint in Kürze</h2><p>{html.escape(r["soon"])}</p>'
                    f'<p class="btnrow"><a class="btn" href="{SHOP}" rel="noopener">Zum Snice-Shop auf eduki</a></p></div>')
            js = ""
        out += f"""<section class="hero small">
<nav class="crumbs" aria-label="Navigationspfad"><a href="index.html">Start</a> › <span>{html.escape(r["name"])}</span></nav>
<h1>{html.escape(r["h1"])}</h1>
<p class="sub">{html.escape(r["intro"])}</p>
{count}
</section>
<section class="section tiles">{tiles}</section>
<main>
{body}
{editorial_block(r["sections"], r["faq"])}
</main>
{js}
""" + foot()
        open(os.path.join(OUT, r["slug"] + ".html"), "w", encoding="utf-8").write(out)
        EXTRA_URLS.append(url)
        res[key] = n
    return res


def render_blog_index(posts, k=60):
    """Blog-Uebersicht: neueste Beitraege zuerst (veroeffentlichte Praxis-Beitraege aus _blog_takt.py erscheinen oben)."""
    latest = sorted(posts, key=lambda x: (x["date"], x["pid"]), reverse=True)[:k]
    url = f"{SITE}/blog.html"
    items = "".join(
        f'<a class="tile link" href="posts/{p["slug"]}.html"><p class="card-meta">{datetime.date.fromisoformat(p["date"]).strftime("%d.%m.%Y")}'
        f'{(" · " + html.escape(p["fach"])) if p.get("fach") else ""}</p><h3>{html.escape(p["title"])}</h3>'
        f'<p>{html.escape(p["desc"])}</p></a>' for p in latest)
    out = head("Blog: Praxis-Tipps für den Unterricht", "Praxis-Tipps für Lehrkräfte: Lesespuren, Rechenwelten, "
               "Lesespaziergänge, saisonale Themen und Ideen für differenzierten Unterricht.", url, "",
               extra_ld=[breadcrumb_ld([("Start", SITE + "/"), ("Blog", url)])])
    out += f"""<section class="hero small">
<nav class="crumbs" aria-label="Navigationspfad"><a href="index.html">Start</a> › <span>Blog</span></nav>
<h1>Blog: Praxis-Tipps für den Unterricht</h1>
<p class="sub">Ideen und Erfahrungen aus meinem Unterricht – zu Lesespuren, Rechenwelten, Lesespaziergängen und den Themen der Saison.</p>
</section>
<main><section class="section tiles bloglist">{items}</section></main>
""" + foot()
    open(os.path.join(OUT, "blog.html"), "w", encoding="utf-8").write(out)
    EXTRA_URLS.append(url)
    return len(latest)


SAISON_HOME = {
    "herbst": ("Herbst, Halloween & St. Martin",
               "Kürbis, Igel, Laterne, Zugvögel und Erntezeit – dazu Materialien für Halloween und St. Martin."),
    "advent-winter": ("Advent & Winter",
                      "Barbarazweige, Nikolaus, Weihnachtsmarkt, Schnee und Tiere im Winter – alles für die dunkle Jahreszeit."),
}


def home_reihen():
    aktuell = saison_aktuell()
    h = ""
    for key in ("rechenwelt", "lesespaziergang", "basteln"):
        name, href, blurb = LINE_META[key]
        ms = reihe_mats(key)
        ms = sorted(ms, key=lambda m: (0 if any(saison_match(sl, m) for sl in aktuell) else 1, -int(m["id"])))
        if ms:
            body = '<div class="grid grid-home">' + "\n".join(cat_card_html(m) for m in ms[:4]) + "</div>"
            more = f'<a class="more" href="{href}">{"Alle " + str(len(ms)) + " ansehen" if len(ms) > 1 else "Mehr erfahren"} →</a>'
        else:
            body = f'<p class="soon">Erscheint in Kürze – die ersten {name} werden gerade fertiggestellt.</p>'
            more = f'<a class="more" href="{href}">Mehr erfahren →</a>'
        h += (f'<section class="section">\n<div class="sec-head"><div><p class="tag-neu">Neu</p><h2>{name}</h2>'
              f'<p class="lead">{blurb}</p></div>\n{more}</div>\n{body}\n</section>\n')
    return h


def saison_home_text(sl, heute=None):
    """27.10.: ab 1.11. ohne Halloween (Saison vorbei)."""
    d = heute or datetime.date.today()
    if sl == "herbst" and d.month == 11:
        return ("Herbst & St. Martin", "Laterne, Igel, Zugvögel und Novemberwetter – Materialien rund um St. Martin und den späten Herbst.")
    return SAISON_HOME[sl]


def home_saison(mats):
    h = ""
    for i, sl in enumerate(saison_aktuell()):
        sel = [m for m in mats if saison_match(sl, m)]
        if not sel:
            continue
        name, blurb = saison_home_text(sl)
        k = 8 if i == 0 else 4
        ms = [m for m in sort_mats(sel) if m.get("cover")][:k] or sort_mats(sel)[:k]
        h += (f'<section class="section">\n<div class="sec-head"><div><h2>{html.escape(name)}</h2><p class="lead">{html.escape(blurb)}</p></div>\n'
              f'<a class="more" href="{sl}.html">Alle {nfmt(len(sel))} ansehen →</a></div>\n'
              f'<div class="grid grid-home">{"".join(cat_card_html(m) for m in ms)}</div>\n</section>\n')
    return h


NEU_N = 48


def neueste(k=NEU_N):
    """26.10.: neueste deutsche Materialien (hoechste eduki-ID zuerst) fuer Startseite + neu.html."""
    return sorted(katalog_de(), key=lambda m: -int(m["id"]))[:k]


def home_neu(k=8):
    ms = [m for m in neueste() if m.get("cover")][:k]
    if not ms:
        return ""
    return (f'<section class="section">\n<div class="sec-head"><div><p class="tag-neu">Neu</p><h2>Neu erschienen</h2>'
            f'<p class="lead">Die neuesten Materialien aus meinem Shop – frisch geprüft und auf eduki erhältlich.</p></div>\n'
            f'<a class="more" href="neu.html">Alle Neuheiten ansehen →</a></div>\n'
            f'<div class="grid grid-home">{"".join(cat_card_html(m) for m in ms)}</div>\n</section>\n')


def render_neu_page():
    mats = neueste()
    if not mats:
        return 0
    return grid_page("neu", "Neu erschienen: die neuesten Unterrichtsmaterialien",
                     "Neu erschienen",
                     f"Die {len(mats)} neuesten Unterrichtsmaterialien von {SITE_NAME}: Lesespuren, Rechenwelten, "
                     "Lesespaziergänge, Bastelvorlagen und Arbeitsblätter mit Lösungen – neueste zuerst.",
                     "Hier erscheinen meine neuesten Materialien zuerst – von Bastelvorlagen und Rechenwelten bis zu "
                     "Lesespurgeschichten und Prüfungstrainings. Die Liste aktualisiert sich automatisch.",
                     mats, [], itemlist_name="Neu erschienen", sort=False)


def home_blog(posts, k=3):
    if not posts:
        return ""
    latest = sorted(posts, key=lambda x: (x["date"], x["pid"]), reverse=True)[:k]
    items = "".join(f'<a class="tile link" href="posts/{p["slug"]}.html"><h3>{html.escape(p["title"])}</h3>'
                    f'<p>{html.escape(p["desc"])}</p></a>' for p in latest)
    return (f'<section class="section">\n<div class="sec-head"><div><h2>Aus dem Blog</h2>'
            f'<p class="lead">Praxis-Tipps aus meinem Unterricht.</p></div>\n<a class="more" href="blog.html">Alle Beiträge →</a></div>\n'
            f'<div class="tiles">{items}</div>\n</section>\n')


# 27.10. (Nutzer-OK): Hero mit Cover-Collage. Bilder = Original-Deckblaetter ohne eduki-Wasserzeichen
# (assets/hero/<id>.webp, 560 px). Bis 11.11. St. Martin + Winter, danach Advent + Winter. Nur Materialien, die live sind.
HERO_SETS = [((10, 1), (11, 11), ["2348548", "2341186", "2324381", "2341189", "2324533"]),
             ((11, 12), (2, 28), ["2324800", "2324483", "2324381", "2341189", "2324533"])]


def hero_ids(heute=None):
    d = heute or datetime.date.today()
    md = (d.month, d.day)
    for von, bis, ids in HERO_SETS:
        if (von <= md <= bis) if von <= bis else (md >= von or md <= bis):
            return ids
    return []   # ausserhalb der Saison-Sets: Hero ohne Collage (neue Sets bis Maerz anlegen)


def hero_cta(heute=None):
    d = heute or datetime.date.today()
    if d.month == 10 or (d.month == 11 and d.day <= 11):
        return "Neu für November &amp; Advent", "advent-winter.html"
    if d.month in (11, 12, 1, 2):
        return "Advent &amp; Winter entdecken", "advent-winter.html"
    return "Neu erschienen", "neu.html"


def hero_sale(heute=None):
    """Cyber-Sale-Hinweis (eduki rechnet 20 % selbst ab) nur 12.-17.11.2026; keine Preise."""
    d = heute or datetime.date.today()
    if datetime.date(2026, 11, 12) <= d < datetime.date(2026, 11, 15):
        t = "Ab 15.11.: eduki Cyber Sale – 20 % auf alle Materialien. Jetzt Favoriten merken."
    elif datetime.date(2026, 11, 15) <= d <= datetime.date(2026, 11, 17):
        t = "Nur bis 17.11.: eduki Cyber Sale – 20 % auf alle aktiven Materialien."
    else:
        return ""
    return f'<p class="sub" style="font-weight:600;color:#c2410c">{t}</p>\n'


def hero_html(mats):
    by_id = {m["id"]: m for m in mats}
    n_all = len(mats)
    n_ls = sum(1 for m in mats if is_lesespur(m))
    imgs = ""
    for k, i in enumerate([i for i in hero_ids() if i in by_id and os.path.exists(os.path.join(OUT, "assets", "hero", i + ".webp"))][:5]):
        m = by_id[i]
        href = MAT_PAGES.get(i) or f'{EDUKI_MAT}/{i}/{m.get("slug", "")}'
        load = 'fetchpriority="high"' if k == 0 else 'loading="lazy"'
        imgs += (f'<a class="c{k}" href="{href}"><img src="assets/hero/{i}.webp" alt="{html.escape(m["title"])}" '
                 f'width="560" height="792" {load} decoding="async"></a>')
    cta, cta_href = hero_cta()
    return f"""<section class="hero2{'' if imgs else ' noimg'}">
<div class="h2text">
<p class="eyebrow">Von einer Lehrkraft für Lehrkräfte</p>
<h1>Unterricht vorbereitet.<br><span>In fünf Minuten.</span></h1>
<p class="sub">Über {nfmt(n_all // 100 * 100)} fertige Unterrichtsmaterialien mit Lösungen – Lesespurgeschichten, Rechenwelten, Lesespaziergänge und Bastelvorlagen, 3-fach differenziert (★/★★/★★★).</p>
<form class="searchwrap" action="materialien.html" method="get" role="search">
<svg viewBox="0 0 24 24" fill="none" stroke-width="2" stroke-linecap="round"><circle cx="11" cy="11" r="7"></circle><path d="M21 21l-4.3-4.3"></path></svg>
<input name="q" type="search" placeholder="Thema suchen: z. B. St. Martin, Igel, Bruchrechnung …" autocomplete="off" aria-label="Materialien durchsuchen">
<button class="sbtn" type="submit">Suchen</button>
</form>
{hero_sale()}<p class="btnrow"><a class="btn" href="{cta_href}">{cta}</a><a class="btn ghost" href="materialien.html">Alle {nfmt(n_all)} Materialien ansehen</a></p>
<nav class="wege" aria-label="Schnell zum Ziel"><a class="w1" href="{cta_href}">{cta}</a><a href="kostenlos.html">Gratis-Material</a><a href="newsletter.html">Newsletter + Geschenke</a><a href="pruefungsuhr.html">Prüfungsuhr</a><a href="noten.html">Notenrechner</a><a href="materialien.html">Alle Materialien</a><a href="https://eduki.com/de/shop/400839" target="_blank" rel="noopener">eduki-Shop</a></nav>
<ul class="trust"><li><b>{nfmt(n_all // 100 * 100)}+</b> Materialien</li><li><b>{nfmt(n_ls // 10 * 10)}+</b> Lesespurgeschichten</li><li><b>Lösungen</b> inklusive</li><li><b>Kl. 1–10</b> alle Fächer</li></ul>
</div>
<div class="collage">{imgs}</div>
</section>
"""


def render_index(posts=None):
    """Kuratierte Startseite (Apple-Stil): Hero, Nutzen, Materialarten, Faecher, Klassen, Saison, Gratis, FAQ."""
    mats = katalog_de()
    allm = load_katalog()
    n_all = len(mats)
    by_line = collections.defaultdict(list)
    for m in mats:
        by_line[m["line"]].append(m)
    fach_c = collections.Counter(m["fach"] for m in mats if m.get("fach"))
    kl_c = collections.Counter()
    for m in mats:
        for n in grade_nums(m.get("grades")):
            kl_c[n] += 1
    reihen_html = home_reihen()
    saison_html = home_saison(allm)
    neu_html = home_neu()
    blog_html = home_blog(posts or [])

    def cards(ms, k=8):
        ms = [m for m in sort_mats(ms) if m.get("cover")][:k] or sort_mats(ms)[:k]
        return "\n".join(cat_card_html(m) for m in ms)

    def line_section(key, ms):
        name, href, blurb = LINE_META[key]
        return f"""<section class="section">
<div class="sec-head"><div><h2>{name}</h2><p class="lead">{blurb}</p></div>
<a class="more" href="{href}">Alle {nfmt(len(ms))} ansehen →</a></div>
<div class="grid grid-home">{cards(ms)}</div>
</section>"""

    fach_tiles = "".join(
        f'<a class="fach-tile" href="{fach_slug(f)}.html"><span class="fb" aria-hidden="true">{html.escape(f[:1].upper())}</span><span class="fname">{html.escape(f)}</span>'
        f'<span class="fn">{nfmt(n)} Materialien</span></a>'
        for f, n in sorted(fach_c.items(), key=lambda x: -x[1]) if n >= 10)
    kl_chips = "".join(f'<a class="chip big" href="klasse-{n}.html">{n}. Klasse<span class="n">{nfmt(kl_c[n])}</span></a>'
                       for n in sorted(kl_c) if kl_c[n] >= 10)
    faq_html = "".join(f'<details><summary>{html.escape(q)}</summary><p>{html.escape(a)}</p></details>' for q, a in FAQ)
    faq_ld = {"@context": "https://schema.org", "@type": "FAQPage",
              "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]}
    site_ld = {"@context": "https://schema.org", "@type": "WebSite", "name": SITE_NAME, "url": SITE + "/",
               "inLanguage": "de", "publisher": ORG_LD,
               "potentialAction": {"@type": "SearchAction", "target": {"@type": "EntryPoint",
                                   "urlTemplate": SITE + "/materialien.html?q={search_term_string}"},
                                   "query-input": "required name=search_term_string"}}
    org_ld = dict(ORG_LD); org_ld["@context"] = "https://schema.org"
    title = f"Unterrichtsmaterial & Lesespurgeschichten mit Lösungen | Snice"   # 27.10.: <= 62 Zeichen
    desc = (f"Über {nfmt(n_all // 100 * 100)} fertige Arbeitsblätter, Lesespurgeschichten, Prüfungstrainings und Lückentexte mit Hörverstehen – "
            "differenziert, mit Lösungen, lehrplanorientiert. Von einer Lehrkraft für Lehrkräfte. Grundschule bis Klasse 10.")
    out = head(title, desc, SITE + "/", "", extra_ld=[site_ld, org_ld, faq_ld], title_raw=True)
    import tagesaktuell_seite; out += tagesaktuell_seite.home_block()   # 23.11.: Gratis-News-Block ganz oben
    import lehrerzimmer_banner; out += lehrerzimmer_banner.block("de")   # 14.12. lehrer_spass
    out += hero_html(mats)
    import startseite_neu; out += startseite_neu.teile(fach_tiles, kl_chips, neu_html, _lp("home_block"))   # 23.11.: neue Struktur
    out += f"""

{blog_html}
{nl_block()}
<section class="section faq">
<h2>Häufige Fragen</h2>
{faq_html}
</section>

<section class="section about">
<h2>Von einer Lehrkraft für Lehrkräfte</h2>
<p class="lead">Hinter {SITE_NAME} steht eine Lehrkraft aus der Praxis. Alle Materialien entstehen aus der Unterrichtspraxis, werden inhaltlich geprüft und laufend erweitert – damit du weniger vorbereitest und mehr unterrichtest. <a href="ueber-mich.html">Mehr über mich →</a></p>
</section>
<script>[].forEach.call(document.querySelectorAll('.card'),function(c){{c.classList.add('in');}});</script>
""" + foot()
    open(os.path.join(OUT, "index.html"), "w", encoding="utf-8").write(out)
    return n_all


PAGE_DESC = {
    "ig": "Willkommen von Instagram: Newsletter mit 50-%-Gutschein und Wunschmaterial gratis, dazu kostenloses Unterrichtsmaterial nach Fach und Klasse.",
    "impressum": f"Impressum von {SITE_NAME}: Anbieterkennzeichnung und Kontakt.",
    "ueber-mich": f"Über mich: Wer hinter {SITE_NAME} steht, wie meine Unterrichtsmaterialien entstehen und welche "
                  "Materiallinien es gibt – Lesespuren, Rechenwelten, Lesespaziergänge, Bastelvorlagen und mehr.",
    "kontakt": f"Kontakt zu {SITE_NAME}: Kontaktformular und E-Mail-Adresse für Fragen, Wünsche und Fehlerhinweise.",
    "newsletter": f"Newsletter von {SITE_NAME}: etwa alle zwei Wochen Unterrichtsideen, Gratis-Material und neue Materialien für Lehrkräfte – jederzeit abbestellbar.",
    "newsletter-bestaetigt": f"Newsletter-Anmeldung bei {SITE_NAME} bestätigt.",
    "gutschein-blitz": f"Gutschein-Aktion von {SITE_NAME}: Schnell sein lohnt sich.",
    "geschenk": f"Willkommensgeschenk für Newsletter-Abonnenten von {SITE_NAME}.",
    "datenschutz": f"Datenschutzerklärung von {SITE_NAME}: keine Cookies, kein Tracking, Hosting und eingebundene Vorschaubilder.",
    "404": "Diese Seite gibt es nicht (mehr). Zur Startseite und zur Materialsuche.",
}


def render_page(slug, title, inner):
    out = (head(title, PAGE_DESC.get(slug, title), f"{SITE}/{slug}.html", "",
                robots="noindex,follow" if slug in ("404", "newsletter-bestaetigt", "gutschein-blitz", "geschenk", "ig") else "index,follow,max-image-preview:large")
           + '<main class="article-wrap">' + inner + "</main>" + foot())
    open(os.path.join(OUT, slug + ".html"), "w", encoding="utf-8").write(out)


EXTRA_URLS = []
LS_INTRO = ("Eine Lesespurgeschichte ist ein differenziertes Lese- und Sachmaterial: Die Klasse liest eine Geschichte "
            "in drei Niveaustufen (leicht, mittel, schwer), folgt den Hinweisen über einen Lageplan von Station zu "
            "Station und sammelt dabei Buchstaben für ein Lösungswort. Jedes Paket enthält Anleitung, drei "
            "Geschichten, Lageplan, Hörverstehen mit QR-Code, Rätselseite, Ausmalbild und Lösungen – in Farbe und als "
            "kopierfreundliche Schwarz-Weiß-Version. Die Themen orientieren sich an den Lehrplänen aller Bundesländer "
            "und passen für alle Schularten (Grundschule, Mittel-, Haupt-, Real-, Ober-, Gesamt- und "
            "Gemeinschaftsschule, Gymnasium).")


def is_lesespur(m):
    if m.get("line") in ("rechenwelt", "lesespaziergang", "basteln"):
        return False
    return "lesespur" in (m.get("title", "") + " " + m.get("desc", "")).lower()


def _ls_page(slug, title, h1, desc, intro, mats, links_html="", editorial="", faq=None, newest=False, crumbs=None, static_max=0):
    """Landingpage mit Karten-Grid (gleiche Karten wie der Finder, ohne JS-Filter).
    26.10.: newest=True -> neueste zuerst (Saisonseiten), crumbs=Name -> Breadcrumb Start > Name."""
    if newest:
        mats = sorted(mats, key=lambda x: (0 if x.get("cover") else 1, -int(x["id"])))
    else:
        mats = sorted(mats, key=lambda x: (0 if x.get("cover") else 1, x.get("title", "")))
    url = f"{SITE}/{slug}.html"
    n = len(mats)
    # 15.11.: static_max -> nur die ersten Karten statisch, Rest per Finder aus eigenem Teil-Index (<slug>.json)
    finder = bool(static_max and n > static_max)
    grid_attr, more_btn, gridmats = "", "", mats
    if finder:
        idxname = f"index-{slug}.json"
        open(os.path.join(OUT, idxname), "w", encoding="utf-8").write(
            json.dumps([idx_entry(m) for m in mats], ensure_ascii=False))
        grid_attr = f' data-src="{idxname}"'
        more_btn = '<p class="btnrow"><button class="btn ghost" id="more" type="button">Mehr anzeigen</button></p>'
        gridmats = mats[:static_max]
    ld = [faq_ld_of(faq)] if faq else []
    crumb_nav = ""
    if slug.startswith("lesespurgeschichten-"):   # 16.10.: Breadcrumb (sichtbar + JSON-LD) im Build statt Nachpatch vom 16.09.
        label = h1.replace("Lesespurgeschichten ", "", 1)
        ld.append(breadcrumb_ld([("Start", f"{SITE}/"), ("Lesespurgeschichten", f"{SITE}/lesespurgeschichten.html"),
                                 (label, url)]))
        crumb_nav = ('<nav class="crumbs" aria-label="Navigationspfad"><a href="index.html">Start</a> › '
                     f'<a href="lesespurgeschichten.html">Lesespurgeschichten</a> › <span>{html.escape(label)}</span></nav>\n')
    elif crumbs:
        ld.append(breadcrumb_ld([("Start", f"{SITE}/"), (crumbs, url)]))
        crumb_nav = ('<nav class="crumbs" aria-label="Navigationspfad"><a href="index.html">Start</a> › '
                     f'<span>{html.escape(crumbs)}</span></nav>\n')
    out = head(title, desc, url, mats[0].get("cover", "") if mats else "", extra_ld=ld or None)
    out += f"""<section class="hero small">
{crumb_nav}<h1>{html.escape(h1)}</h1>
<p class="sub">{html.escape(intro)}</p>
<p class="count"><span id="cnt">{nfmt(n)} {('Lesespurgeschichte' if n == 1 else 'Lesespurgeschichten') if slug.startswith('lesespur') else ('Material' if n == 1 else 'Materialien')}</span> · Klick führt direkt zu eduki</p>
</section>
{links_html}
<main><div class="grid" id="grid"{grid_attr}>
{chr(10).join(cat_card_html(m) for m in gridmats)}
</div>
{more_btn}
{editorial}
</main>
{FINDER_JS if finder else ""}
<script>[].forEach.call(document.querySelectorAll('.card'),function(c){{c.classList.add('in');}});</script>
""" + foot()
    open(os.path.join(OUT, slug + ".html"), "w", encoding="utf-8").write(out)
    EXTRA_URLS.append(url)
    return url



LS_FACH_TEXT = {
    "Biologie": ("Im Biologieunterricht führt die Lesespur durch einen Körper, ein Ökosystem oder einen "
                 "Kreislauf. Die Stationen sind die Teile des Systems, und die Reihenfolge ist keine "
                 "Erfindung: Wer die Wege vertauscht, landet in einer Sackgasse. So wird nebenbei "
                 "geübt, was in Biologie zählt – Abläufe in der richtigen Ordnung zu erfassen."),
    "Chemie": ("Chemische Vorgänge lassen sich schwer beobachten und gut erlesen. Die Stationen "
               "entsprechen den Schritten eines Verfahrens oder den Stufen einer Umwandlung; das "
               "Lösungswort ist der Fachbegriff, auf den die Stunde hinausläuft. Er taucht im "
               "Schülertext bewusst nie auf."),
    "Deutsch": ("Für den Deutschunterricht ist die Lesespur vor allem eine Übung im sinnentnehmenden "
                "Lesen. Der Text gibt die Information, die Aufgabe verlangt eine Entscheidung, und "
                "die Entscheidung ist nur richtig, wenn der Abschnitt verstanden wurde. Das macht "
                "Lesekompetenz sichtbar, ohne dass abgefragt wird."),
    "Erdkunde": ("Die Stationen bilden einen Raum ab – einen Flusslauf, ein Gebirge, eine Anlage. "
                 "Die Klasse arbeitet dabei mit einem Lageplan und übt, sich in einer Darstellung zu "
                 "orientieren und Informationen einem Ort zuzuordnen."),
    "Geschichte": ("Geschichte wird hier als Weg erzählt: Die Stationen folgen einem Ablauf oder einem "
                   "Ort zu einer bestimmten Zeit. Weil jede Station einen eigenen kurzen Sachtext hat, "
                   "lässt sich eine Epoche in einer Stunde erarbeiten, ohne dass jemand den Faden verliert."),
    "Physik": ("Physikalische Zusammenhänge werden begreifbar, wenn man sie abschreitet. Die Stationen "
               "sind Bauteile oder Stufen eines Vorgangs, die Aufgaben verlangen Rechnen und Begründen, "
               "und das Ergebnis entscheidet über den nächsten Schritt."),
    "Mathematik": ("Hier trägt das Rechnen die Geschichte: Das Ergebnis einer Aufgabe bestimmt, welche "
                   "Station als Nächstes kommt. Ein Rechenfehler führt sichtbar in die Irre, also lohnt "
                   "sich das Nachrechnen von selbst."),
    "Sachunterricht": ("Für die Grundschule ist die Lesespur ein Einstieg in selbstständiges Arbeiten. "
                       "Der Lageplan gibt Halt, die Texte sind kurz, und die gesammelten Buchstaben "
                       "zeigen am Ende, ob der Weg gestimmt hat."),
    "Musik": ("Die Stationen führen durch ein Instrument, eine Werkstatt oder einen Klangvorgang. "
              "Fachbegriffe werden dabei im Zusammenhang gelernt und nicht als Liste."),
    "Informatik/ITG": ("Die Stationen bilden einen technischen Ablauf ab – Schritt für Schritt, in der "
                       "Reihenfolge, in der er tatsächlich passiert. Das schult genau das Denken in "
                       "Abfolgen, das der Fachunterricht braucht."),
    "Wirtschaft": ("Die Stationen folgen einem Weg durch Betrieb, Markt oder Verwaltung. Wirtschaftliche "
                   "Begriffe erscheinen dort, wo sie gebraucht werden, und bleiben deshalb hängen."),
    "Hauswirtschaft": ("Die Stationen entsprechen den Arbeitsschritten, die auch in der Küche oder Werkstatt "
                       "in dieser Reihenfolge nötig sind. Wer sie vertauscht, merkt es sofort."),
    "Sport": ("Die Stationen führen durch Bewegungsabläufe, Regeln oder eine Sportstätte. Das Material "
              "eignet sich für Theoriestunden und für Tage, an denen die Halle ausfällt."),
}

LS_KLASSE_TEXT = {
    3: ("In der dritten Klasse sind die Texte kurz und die Wege übersichtlich. Der Lageplan hilft beim "
        "Orientieren, und das Lösungswort macht die Selbstkontrolle auch für Leseanfängerinnen und "
        "Leseanfänger möglich."),
    4: ("Für die vierte Klasse sind die Sachtexte etwas länger und die Aufgaben verlangen schon genaues "
        "Hinsehen. Die leichte Fassung bleibt für schwächere Leser dabei immer verfügbar."),
    5: ("Der Übergang in die weiterführende Schule zeigt sich in der Klasse besonders deutlich. Weil "
        "alle drei Niveaustufen denselben Weg und dasselbe Lösungswort haben, können sie nebeneinander "
        "laufen, ohne dass jemand ausgestellt wird."),
    6: ("In der sechsten Klasse tragen die Aufgaben mehr Fachsprache, und die Texte verlangen, "
        "Informationen aus mehreren Sätzen zusammenzuziehen."),
    7: ("Ab der siebten Klasse sind die Themen fachlich verankert und die Maskottchen bewusst "
        "jugendlich gehalten. Die Aufgaben verlangen Begründen und Rechnen, nicht nur Wiedererkennen."),
    8: ("In der achten Klasse liegt der Schwerpunkt auf Fachtexten: Die Stationen bilden technische oder "
        "naturwissenschaftliche Abläufe ab, wie sie auch im Lehrplan stehen."),
    9: ("Für die neunte Klasse sind die Texte dichter und die Rechenschritte anspruchsvoller. Das "
        "Material eignet sich auch zur Wiederholung vor Leistungsnachweisen."),
    10: ("In der zehnten Klasse dient die Lesespur vor allem der Wiederholung: Ein ganzes Lehrplanthema "
         "wird in einer Stunde abgeschritten, mit Aufgaben im Prüfungsformat."),
}


def ls_beispiele(mats, grenze=8):
    """Konkrete Themen dieser Seite als interne Links auf die Material-Detailseiten."""
    links = []
    for m in mats:
        if m["id"] not in MAT_PAGES:
            continue
        titel = m["title"].split(" – ")[0].split(" - ")[0].strip()
        links.append(f'<a href="{MAT_PAGES[m["id"]]}">{html.escape(titel)}</a>')
        if len(links) >= grenze:
            break
    if len(links) < 3:
        return None
    return "Beispiele aus dieser Sammlung: " + " · ".join(links) + "."


def ls_editorial(mats, fach=None, klasse=None):
    if fach:
        kopf = f"Lesespurgeschichten im Fach {fach}"
        text = LS_FACH_TEXT.get(fach)
    else:
        kopf = f"Lesespurgeschichten in der {klasse}. Klasse"
        text = LS_KLASSE_TEXT.get(klasse)
    if not text:
        return ""
    abschnitte = [(kopf, [text,
                          "Jede Geschichte liegt in drei Niveaustufen vor, die sich in Textlänge, Satzbau "
                          "und Aufgabenanspruch unterscheiden. Weg, Stationen und Lösungswort bleiben "
                          "gleich, sodass alle Fassungen gleichzeitig in einer Klasse laufen können."])]
    bsp = ls_beispiele(mats)
    if bsp:
        abschnitte.append(("Themen auf dieser Seite", [bsp]))
    return editorial_block(abschnitte)


SAISON = {
    "st-martin": {   # P2-STMARTIN-SEITE 27.10. Suchintention „st martin arbeitsblatt grundschule“ (Google-Suggest)
        "title": "St. Martin Arbeitsblätter für die Grundschule",
        "h1": "St. Martin im Unterricht",
        "desc": "Material zu St. Martin und zum Laternenfest: Lesespurgeschichten, Lesekartei, Lesespaziergang DaZ, "
                "Laternen-Bastelvorlagen und Lückentexte mit Hörverstehen – 3-fach differenziert, mit Lösungen.",
        "intro": "Vom Teilen und Helfen bis zum Laternenumzug: Hier findest du alle Materialien rund um St. Martin auf "
                 "einen Blick – Lesespurgeschichten mit Rätselaufgaben, eine Lesekartei mit Kinderfragen, einen "
                 "Lesespaziergang für DaZ-Kinder, Laternen zum Basteln und Lückentexte mit Hörverstehen für die "
                 "Klassen 5 und 6, jeweils mit Lösungen und direktem Link zu eduki.",
        "kw": r"st\. martin|st\.-martin|sankt martin|martinstag|martinsfeuer|martin von tours|laternenfest|laternenumzug|laterne\b",
        "block": r"luther|king|opitz|worksheet",
    },
    "advent-winter": {
        "title": "Advent- und Winter-Materialien für den Unterricht",
        "h1": "Advent & Winter im Unterricht",
        "desc": "Arbeitsblätter, Lesespurgeschichten und Hörverstehen für Advent, Weihnachten und Winter: Weihnachtsmarkt, "
                "Barbarazweige, Wintersonnenwende, Schnee, Eis und Tiere im Winter – mit Lösungen, Grundschule und Sek I.",
        "intro": "Von den Barbarazweigen über den Weihnachtsmarkt bis zur Wintersonnenwende: Hier findest du alle Materialien "
                 "für die dunkle Jahreszeit auf einen Blick – Lesespurgeschichten in drei Niveaustufen, Lückentexte mit "
                 "Hörverstehen und Steckbriefe, jeweils mit Lösungen und direktem Link zu eduki.",
        "kw": r"\bwinter|advent|weihnacht|nikolaus|barbarazweig|santa lucia|lucia|krippe|\bschnee|glatteis|\bfrost|"
              r"silvester|neujahr|sternsinger|plätzchen|\bkerze|christbaum|christrose|weihnachtsstern|glocken|oratorium|"
              r"saturnalien|sonnenwende|schlitten|schlittschuh|eisbär|pinguin|winterschlaf|wintervögel|streusalz|kältehilfe",
        "block": r"kreis|regierungsbezirk|buchführung|worksheet|adventure|kalifornien|regenwald|knaller|zeitstrahl|glockenspiel|röhrenglocken",
    },
    "herbst": {
        "title": "Herbst-Materialien für den Unterricht",
        "h1": "Herbst im Unterricht",
        "desc": "Arbeitsblätter, Lesespurgeschichten und Hörverstehen rund um den Herbst: Kürbis, Kastanie, Igel, "
                "Zugvögel, Nebel, Ernte, Kartoffel und Wald – für Grundschule und Sekundarstufe, mit Lösungen.",
        "intro": "Der Herbst bringt die schönsten Sachthemen ins Klassenzimmer: Kastanien und Kürbisse, Igel und "
                 "Zugvögel, Nebelmorgen und Erntezeit, dazu Halloween und St. Martin. Hier findest du alle passenden "
                 "Materialien auf einen Blick – Lesespurgeschichten, Lesespaziergänge, Rechenwelten, Lückentexte mit "
                 "Hörverstehen und Steckbriefe, jeweils mit Lösungen und direktem Link zu eduki.",
        "kw": r"\bherbst|halloween|gruselparty|martinstag|st\. martin|laternenumzug|kürbis|kastanie|\bigel\b|\bigel[ -]|zugvögel|\bkranich|storch|\bpilz|ernte|\bnebel\b|laubbaum|laubblatt|herbstlaub|"
              r"\bapfel\b|apfelbaum|kartoffel|\bdrachen\b|eichhörnchen|\beichel|haselnuss|walnuss|wetterstation|jahreszeiten|"
              r"winterschlaf|erntedank|laterne|sankt martin|waldkauz|waldtiere|lebensraum wald|\bwald\b|tiere des waldes|\bwolf\b|"
              r"\bhirsch\b|\breh\b|wildschwein|\bfuchs\b|\bhase\b|\bmais\b|weizen|\bwein(lese|bau)|trauben|zwiebel|\brübe|federweiße",
        "block": r"kreis|stadt\b|-stadt|regierungsbezirk|buchführung|blaubär|kalifornien|kokosnuss|regenwald|worksheet|"
                 r"bayerischer wald|oberpfälzer|thüringer wald|teutoburger|rübezahl|dissen",
    },
}


def render_saison_pages():
    """Saisonale Landingpages (z. B. Herbst): Keyword-Auswahl aus dem Katalog, alle Fächer/Klassen."""
    mats = load_katalog()
    n_total = 0
    for slug, s in SAISON.items():
        sel = [m for m in mats
               if re.search(s["kw"], m["title"].lower()) and not re.search(s["block"], m["title"].lower())]
        if not sel:
            continue
        n_total += len(sel)
        andere = [o for o in SAISON if o != slug]
        links = ('<div class="filters"><div class="row">'
                 + "".join(f'<a class="chip" href="{o}.html">{SAISON_NAV[o]}</a>' for o in andere)
                 + '<a class="chip" href="neu.html">Neu erschienen</a>'
                 '<a class="chip" href="bastelvorlagen.html">Bastelvorlagen</a>'
                 '<a class="chip" href="lesespurgeschichten.html">Alle Lesespurgeschichten</a>'
                 '<a class="chip" href="materialien.html">Alle Materialien</a></div></div>')
        t = hub_texte.get(slug, len(sel), nfmt)
        desc, intro, secs, faq = s["desc"], s["intro"], None, None
        if t:
            desc, intro, secs, faq = t["desc"], t["intro"], t["sections"], t["faq"]
        else:
            lines = collections.Counter(m["line"] for m in sel)
            fb = hub_texte.fallback(s["h1"], "zu diesem Thema", _bsp_titel(sel), len(sel),
                                    hub_texte.lines_text(lines, fmt=nfmt), nfmt)
            secs = fb["sections"]
        _ls_page(slug, s["title"], s["h1"], desc, intro, sel, links, newest=True,
                 crumbs=SAISON_NAV[slug].replace("&amp;", "&"),
                 editorial=editorial_block(secs, faq), faq=faq, static_max=HUB_STATIC_MAX)
    return n_total


def render_lesespur_pages():
    """Hub + Landingpages je Fach und je Klasse fuer Lesespurgeschichten (SEO-Suchintention
    'Lesespurgeschichte Klasse 8 Physik'). Alle Karten verlinken direkt zum eduki-Material."""
    mats = [m for m in load_katalog() if is_lesespur(m)]
    if not mats:
        return 0
    by_fach = collections.defaultdict(list)
    by_kl = collections.defaultdict(list)
    for m in mats:
        if m.get("fach"):
            by_fach[m["fach"]].append(m)
        for n in grade_nums(m.get("grades")):
            by_kl[n].append(m)
    fach_links = "".join(
        f'<a class="chip" href="lesespurgeschichten-{slugify(f)}.html">{html.escape(f)}<span class="n">{len(v)}</span></a>'
        for f, v in sorted(by_fach.items(), key=lambda x: -len(x[1])))
    kl_links = "".join(
        f'<a class="chip" href="lesespurgeschichten-klasse-{n}.html">{n}. Kl.<span class="n">{len(by_kl[n])}</span></a>'
        for n in sorted(by_kl))
    links = (f'<div class="filters"><div class="row"><span class="flabel">Fach</span>{fach_links}</div>'
             f'<div class="row"><span class="flabel">Klasse</span>{kl_links}</div></div>')
    hub_link = '<div class="filters"><div class="row"><a class="chip" href="lesespurgeschichten.html">← Alle Lesespurgeschichten</a></div></div>'
    _ls_page("lesespurgeschichten", "Lesespurgeschichten für alle Fächer und Klassen",
             "Lesespurgeschichten",
             f"{len(mats)} Lesespurgeschichten mit drei Niveaustufen, Lageplan, Hörverstehen (QR) und Lösungswort – "
             "für Grundschule bis Sekundarstufe, alle Fächer, alle Bundesländer.",
             LS_INTRO, mats, links,
             editorial=editorial_block(LS_SECTIONS, LS_FAQ), faq=LS_FAQ)
    for f, v in by_fach.items():
        _ls_page(f"lesespurgeschichten-{slugify(f)}", f"Lesespurgeschichten {f}",
                 f"Lesespurgeschichten {f}",
                 f"{hub_texte.pl(len(v), 'Lesespurgeschichte', 'Lesespurgeschichten')} {hub_texte.fach_fuer(f)}: differenziert in drei Niveaustufen, mit Lageplan, "
                 "Hörverstehen und Lösungswort – lehrplanorientiert für alle Bundesländer und Schularten.",
                 f"Lesespurgeschichten {hub_texte.fach_fuer(f)}. " + LS_INTRO, v, hub_link,
                 editorial=ls_editorial(v, fach=f))
    for n, v in by_kl.items():
        _ls_page(f"lesespurgeschichten-klasse-{n}", f"Lesespurgeschichten Klasse {n}",
                 f"Lesespurgeschichten Klasse {n}",
                 f"{hub_texte.pl(len(v), 'Lesespurgeschichte', 'Lesespurgeschichten')} für die {n}. Klasse: drei Niveaustufen, Lageplan, Hörverstehen mit "
                 "QR-Code und Lösungswort – passend zu den Lehrplänen aller Bundesländer und Schularten.",
                 f"Lesespurgeschichten für die {n}. Jahrgangsstufe, sprachlich und inhaltlich auf das Alter abgestimmt. " + LS_INTRO,
                 v, hub_link, editorial=ls_editorial(v, klasse=n))
    return len(mats)


def write_feed(posts):
    latest = sorted(posts, key=lambda x: x["date"], reverse=True)[:50]
    items = ""
    for p in latest:
        items += (f"<item><title>{html.escape(p['title'])}</title>"
                  f"<link>{SITE}/posts/{p['slug']}.html</link>"
                  f"<guid>{SITE}/posts/{p['slug']}.html</guid>"
                  f"<description>{html.escape(p['desc'])}</description></item>\n")
    feed = (f'<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel>'
            f'<title>{SITE_NAME}</title><link>{SITE}/</link>'
            f'<description>{TAGLINE}</description><language>de</language>\n{items}</channel></rss>')
    open(os.path.join(OUT, "feed.xml"), "w", encoding="utf-8").write(feed)


I18N_FILES = []


def write_meta(posts):
    u = [f"<url><loc>{SITE}/</loc>{I18N_SITEMAP_ALT(SITE + '/')}<priority>1.0</priority></url>",
         f"<url><loc>{SITE}/impressum.html</loc></url>",
         f"<url><loc>{SITE}/ueber-mich.html</loc></url>",
         f"<url><loc>{SITE}/kontakt.html</loc></url>",
         f"<url><loc>{SITE}/newsletter.html</loc></url>",
         f"<url><loc>{SITE}/empfehlungen.html</loc></url>",
         f"<url><loc>{SITE}/datenschutz.html</loc></url>"]
    u += [f"<url><loc>{x}</loc>{I18N_SITEMAP_ALT(x)}<priority>0.8</priority></url>" for x in EXTRA_URLS]
    for p in posts:
        u.append(f"<url><loc>{SITE}/posts/{p['slug']}.html</loc><lastmod>{p.get('lastmod') or p['date']}</lastmod></url>")
    open(os.path.join(OUT, "sitemap-seiten.xml"), "w", encoding="utf-8").write(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
        + "\n".join(u) + "\n</urlset>")
    mfiles, today = write_material_sitemaps()
    open(os.path.join(OUT, "sitemap.xml"), "w", encoding="utf-8").write(
        '<?xml version="1.0" encoding="UTF-8"?>\n<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(f"<sitemap><loc>{SITE}/{f}</loc><lastmod>{today}</lastmod></sitemap>" for f in ["sitemap-seiten.xml"] + mfiles + I18N_FILES)
        + "\n</sitemapindex>")
    # SEO 01.11.: Sitemap-Index + Sprach-Sitemaps einzeln (Bing/Yandex lesen robots.txt-Sitemaps direkt)
    open(os.path.join(OUT, "robots.txt"), "w", encoding="utf-8").write(
        "User-agent: *\nAllow: /\n"
        + "".join(f"Sitemap: {SITE}/{f}\n" for f in ["sitemap.xml"] + list(I18N_FILES)))
    if BING_VERIFY:   # Bing Webmaster Tools: XML-Datei-Methode (Inhalt = Code aus Bing, siehe Bericht)
        open(os.path.join(OUT, "BingSiteAuth.xml"), "w", encoding="utf-8").write(
            f'<?xml version="1.0"?>\n<users>\n\t<user>{BING_VERIFY}</user>\n</users>')
    open(os.path.join(OUT, ".nojekyll"), "w").write("")


def build_foot_cols():
    mats = katalog_de()
    fach_c = collections.Counter(m["fach"] for m in mats if m.get("fach"))
    kl_c = collections.Counter()
    for m in mats:
        for n in grade_nums(m.get("grades")):
            kl_c[n] += 1
    f_links = " · ".join(f'<a href="{fach_slug(f)}.html">{html.escape(f)}</a>'
                         for f, n in sorted(fach_c.items(), key=lambda x: -x[1]) if n >= 10)
    k_links = " · ".join(f'<a href="klasse-{n}.html">Klasse {n}</a>' for n in sorted(kl_c) if kl_c[n] >= 10)
    a_links = (' · '.join(f'<a href="{href}">{name}</a>' for name, href, _ in LINE_META.values())
               + (' · <a href="berufsschule.html">Berufsschule</a>' if len(lernpakete()) >= BS_MIN_HUB else "")
               + (' · <a href="lernvideos.html">Lernvideos</a>' if sum(1 for e in lernpakete() if e["yt_id"]) >= LV_MIN_HUB else "")
               + ' · <a href="lehrplan-themen.html">Lehrplanthemen</a> · <a href="neu.html">Neu erschienen</a> · <a href="herbst.html">Herbst</a> · <a href="advent-winter.html">Advent &amp; Winter</a> · <a href="english-worksheets.html">English</a> · <a href="blog.html">Blog</a> · <a href="newsletter.html">Newsletter</a> · <a href="kontakt.html">Kontakt</a>')
    return (f'<div class="fcols"><div><h4>Nach Fach</h4><p>{f_links}</p></div>'
            f'<div><h4>Nach Klasse</h4><p>{k_links}</p></div>'
            f'<div><h4>Materialarten</h4><p>{a_links}</p></div></div>')


# ---------------------------------------------------------------- Material-Detailseiten (Rat 13.09.)
MAT_DIR = os.path.join(OUT, "material")
MAT_MIN_DESC = 300   # Volltexte aus _katalog_desc.json (13.09.)


def is_free(m):
    return str(m.get("is_free")) in ("True", "true", "1")


_AKTION = None
def in_aktion(m):
    """15.11. (Auftrag B): Material in laufender/naher Gratis- oder Rabatt-Aktion zeigt keinen festen Preis (Seite wird nur 1x taeglich
    gebaut, der Preis wechselt auf eduki stundengenau). Quelle: Skripte/uebergabe/aktion_preise.json =
    [{"id": "2398100", "seit": "2026-11-15T09:00", "bis": "2026-11-16T09:00"}, ...] (pflegt Fenster B).
    Fenster: 36 h vor 'seit' bis 36 h nach 'bis'. Datei fehlt/defekt -> keine Wirkung."""
    global _AKTION
    if _AKTION is None:
        _AKTION = {}
        try:
            now = datetime.datetime.now(); pad = datetime.timedelta(hours=36)
            for e in json.load(open("C:/Skripte/uebergabe/aktion_preise.json", encoding="utf-8")):
                try:
                    if datetime.datetime.fromisoformat(e["seit"]) - pad <= now <= datetime.datetime.fromisoformat(e["bis"]) + pad:
                        _AKTION[str(e["id"])] = 1
                except Exception: pass
        except Exception: pass
    return str(m.get("id")) in _AKTION


_GRATIS_BIS = None
def gratis_bis(m):
    """16.11. (Auftrag C): befristet gratis (Kulanz/Aktion). Quelle: C:/Skripte/uebergabe/gratis_bis.json =
    [{"id": "2398100", "bis": "2026-11-17T09:00"}, ...]. Solange 'bis' in der Zukunft liegt, zeigt die Seite
    'Kostenlos bis TT.MM., HH:MM Uhr' und Preis 0. Datei fehlt/defekt -> keine Wirkung."""
    global _GRATIS_BIS
    if _GRATIS_BIS is None:
        _GRATIS_BIS = {}
        try:
            now = datetime.datetime.now()
            for e in json.load(open("C:/Skripte/uebergabe/gratis_bis.json", encoding="utf-8")):
                try:
                    b = datetime.datetime.fromisoformat(e["bis"])
                    if now < b: _GRATIS_BIS[str(e["id"])] = b
                except Exception: pass
        except Exception: pass
    return _GRATIS_BIS.get(str(m.get("id")))


def price_label(m):
    if is_free(m):
        return "Kostenlos"   # 09.11.: kein Preis bei Gratis-Material
    if gratis_bis(m):
        return "Kostenlos bis " + gratis_bis(m).strftime("%d.%m., %H:%M Uhr")
    if in_aktion(m):
        return "Aktionspreis – aktueller Preis auf eduki"
    try:
        p = float(m.get("price") or 0)
    except Exception:
        p = 0
    return (f"{p:.2f} €".replace(".", ",")) if p > 0 else "0,00 €"


def mat_path(m):
    return f"material/{m['id']}-{m['slug']}.html"


_CAMEL_OK = ("PowerPoint", "WhatsApp", "YouTube", "LearningApps", "TikTok", "OneNote", "GeoGebra", "BookCreator",
             "LehrplanPLUS", "iPad", "OneDrive", "GoodNotes")


def desc_norm(desc):
    """27.10.: eduki-Texte kommen oft ohne Zeilenumbrueche (Aufzaehlungen/Saetze zusammengeklebt).
    Umbrueche vor Aufzaehlungszeichen, Sterne-Stufen und nach Satzenden ohne Leerzeichen einfuegen."""
    t = (desc or "").replace("\r", "")
    keep = {}
    for i, w in enumerate(_CAMEL_OK):
        if w in t:
            keep[f"\x00{i}\x00"] = w; t = t.replace(w, f"\x00{i}\x00")
    for j, w in enumerate(sorted(set(re.findall(r"#\w+", t)), key=len, reverse=True)):
        keep[f"\x01{j}\x01"] = w; t = t.replace(w, f"\x01{j}\x01")
    t = re.sub(r"\s*•\s*", "\n• ", t)
    t = re.sub(r"(?<=[^\s★(/\n])(★{1,3})(?=\s)", r"\n\1", t)
    t = re.sub(r"(?<=[a-zäöüß)]{2}[.!?:])(?=[A-ZÄÖÜ][a-zäöüß])", "\n", t)
    t = re.sub(r"(?<=[a-zäöüß]{3})(?=[A-ZÄÖÜ][a-zäöüß]{2,})", "\n", t)
    for k, w in keep.items():
        t = t.replace(k, w)
    t = re.sub(r"(?:[ \t]*#\w+){3,}[ \t]*", " ", t)   # Hashtag-Bloecke (eduki-SEO) nicht als Fliesstext zeigen
    return re.sub(r"[ \t]+\n", "\n", t).strip()


def desc_paras(desc):
    parts = [x.strip() for x in re.split(r"\n\s*\n|\n", desc_norm(desc)) if x.strip()]
    out, ul = "", []
    for x in parts + [""]:
        if x.startswith(("• ", "★")):
            ul.append(x.lstrip("• ").strip()); continue
        if ul:
            out += "<ul>" + "".join(f"<li>{html.escape(li)}</li>" for li in ul) + "</ul>"; ul = []
        if x:
            out += f"<p>{html.escape(x)}</p>"
    return out


def register_material_pages():
    """Vor dem Rendern der Karten aufrufen: welche Materialien bekommen eine Detailseite."""
    MAT_PAGES.clear()
    for m in katalog_de():
        if len((m.get("desc") or "").strip()) >= MAT_MIN_DESC:
            MAT_PAGES[m["id"]] = mat_path(m)
    return len(MAT_PAGES)


MAT_CSS = """<style>
.mat{max-width:1120px;margin:0 auto;padding:36px 22px 60px}
.mat .crumbs{margin-bottom:18px}
.mat-top{display:grid;grid-template-columns:minmax(0,5fr) minmax(0,6fr);gap:40px;align-items:start}
.mat-cover img{width:100%;height:auto;border-radius:20px;box-shadow:0 20px 60px rgba(0,0,0,.12);display:block}
.mat h1{font-size:clamp(28px,3.6vw,42px);line-height:1.08;letter-spacing:-.025em;margin:0 0 10px}
.mat .meta{color:var(--muted);font-size:15px;margin:0 0 18px}
.mat .meta a{color:inherit}
.mat .buy{display:flex;align-items:center;gap:18px;flex-wrap:wrap;margin:18px 0 26px}
.mat .price{font-size:30px;font-weight:700;letter-spacing:-.02em}
.mat .desc p{font-size:17px;line-height:1.65;margin:0 0 14px}
.mat .facts{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:12px;margin:26px 0}
.mat .facts div{background:rgba(127,127,127,.08);border-radius:14px;padding:12px 14px;font-size:14px}
.mat .facts b{display:block;font-size:12px;text-transform:uppercase;letter-spacing:.06em;color:var(--muted);margin-bottom:4px}
.mat h2{font-size:24px;letter-spacing:-.02em;margin:46px 0 16px}
@media(max-width:820px){.mat-top{grid-template-columns:1fr}}
</style>"""


# SEO 01.11.2026 (_seo_bericht_20261101.md): Suchmuster der Lehrkraefte laut Google-Autocomplete =
# "<Thema> Arbeitsblatt", "... Klasse N", "... PDF", "... kostenlos". Title: Originaltitel vorn, dann nur so viele
# Zusaetze, wie in ~68 Zeichen passen (Google schneidet sonst ab). H1 bleibt der Originaltitel.
SEO_TITLE_MAX = 68
_SEO_TYP_RE = re.compile(r"arbeitsbl|lesespur|rechenwelt|lesespaziergang|bastel|pr(ü|ue)fung|w(ö|oe)rterheft|test\b", re.I)


SEO_LINE_DE = {"lueckentext": "Lückentext-Arbeitsblatt", "lesespur": "Lesespurgeschichte", "pt": "Prüfungstraining",
               "rechenwelt": "Rechenwelt (Mathe-Rollenspiel)", "lesespaziergang": "Lesespaziergang", "basteln": "Bastelvorlage mit Sachtext"}


def seo_title_de(m, nums):
    t = re.sub(r"\s+", " ", m["title"]).strip()
    kl = (f"Klasse {nums[0]}" if len(nums) == 1 else f"Klasse {nums[0]}–{nums[-1]}") if nums else ""
    if m.get("line") == "lueckentext" and " Lückentext" in t:   # 4.500 Seiten "<Thema> Lückentext mit Wortspeicher ..."
        base = t.split(" Lückentext")[0].strip(" –-") + " – Lückentext-Arbeitsblatt"
        for z in ((" " + kl) if kl else "", " mit Hörverstehen", " (PDF)", " | Snice"):
            if z and len(base) + len(z) <= SEO_TITLE_MAX:
                base += z
        return base
    typ = "" if _SEO_TYP_RE.search(t) else ("Kostenloses Arbeitsblatt" if is_free(m) else "Arbeitsblatt")
    zus = []
    if typ or (kl and "klasse" not in t.lower()):
        zus.append(" – " + " ".join(x for x in (typ, kl if "klasse" not in t.lower() else "") if x))
    zus += [" – PDF" if t.endswith(")") else " (PDF)", " | Snice"]
    for z in zus:
        if len(t) + len(z) <= SEO_TITLE_MAX:
            t += z
    return t


def seo_desc_de(m, fach, nums, desc):
    kl = (f"Klasse {nums[0]}" if len(nums) == 1 else f"Klasse {nums[0]}–{nums[-1]}") if nums else ""
    los = " mit Lösungen" if re.search(r"l(ö|oe)sung", desc, re.I) else ""
    art = SEO_LINE_DE.get(m.get("line")) or f"Arbeitsblatt {fach}"
    tl0 = re.sub(r"\s+", " ", m["title"]).strip()
    teile = [x.strip(" –-:") for x in re.split(r" Lückentext| – |: | \(", tl0) if x.strip(" –-:")] or [tl0]
    thema = teile[0]
    if len(teile) > 1 and re.match(r"(?i)(lesespaziergang|rechenwelt|bastel|lesespur|prüfungstraining|quali|msa)\b", thema):
        thema = teile[1]   # "Lesespaziergang: Blätter und Bäume ..." -> Thema = 2. Teil
    pre = (f"{'Kostenlos: ' if is_free(m) else ''}{(thema + ' – ') if thema and len(thema) <= 50 else ''}"
           f"{art}{(' ' + kl) if kl else ''} als PDF{los}: ")
    body = re.sub(r"\s+", " ", desc_norm(desc).replace("\n• ", "; ").replace("\n", " ")).strip()
    body = re.sub(r"^.{0,170}?\|\s*mit L(ö|oe)sungen\s*", "", body)   # eduki-Kopfzeile "Thema – ... | Klasse 4–7 | mit Lösungen"
    tl = re.sub(r"\s+", " ", m["title"]).strip()
    if body.lower().startswith(tl.lower()):   # eduki-Texte beginnen oft mit dem Titel -> nicht doppeln
        body = body[len(tl):].lstrip(" –-|:;,.")
    s = pre + body
    return s if len(s) <= 158 else s[:155].rsplit(" ", 1)[0].rstrip(" ,;:–-") + " …"


def learning_ld_fields(lang, nums, typ, free, about=None):
    """schema.org LearningResource-Felder (Mehrfachtyp Product+LearningResource)."""
    d = {"learningResourceType": typ, "inLanguage": lang, "isAccessibleForFree": bool(free),
         "encodingFormat": "application/pdf"}
    if nums:
        d["educationalLevel"] = [f"Klasse {n}" if lang == "de" else f"Grade {n}" for n in nums]
    if about:
        d["about"] = {"@type": "Thing", "name": about}
    return d


def render_material_page(m, related):
    url = f"{SITE}/{mat_path(m)}"
    title = m["title"]; fach = m.get("fach", "") or "Unterricht"
    grades = as_list(m.get("grades")); nums = grade_nums(grades)
    kl = klasse_label(grades); schul = ", ".join(as_list(m.get("school_types")))
    typen = ", ".join(as_list(m.get("types"))[:4])
    eduki = f'{EDUKI_MAT}/{m["id"]}/{m["slug"]}'
    desc = (m.get("desc") or "").strip()
    meta_desc = seo_desc_de(m, fach, nums, desc)
    line_name, line_href = LINE_META.get(m.get("line"), ("Unterrichtsmaterial", "materialien.html", ""))[:2]
    price = price_label(m)
    try:
        pnum = 0 if (is_free(m) or gratis_bis(m)) else float(m.get("price") or 0)
    except Exception:
        pnum = 0
    product_ld = {"@context": "https://schema.org", "@type": ["Product", "LearningResource"], "name": title, "description": meta_desc,
                  "image": m.get("cover") or f"{SITE}/assets/logo.png", "url": url, "sku": str(m["id"]),
                  "brand": {"@type": "Brand", "name": SITE_NAME},
                  "category": f"{fach} · {kl}" if kl else fach,
                  **learning_ld_fields("de", [n for n in nums if 1 <= n <= 13], "Arbeitsblatt", pnum == 0, fach),
                  "offers": {"@type": "Offer", "price": f"{pnum:.2f}", "priceCurrency": "EUR", "url": eduki,
                             "availability": "https://schema.org/InStock", "seller": ORG_LD}}
    # SEO 01.11.: Breadcrumb + Links auf die Fach×Klasse-Hubs ("Arbeitsblätter Erdkunde Klasse 5"), sonst Klassen-Seite
    fk = [n for n in nums if (m.get("fach"), n) in fk_kombis()]
    crumbs = [("Start", f"{SITE}/"), (fach, f"{SITE}/{fach_slug(fach)}.html")]
    if fk:
        crumbs.append((f"{fach} Klasse {fk[0]}", f"{SITE}/{fk_slug(fach, fk[0])}.html"))
    crumbs.append((title, url))
    crumb_html = (f'<nav class="crumbs"><a href="../index.html">Start</a> › '
                  f'<a href="../{fach_slug(fach)}.html">{html.escape(fach)}</a> › '
                  + (f'<a href="../{fk_slug(fach, fk[0])}.html">Klasse {fk[0]}</a> › ' if fk else "")
                  + f'<a href="../{line_href}">{html.escape(line_name)}</a></nav>')
    kl_links = " · ".join((f'<a href="../{fk_slug(fach, n)}.html">{html.escape(fach)} Klasse {n}</a>' if n in fk
                           else f'<a href="../klasse-{n}.html">Klasse {n}</a>') for n in nums if 1 <= n <= 13)
    cover = (f'<div class="mat-cover"><img src="{html.escape(m["cover"])}" alt="{html.escape(title)} – Vorschau" width="600" height="850"></div>'
             if m.get("cover") else "")
    rel_html = "".join(cat_card_html(r, root="../") for r in related)
    _pz = POST_ZU_MAT.get(m["id"])
    idee_html = (f'<p class="meta"><a href="../posts/{_pz["slug"]}.html">Unterrichtsideen zu diesem Thema →</a></p>\n' if _pz else "")
    facts ="".join(f"<div><b>{k}</b>{html.escape(v)}</div>" for k, v in
                    (("Fach", fach), ("Klasse", kl or "–"), ("Schulform", schul or "–"), ("Materialart", typen or line_name))
                    if v)
    body = f"""{MAT_CSS}
<main class="mat">
{crumb_html}
<div class="mat-top">
{cover}
<div>
<h1>{html.escape(title)}</h1>
<p class="meta">{html.escape(fach)}{(" · " + html.escape(kl)) if kl else ""}{(" · " + html.escape(schul)) if schul else ""} · {html.escape(line_name)}</p>
<div class="buy"><span class="price">{price}</span><a class="btn" href="{eduki}" target="_blank" rel="noopener">Material auf eduki ansehen</a></div>
<div class="desc">{desc_paras(desc)}</div>
<div class="facts">{facts}</div>
<p class="meta">Passende Übersichten: <a href="../{fach_slug(fach)}.html">{html.escape(fach)}</a>{(" · " + kl_links) if kl_links else ""} · <a href="../{line_href}">{html.escape(line_name)}</a>{_lp("mat_links", m)}</p>
</div>
</div>
{idee_html}{__import__("gratis_aktionen").box("../") if (is_free(m) or gratis_bis(m)) else ""}{"<h2>Ähnliche Materialien</h2><div class='grid'>" + rel_html + "</div>" if related else ""}
</main>
"""
    page = head(seo_title_de(m, [n for n in nums if 1 <= n <= 13]), meta_desc, url, m.get("cover"), root="../",
                extra_ld=[product_ld, breadcrumb_ld(crumbs)], title_raw=True, og_type="article") + body + foot("../")
    open(os.path.join(MAT_DIR, os.path.basename(mat_path(m))), "w", encoding="utf-8").write(page)


def render_material_pages():
    os.makedirs(MAT_DIR, exist_ok=True)
    mats = [m for m in katalog_de() if m["id"] in MAT_PAGES]
    by_fach = collections.defaultdict(list)
    for m in mats:
        by_fach[m.get("fach", "")].append(m)
    for m in mats:
        nums = set(grade_nums(as_list(m.get("grades"))))
        cands = [x for x in by_fach[m.get("fach", "")] if x is not m]

        def score(x):
            return ((x.get("line") == m.get("line")) * 2
                    + (bool(nums & set(grade_nums(as_list(x.get("grades")))))) * 1
                    + (0.5 if x.get("cover") else 0))
        cands.sort(key=lambda x: (-score(x), -int(x["id"])))
        render_material_page(m, PASSEND.fuer_material(m) if PASSEND else cands[:8])
    # 16.10.: Detailseiten offline gegangener/umbenannter Materialien entfernen (generierte Artefakte)
    keep = {os.path.basename(mat_path(m)) for m in mats}
    import i18n_build as _I   # 02.11.: Weiterleitungs-Stub statt 404 (Ziel: Fachseite des inaktiven Materials, sonst materialien.html)
    _I.moved_load()
    alle = {str(m.get("id")): m for m in load_katalog()}
    # 18.11.: Schutz gegen lueckenhaften Katalogabruf (14:08 wurden 229 Live-Seiten faelschlich zu Weiterleitungen, Kundenlinks liefen ins Leere):
    # eine Seite wird erst stillgelegt, wenn sie in 3 Laeufen an 2 verschiedenen Tagen fehlt; fehlen in einem Lauf mehr als 25 neu, wird gar nichts stillgelegt (Alarm).
    _fp = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_retire_zaehler.json")
    try: _fz = json.load(open(_fp, encoding="utf-8"))
    except Exception: _fz = {}
    _heute = datetime.date.today().isoformat()
    _kand = [f for f in glob.glob(os.path.join(MAT_DIR, "*.html")) if os.path.basename(f) not in keep and not _I.is_stub(f)]
    _kn = {os.path.basename(f) for f in _kand}
    _fz = {k: v for k, v in _fz.items() if k in _kn}
    _neu = [k for k in _kn if k not in _fz]
    _sperre = len(_neu) > 25
    if _sperre:
        try: open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Skripte", "ALARM.txt"), "a", encoding="utf-8").write(f"{_heute} HOMEPAGE-RETIRE-SPERRE: {len(_neu)} Detailseiten fehlen ploetzlich im Katalog - nichts stillgelegt, Katalogabruf pruefen"+chr(10))
        except Exception: pass
        print("RETIRE-SPERRE:", len(_neu), "Seiten fehlen neu im Katalog, nichts stillgelegt")
    else:
        for k in _kn:
            e = _fz.setdefault(k, {"n": 0, "tage": []}); e["n"] += 1
            if _heute not in e["tage"]: e["tage"].append(_heute)
    json.dump(_fz, open(_fp, "w", encoding="utf-8"), ensure_ascii=False)
    for f in _kand:
        e = _fz.get(os.path.basename(f))
        if _sperre or not e or e["n"] < 3 or len(e["tage"]) < 2:
            continue
        mid = os.path.basename(f).split("-", 1)[0]; m0 = alle.get(mid, {})
        tgt = f"{fach_slug(m0['fach'])}.html" if m0.get("fach") and os.path.exists(os.path.join(OUT, f"{fach_slug(m0['fach'])}.html")) else "materialien.html"
        if not _I.retire("de", "material/" + os.path.basename(f), tgt, m0.get("fach") or "Materialien"):
            os.remove(f)
    _I.moved_save()
    return len(mats)


_LM = None


def _mat_lastmod(m, today):
    """P3-LASTMOD 27.10.: echtes Aenderungsdatum je Material (Hash aus Titel/Text/Preis/Cover), gespeichert in _lastmod.json.
    Taeglich 'heute' fuer 6.000 URLs ist ungenau -> Google ignoriert lastmod dann ganz."""
    global _LM
    p = os.path.join(OUT, "_lastmod.json")
    if _LM is None:
        try: _LM = json.load(open(p, encoding="utf-8"))
        except Exception: _LM = {}
    h = hashlib.md5(("|".join(str(m.get(k, "")) for k in ("title", "desc", "price", "cover")) + SEO_REV).encode("utf-8")).hexdigest()[:12]
    e = _LM.get(str(m["id"]))
    if not e or e[0] != h:
        _LM[str(m["id"])] = e = [h, today]
    return e[1]


def _lastmod_speichern():
    if _LM is not None:
        json.dump(_LM, open(os.path.join(OUT, "_lastmod.json"), "w", encoding="utf-8"), separators=(",", ":"))


def write_material_sitemaps():
    """Sitemap-Index: sitemap.xml -> sitemap-seiten.xml + sitemap-material-N.xml (2.000 je Datei, Lesespuren zuerst)."""
    mats = [m for m in katalog_de() if m["id"] in MAT_PAGES]
    mats.sort(key=lambda m: (LINE_ORDER.get(m.get("line"), 9), -int(m["id"])))
    today = datetime.date.today().isoformat()
    files = []
    for i in range(0, len(mats), 2000):
        chunk = mats[i:i + 2000]; name = f"sitemap-material-{i // 2000 + 1}.xml"
        open(os.path.join(OUT, name), "w", encoding="utf-8").write(
            '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            + "\n".join(f"<url><loc>{SITE}/{mat_path(m)}</loc><lastmod>{_mat_lastmod(m, today)}</lastmod></url>" for m in chunk)
            + "\n</urlset>")
        files.append(name)
    _lastmod_speichern()   # P3-LASTMOD-SAVE
    for f in glob.glob(os.path.join(OUT, "sitemap-material-*.xml")):
        if os.path.basename(f) not in files:
            os.remove(f)
    return files, today


def main():
    global FOOT_COLS
    os.makedirs(POSTS_DIR, exist_ok=True)
    FOOT_COLS = build_foot_cols()
    import sys, i18n_build   # 27.10.: Sprachversionen /en/ /es/ /fr/ /it/
    n_i18n = i18n_build.prepare(sys.modules[__name__])
    register_material_pages()
    import lehrplan_seiten; lehrplan_seiten.prepare(globals())   # 10.11.: Lehrplan-Themenseiten (Zuordnung vor allen Hubs)
    posts = load_posts()
    global PASSEND
    try:   # 17.11. (Nutzerauftrag): thematisch passendes Material auf Blog- und Detailseiten
        import passend
        _zus = {}
        for p in posts:
            for mid in _MAT_ID_RE.findall((p.get("eduki") or "") + " " + p["body_md"])[:1]:
                _zus[mid] = _zus.get(mid, "") + " " + p["body_md"]; POST_ZU_MAT.setdefault(mid, p)
        PASSEND = passend.Passend([m for m in katalog_de() if m["id"] in MAT_PAGES], grade_nums, as_list, STOP, _zus)
    except Exception as e:
        PASSEND = None; print("WARNUNG passend.py:", repr(e), flush=True)
    for p in posts:
        render_post(p)
    nmat = render_finder()
    render_index(posts)
    n_reihen = render_reihe_pages()
    n_neu = render_neu_page()
    n_blog = render_blog_index(posts)
    faecher = render_fach_pages()
    klassen = render_klasse_pages()
    fk = render_fachklasse_pages()
    n_pt, n_lt, n_gratis, n_en = render_line_pages()
    nls = render_lesespur_pages()
    nsa = render_saison_pages()
    n_pk = render_materialpakete()   # 19.11.: Materialpakete-Uebersicht + Fach-/Klassenseiten
    n_bs, n_lv = render_berufsschule_lernvideos()   # SEO 02.11.: Berufsschule/Lernvideos (erst ab Mindestmenge)
    import baukasten_seiten; baukasten_seiten.render(globals())   # 09.11.: Gratis-Baukasten
    import escape_seiten; escape_seiten.render(globals())   # 09.11.: Escape-Room Winter gratis
    lehrplan_seiten.render(globals())   # 10.11.: Lehrplan-Themenseiten + Uebersicht
    import wissen_seiten; wissen_seiten.render(globals())   # 17.11.: Wissens-Seiten (Textquelle der Hoerblaetter)
    import noten_seiten; noten_seiten.render(globals())   # 18.11.: Notenrechner fuer Lehrkraefte (nur Browser, keine Datenuebertragung)
    EXTRA_URLS.append(f"{SITE}/pruefungsuhr.html")
    import laender_seiten; laender_seiten.render(globals())   # 20.11.: Landessprachen-Seiten + Sprachmenue
    import tagesaktuell_seite; tagesaktuell_seite.render(globals())   # 23.11.: Tagesaktuell-Gratis-Arbeitsblaetter zum Nachrichten-Reel
    n_matpages = render_material_pages()
    import gratis_aktionen; gratis_aktionen.nachbessern(globals())   # 08.12.: Newsletter-Kasten auf statischen Gratis-Seiten
    render_page("impressum", "Impressum", f"""<h1>Impressum</h1>
<p>Angaben gemäß § 5 DDG:</p>
<p>{INHABER}<br>{ANSCHRIFT}</p>
<p><strong>Kontakt:</strong><br>E-Mail: <a href="mailto:{KONTAKT_MAIL}">{KONTAKT_MAIL}</a><br>Kontaktformular: <a href="kontakt.html">Nachricht schreiben</a></p>
<p><strong>Verantwortlich für den Inhalt</strong> nach § 18 Abs. 2 MStV: {INHABER} (Anschrift wie oben).</p>
<p>Dieser Blog verweist auf eigene Unterrichtsmaterialien im <a href="{SHOP}" rel="noopener">Snice-Shop auf eduki</a>.</p>""")
    render_page("kontakt", "Kontakt", f"""<h1>Kontakt</h1>
<p class="sub">Frage, Wunsch oder Fehler entdeckt? Schreib mir – ich antworte selbst.</p>
<style>
.kform{{max-width:640px}}.kform label{{display:block;font-weight:700;margin:14px 0 4px}}
.kform input[type=text],.kform input[type=email],.kform textarea{{width:100%;box-sizing:border-box;padding:10px 12px;border:1px solid #b8c2cc;border-radius:8px;font:inherit;background:#fff;color:#111}}
.kform textarea{{min-height:170px}}.kform .hp{{position:absolute;left:-9999px}}
.kform .ein{{display:flex;gap:10px;align-items:flex-start;font-weight:400;margin-top:16px}}.kform .ein input{{margin-top:5px}}
.kmeld{{padding:12px 14px;border-radius:8px;font-weight:700;max-width:640px;box-sizing:border-box}}
.kmeld.ok{{background:#e3f6e8;color:#14532d}}.kmeld.fehler{{background:#fde8e8;color:#7f1d1d}}
</style>
<p id="kmeld" class="kmeld" hidden></p>
<form class="kform" method="post" action="/api/kontakt">
<label for="k-name">Name (freiwillig)</label>
<input type="text" id="k-name" name="name" maxlength="120" autocomplete="name">
<label for="k-mail">E-Mail-Adresse</label>
<input type="email" id="k-mail" name="email" maxlength="200" required autocomplete="email">
<label for="k-text">Nachricht</label>
<textarea id="k-text" name="nachricht" maxlength="5000" required></textarea>
<div class="hp" aria-hidden="true"><label for="k-web">Bitte leer lassen</label><input type="text" id="k-web" name="website" tabindex="-1" autocomplete="off"></div>
<label class="ein"><input type="checkbox" name="einwilligung" value="1" required>
<span>Ich bin einverstanden, dass meine Angaben zur Beantwortung meiner Anfrage verarbeitet werden. Näheres in der <a href="datenschutz.html">Datenschutzerklärung</a>.</span></label>
<p class="btnrow"><button class="btn" type="submit">Nachricht senden</button></p>
</form>
<p>Lieber per E-Mail? <a href="mailto:{KONTAKT_MAIL}">{KONTAKT_MAIL}</a></p>
<script>(function(){{var s=new URLSearchParams(location.search).get("s"),m=document.getElementById("kmeld");if(!s||!m)return;
m.hidden=false;m.className="kmeld "+(s==="ok"?"ok":"fehler");
m.textContent=s==="ok"?"Danke! Deine Nachricht ist angekommen. Ich melde mich per E-Mail bei dir.":"Das hat leider nicht geklappt. Bitte prüfe E-Mail-Adresse, Nachricht und das Häkchen – oder schreib mir direkt per E-Mail.";}})();</script>""")
    render_page("newsletter", "Newsletter", f"""<h1>Newsletter für Lehrkräfte</h1>
<p class="sub">Etwa alle zwei Wochen eine kurze Mail: eine Idee für deinen Unterricht, Gratis-Material und Gutscheine nur für Abonnenten. Zur Begrüßung: 50-%-Gutschein und ein Wunschmaterial geschenkt.</p>
<style>
.kform{{max-width:640px}}.kform label{{display:block;font-weight:700;margin:14px 0 4px}}
.kform input[type=email],.kform input[type=text],.kform select{{width:100%;box-sizing:border-box;padding:10px 12px;border:1px solid #b8c2cc;border-radius:8px;font:inherit;background:#fff;color:#111}}
.kform .hp{{position:absolute;left:-9999px}}
.kform .ein{{display:flex;gap:10px;align-items:flex-start;font-weight:400;margin-top:16px}}.kform .ein input{{margin-top:5px}}
.kmeld{{padding:12px 14px;border-radius:8px;font-weight:700;max-width:640px;box-sizing:border-box}}
.kmeld.ok{{background:#e3f6e8;color:#14532d}}.kmeld.fehler{{background:#fde8e8;color:#7f1d1d}}
</style>
<p id="kmeld" class="kmeld" hidden></p>
<ul>
<li><strong>Kurz:</strong> in zwei Minuten gelesen, sofort im Unterricht einsetzbar.</li>
<li><strong>Gratis-Material:</strong> regelmäßig ein vollständiges Material zum Herunterladen.</li>
<li><strong>Willkommensgeschenk:</strong> Nach deiner Anmeldung bekommst du einen eigenen 50-%-Gutschein für meine Materialien bei eduki – und ein Material deiner Wahl gratis, wenn du mir verrätst, welche Fächer du unterrichtest.</li>
<li><strong>Gutscheine nur für Abonnenten:</strong> immer wieder ein 50-%-Gutschein – jeweils für kurze Zeit.</li>
<li><strong>Zuerst informiert:</strong> neue Materialien und Aktionen, bevor sie woanders stehen.</li>
</ul>
<form class="kform" method="post" action="/api/newsletter" id="nlform">
<label for="n-mail">E-Mail-Adresse</label>
<input type="email" id="n-mail" name="email" maxlength="200" required autocomplete="email">
<label for="n-vn">Dein Vorname (freiwillig – dann kann ich dich persönlich ansprechen)</label>
<input type="text" id="n-vn" name="vorname" maxlength="40" autocomplete="given-name">
<label for="n-stufe">Wo unterrichtest du? (freiwillig)</label>
<select id="n-stufe" name="schulstufe">
<option value="">– bitte wählen –</option>
<option>Grundschule</option>
<option>Sekundarstufe I</option>
<option>Berufsschule</option>
<option>Förderschule</option>
<option>Sonstiges</option>
</select>
<div class="hp" aria-hidden="true"><label for="n-web">Bitte leer lassen</label><input type="text" id="n-web" name="website" tabindex="-1" autocomplete="off"></div>
<label class="ein"><input type="checkbox" name="einwilligung" value="1" required>
<span>Ja, ich möchte den Newsletter von {SITE_NAME} per E-Mail erhalten – mit Unterrichtsideen, Gratis-Material und Hinweisen auf neue Materialien und Angebote.
Ich kann mich jederzeit über den Link in jeder Mail wieder abmelden. Näheres in der <a href="datenschutz.html">Datenschutzerklärung</a>.</span></label>
<p class="btnrow"><button class="btn" type="submit">Newsletter abonnieren</button></p>
</form>
<p><small>Nach dem Absenden bekommst du eine Mail mit einem Bestätigungslink. Erst nach deinem Klick darauf bist du angemeldet.</small></p>
<h2 id="abbestellen">Newsletter abbestellen</h2>
<p>Du möchtest keine Mails mehr? Trag deine E-Mail-Adresse ein – du wirst sofort ausgetragen. Alternativ findest du in jeder Ausgabe unten einen Abmeldelink.</p>
<p id="abmeld" class="kmeld" hidden></p>
<form class="kform" method="post" action="/api/abmelden">
<label for="a-mail">E-Mail-Adresse</label>
<input type="email" id="a-mail" name="email" maxlength="200" required autocomplete="email">
<div class="hp" aria-hidden="true"><label for="a-web">Bitte leer lassen</label><input type="text" id="a-web" name="website" tabindex="-1" autocomplete="off"></div>
<p class="btnrow"><button class="btn" type="submit">Newsletter abbestellen</button></p>
</form>
<script>(function(){{var s=new URLSearchParams(location.search).get("s"),m=document.getElementById("kmeld"),a=document.getElementById("abmeld");if(!s||!m)return;
if(s==="ab"||s==="abfehler"){{a.hidden=false;a.className="kmeld "+(s==="ab"?"ok":"fehler");
a.textContent=s==="ab"?"Erledigt – du bekommst keinen Newsletter mehr. Danke, dass du dabei warst!":"Das hat leider nicht geklappt. Bitte prüfe die E-Mail-Adresse oder schreib mir über das Kontaktformular.";return;}}
m.hidden=false;m.className="kmeld "+(s==="ok"?"ok":"fehler");
m.textContent=s==="ok"?"Fast geschafft! Ich habe dir eine Mail geschickt. Bitte klicke dort auf „Anmeldung bestätigen“ – schau auch im Spam-Ordner nach.":"Das hat leider nicht geklappt. Bitte prüfe die E-Mail-Adresse und das Häkchen und versuche es noch einmal.";
if(s==="ok"){{var f=document.getElementById("nlform");if(f)f.hidden=true;}}}})();</script>""")
    render_page("ig", "Willkommen von Instagram", f"""<style>
.igkarte{{background:#f6f1e4;border:2px solid #2f5d46;border-radius:18px;padding:22px 22px 18px;color:#2f5d46;margin:8px 0 26px}}
.igkarte h1{{margin:0 0 6px;color:#2f5d46}}.igkarte .gs{{display:flex;flex-wrap:wrap;gap:12px;margin:14px 0}}
.igkarte .g{{flex:1 1 220px;background:#2f5d46;color:#fff;border-radius:14px;padding:14px 16px}}.igkarte .g b{{display:block;font-size:19px;margin-bottom:2px}}
.igkarte .btn{{background:#2f5d46;color:#fff}}.igwege .btn{{margin:0 6px 8px 0}}
</style>
<section class="igkarte"><h1>Schön, dass du da bist!</h1>
<p>Melde dich zum Newsletter für Lehrkräfte an und spar dir ab jetzt Vorbereitungszeit: etwa alle zwei Wochen eine fertige Idee für deinen Unterricht. Als Dankeschön bekommst du sofort zwei Geschenke:</p>
<div class="gs"><div class="g"><b>50-%-Gutschein</b>persönlich für dich, für meine Materialien bei eduki</div>
<div class="g"><b>Wunschmaterial gratis</b>verrate mir deine Fächer und Klassen – du bekommst ein passendes Material geschenkt</div></div>
<p class="btnrow"><a class="btn" href="newsletter.html">Jetzt Geschenke sichern</a></p>
<p><small>Freiwillig und jederzeit abbestellbar. Alle Gratis-Materialien unten bekommst du auch ohne Anmeldung.</small></p></section>
<section class="igwege"><h2>Gratis-Material zum Sofort-Ausdrucken</h2>
<p>Fertige Materialien ohne Anmeldung: Werkstätten, Bildkarten, Lesespuren und mehr.</p>
<p><a class="btn" href="kostenlos.html">Alle kostenlosen Materialien</a> <a class="btn ghost" href="lesespurgeschichten.html">Lesespurgeschichten</a> <a class="btn ghost" href="rechenwelten.html">Rechenwelten</a> <a class="btn ghost" href="neu.html">Neu erschienen</a></p>
<h2>Material nach Fach</h2><p><a class="btn ghost" href="fach-deutsch.html">Deutsch</a> <a class="btn ghost" href="fach-mathematik.html">Mathe</a> <a class="btn ghost" href="fach-sachunterricht.html">Sachunterricht</a> <a class="btn ghost" href="fach-englisch.html">Englisch</a> <a class="btn ghost" href="fach-daz-daf.html">DaZ/DaF</a> <a class="btn ghost" href="fach-religion.html">Religion</a> <a class="btn ghost" href="fach-kunst.html">Kunst</a> <a class="btn ghost" href="fach-musik.html">Musik</a> <a class="btn ghost" href="materialien.html">Alle Fächer</a></p>
<h2>Material nach Klasse</h2><p><a class="btn ghost" href="klasse-1.html">Klasse 1</a> <a class="btn ghost" href="klasse-2.html">Klasse 2</a> <a class="btn ghost" href="klasse-3.html">Klasse 3</a> <a class="btn ghost" href="klasse-4.html">Klasse 4</a> <a class="btn ghost" href="klasse-5.html">Klasse 5</a> <a class="btn ghost" href="klasse-6.html">Klasse 6</a> </p>
<p><small>Ich bin Snice, Lehrer und Autor dieser Materialien. Mehr über mich auf der Seite <a href="ueber-mich.html">Über mich</a>.</small></p></section>""")
    render_page("newsletter-bestaetigt", "Anmeldung bestätigt", f"""<h1>Danke – du bist angemeldet!</h1>
<p class="sub">Deine Newsletter-Anmeldung ist bestätigt. In wenigen Minuten bekommst du eine Mail mit deinem Willkommensgeschenk: deinem eigenen 50-%-Gutschein.</p>
<p><strong>Dein zweites Geschenk:</strong> ein Material deiner Wahl gratis. Sag mir dafür kurz, was du unterrichtest.</p>
<p class="btnrow"><a class="btn" href="geschenk.html">Wunschmaterial aussuchen</a></p>
<p>Damit die Mails nicht im Spam landen, füge am besten <strong>{NEWSLETTER_MAIL}</strong> zu deinen Kontakten hinzu.</p>
<p class="btnrow"><a class="btn" href="index.html">Zu den Materialien</a></p>""")
    render_page("geschenk", "Dein Wunschmaterial", f"""<h1>Dein Wunschmaterial – geschenkt</h1>
<p class="sub">Als Dankeschön für deine Newsletter-Anmeldung bekommst du ein Material deiner Wahl gratis. Sag mir dafür kurz, was du unterrichtest.</p>
<style>.kform{{max-width:680px}}.kform>label,.kform legend{{display:block;font-weight:700;margin:18px 0 6px}}.kform fieldset{{border:0;padding:0;margin:0}}
.kform input[type=email],.kform input[type=text]{{width:100%;box-sizing:border-box;padding:10px 12px;border:1px solid #b8c2cc;border-radius:8px;font:inherit;background:#fff;color:#111}}
.kform .hp{{position:absolute;left:-9999px}}.gw{{display:flex;flex-wrap:wrap;gap:8px}}.gw label{{font-weight:400;border:1px solid #b8c2cc;border-radius:999px;padding:7px 13px;cursor:pointer;margin:0}}
.gw input{{margin-right:5px}}.kmeld{{padding:12px 14px;border-radius:8px;font-weight:700;max-width:680px;box-sizing:border-box}}
.kmeld.ok{{background:#e3f6e8;color:#14532d}}.kmeld.fehler{{background:#fde8e8;color:#7f1d1d}}</style>
<p id="kmeld" class="kmeld" hidden></p>
<form class="kform" method="post" action="/api/geschenk" id="gform">
<label for="g-mail">Deine E-Mail-Adresse (mit der du den Newsletter abonniert hast)</label>
<input type="email" id="g-mail" name="email" maxlength="200" required autocomplete="email">
<label for="g-vn">Dein Vorname (freiwillig)</label>
<input type="text" id="g-vn" name="vorname" maxlength="40" autocomplete="given-name">
<fieldset><legend>An welcher Schulart bist du?</legend><div class="gw"><label><input type="checkbox" name="schulart" value="Grundschule"> Grundschule</label><label><input type="checkbox" name="schulart" value="Förderschule"> Förderschule</label><label><input type="checkbox" name="schulart" value="Mittel-/Hauptschule"> Mittel-/Hauptschule</label><label><input type="checkbox" name="schulart" value="Realschule"> Realschule</label><label><input type="checkbox" name="schulart" value="Gesamt-/Gemeinschaftsschule"> Gesamt-/Gemeinschaftsschule</label><label><input type="checkbox" name="schulart" value="Gymnasium"> Gymnasium</label><label><input type="checkbox" name="schulart" value="Berufliche Schule"> Berufliche Schule</label><label><input type="checkbox" name="schulart" value="Kita/Vorschule"> Kita/Vorschule</label><label><input type="checkbox" name="schulart" value="Andere"> Andere</label></div></fieldset>
<div style="display:flex;flex-wrap:wrap;gap:0 16px"><div style="flex:1 1 230px"><label for="g-land">Bundesland <span style="font-weight:400;color:#6e6e73">(freiwillig)</span></label><select id="g-land" name="land" style="width:100%;box-sizing:border-box;padding:10px 12px;border:1px solid #b8c2cc;border-radius:8px;font:inherit;background:#fff;color:#111"><option value="">Bitte wählen</option><option>Baden-Württemberg</option><option>Bayern</option><option>Berlin</option><option>Brandenburg</option><option>Bremen</option><option>Hamburg</option><option>Hessen</option><option>Mecklenburg-Vorpommern</option><option>Niedersachsen</option><option>Nordrhein-Westfalen</option><option>Rheinland-Pfalz</option><option>Saarland</option><option>Sachsen</option><option>Sachsen-Anhalt</option><option>Schleswig-Holstein</option><option>Thüringen</option><option>Österreich</option><option>Schweiz</option><option>Anderes Land</option></select></div>
<div style="flex:1 1 230px"><label for="g-rolle">Ich bin … <span style="font-weight:400;color:#6e6e73">(freiwillig)</span></label><select id="g-rolle" name="rolle" style="width:100%;box-sizing:border-box;padding:10px 12px;border:1px solid #b8c2cc;border-radius:8px;font:inherit;background:#fff;color:#111"><option value="">Bitte wählen</option><option>Lehrkraft</option><option>Referendariat/Studium</option><option>Quer-/Seiteneinstieg</option><option>Förderlehrkraft/Schulbegleitung</option><option>Vertretungslehrkraft</option><option>Eltern/Homeschooling</option><option>Nachhilfe/Lerntherapie</option><option>Sonstiges</option></select></div></div>
<fieldset><legend>Welche Fächer unterrichtest du?</legend><div class="gw"><label><input type="checkbox" name="fach" value="Deutsch"> Deutsch</label><label><input type="checkbox" name="fach" value="Mathematik"> Mathematik</label><label><input type="checkbox" name="fach" value="Sachunterricht"> Sachunterricht</label><label><input type="checkbox" name="fach" value="Englisch"> Englisch</label><label><input type="checkbox" name="fach" value="DaZ"> DaZ</label><label><input type="checkbox" name="fach" value="Biologie"> Biologie</label><label><input type="checkbox" name="fach" value="Erdkunde"> Erdkunde</label><label><input type="checkbox" name="fach" value="Geschichte"> Geschichte</label><label><input type="checkbox" name="fach" value="Physik/Chemie"> Physik/Chemie</label><label><input type="checkbox" name="fach" value="Kunst"> Kunst</label><label><input type="checkbox" name="fach" value="Musik"> Musik</label><label><input type="checkbox" name="fach" value="Religion/Ethik"> Religion/Ethik</label><label><input type="checkbox" name="fach" value="Sport"> Sport</label><label><input type="checkbox" name="fach" value="Wirtschaft/Beruf"> Wirtschaft/Beruf</label><label><input type="checkbox" name="fach" value="Sonstiges"> Sonstiges</label></div><input class="frei" style="margin-top:8px" type="text" name="fach_frei" maxlength="80" placeholder="Anderes Fach: …" aria-label="Anderes Fach: …"></fieldset>
<fieldset><legend>In welchen Klassen?</legend><div class="gw"><label><input type="checkbox" name="klasse" value="Vorschule"> Vorschule</label><label><input type="checkbox" name="klasse" value="Klasse 1-2"> Klasse 1–2</label><label><input type="checkbox" name="klasse" value="Klasse 3-4"> Klasse 3–4</label><label><input type="checkbox" name="klasse" value="Klasse 5-6"> Klasse 5–6</label><label><input type="checkbox" name="klasse" value="Klasse 7-8"> Klasse 7–8</label><label><input type="checkbox" name="klasse" value="Klasse 9-10"> Klasse 9–10</label><label><input type="checkbox" name="klasse" value="Berufsschule"> Berufsschule</label></div><input class="frei" style="margin-top:8px" type="text" name="klasse_frei" maxlength="80" placeholder="Andere Klasse oder Lerngruppe: …" aria-label="Andere Klasse oder Lerngruppe: …"></fieldset>
<fieldset><legend>Welches Material hilft dir am meisten?</legend><div class="gw"><label><input type="checkbox" name="art" value="Arbeitsblätter"> Arbeitsblätter</label><label><input type="checkbox" name="art" value="Lesetexte/Lesespuren"> Lesetexte/Lesespuren</label><label><input type="checkbox" name="art" value="Hörverstehen"> Hörverstehen</label><label><input type="checkbox" name="art" value="Escape-Rätsel"> Escape–Rätsel</label><label><input type="checkbox" name="art" value="Spiele"> Spiele</label><label><input type="checkbox" name="art" value="Basteln"> Basteln</label><label><input type="checkbox" name="art" value="Stationen/Werkstätten"> Stationen/Werkstätten</label><label><input type="checkbox" name="art" value="Leistungsnachweise"> Leistungsnachweise</label><label><input type="checkbox" name="art" value="Vertretungsstunden"> Vertretungsstunden</label><label><input type="checkbox" name="art" value="Saisonales"> Saisonales</label></div><input class="frei" style="margin-top:8px" type="text" name="art_frei" maxlength="80" placeholder="Etwas anderes: …" aria-label="Etwas anderes: …"></fieldset>
<label for="g-thema">Welches Thema fehlt dir gerade? <span style="font-weight:400;color:#6e6e73">(freiwillig – daraus entsteht neues Material)</span></label>
<input type="text" id="g-thema" name="thema" maxlength="200" placeholder="z. B. Bruchrechnen Klasse 6, Wortarten, Mittelalter …">
<label for="g-wunsch">Dein Wunschmaterial: Materialnummer oder eduki-Link</label>
<input type="text" id="g-wunsch" name="wunsch" maxlength="300" required placeholder="z. B. 2380911">
<p><small>Die Materialnummer ist die Zahl im Link des Materials bei eduki (eduki.com/de/material/<strong>2380911</strong>/…). Such dir dein Material <a href="https://eduki.com/de/shop/400839" target="_blank" rel="noopener">in meinem eduki-Shop</a> oder hier über die <a href="index.html">Materialsuche</a> aus. Wählbar ist jedes Einzelmaterial, keine Pakete.</small></p>
<div class="hp" aria-hidden="true"><label for="g-web">Bitte leer lassen</label><input type="text" id="g-web" name="website" tabindex="-1" autocomplete="off"></div>
<p class="btnrow"><button class="btn" type="submit">Wunschmaterial anfordern</button></p>
</form>
<p><small>Deine Angaben speichere ich zu deiner Newsletter-Adresse, damit du künftig vor allem Hinweise bekommst, die zu deinen Fächern und Klassen passen. Näheres in der <a href="datenschutz.html">Datenschutzerklärung</a>. Ein Wunschmaterial je Abonnentin oder Abonnent.</small></p>
<script>(function(){{var q=new URLSearchParams(location.search),s=q.get("s"),e=q.get("e"),m=document.getElementById("kmeld"),f=document.getElementById("gform");
if(e)document.getElementById("g-mail").value=e;if(!s)return;var T={{ok:"Danke! Du bekommst in wenigen Minuten (spätestens in 48 Stunden) eine E-Mail mit deinem persönlichen Download-Link – so hast du dein Wunschmaterial sofort einsatzbereit. Schau auch im Spam-Ordner nach.",
schon:"Für diese Adresse wurde schon ein Wunschmaterial angefordert. Der Download-Link kommt per E-Mail – schau auch im Spam-Ordner nach.",
unbekannt:"Diese Adresse ist noch nicht als Newsletter-Abonnent bestätigt. Bitte melde dich zuerst zum Newsletter an und klicke auf den Bestätigungslink in der Mail.",
fehler:"Das hat leider nicht geklappt. Bitte gib Schulart, mindestens ein Fach, eine Klassenstufe und eine Materialart an – und eine gültige Materialnummer."}};
m.hidden=false;m.className="kmeld "+(s==="ok"||s==="schon"?"ok":"fehler");m.textContent=T[s]||T.fehler;if(s==="ok"||s==="schon")f.hidden=true;
if(s==="unbekannt"){{var a=document.createElement("a");a.href="newsletter.html";a.textContent=" Zur Newsletter-Anmeldung";m.appendChild(a);}}}})();</script>""")
    render_page("gutschein-blitz", "Gutschein: Schnell sein lohnt sich", f"""<h1>Schnell sein lohnt sich!</h1>
<p class="sub">Dein Gutschein: 50&nbsp;% auf alle meine Materialien bei eduki – nur 25 Einlösungen.</p>
<p style="text-align:center;font-size:2.2rem;font-weight:800;letter-spacing:.06em;border:3px dashed currentColor;border-radius:16px;padding:18px 10px;margin:22px 0">SNICE_5ZQPT4</p>
<h2>So löst du ihn ein</h2>
<ol>
<li>Such dir bei eduki aus, was du brauchst – der Gutschein gilt für <strong>alle Materialien von Snice</strong>, auch für Pakete.</li>
<li>Leg alles in den Warenkorb.</li>
<li>Gib im Warenkorb den Code <strong>SNICE_5ZQPT4</strong> ein. Der Rabatt wird am Ende abgezogen.</li>
</ol>
<p class="btnrow"><a class="btn" href="https://eduki.com/de/shop/400839">Zu meinen Materialien bei eduki</a> <a class="btn" href="advent-winter.html">Ideen für Advent und Winter</a></p>
<h2>Gut zu wissen</h2>
<ul>
<li>Der Gutschein lässt sich <strong>insgesamt 25-mal</strong> einlösen. Danach nimmt eduki ihn nicht mehr an – wer zuerst einlöst, bekommt den Rabatt.</li>
<li>Gültig bis einschließlich <strong>Montag, 23. November 2026</strong>.</li>
<li>Er gilt nur für Materialien von Snice, nicht für andere Autorinnen und Autoren.</li>
</ul>
<h2>Zu spät dran?</h2>
<p>Im <a href="newsletter.html">Newsletter</a> erfährst du als Erste oder Erster von neuen Gutscheinen und bekommst regelmäßig ein fertiges Gratis-Material.</p>""")
    render_page("ueber-mich", "Über mich", f"""<h1>Über mich</h1>
<p class="sub">Lehrer aus Leidenschaft – mit Liebe zum Detail und motivierenden Materialien für den Unterricht.</p>

<p>Hinter <strong>{SITE_NAME}</strong> steht <strong>Snice</strong>: eine Lehrkraft, die seit Jahren eigene
Unterrichtsmaterialien entwickelt – zuerst für die eigenen Klassen, inzwischen für Kolleginnen und Kollegen
in ganz Deutschland, Österreich und der Schweiz. Jedes Arbeitsblatt entsteht aus dem Unterricht heraus und
wird dort auch erprobt.</p>

<h2>Was mir wichtig ist</h2>
<p><strong>Sofort einsetzbar.</strong> Kein Material, das erst noch zusammengesucht werden muss: Jede Datei
kommt mit Lösungen, klarer Struktur und einer drucksparenden Schwarz-Weiß-Fassung.</p>
<p><strong>Differenziert.</strong> Die Lesespurgeschichten gibt es in drei Niveaus, die Lückentexte mit
Wortspeicher und Hörverstehen – damit in einer Klasse alle am selben Thema arbeiten können.</p>
<p><strong>Motivierend.</strong> Lesespuren mit Lageplan und Lösungswort, Hörtexte per QR-Code, Rätselseiten
und Ausmalbilder. Kinder merken, dass Lesen sich lohnt, wenn es zu einem Ziel führt.</p>
<p><strong>Lehrplanorientiert.</strong> Die Themen folgen den Lehrplänen der Sekundarstufe I und der
Grundschule – von den Wirbeltieren über die Prozentrechnung bis zu Wetter, Politik und Chemie.</p>

<h2>Meine Materiallinien</h2>
<ul>
<li><a href="lesespurgeschichten.html"><strong>Lesespurgeschichten</strong></a> – Lese-Abenteuer in drei
Niveaus mit farbigem Lageplan, eingebetteten Aufträgen, Hörverstehen und geheimem Lösungswort.</li>
<li><a href="pruefungstraining.html"><strong>Prüfungstraining</strong></a> – kompakte Pakete für Klasse 8–10:
Zusammenfassung, Aufgaben in Prüfungsform, Musterlösungen.</li>
<li><a href="lueckentexte.html"><strong>Lückentexte mit Hörverstehen</strong></a> – Sachtext, Wortspeicher,
Hörtext per QR-Code und Suchsel, in Minuten einsetzbar.</li>
<li><a href="rechenwelten.html"><strong>Rechenwelten</strong></a> – analoge Mathe-Rollenspiele für Klasse 1–4:
Die Klasse spielt eine Welt nach und rechnet dabei, 3-fach differenziert (★/★★/★★★).</li>
<li><a href="lesespaziergaenge.html"><strong>Lesespaziergänge</strong></a> – Lesen in Bewegung für Klasse 2–4:
zehn Bildkarten im Rundlauf, drei Lesestufen und ein Lösungswort.</li>
<li><a href="bastelvorlagen.html"><strong>Bastelvorlagen mit Sachtext</strong></a> – Basteln und Lernen für Klasse 1–4:
Bastelbogen mit Bauanleitung und ein Sachtext mit Aufgaben in drei Stufen.</li>
</ul>

<h2>Wo du mich findest</h2>
<p>Alle Materialien liegen im <a href="{SHOP}" rel="noopener">Snice-Shop auf eduki</a>. Neue Materialien,
Aktionen und Einblicke in die Entstehung gibt es auf
<a href="https://www.instagram.com/snice.eduki/" rel="noopener">Instagram</a> und
<a href="https://www.pinterest.de/sniceeduki/" rel="noopener">Pinterest</a>. Englische Materialien findest du in meinem
<a href="https://www.teacherspayteachers.com/store/snice" rel="noopener">Shop auf Teachers Pay Teachers</a>.</p>
<p>Fragen, Wünsche oder ein Fehler entdeckt? Schreib mir über das <a href="kontakt.html">Kontaktformular</a> oder an <a href="mailto:{KONTAKT_MAIL}">{KONTAKT_MAIL}</a> – ich
antworte selbst und bessere Material auch nachträglich nach. Weitere Seiten und Blogs für Lehrkräfte empfehle ich auf der Seite <a href="empfehlungen.html">Empfehlungen</a>.</p>

<p class="btnrow"><a class="btn" href="materialien.html">Alle Materialien durchsuchen</a>
<a class="more" href="rechenwelten.html">Rechenwelten ansehen</a></p>""")
    render_page("empfehlungen", "Empfehlungen: Seiten und Blogs für Lehrkräfte", f"""<h1>Empfehlungen: Seiten und Blogs für Lehrkräfte</h1>
<p>Hier sammle ich Angebote, die ich Lehrkräften guten Gewissens weiterempfehle. Die Liste wächst nach und nach; jeder Eintrag ist von Hand ausgewählt und nicht bezahlt.</p>
<h2>Kostenlose Angebote hier auf Snice Unterricht</h2>
<ul>
<li><a href="kostenlos.html"><strong>Kostenloses Unterrichtsmaterial zum Ausdrucken</strong></a> – Werkstätten, Bildkarten und Baukästen für Lehrkräfte.</li>
<li><a href="noten.html"><strong>Notenrechner für Lehrkräfte</strong></a> – Prozent-Notenschlüssel, Notenliste und Durchschnitt, ohne Anmeldung.</li>
</ul>
<h2>Blogs und Portale für Lehrkräfte</h2>
<ul>
<li><a href="https://www.lehrcare.de/en/23-blogs-von-und-fuer-lehrkraefte/" rel="noopener">Lehrcare: 23 Blogs von und für Lehrkräfte</a> – eine kommentierte Übersicht lesenswerter Lehrerblogs.</li>
<li><a href="https://www.lehrerfreund.de/newsletter" rel="noopener">Der Lehrerfreund</a> – monatlicher Newsletter und Blog für den Schulalltag.</li>
<li><a href="https://www.bildungsserver.de/" rel="noopener">Deutscher Bildungsserver</a> – das zentrale Portal für Bildungsinformationen und Materialien.</li>
<li><a href="https://wirlernenonline.de/" rel="noopener">WirLernenOnline</a> – freie Bildungsmaterialien, von Fachredaktionen geprüft.</li>
</ul>
<p>Du betreibst einen Blog oder ein Angebot für Lehrkräfte und möchtest dich austauschen? Schreib mir über das <a href="kontakt.html">Kontaktformular</a>.</p>""")
    render_page("datenschutz", "Datenschutzerklärung", f"""<h1>Datenschutzerklärung</h1>
<p><strong>Verantwortlicher:</strong> {INHABER}, E-Mail: {KONTAKT_MAIL} (Anschrift siehe <a href="impressum.html">Impressum</a>).</p>
<h2>Hosting</h2>
<p>Diese Website wird als statische Seite über <strong>GitHub Pages</strong> (GitHub, Inc., 88 Colin P. Kelly Jr. St, San Francisco, CA 94107, USA)
ausgeliefert. Beim Aufruf verarbeitet GitHub technisch notwendige Verbindungsdaten (IP-Adresse, Zeitpunkt, aufgerufene Seite, Browser)
in Server-Logs, um die Seite auszuliefern und die Sicherheit des Dienstes zu gewährleisten (Art. 6 Abs. 1 lit. f DSGVO).
Details: <a href="https://docs.github.com/de/site-policy/privacy-policies/github-general-privacy-statement" rel="noopener">GitHub Privacy Statement</a>.
GitHub ist nach dem EU-US Data Privacy Framework zertifiziert.</p>
<h2>Cloudflare (Auslieferung und Reichweitenmessung)</h2>
<p>Die Website wird über das Netzwerk von <strong>Cloudflare</strong> (Cloudflare, Inc., 101 Townsend St, San Francisco, CA 94107, USA) ausgeliefert,
das die Verbindung absichert und Angriffe abwehrt; dabei verarbeitet Cloudflare technisch notwendige Verbindungsdaten wie die IP-Adresse (Art. 6 Abs. 1 lit. f DSGVO).
Zur Reichweitenmessung nutze ich <strong>Cloudflare Web Analytics</strong>: Ein kleines Skript von static.cloudflareinsights.com erfasst anonymisiert, welche Seiten
aufgerufen werden, Ladezeit, Herkunftsseite, Land sowie Browser- und Gerätetyp. Es setzt <strong>keine Cookies</strong>, nutzt keinen lokalen Speicher,
erstellt keine Profile und verfolgt dich nicht über andere Websites; ich erhalte nur zusammengefasste Zahlen (Art. 6 Abs. 1 lit. f DSGVO, berechtigtes Interesse
an einer datensparsamen Reichweitenmessung). Cloudflare ist nach dem EU-US Data Privacy Framework zertifiziert. Details:
<a href="https://www.cloudflare.com/de-de/privacypolicy/" rel="noopener">Datenschutzerklärung von Cloudflare</a>.</p>
<h2>Keine Cookies, keine Werbung</h2>
<p>Diese Website setzt keine Cookies, verwendet keine Werbedienste und bindet keine Schriftarten von Drittanbietern ein.
Die Suche und die Filter laufen vollständig in deinem Browser; dabei werden keine Daten übertragen.</p>
<h2>Notenrechner</h2>
<p>Der <a href="noten.html">Notenrechner</a> arbeitet ausschließlich in deinem Browser. Titel, Klasse, Namen, Punkte und Noten, die du dort einträgst, werden nicht an mich oder an Dritte übertragen und nicht gespeichert, weder auf einem Server noch in deinem Browser (kein Cookie, kein lokaler Speicher). Eine technische Sperre der Seite (Content-Security-Policy) verhindert jede Datenübertragung aus dem Rechner und blockiert auch die Reichweitenmessung. Beim Schließen oder Neuladen der Seite sind alle Eingaben gelöscht. Beim Aufruf der Seite selbst fallen nur die oben unter „Hosting“ beschriebenen Zugriffsdaten an. Für das ausgedruckte oder als PDF gespeicherte Übersichtsblatt bist du selbst verantwortlich.</p>
<h2>Externe Links und eingebundene Bilder</h2>
<p>Die Vorschaubilder der Materialien werden direkt vom Marktplatz <strong>eduki</strong> (eduki GmbH, Berlin) geladen; dabei erhält eduki deine IP-Adresse.
Über die Links „Material auf eduki" gelangst du auf eduki.com; dort gelten die
<a href="https://eduki.com/de/datenschutz" rel="noopener">Datenschutzhinweise von eduki</a>.</p>
<h2>Sprachversionen und Sprachwahl</h2>
<p>Die Website gibt es auf Deutsch, Englisch, Spanisch, Französisch und Italienisch. Beim ersten Aufruf der Startseite schlägt sie anhand der
Spracheinstellung deines Browsers und des Landes, das Cloudflare für deine Verbindung ermittelt (Abruf von <code>/cdn-cgi/trace</code> auf dieser Domain),
die passende Sprachversion vor. Wählst du eine Sprache über den Umschalter, wird nur dieses Sprachkürzel im lokalen Speicher deines Browsers
(localStorage) abgelegt, damit die Wahl beim nächsten Besuch erhalten bleibt. Es wird kein Cookie gesetzt und nichts an mich übertragen; du kannst
den Eintrag jederzeit über die Browser-Einstellungen löschen (§ 25 Abs. 2 Nr. 2 TDDDG).</p>
<p>Die Vorschaubilder der englischen, spanischen, französischen und italienischen Seiten liefert diese Website selbst aus.
Über die Schaltflächen „View on TpT“, „Ver en TpT“, „Voir sur TpT“ bzw. „Vedi su TpT“ gelangst du auf teacherspayteachers.com (Teachers Pay Teachers Inc., USA),
über „Ver en eduki“, „Voir sur eduki“ bzw. „Vedi su eduki“ auf eduki.com; beide öffnen sich in einem neuen Tab. Dort gelten die Datenschutzhinweise des jeweiligen Marktplatzes.</p>
<h2>Kontakt per E-Mail und Kontaktformular</h2>
<p>Wenn du mir eine E-Mail schreibst oder das <a href="kontakt.html">Kontaktformular</a> nutzt, verarbeite ich deine Angaben (E-Mail-Adresse, Nachricht und,
falls angegeben, deinen Namen) ausschließlich zur Bearbeitung deiner Anfrage (Art. 6 Abs. 1 lit. b bzw. f DSGVO) und lösche sie, sobald sie nicht mehr benötigt werden.
Das Formular wird von <strong>Cloudflare</strong> (siehe oben) entgegengenommen und als E-Mail an mein Postfach weitergeleitet; eine Speicherung in einer
Datenbank findet nicht statt. E-Mails an Adressen dieser Domain leitet Cloudflare (Email Routing) an mein Postfach bei Google (Google Ireland Ltd., Gmail) weiter.
Das Formular setzt keine Cookies.</p>
<h2>Newsletter</h2>
<p>Wenn du dich auf der Seite <a href="newsletter.html">Newsletter</a> anmeldest, verarbeite ich deine E-Mail-Adresse und – falls du sie angibst – deinen Vornamen und deine Schulstufe,
um dir etwa alle zwei Wochen den Newsletter mit Unterrichtsideen, Gratis-Material und Hinweisen auf neue Materialien und Angebote zu schicken.
Rechtsgrundlage ist deine Einwilligung (Art. 6 Abs. 1 lit. a DSGVO). Die Anmeldung erfolgt im Double-Opt-in-Verfahren: Du bekommst eine Mail mit einem
Bestätigungslink und bist erst nach dem Klick darauf angemeldet. Zeitpunkt und IP-Adresse von Anmeldung und Bestätigung werden gespeichert, um die Einwilligung
nachweisen zu können (Art. 6 Abs. 1 lit. f DSGVO).</p>
<p>Nach der Bestätigung bekommst du als Willkommensgeschenk eine Mail mit einem persönlichen Gutscheincode; ich speichere, welcher Code deiner Adresse zugeordnet wurde.
Wenn du auf der Seite <a href="geschenk.html">Wunschmaterial</a> freiwillig angibst, an welcher Schulart und in welchem Bundesland du arbeitest, in welcher Rolle, welche Fächer und Klassen du unterrichtest, welche Materialarten und Themen dich interessieren und
welches Material du dir wünschst, speichere ich diese Angaben zu deiner Newsletter-Adresse. Ich nutze sie, um dir das Wunschmaterial per E-Mail zu schicken und um den Newsletter
auf deine Fächer und Klassen abzustimmen (Art. 6 Abs. 1 lit. a DSGVO). Die Angaben werden mit deiner Abmeldung gelöscht; du kannst sie auch jederzeit löschen lassen.</p>
<p>Den Versand übernimmt als Auftragsverarbeiter <strong>Brevo</strong> (Sendinblue GmbH, Köpenicker Straße 126, 10179 Berlin). Das Anmeldeformular liegt auf dieser Seite,
wird von Cloudflare (siehe oben) entgegengenommen und direkt an Brevo übergeben; es setzt keine Cookies und lädt keine fremden Skripte. Brevo wertet aus,
ob eine Mail geöffnet und welche Links angeklickt wurden, damit ich den Newsletter verbessern kann.</p>
<p>Du kannst deine Einwilligung jederzeit widerrufen – über den Abmeldelink am Ende jeder Mail, über das Formular <a href="newsletter.html#abbestellen">Newsletter abbestellen</a> oder mit einer Nachricht an die oben genannte E-Mail-Adresse.
Danach wird deine Adresse für den Versand gesperrt und nicht mehr angeschrieben. Ohne Bestätigung der Anmeldung wird deine Adresse nicht für den Versand genutzt.</p>
<h2>Deine Rechte</h2>
<p>Du hast das Recht auf Auskunft, Berichtigung, Löschung, Einschränkung der Verarbeitung, Datenübertragbarkeit und Widerspruch (Art. 15–21 DSGVO)
sowie das Recht auf Beschwerde bei einer Datenschutz-Aufsichtsbehörde. Wende dich dazu an die oben genannte E-Mail-Adresse.</p>
<p><small>Stand: November 2026</small></p>""")
    render_page("404", "Seite nicht gefunden", f"""<h1>Seite nicht gefunden</h1>
<p>Diese Seite gibt es nicht (mehr). Vielleicht hilft dir die Suche auf der <a href="/index.html">Startseite</a> weiter –
dort findest du alle Materialien nach Fach und Klasse.</p>
<p><a class="btn" href="/index.html">Zur Startseite</a> · <a href="/lesespurgeschichten.html">Lesespurgeschichten</a> · <a href="{SHOP}" rel="noopener">Snice-Shop auf eduki</a></p>""")
    global I18N_FILES
    import escape_seiten; escape_seiten.render_i18n(globals())   # 09.11.: Escape-Room Winter Landesseiten
    I18N_FILES, _ = i18n_build.render()
    print("i18n:", n_i18n, i18n_build.STATS.get("render"))
    print("Marktseiten hreflang:", laender_seiten.nachbessern(globals()))   # 21.11.: hreflang der Markt-Cluster in die Bestandsstartseiten
    import snice_portal_hook; print("DE-Portal:", snice_portal_hook.lauf(OUT))   # 22.12.: Codex WEB-DE-1220 R2 + WEB-REL-1220 R1
    write_feed(posts); write_meta(posts)
    print(f"OK: {len(posts)} Artikel, {nmat} DE-Materialien im Finder, {len(faecher)} Fach-Seiten, {len(klassen)} Klassen-Seiten, "
          f"PT {n_pt} / Lückentexte {n_lt} / Gratis {n_gratis} / EN {n_en}, {nls} Lesespuren, {nsa} Saison-Treffer, "
          f"{len(EXTRA_URLS)} Landingpages gesamt ({len(fk)} Fach×Klasse), {n_matpages} Material-Detailseiten, "
          f"Rechenwelten {n_reihen.get('rechenwelt', 0)} / Lesespaziergänge {n_reihen.get('lesespaziergang', 0)} / "
          f"Bastelvorlagen {n_reihen.get('basteln', 0)}, Neu {n_neu}, Blog-Index {n_blog}, Berufsschule-Lernpakete live {n_bs}, Lernvideos {n_lv}.")


if __name__ == "__main__":
    main()
