# -*- coding: utf-8 -*-
"""08.12.2026 Mobil-Umbau: (1) Newsletter-Kasten bei jedem Gratismaterial, (2) dauerhafte Gratis-Aktionen (Demokratie).
Aufruf aus build.py: box(root), aktionen_html(root), nachbessern(globals()).
Daten: _gratis_aktionen.json = Liste {titel, teaser, thumb, links:[{text,href}], pruefe:[Dateien relativ zum Repo]}.
Ein Eintrag erscheint nur, wenn alle 'pruefe'-Dateien existieren (neue Materialien einfach in die JSON eintragen).
KEIN Ablaufdatum (Nutzer 08.12.: dauerhaft online). Keine Preise in der Werbung."""
import html, json, os, re

H = os.path.dirname(os.path.abspath(__file__))
e = html.escape
MARK = 'class="nlgratis"'
_n = [0]


def box(root="", anlass="Gratis-Material"):
    """Kompakter Newsletter-Kasten (Nutzen, ohne Preis). Anmeldung wie nl_block: Double-Opt-in ueber /api/newsletter."""
    _n[0] += 1; i = _n[0]
    return f"""<aside {MARK} aria-labelledby="nlg-h{i}"><div class="nlg-in">
<p class="nlg-k">Newsletter für Lehrkräfte</p>
<h2 id="nlg-h{i}">Kein neues Gratis-Material mehr verpassen</h2>
<ul class="nlg-v"><li>Neues Gratis-Material direkt ins Postfach</li><li>Fertige Unterrichtsideen, die Vorbereitungszeit sparen</li><li>Zwei Willkommensgeschenke zur Anmeldung</li></ul>
<form method="post" action="/api/newsletter">
<label for="nlg-m{i}">Deine E-Mail-Adresse</label>
<div class="nlg-row"><input type="email" id="nlg-m{i}" name="email" maxlength="200" required autocomplete="email" placeholder="name@schule.de"><button class="btn" type="submit">Anmelden</button></div>
<div class="nlb-hp" aria-hidden="true"><label for="nlg-w{i}">Bitte leer lassen</label><input type="text" id="nlg-w{i}" name="website" tabindex="-1" autocomplete="off"></div>
<label class="nlg-ein"><input type="checkbox" name="einwilligung" value="1" required><span>Ja, ich möchte den Newsletter per E-Mail erhalten. Abmeldung jederzeit möglich. <a href="{root}datenschutz.html">Datenschutz</a></span></label>
</form>
<p class="nlg-klein">Dieses Material bleibt auch ohne Anmeldung frei. <a href="{root}newsletter.html">Mehr zum Newsletter</a></p>
</div></aside>"""


def _daten():
    p = os.path.join(H, "_gratis_aktionen.json")
    if not os.path.exists(p):
        return []
    return [a for a in json.load(open(p, encoding="utf-8"))
            if all(os.path.exists(os.path.join(H, f)) for f in a.get("pruefe", []))]


def aktionen_html(root="", titel="Aus aktuellem Anlass: Demokratie – gratis", mit_box=False):
    ak = _daten()
    if not ak:
        return ""
    k = ""
    for a in ak:
        links = "".join(f'<a class="{"pri" if j == 0 else ""}" href="{root}{e(l["href"])}"{" download" if l["href"].endswith(".pdf") else ""}>{e(l["text"])}</a>'
                        for j, l in enumerate(a["links"]))
        k += (f'<article class="akt"><img src="{root}{e(a["thumb"])}" alt="Vorschau: {e(a["titel"])}" loading="lazy" width="300" height="424">'
              f'<div class="akb"><span class="akg">Gratis</span><h3>{e(a["titel"])}</h3><p>{e(a["teaser"])}</p><div class="akl">{links}</div></div></article>')
    return (f'<section class="aktionen" id="aktionen" aria-labelledby="akt-h"><h2 id="akt-h">{e(titel)}</h2>'
            f'<p class="aksub">Dauerhaft kostenlos für deinen Unterricht, zum Ausdrucken.</p><div class="akgrid">{k}</div>'
            + (box(root) if mit_box else "") + "</section>")


# Seiten, die zusaetzlich einen Kasten bekommen (nach dem Build, idempotent)
SEITEN = ["wir-sind-bunt.html", "escape-room-winter-deutsch-klasse-5.html", "baukasten.html"]


def nachbessern(g):
    out = g["OUT"]; n = 0
    names = list(SEITEN) + [f for f in os.listdir(out) if re.match(r"baukasten-band-\d+\.html$", f)]
    for nm in names:
        p = os.path.join(out, nm)
        if not os.path.exists(p):
            continue
        h = open(p, encoding="utf-8").read()
        if MARK in h or "</main>" not in h:
            continue
        h = h.replace("</main>", box("") + "</main>", 1)
        open(p, "w", encoding="utf-8").write(h); n += 1
    print("Gratis-Newsletter-Kasten nachgetragen:", n, flush=True)
    return n
