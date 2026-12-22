"""Chef 22.12.2026 (Nutzerauftrag): Codex-Entwuerfe WEB-DE-1220 R2 (snice_portal) und WEB-REL-1220 R1 (Ausbau
Weltreligionen/Prozentrechnung) als letzter Schritt des Tagesbaus. Beide schreiben erst nach bestandener Pruefung;
scheitert eine Pruefung, bleibt der normale Bau stehen und es entsteht ein Alarm fuer den Chef (kein Bauabbruch)."""
import sys, time, traceback, importlib.util
from pathlib import Path

AUSBAU = Path("C:/Skripte/website_umsatz_20261220/ausbau")
ALARM = Path("C:/Skripte/chef_waechter/ALARM_homepage_portal.txt")


def _alarm(teil, fehler):
    try:
        with ALARM.open("a", encoding="utf-8") as f:
            f.write(f"[{time.strftime('%d.%m. %H:%M')}] Homepage {teil} NICHT eingebaut (Bau lief ohne weiter): {fehler}\n")
    except OSError:
        pass


def lauf(out):
    out = Path(out)
    try:
        import snice_portal
        n = snice_portal.render(out)
    except Exception as e:
        _alarm("DE-Portal", repr(e)[:300]); traceback.print_exc()
        return "Portal FEHLER (Standardseiten bleiben)"
    try:
        if str(AUSBAU) not in sys.path:
            sys.path.insert(0, str(AUSBAU))
        import einbau
        from bauen import W, M, S, data, read
        raw = {x[0]: read(out / x[4]) for x in data(out / "assets/portal-katalog.json") if x[0] in (W, M)}
        spec = importlib.util.spec_from_file_location("prozent", S / "prozent.py")
        prozent = importlib.util.module_from_spec(spec); spec.loader.exec_module(prozent)
        files = einbau.paket(out, raw, prozent)          # nur Daten, schreibt nichts
        for name, value in files.items():
            ziel = (out / name)
            assert ziel.resolve().is_relative_to(out.resolve())
            ziel.write_bytes(value.encode("utf-8") if isinstance(value, str) else value)
        return f"{n} Portalseiten, Ausbau {len(files)} Dateien"
    except Exception as e:
        _alarm("Ausbau Weltreligionen/Prozent", repr(e)[:300]); traceback.print_exc()
        return f"{n} Portalseiten, Ausbau FEHLER (Portal ohne Ausbau)"
