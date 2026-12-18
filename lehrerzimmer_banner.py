# -*- coding: utf-8 -*-
"""Banner zum Lehrerzimmer auf der Startseite (Nutzer 14.12.). Stil wie der Gratis-News-Block (.tablock). Von build.py/i18n_build.py aufgerufen."""
CSS = ("<style>.lzban{display:flex;align-items:center;gap:24px;box-sizing:border-box;max-width:1180px;margin:16px auto 0;padding:24px 26px;border-radius:var(--radius);"
       "background:var(--surface);border:1px solid var(--line);border-top:5px solid var(--accent);color:var(--text);text-decoration:none}"
       ".lzban img{width:42%;height:auto;aspect-ratio:16/9;object-fit:cover;border-radius:16px;flex:none}"
       ".lzban .eb{display:block;font-size:14px;font-weight:600;color:var(--accent);letter-spacing:.04em;text-transform:uppercase;margin:0 0 6px}"
       ".lzban .h{display:block;font-size:clamp(24px,3.2vw,34px);line-height:1.1;letter-spacing:-.03em;font-weight:700;margin:0 0 6px}"
       ".lzban .t{display:block;color:var(--muted);font-size:16px;margin:0 0 14px}"
       ".lzban .b{display:inline-flex;align-items:center;min-height:48px;padding:0 24px;border-radius:999px;background:var(--accent);color:#fff;font-weight:600}"
       "@media(max-width:1224px){.lzban{margin:12px 14px 0;padding:18px 16px}}@media(max-width:700px){.lzban{flex-direction:column;align-items:stretch;gap:14px}.lzban img{width:100%}}</style>")
TXT = {
    "de": ("lehrerzimmer/", "assets/lehrerzimmer-banner.webp", "Nur für Lehrkräfte", "Lehrerzimmer – Spiele für Lehrkräfte",
           "Neu: Kreidestaub, das Lehrer-Adventure. Dazu Klassenzimmer-Simulator, Konferenz-Bingo und mehr.", "Ins Lehrerzimmer",
           "Kolleginnen und Kollegen lachen im Lehrerzimmer neben Kopierer, Kaffee und Bingo-Karte"),
    "en": ("teachers-lounge/", "../assets/lehrerzimmer-banner.webp", "For teachers only", "Teachers’ Lounge – games for teachers",
           "Survive a lesson in the classroom simulator, play meeting bingo and more.", "Enter the lounge",
           "Teachers laughing in the staff room next to the copier, coffee and a bingo card"),
}


def block(lang="de"):
    href, img, eb, h, t, b, alt = TXT[lang]
    return (f'{CSS}<a class="lzban" href="{href}"><img src="{img}" alt="{alt}" width="960" height="540" decoding="async" loading="lazy">'
            f'<span><span class="eb">{eb}</span><span class="h">{h}</span><span class="t">{t}</span><span class="b">{b} →</span></span></a>')
