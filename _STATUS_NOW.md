# Status snice-unterricht.eu — 20.10.2026 ~23:45

## ✅ 20.10. Neue Linien, Gratis raus, Blog-Takt (Commit afd90b69)
- Neu: `rechenwelten.html` (5 live) + `lesespaziergaenge.html` (2 live), füllen sich je Build aus dem Katalog (sonst „Erscheint in Kürze“); Kachel/Abschnitte Startseite, Nav, Footer, Über-mich. Erkennung `line_of()` per Titelmuster (Rechenwelten-Titel enthalten „Rollenspiel … 3-fach differenziert“).
- Saison auf Startseite datumsabhängig (`saison_aktuell()`): Sep/Okt Herbst/Halloween/St. Martin, 1.–11.11. beides, danach Advent bis Feb.
- Gratis/kostenlos aus Startseite/Nav/FAQ/Hero/Footer entfernt; `gratis.html` = noindex-Weiterleitung → materialien.html, nicht in Sitemap. Fix: Backspace-Zeichen in Advent-Regex → `\b` (Advent-Seite größer).
- Blog-Takt `Skripte\_blog_takt.py`: Entwürfe via ask.js → `Marketing\blog\_queue\` (zu_pruefen), Gates, Freigabe nur manuell. `_homepage_daily.py` (04:40) veröffentlicht 1 freigegebenen Beitrag/Tag vor dem Build, Nachschub bei < 5 freigegeben → Log + Zeile hier „BLOG_PRUEFEN n“. Stand: 1 veröffentlicht, 12 freigegeben. `blog.html` neu.
- Live geprüft: neue Seiten 200, Linkcheck 6364 Kacheln / 7046 Seiten 0 tot/offline.
- Offen: „Deckblatt Lesespaziergang …“-Materialien aktiv auf eduki (gefiltert), 47 Materialien laut API noch gratis, keine TpT-Links für die neuen Linien, Impressum weiter Platzhalter.

# Status snice-unterricht.eu — 16.10.2026 ~17:00

## ✅ 16.10. HTTPS + Katalog
- https läuft (Cloudflare-Proxy Apex+www, www → 301 Apex). `SITE` = https (Canonicals, Sitemap, JSON-LD, robots).
- Katalog frisch: 6466 aktiv, 6323 DE-Kacheln, 5802 Detailseiten; 68 offline + „Cover …“-Junk raus. Linkcheck https: 0 tot / 0 offline; 10 eduki-Links im Browser = richtiges Material.
- Täglich 04:40 Task `SniceHomepageDaily` (`Skripte\_homepage_daily.py`): Pull → Build → Push → Pages → Linkcheck; Fehler → `Skripte\_homepage_daily.log` + Zeile hier unten.

# Status snice-unterricht.eu — 15.09.2026 ~02:20 (QA-Prüfung, Rat)

## ✅ HEUTE
- **Vollprüfung der Website (Playwright, lokaler Build serviert):** index, materialien (Finder), material/<id>-Detailseite, Mobil 390px — **0 Konsolenfehler, kein horizontales Scrollen**. Index: Titel/Meta/Canonical/H1/Suche/Nav ok, 4 JSON-LD, alle Bilder mit Alt. Finder: Suche filtert korrekt (vulkan→5), DOM gedeckelt (performant), Direktlink eduki. Detailseite: JSON-LD WebPage+Product+BreadcrumbList, Canonical, eduki-CTA, Alt-Texte.
- **Rebuild identisch zum Live-Stand (git clean)** → nichts zu pushen; Live-Seite hat bereits diese Qualität. Build: 1012 Artikel, 6003 Materialien, 148 Landingpages (87 Fach×Klasse), 5416 Detailseiten, 495 Lesespuren.
- Rat VOR+NACH protokolliert (Lesespurgeschichten\_RAT_LOG.md, 02:10 + 02:20).

## ⛔ OFFEN (Nutzer)
- **HTTPS/Cloudflare:** braucht 1× Google-Login + API-Token (`cloudflare_api_token` in credentials.json). Danach Zone/DNS/NS/SSL per API.
- **Impressum:** weiterhin Platzhalter (kein Privatadresse-Zwang → c/o-Impressumsdienst nötig).
- **Politur (niedrige Prio, kein Fehler):** sichtbarer Breadcrumb-Pfad auf Detailseiten (Strukturdaten sind bereits vorhanden).

# Status snice-unterricht.eu — 14.09.2026 12:20

## ✅ NEU HEUTE
- **87 Landingpages „Arbeitsblätter <Fach> Klasse <n>"** (`arbeitsblaetter-<fach>-klasse-<n>.html`, Commit 85870d68): genau die Formulierung, nach der Lehrkräfte suchen. Regeln: nur Kombinationen mit ≥ 8 Materialien (FK_MIN, kein Thin Content), max. 120 Karten je Seite (FK_MAX_CARDS, Ladezeit) + Hinweis auf den Finder, ItemList- und BreadcrumbList-Strukturdaten, interne Verlinkung zu Fachseite, Klassenseite und allen Nachbarklassen desselben Fachs.
- **Über-mich** komplett neu aus dem eduki-Profil (publicName „Snice", „Lehrer aus Leidenschaft"), ohne Foto (Nutzerwunsch), mit den drei Materiallinien, Instagram und Pinterest. `ORG_LD.sameAs` enthält jetzt Shop + Instagram + Pinterest (Entitätssignal).
- **109 Blogartikel** verlinken über `post_cta()` auf die interne Material-Detailseite statt direkt zu eduki (eduki bleibt als zweiter Link) → interne Linkkraft auf die Detailseiten.
- Search Console: `pruefungstraining.html` zur Indexierung angemeldet; `materialien.html` und `fach-biologie.html` sind bereits indexiert.

## ⛔ OFFEN
- **HTTPS/Cloudflare:** Registrierung und Login sind automatisiert nicht möglich (Turnstile, danach Bot-Interstitial). Nutzer muss sich einmal mit Google anmelden und einen API-Token (Vorlage „Edit zone DNS") in `credentials.json` als `cloudflare_api_token` ablegen; danach Zone, DNS, Nameserver (netcup-TAN via Gmail) und SSL-Modus per API. Details: [[project_cloudflare_https_20260914]].
- **Impressum:** weiterhin Platzhalter statt ladungsfähiger Anschrift (Nutzer will keine Privatadresse → Impressumsservice mit c/o nötig).
- Backups von build.py: `.bak_20260913`, `.bak_about`, `.bak_fachklasse`, `.bak_20260914`.

# Status snice-unterricht.eu — 13.09.2026 21:20 (SEO-Offensive, Rat 20:15)

## ✅ HEUTE
- **Search Console:** Property `http://snice-unterricht.eu/` VERIFIZIERT (HTML-Datei `google4340d9074c6c83c3.html` im Repo — NIE löschen). `sitemap.xml` (Index) eingereicht. Befund vorher: Domain war Google KOMPLETT unbekannt („URL ist Google nicht bekannt“, keine Sitemaps). Indexierung beantragt: Startseite, klasse-8.html (Rest per Tageskontingent nachholen: lesespurgeschichten, pruefungstraining, lueckentexte, materialien, fach-biologie, gratis). Zugang: Google-Session im ChatGPT-Profil `chatgpt-bot\browser-profile` (Skripte im Session-Scratchpad `_gsc_*.py`; Suchfeld aria-label „Jede URL…“, Button-Text „Indexierung beantragen“ via `:text-matches`).
- **Material-Detailseiten:** `material/<id>-<slug>.html` für alle DE-Materialien mit Beschreibung ≥ 200 Zeichen (5.489, Commit bc0dbe70): Title/Meta/Canonical/OG, Product-JSON-LD (Preis EUR, eduki-URL), BreadcrumbList, Facts (Fach/Klasse/Schulform/Materialart), 8 ähnliche Materialien (Fach+Linie+Klasse), Links zu Fach-/Klassen-/Linien-Seite. Finder-/Landingpage-Karten verlinken jetzt auf die Detailseite (eduki-CTA dort). Sitemap-Index: `sitemap.xml` → `sitemap-seiten.xml` + `sitemap-material-1..3.xml` (Lesespuren zuerst, `lastmod`).
- **Site-URL vorübergehend http** (`SITE` in build.py), weil das GitHub-Pages-Zertifikat weiter in `authorization_created` hängt → Canonicals/Sitemap = http = Property. Nach Cert-Ausstellung: SITE zurück auf https, https-Property anlegen (gleiche HTML-Datei), Sitemap dort neu einreichen.
- **Volltext-Beschreibungen:** `Skripte\_katalog_desc_pull.py` (v1 materials API, 6 Threads, 429-Backoff, resumefähig) → `_katalog_desc.json` (gitignored); `load_katalog()` mischt sie ein. Danach `MAT_MIN_DESC` auf 300 zurück, Build, Push.
- `grade_nums`/`as_list`: Katalogfelder (String-Repr-Listen) werden jetzt korrekt geparst (Klasse 10 war vorher falsch).

- 22:20: Volltext-Rebuild live (0f493a1f, Nebel-Seite 2.437 Zeichen). Sitemap-Index erneut + 4 Teil-Sitemaps direkt eingereicht (sitemap-seiten, sitemap-material-1..3) → Teil-Sitemaps „Erfolgreich“ gelesen; Index-Status prüfen (Konnte-nicht-abgerufen = alter Fetch).

## ⛔ OFFEN
- HTTPS-Zertifikat (Nutzer: Cloudflare-Konto + Nameserver bei netcup mit TAN — einzige belastbare Lösung nach 3 Re-Requests).
- Indexierungsanträge für die restlichen Hubs (Kontingent), wöchentlicher Search-Console-Check (Seiten/Abdeckung), Backlinks: IG-Bio/Pinterest → Detailseiten.

# Status snice-unterricht.eu — 12.09.2026 18:40 (Startseite NEU, kuratiert)

## ✅ LIVE (Commit 4d7ad1f)
- **Startseite = kuratierte Landingpage (Apple-Stil, 50 KB):** Hero mit Suche (→ materialien.html?q=), 3 Nutzenkacheln, Sektionen Lesespurgeschichten / Prüfungstraining / Lückentexte (je 8 Cover-Karten + Hub-Link), Fächer-Kacheln (21), Klassen-Chips (10), Herbst-Teaser, Gratis (44), FAQ (FAQPage-Schema), Über mich. Schema.org WebSite+SearchAction, Organization, FAQPage.
- **Voll-Finder** = `materialien.html` (5.725 DE-Materialien, Suche/Filter, `?q=` vorbelegbar).
- **SEO-Landingpages:** `fach-<fach>.html` (21, mit Klassen-Filter), `klasse-<n>.html` (10), `pruefungstraining.html`, `lueckentexte.html`, `gratis.html`, `english-worksheets.html` (EN getrennt), Lesespur-Hub + 19 Unterseiten, `herbst.html`. Jede mit BreadcrumbList + ItemList, eigenem Title/Description. Footer verlinkt alle Fächer/Klassen/Materialarten. Sitemap 1.073 URLs.
- **Katalog-Bereinigung im Build (`load_katalog`)**: Junk-Titel raus („Unterrichtsmaterial", „Deckblatt …"), Titel-Dubletten → nur neueste ID (waren 23 EN-Paare + 7 DE), EN-Materialien nur auf english-worksheets. → „doppelte Vorschauen" behoben.
- `datenschutz.html`, `404.html` vorhanden.

## ⛔ OFFEN
- **HTTPS-Zertifikat** (GitHub/Let's Encrypt) seit 26.08. „authorization_created"; 12.09. 17:00 sauber neu angefordert, Task `SniceHomepageHttps` erzwingt automatisch. Bitdefender warnt Kunden bei https:// (Cert = *.github.io). DNS ist sauber (kein AAAA/CAA/DS; Health-API: alles valid). **netcup-DNS-Änderungen nicht mehr autonom möglich** (TAN kommt per Gmail, Outlook-OAuth tot). Plan B: Cloudflare (Universal SSL sofort) → braucht Cloudflare-Konto + Nameserver-Wechsel bei netcup (TAN vom Nutzer).
- eduki-Shop-Cleanup: 23 EN-Dubletten (alt+neu beide live) + 18× „Unterrichtsmaterial" + 10× „Deckblatt St" → nach Login ältere pausieren/prüfen (Datenbankmanager-Auftrag).
- Impressum-Anschrift = Platzhalter (Nutzer-Entscheidung, keine Privatadresse).

- ⛔ 27.10. 19:19 Homepage-Tageslauf: commit:  tell me who you are.

Run

  git config --global user.email "you@example.com"
  git config --global user.name "Your Name"

to set your account's default identity.
Omit --global to set the identity only in this repository.

fatal: unable to a (Log `Skripte\_homepage_daily.log`)

- ⛔ 27.10. 23:41 Homepage-Tageslauf: build.py fehlgeschlagen:  (Log `Skripte\_homepage_daily.log`)

- ⛔ 31.10. 20:46 Homepage-Tageslauf: Katalog-Pull fehlgeschlagen:                         context=self._context)
                        ^^^^^^^^^^^^^^^^^^^^^^
  File "C:\Python314\Lib\urllib\request.py", line 1324, in do_open
    raise URLError(err)
urllib.error.URLError: <urlopen erro (Log `Skripte\_homepage_daily.log`)

- ⛔ 02.11. 00:51 Homepage-Tageslauf: Katalog-Pull unplausibel (4475 aktiv statt ~7056) -> nicht uebernommen (Log `Skripte\_homepage_daily.log`)

- ⛔ 02.11. 05:33 Homepage-Tageslauf: push: fatal: unable to access 'https://github.com/Snice-Eduki/snice-unterricht.git/': Recv failure: Connection was reset (Log `Skripte\_homepage_daily.log`)

- ⛔ 02.11. 13:40 Homepage-Tageslauf: push: error: RPC failed; curl 55 Send failure: Connection was aborted
send-pack: unexpected disconnect while reading sideband packet
fatal: the remote end hung up unexpectedly (Log `Skripte\_homepage_daily.log`)

- ⛔ 02.11. 19:42 Homepage-Tageslauf: i18n-Check fehlgeschlagen -> kein Push: itemap it: 2560 URLs, 101 Alternates
Seiten 13732, interne Links 1104753, Ziele 20385
FEHLER: {'privatadresse': 3}
  privatadresse ['https://snice-unterricht.eu/es/p/2088338-distrito-de-danubio-ries.html: Gunze (Log `Skripte\_homepage_daily.log`)

- ⛔ 03.11. 16:02 Homepage-Tageslauf: Linkcheck: 800 tot, 0 offline, 0 Junk  (Log `Skripte\_homepage_daily.log`)

- ⛔ 05.11. 19:48 Homepage-Tageslauf: Pages-Build errored: {'message': 'Page build failed.'} (Log `Skripte\_homepage_daily.log`)

- ⛔ 06.11. 19:42 Homepage-Tageslauf: Pages-Build errored: {'message': 'Page build failed.'} (Log `Skripte\_homepage_daily.log`)

- ⛔ 06.11. 23:36 Homepage-Tageslauf: Pages-Build errored: {'message': 'Page build failed.'} (Log `Skripte\_homepage_daily.log`)

- ⛔ 07.11. 17:54 Homepage-Tageslauf: Command '['C:\\Python314\\python.exe', '-X', 'utf8', 'build.py']' timed out after 2400 seconds (Log `Skripte\_homepage_daily.log`)

- ⛔ 08.11. 04:33 Homepage-Tageslauf: BLOG_PRUEFEN 3 – Entwuerfe in Marketing\blog\_queue pruefen/freigeben (_blog_takt.py) (Log `Skripte\_homepage_daily.log`)

- ⛔ 08.11. 14:01 Homepage-Tageslauf: Command '['C:\\Python314\\python.exe', '-X', 'utf8', '_homepage_i18n_check.py', 'C:\\Claude-Arbeitsblätter\\snice-unterricht']' timed out after 1800 seconds (Log `Skripte\_homepage_daily.log`)

- ⛔ 09.11. 02:16 Homepage-Tageslauf: Command '['C:\\Python314\\python.exe', '-X', 'utf8', '_homepage_i18n_check.py', 'C:\\Claude-Arbeitsblätter\\snice-unterricht']' timed out after 1800 seconds (Log `Skripte\_homepage_daily.log`)

- ⛔ 09.11. 04:34 Homepage-Tageslauf: BLOG_PRUEFEN 6 – Entwuerfe in Marketing\blog\_queue pruefen/freigeben (_blog_takt.py) (Log `Skripte\_homepage_daily.log`)

- ⛔ 09.11. 07:52 Homepage-Tageslauf: i18n-Check fehlgeschlagen -> kein Push: ', 'https://snice-unterricht.eu/en/winter-escape-room-english-year-6.html -> ../reading-comprehension-worksheets.html', 'https://snice-unterricht.eu/en/winter-escape-room-english-year-6.html -> ../bundles.html' (Log `Skripte\_homepage_daily.log`)

- ⛔ 09.11. 08:27 Homepage-Tageslauf: i18n-Check fehlgeschlagen -> kein Push: ', 'https://snice-unterricht.eu/en/winter-escape-room-english-year-6.html -> ../reading-comprehension-worksheets.html', 'https://snice-unterricht.eu/en/winter-escape-room-english-year-6.html -> ../bundles.html' (Log `Skripte\_homepage_daily.log`)

- ⛔ 09.11. 20:35 Homepage-Tageslauf: Pages nach 45 Min nicht live (Log `Skripte\_homepage_daily.log`)

- ⛔ 10.11. 01:37 Homepage-Tageslauf: Command '['C:\\Python314\\python.exe', '-X', 'utf8', 'build.py']' timed out after 2400 seconds (Log `Skripte\_homepage_daily.log`)

- ⛔ 10.11. 04:37 Homepage-Tageslauf: Pages nach 45 Min nicht live (Log `Skripte\_homepage_daily.log`)

- ⛔ 10.11. 08:32 Homepage-Tageslauf: Pages nach 45 Min nicht live (Log `Skripte\_homepage_daily.log`)

- ⛔ 11.11. 20:48 Homepage-Tageslauf: Katalog-Pull unplausibel (5939 aktiv statt ~8489) -> nicht uebernommen (Log `Skripte\_homepage_daily.log`)

- ⛔ 12.11. 02:48 Homepage-Tageslauf: Katalog-Pull unplausibel (6931 aktiv statt ~8487) -> nicht uebernommen (Log `Skripte\_homepage_daily.log`)

- ⛔ 12.11. 03:43 Homepage-Tageslauf: Katalog-Pull unplausibel (6375 aktiv statt ~8487) -> nicht uebernommen (Log `Skripte\_homepage_daily.log`)

- ⛔ 12.11. 20:48 Homepage-Tageslauf: Katalog-Pull unplausibel (6725 aktiv statt ~8501) -> nicht uebernommen (Log `Skripte\_homepage_daily.log`)

- ⛔ 13.11. 02:48 Homepage-Tageslauf: Katalog-Pull unplausibel (6868 aktiv statt ~8506) -> nicht uebernommen (Log `Skripte\_homepage_daily.log`)

- ⛔ 13.11. 05:02 Homepage-Tageslauf: BLOG_PRUEFEN 6 – Entwuerfe in Marketing\blog\_queue pruefen/freigeben (_blog_takt.py) (Log `Skripte\_homepage_daily.log`)

- ⛔ 13.11. 08:48 Homepage-Tageslauf: Katalog-Pull unplausibel (7116 aktiv statt ~8516) -> nicht uebernommen (Log `Skripte\_homepage_daily.log`)

- ⛔ 14.11. 04:34 Homepage-Tageslauf: Command '['C:\\Python314\\python.exe', '-X', 'utf8', '_homepage_i18n_check.py', 'C:\\Claude-Arbeitsblätter\\snice-unterricht']' timed out after 1800 seconds (Log `Skripte\_homepage_daily.log`)

- ⛔ 14.11. 06:21 Homepage-Tageslauf: Command '['C:\\Python314\\python.exe', '-X', 'utf8', '_homepage_i18n_check.py', 'C:\\Claude-Arbeitsblätter\\snice-unterricht']' timed out after 1800 seconds (Log `Skripte\_homepage_daily.log`)

- ⛔ 14.11. 12:09 Homepage-Tageslauf: Command '['C:\\Python314\\python.exe', '-X', 'utf8', '_homepage_i18n_check.py', 'C:\\Claude-Arbeitsblätter\\snice-unterricht']' timed out after 1800 seconds (Log `Skripte\_homepage_daily.log`)

- ⛔ 14.11. 14:12 Homepage-Tageslauf: Command '['C:\\Python314\\python.exe', '-X', 'utf8', '_homepage_i18n_check.py', 'C:\\Claude-Arbeitsblätter\\snice-unterricht']' timed out after 1800 seconds (Log `Skripte\_homepage_daily.log`)

- ⛔ 14.11. 16:16 Homepage-Tageslauf: Command '['C:\\Python314\\python.exe', '-X', 'utf8', '_homepage_i18n_check.py', 'C:\\Claude-Arbeitsblätter\\snice-unterricht']' timed out after 1800 seconds (Log `Skripte\_homepage_daily.log`)

- ⛔ 14.11. 18:05 Homepage-Tageslauf: Command '['C:\\Python314\\python.exe', '-X', 'utf8', '_homepage_i18n_check.py', 'C:\\Claude-Arbeitsblätter\\snice-unterricht']' timed out after 1800 seconds (Log `Skripte\_homepage_daily.log`)

- ⛔ 14.11. 20:25 Homepage-Tageslauf: Command '['C:\\Python314\\python.exe', '-X', 'utf8', '_homepage_i18n_check.py', 'C:\\Claude-Arbeitsblätter\\snice-unterricht']' timed out after 1800 seconds (Log `Skripte\_homepage_daily.log`)

- ⛔ 14.11. 20:51 Homepage-Tageslauf: Katalog-Pull unplausibel (6406 aktiv statt ~8544) -> nicht uebernommen (Log `Skripte\_homepage_daily.log`)

- ⛔ 15.11. 02:56 Homepage-Tageslauf: Katalog-Pull fehlgeschlagen: Python314\Lib\ssl.py", line 1304, in recv_into
    return self.read(nbytes, buffer)
           ~~~~~~~~~^^^^^^^^^^^^^^^^
  File "C:\Python314\Lib\ssl.py", line 1138, in read
    return self._sslobj.read(len, buffer)
      (Log `Skripte\_homepage_daily.log`)

- ⛔ 15.11. 06:30 Homepage-Tageslauf: Command '['C:\\Python314\\python.exe', '-X', 'utf8', 'build.py']' timed out after 4800 seconds (Log `Skripte\_homepage_daily.log`)

- ⛔ 16.11. 16:54 Homepage-Tageslauf: Katalog-Pull unplausibel (5971 aktiv statt ~8632) -> nicht uebernommen (Log `Skripte\_homepage_daily.log`)

- ⛔ 16.11. 19:08 Homepage-Tageslauf: Katalog-Pull unplausibel (6028 aktiv statt ~8632) -> nicht uebernommen (Log `Skripte\_homepage_daily.log`)

- ⛔ 16.11. 22:54 Homepage-Tageslauf: Katalog-Pull unplausibel (6040 aktiv statt ~8651) -> nicht uebernommen (Log `Skripte\_homepage_daily.log`)

- ⛔ 18.11. 00:55 Homepage-Tageslauf: Katalog-Pull unplausibel (7344 aktiv statt ~8696) -> nicht uebernommen (Log `Skripte\_homepage_daily.log`)

- ⛔ 18.11. 02:54 Homepage-Tageslauf: Katalog-Pull unplausibel (5915 aktiv statt ~8696) -> nicht uebernommen (Log `Skripte\_homepage_daily.log`)

- ⛔ 18.11. 03:50 Homepage-Tageslauf: Katalog-Pull unplausibel (7255 aktiv statt ~8696) -> nicht uebernommen (Log `Skripte\_homepage_daily.log`)

- ⛔ 18.11. 04:54 Homepage-Tageslauf: Katalog-Pull unplausibel (5999 aktiv statt ~8696) -> nicht uebernommen (Log `Skripte\_homepage_daily.log`)

- ⛔ 18.11. 06:54 Homepage-Tageslauf: Katalog-Pull unplausibel (5590 aktiv statt ~8696) -> nicht uebernommen (Log `Skripte\_homepage_daily.log`)

- ⛔ 18.11. 08:54 Homepage-Tageslauf: Katalog-Pull unplausibel (5885 aktiv statt ~8696) -> nicht uebernommen (Log `Skripte\_homepage_daily.log`)

- ⛔ 18.11. 10:55 Homepage-Tageslauf: Katalog-Pull unplausibel (5900 aktiv statt ~8696) -> nicht uebernommen (Log `Skripte\_homepage_daily.log`)

- ⛔ 18.11. 16:54 Homepage-Tageslauf: Katalog-Pull unplausibel (6058 aktiv statt ~8413) -> nicht uebernommen (Log `Skripte\_homepage_daily.log`)

- ⛔ 18.11. 18:56 Homepage-Tageslauf: Katalog-Pull unplausibel (6405 aktiv statt ~8413) -> nicht uebernommen (Log `Skripte\_homepage_daily.log`)

- ⛔ 18.11. 20:54 Homepage-Tageslauf: Katalog-Pull unplausibel (6131 aktiv statt ~8413) -> nicht uebernommen (Log `Skripte\_homepage_daily.log`)

- ⛔ 18.11. 23:04 Homepage-Tageslauf: Katalog-Pull unplausibel (6052 aktiv statt ~8413) -> nicht uebernommen (Log `Skripte\_homepage_daily.log`)

- ⛔ 19.11. 00:56 Homepage-Tageslauf: Katalog-Pull unplausibel (6048 aktiv statt ~8413) -> nicht uebernommen (Log `Skripte\_homepage_daily.log`)

- ⛔ 19.11. 02:56 Homepage-Tageslauf: Katalog-Pull unplausibel (6037 aktiv statt ~8413) -> nicht uebernommen (Log `Skripte\_homepage_daily.log`)

- ⛔ 19.11. 05:20 Homepage-Tageslauf: BLOG_PRUEFEN 6 – Entwuerfe in Marketing\blog\_queue pruefen/freigeben (_blog_takt.py) (Log `Skripte\_homepage_daily.log`)

- ⛔ 19.11. 12:56 Homepage-Tageslauf: Katalog-Pull unplausibel (6322 aktiv statt ~9100) -> nicht uebernommen (Log `Skripte\_homepage_daily.log`)

- ⛔ 19.11. 18:56 Homepage-Tageslauf: Katalog-Pull unplausibel (6413 aktiv statt ~9606) -> nicht uebernommen (Log `Skripte\_homepage_daily.log`)

- ⛔ 19.11. 20:56 Homepage-Tageslauf: Katalog-Pull unplausibel (7286 aktiv statt ~9606) -> nicht uebernommen (Log `Skripte\_homepage_daily.log`)

- ⛔ 19.11. 22:56 Homepage-Tageslauf: Katalog-Pull unplausibel (6427 aktiv statt ~9606) -> nicht uebernommen (Log `Skripte\_homepage_daily.log`)

- ⛔ 20.11. 11:33 Homepage-Tageslauf: build.py fehlgeschlagen: cent call last):
  File "C:\Claude-Arbeitsblätter\snice-unterricht\build.py", line 2986, in <module>
    main()
    ~~~~^^
  File "C:\Claude-Arbeitsblätter\snice-unterricht\build.py", line 2788, in main
    <h2>Material nach  (Log `Skripte\_homepage_daily.log`)

- ⛔ 20.11. 11:38 Homepage-Tageslauf: build.py fehlgeschlagen: cent call last):
  File "C:\Claude-Arbeitsblätter\snice-unterricht\build.py", line 2986, in <module>
    main()
    ~~~~^^
  File "C:\Claude-Arbeitsblätter\snice-unterricht\build.py", line 2788, in main
    <h2>Material nach  (Log `Skripte\_homepage_daily.log`)

- ⛔ 20.11. 12:31 Homepage-Tageslauf: i18n-Check fehlgeschlagen -> kein Push: sitemap en: 5963 URLs, 225 Alternates
sitemap es: 3992 URLs, 213 Alternates
sitemap fr: 3806 URLs, 183 Alternates
sitemap it: 3299 URLs, 155 Alternates
Seiten 17445, interne Links 1489854, Ziele 26700, Weiterle (Log `Skripte\_homepage_daily.log`)

- ⛔ 21.11. 16:56 Homepage-Tageslauf: Katalog-Pull fehlgeschlagen: ~~~~^^^^^^^
  File "C:\Python314\Lib\urllib\request.py", line 464, in _call_chain
    result = func(*args)
  File "C:\Python314\Lib\urllib\request.py", line 611, in http_error_default
    raise HTTPError(req.full_url, cod (Log `Skripte\_homepage_daily.log`)

- ⛔ 21.11. 22:56 Homepage-Tageslauf: Katalog-Pull fehlgeschlagen: ~~~~^^^^^^^
  File "C:\Python314\Lib\urllib\request.py", line 464, in _call_chain
    result = func(*args)
  File "C:\Python314\Lib\urllib\request.py", line 611, in http_error_default
    raise HTTPError(req.full_url, cod (Log `Skripte\_homepage_daily.log`)

- ⛔ 22.11. 00:55 Homepage-Tageslauf: Katalog-Pull fehlgeschlagen: ~~~~^^^^^^^
  File "C:\Python314\Lib\urllib\request.py", line 464, in _call_chain
    result = func(*args)
  File "C:\Python314\Lib\urllib\request.py", line 611, in http_error_default
    raise HTTPError(req.full_url, cod (Log `Skripte\_homepage_daily.log`)

- ⛔ 22.11. 06:53 Homepage-Tageslauf: Katalog-Pull fehlgeschlagen: ~~~~^^^^^^^
  File "C:\Python314\Lib\urllib\request.py", line 464, in _call_chain
    result = func(*args)
  File "C:\Python314\Lib\urllib\request.py", line 611, in http_error_default
    raise HTTPError(req.full_url, cod (Log `Skripte\_homepage_daily.log`)

- ⛔ 22.11. 14:56 Homepage-Tageslauf: Katalog-Pull fehlgeschlagen: ~~~~^^^^^^^
  File "C:\Python314\Lib\urllib\request.py", line 464, in _call_chain
    result = func(*args)
  File "C:\Python314\Lib\urllib\request.py", line 611, in http_error_default
    raise HTTPError(req.full_url, cod (Log `Skripte\_homepage_daily.log`)

- ⛔ 22.11. 16:58 Homepage-Tageslauf: Katalog-Pull fehlgeschlagen: ~~~~^^^^^^^
  File "C:\Python314\Lib\urllib\request.py", line 464, in _call_chain
    result = func(*args)
  File "C:\Python314\Lib\urllib\request.py", line 611, in http_error_default
    raise HTTPError(req.full_url, cod (Log `Skripte\_homepage_daily.log`)

- ⛔ 22.11. 18:54 Homepage-Tageslauf: Katalog-Pull fehlgeschlagen: ~~~~^^^^^^^
  File "C:\Python314\Lib\urllib\request.py", line 464, in _call_chain
    result = func(*args)
  File "C:\Python314\Lib\urllib\request.py", line 611, in http_error_default
    raise HTTPError(req.full_url, cod (Log `Skripte\_homepage_daily.log`)

- ⛔ 22.11. 20:56 Homepage-Tageslauf: Katalog-Pull fehlgeschlagen: ~~~~^^^^^^^
  File "C:\Python314\Lib\urllib\request.py", line 464, in _call_chain
    result = func(*args)
  File "C:\Python314\Lib\urllib\request.py", line 611, in http_error_default
    raise HTTPError(req.full_url, cod (Log `Skripte\_homepage_daily.log`)

- ⛔ 22.11. 22:54 Homepage-Tageslauf: Katalog-Pull fehlgeschlagen: ~~~~^^^^^^^
  File "C:\Python314\Lib\urllib\request.py", line 464, in _call_chain
    result = func(*args)
  File "C:\Python314\Lib\urllib\request.py", line 611, in http_error_default
    raise HTTPError(req.full_url, cod (Log `Skripte\_homepage_daily.log`)

- ⛔ 23.11. 00:53 Homepage-Tageslauf: Katalog-Pull fehlgeschlagen: ~~~~^^^^^^^
  File "C:\Python314\Lib\urllib\request.py", line 464, in _call_chain
    result = func(*args)
  File "C:\Python314\Lib\urllib\request.py", line 611, in http_error_default
    raise HTTPError(req.full_url, cod (Log `Skripte\_homepage_daily.log`)

- ⛔ 23.11. 02:53 Homepage-Tageslauf: Katalog-Pull fehlgeschlagen: ~~~~^^^^^^^
  File "C:\Python314\Lib\urllib\request.py", line 464, in _call_chain
    result = func(*args)
  File "C:\Python314\Lib\urllib\request.py", line 611, in http_error_default
    raise HTTPError(req.full_url, cod (Log `Skripte\_homepage_daily.log`)

- ⛔ 23.11. 03:49 Homepage-Tageslauf: Katalog-Pull fehlgeschlagen: ~~~~^^^^^^^
  File "C:\Python314\Lib\urllib\request.py", line 464, in _call_chain
    result = func(*args)
  File "C:\Python314\Lib\urllib\request.py", line 611, in http_error_default
    raise HTTPError(req.full_url, cod (Log `Skripte\_homepage_daily.log`)

- ⛔ 23.11. 04:54 Homepage-Tageslauf: Katalog-Pull fehlgeschlagen: ~~~~^^^^^^^
  File "C:\Python314\Lib\urllib\request.py", line 464, in _call_chain
    result = func(*args)
  File "C:\Python314\Lib\urllib\request.py", line 611, in http_error_default
    raise HTTPError(req.full_url, cod (Log `Skripte\_homepage_daily.log`)

- ⛔ 23.11. 06:54 Homepage-Tageslauf: Katalog-Pull fehlgeschlagen: ~~~~^^^^^^^
  File "C:\Python314\Lib\urllib\request.py", line 464, in _call_chain
    result = func(*args)
  File "C:\Python314\Lib\urllib\request.py", line 611, in http_error_default
    raise HTTPError(req.full_url, cod (Log `Skripte\_homepage_daily.log`)

- ⛔ 23.11. 08:54 Homepage-Tageslauf: Katalog-Pull fehlgeschlagen: ~~~~^^^^^^^
  File "C:\Python314\Lib\urllib\request.py", line 464, in _call_chain
    result = func(*args)
  File "C:\Python314\Lib\urllib\request.py", line 611, in http_error_default
    raise HTTPError(req.full_url, cod (Log `Skripte\_homepage_daily.log`)

- ⛔ 23.11. 10:55 Homepage-Tageslauf: Katalog-Pull fehlgeschlagen: ~~~~^^^^^^^
  File "C:\Python314\Lib\urllib\request.py", line 464, in _call_chain
    result = func(*args)
  File "C:\Python314\Lib\urllib\request.py", line 611, in http_error_default
    raise HTTPError(req.full_url, cod (Log `Skripte\_homepage_daily.log`)

- ⛔ 23.11. 20:57 Homepage-Tageslauf: Katalog-Pull fehlgeschlagen: ~~~~^^^^^^^
  File "C:\Python314\Lib\urllib\request.py", line 464, in _call_chain
    result = func(*args)
  File "C:\Python314\Lib\urllib\request.py", line 611, in http_error_default
    raise HTTPError(req.full_url, cod (Log `Skripte\_homepage_daily.log`)

- ⛔ 23.11. 22:54 Homepage-Tageslauf: Katalog-Pull fehlgeschlagen: ~~~~^^^^^^^
  File "C:\Python314\Lib\urllib\request.py", line 464, in _call_chain
    result = func(*args)
  File "C:\Python314\Lib\urllib\request.py", line 611, in http_error_default
    raise HTTPError(req.full_url, cod (Log `Skripte\_homepage_daily.log`)

- ⛔ 24.11. 00:54 Homepage-Tageslauf: Katalog-Pull fehlgeschlagen: ~~~~^^^^^^^
  File "C:\Python314\Lib\urllib\request.py", line 464, in _call_chain
    result = func(*args)
  File "C:\Python314\Lib\urllib\request.py", line 611, in http_error_default
    raise HTTPError(req.full_url, cod (Log `Skripte\_homepage_daily.log`)

- ⛔ 24.11. 01:04 Homepage-Tageslauf: Katalog-Pull fehlgeschlagen: ~~~~^^^^^^^
  File "C:\Python314\Lib\urllib\request.py", line 464, in _call_chain
    result = func(*args)
  File "C:\Python314\Lib\urllib\request.py", line 611, in http_error_default
    raise HTTPError(req.full_url, cod (Log `Skripte\_homepage_daily.log`)

- ⛔ 24.11. 01:36 Homepage-Tageslauf: i18n-Check fehlgeschlagen -> kein Push: .eu/en/ <-> https://snice-unterricht.eu/cz/', 'https://snice-unterricht.eu/en/ <-> https://snice-unterricht.eu/se/', 'https://snice-unterricht.eu/en/ <-> https://snice-unterricht.eu/dk/', 'https://snice-unterri (Log `Skripte\_homepage_daily.log`)

- ⛔ 24.11. 02:53 Homepage-Tageslauf: Katalog-Pull fehlgeschlagen: ~~~~^^^^^^^
  File "C:\Python314\Lib\urllib\request.py", line 464, in _call_chain
    result = func(*args)
  File "C:\Python314\Lib\urllib\request.py", line 611, in http_error_default
    raise HTTPError(req.full_url, cod (Log `Skripte\_homepage_daily.log`)

- ⛔ 24.11. 03:49 Homepage-Tageslauf: Katalog-Pull fehlgeschlagen: ~~~~^^^^^^^
  File "C:\Python314\Lib\urllib\request.py", line 464, in _call_chain
    result = func(*args)
  File "C:\Python314\Lib\urllib\request.py", line 611, in http_error_default
    raise HTTPError(req.full_url, cod (Log `Skripte\_homepage_daily.log`)

- ⛔ 24.11. 04:53 Homepage-Tageslauf: Katalog-Pull fehlgeschlagen: ~~~~^^^^^^^
  File "C:\Python314\Lib\urllib\request.py", line 464, in _call_chain
    result = func(*args)
  File "C:\Python314\Lib\urllib\request.py", line 611, in http_error_default
    raise HTTPError(req.full_url, cod (Log `Skripte\_homepage_daily.log`)

- ⛔ 24.11. 06:54 Homepage-Tageslauf: Katalog-Pull fehlgeschlagen: ~~~~^^^^^^^
  File "C:\Python314\Lib\urllib\request.py", line 464, in _call_chain
    result = func(*args)
  File "C:\Python314\Lib\urllib\request.py", line 611, in http_error_default
    raise HTTPError(req.full_url, cod (Log `Skripte\_homepage_daily.log`)

- ⛔ 24.11. 08:54 Homepage-Tageslauf: Katalog-Pull fehlgeschlagen: ~~~~^^^^^^^
  File "C:\Python314\Lib\urllib\request.py", line 464, in _call_chain
    result = func(*args)
  File "C:\Python314\Lib\urllib\request.py", line 611, in http_error_default
    raise HTTPError(req.full_url, cod (Log `Skripte\_homepage_daily.log`)

- ⛔ 24.11. 10:53 Homepage-Tageslauf: Katalog-Pull fehlgeschlagen: ~~~~^^^^^^^
  File "C:\Python314\Lib\urllib\request.py", line 464, in _call_chain
    result = func(*args)
  File "C:\Python314\Lib\urllib\request.py", line 611, in http_error_default
    raise HTTPError(req.full_url, cod (Log `Skripte\_homepage_daily.log`)

- ⛔ 25.11. 03:48 Homepage-Tageslauf: Katalog-Pull fehlgeschlagen: ~~~~^^^^^^^
  File "C:\Python314\Lib\urllib\request.py", line 464, in _call_chain
    result = func(*args)
  File "C:\Python314\Lib\urllib\request.py", line 611, in http_error_default
    raise HTTPError(req.full_url, cod (Log `Skripte\_homepage_daily.log`)

- ⛔ 25.11. 04:34 Homepage-Tageslauf: i18n-Check fehlgeschlagen -> kein Push: .eu/en/ <-> https://snice-unterricht.eu/cz/', 'https://snice-unterricht.eu/en/ <-> https://snice-unterricht.eu/se/', 'https://snice-unterricht.eu/en/ <-> https://snice-unterricht.eu/dk/', 'https://snice-unterri (Log `Skripte\_homepage_daily.log`)

- ⛔ 26.11. 03:48 Homepage-Tageslauf: Katalog-Pull fehlgeschlagen: ~~~~^^^^^^^
  File "C:\Python314\Lib\urllib\request.py", line 464, in _call_chain
    result = func(*args)
  File "C:\Python314\Lib\urllib\request.py", line 611, in http_error_default
    raise HTTPError(req.full_url, cod (Log `Skripte\_homepage_daily.log`)

- ⛔ 27.11. 03:48 Homepage-Tageslauf: Katalog-Pull fehlgeschlagen: ~~~~^^^^^^^
  File "C:\Python314\Lib\urllib\request.py", line 464, in _call_chain
    result = func(*args)
  File "C:\Python314\Lib\urllib\request.py", line 611, in http_error_default
    raise HTTPError(req.full_url, cod (Log `Skripte\_homepage_daily.log`)

- ⛔ 27.11. 22:13 Homepage-Tageslauf: i18n-Check fehlgeschlagen -> kein Push: .eu/en/ <-> https://snice-unterricht.eu/cz/', 'https://snice-unterricht.eu/en/ <-> https://snice-unterricht.eu/se/', 'https://snice-unterricht.eu/en/ <-> https://snice-unterricht.eu/dk/', 'https://snice-unterri (Log `Skripte\_homepage_daily.log`)

- ⛔ 28.11. 03:49 Homepage-Tageslauf: Katalog-Pull fehlgeschlagen: ~~~~^^^^^^^
  File "C:\Python314\Lib\urllib\request.py", line 464, in _call_chain
    result = func(*args)
  File "C:\Python314\Lib\urllib\request.py", line 611, in http_error_default
    raise HTTPError(req.full_url, cod (Log `Skripte\_homepage_daily.log`)

- ⛔ 29.11. 03:48 Homepage-Tageslauf: Katalog-Pull fehlgeschlagen: ~~~~^^^^^^^
  File "C:\Python314\Lib\urllib\request.py", line 464, in _call_chain
    result = func(*args)
  File "C:\Python314\Lib\urllib\request.py", line 611, in http_error_default
    raise HTTPError(req.full_url, cod (Log `Skripte\_homepage_daily.log`)

- ⛔ 30.11. 04:01 Homepage-Tageslauf: build.py fehlgeschlagen: Tagesaktuell: 8 Tage, Auswahl aktiv (Log `Skripte\_homepage_daily.log`)

- ⛔ 30.11. 04:31 Homepage-Tageslauf: i18n-Check fehlgeschlagen -> kein Push: .eu/en/ <-> https://snice-unterricht.eu/cz/', 'https://snice-unterricht.eu/en/ <-> https://snice-unterricht.eu/se/', 'https://snice-unterricht.eu/en/ <-> https://snice-unterricht.eu/dk/', 'https://snice-unterri (Log `Skripte\_homepage_daily.log`)

- ⛔ 01.12. 03:48 Homepage-Tageslauf: Katalog-Pull fehlgeschlagen: ~~~~^^^^^^^
  File "C:\Python314\Lib\urllib\request.py", line 464, in _call_chain
    result = func(*args)
  File "C:\Python314\Lib\urllib\request.py", line 611, in http_error_default
    raise HTTPError(req.full_url, cod (Log `Skripte\_homepage_daily.log`)

- ⛔ 05.12. 03:44 Homepage-Tageslauf: Katalog-Pull fehlgeschlagen: ~~~~~~~~~~~~~~^^^^^^^
  File "C:\Python314\Lib\urllib\request.py", line 464, in _call_chain
    result = func(*args)
  File "C:\Python314\Lib\urllib\request.py", line 611, in http_error_default
    raise HTTPError(req.ful (Log `Skripte\_homepage_daily.log`)

- ⛔ 06.12. 03:44 Homepage-Tageslauf: Katalog-Pull fehlgeschlagen: ~~~~~~~~~~~~~~^^^^^^^
  File "C:\Python314\Lib\urllib\request.py", line 464, in _call_chain
    result = func(*args)
  File "C:\Python314\Lib\urllib\request.py", line 611, in http_error_default
    raise HTTPError(req.ful (Log `Skripte\_homepage_daily.log`)

- ⛔ 07.12. 03:44 Homepage-Tageslauf: Katalog-Pull fehlgeschlagen: ~~~~~~~~~~~~~~^^^^^^^
  File "C:\Python314\Lib\urllib\request.py", line 464, in _call_chain
    result = func(*args)
  File "C:\Python314\Lib\urllib\request.py", line 611, in http_error_default
    raise HTTPError(req.ful (Log `Skripte\_homepage_daily.log`)

- ⛔ 08.12. 03:44 Homepage-Tageslauf: Katalog-Pull fehlgeschlagen: ~~~~~~~~~~~~~~^^^^^^^
  File "C:\Python314\Lib\urllib\request.py", line 464, in _call_chain
    result = func(*args)
  File "C:\Python314\Lib\urllib\request.py", line 611, in http_error_default
    raise HTTPError(req.ful (Log `Skripte\_homepage_daily.log`)

- ⛔ 08.12. 19:35 Homepage-Tageslauf: build.py fehlgeschlagen: Tagesaktuell: 16 Tage, Auswahl aktiv (Log `Skripte\_homepage_daily.log`)

- ⛔ 09.12. 03:44 Homepage-Tageslauf: Katalog-Pull fehlgeschlagen: ~~~~~~~~~~~~~~^^^^^^^
  File "C:\Python314\Lib\urllib\request.py", line 464, in _call_chain
    result = func(*args)
  File "C:\Python314\Lib\urllib\request.py", line 611, in http_error_default
    raise HTTPError(req.ful (Log `Skripte\_homepage_daily.log`)

- ⛔ 11.12. 03:44 Homepage-Tageslauf: Katalog-Pull fehlgeschlagen: ~~~~~~~~~~~~~~^^^^^^^
  File "C:\Python314\Lib\urllib\request.py", line 464, in _call_chain
    result = func(*args)
  File "C:\Python314\Lib\urllib\request.py", line 611, in http_error_default
    raise HTTPError(req.ful (Log `Skripte\_homepage_daily.log`)

- ⛔ 12.12. 03:44 Homepage-Tageslauf: Katalog-Pull fehlgeschlagen: ~~~~~~~~~~~~~~^^^^^^^
  File "C:\Python314\Lib\urllib\request.py", line 464, in _call_chain
    result = func(*args)
  File "C:\Python314\Lib\urllib\request.py", line 611, in http_error_default
    raise HTTPError(req.ful (Log `Skripte\_homepage_daily.log`)

- ⛔ 13.12. 03:44 Homepage-Tageslauf: Katalog-Pull fehlgeschlagen: ~~~~~~~~~~~~~~^^^^^^^
  File "C:\Python314\Lib\urllib\request.py", line 464, in _call_chain
    result = func(*args)
  File "C:\Python314\Lib\urllib\request.py", line 611, in http_error_default
    raise HTTPError(req.ful (Log `Skripte\_homepage_daily.log`)

- ⛔ 14.12. 03:44 Homepage-Tageslauf: Katalog-Pull fehlgeschlagen: ~~~~~~~~~~~~~~^^^^^^^
  File "C:\Python314\Lib\urllib\request.py", line 464, in _call_chain
    result = func(*args)
  File "C:\Python314\Lib\urllib\request.py", line 611, in http_error_default
    raise HTTPError(req.ful (Log `Skripte\_homepage_daily.log`)

- ⛔ 15.12. 03:44 Homepage-Tageslauf: Katalog-Pull fehlgeschlagen: ~~~~~~~~~~~~~~^^^^^^^
  File "C:\Python314\Lib\urllib\request.py", line 464, in _call_chain
    result = func(*args)
  File "C:\Python314\Lib\urllib\request.py", line 611, in http_error_default
    raise HTTPError(req.ful (Log `Skripte\_homepage_daily.log`)

- ⛔ 16.12. 03:44 Homepage-Tageslauf: Katalog-Pull fehlgeschlagen: ~~~~~~~~~~~~~~^^^^^^^
  File "C:\Python314\Lib\urllib\request.py", line 464, in _call_chain
    result = func(*args)
  File "C:\Python314\Lib\urllib\request.py", line 611, in http_error_default
    raise HTTPError(req.ful (Log `Skripte\_homepage_daily.log`)

- ⛔ 17.12. 03:44 Homepage-Tageslauf: Katalog-Pull fehlgeschlagen: ~~~~~~~~~~~~~~^^^^^^^
  File "C:\Python314\Lib\urllib\request.py", line 464, in _call_chain
    result = func(*args)
  File "C:\Python314\Lib\urllib\request.py", line 611, in http_error_default
    raise HTTPError(req.ful (Log `Skripte\_homepage_daily.log`)
