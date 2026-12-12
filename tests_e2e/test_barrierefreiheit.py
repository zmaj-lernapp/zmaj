# -*- coding: utf-8 -*-
"""axe-core über die Hauptansichten: nach barrierefreiheit_richten.py kein
ernster und kein kritischer Verstoß mehr.

Läuft NICHT mit dem normalen  python3 -m pytest  (testpaths = tests), weil
es einen Browser braucht und etwa eine Minute dauert:

    python3 -m pip install -r requirements-e2e.txt
    python3 -m pytest tests_e2e -q
    ZMAJ_CHROMIUM=/pfad/zu/chrome python3 -m pytest tests_e2e -q   # eigener Chromium

Die Demo wird in ein Zeitverzeichnis gebaut, dort - falls index.html noch
nicht gerichtet ist - mit barrierefreiheit_richten.py gerichtet und über
einen lokalen Server geladen. An web/ ändert sich nichts.

axe liegt in tests_e2e/vendor/ (MPL-2.0, siehe REUSE.toml) und wird nur hier
in die Seite gespritzt. In web/ hat es nichts zu suchen: die App lädt
nichts, was sie nicht braucht.

Gemessen am 04.10.2026: vorher 4 kritische und bis zu 7 ernste Verstöße je
Ansicht, nachher keine. Bericht: docs/barrierefreiheit-2026-10-04.md
"""
import functools
import http.server
import io
import json
import os
import sys
import threading
import time

import pytest
from conftest import Dateiserver, Seite

WURZEL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, WURZEL)
sys.path.insert(0, os.path.join(WURZEL, "store", "bilder_machen"))
AXE = os.path.join(WURZEL, "tests_e2e", "vendor", "axe.min.js")

playwright = pytest.importorskip("playwright.sync_api")

# (Name, JavaScript). Wie in store/bilder_machen/bilder_playwright.py.
ANSICHTEN = [
    ("start", "homeMode='words'; showHome(); scrollTo(0,0); await warte(800);"),
    ("geschichten", "homeMode='stories'; showHome(); await warte(600);"),
    ("wiederholen", "homeMode='topf'; showHome(); await warte(600);"),
    ("level", "homeMode='words'; showHome(); openLevel(12); await warte(600);"),
    ("lektion", "openLevel(12); await warte(400); startLesson(); await warte(900);"),
    ("lektion-auswahl", "const z = Lx.queue.findIndex((q,i) => i>=Lx.i && q.typ==='mc');"
     " while(z>=0 && Lx.i<z){ await window.__antworte(true,'lBody',()=>Lx); } await warte(700);"),
    ("lektion-richtig", "const q = Lx.queue[Lx.i];"
     " const o = [...document.querySelectorAll('#lBody .opt')].find(o => o.textContent === q.w.bs);"
     " if(o) o.click(); await warte(900);"),
    # Satzbau (17.10.2026): eine Kachelaufgabe mit zwei gelegten Kacheln
    ("lektion-kacheln", "openLevel(0); await warte(300); startLesson();"
     " const s = SATZBAU.find(x => satzKacheln(x.bs).length >= 3);"
     " Lx.queue = [{typ:'kacheln', s}]; Lx.i = 0; Lx.total = 1; showLessonTask(); await warte(400);"
     " [...document.querySelectorAll('#lBody #xBank .kachel')].slice(0, 2).forEach(b => b.click());"
     " await warte(600);"),
    # Luecke und Schreiben (17.10.2026): die beiden Aufgaben mit Eingabefeld.
    # Das Lueckenfeld hatte bis dahin keinen Namen (axe-Regel label, kritisch),
    # und keine Ansicht hier zeigte es.
    ("lektion-luecke", "openLevel(0); await warte(300); startLesson();"
     " const s = SENTENCES.find(x => x.text.indexOf('___') >= 0);"
     " Lx.queue = [{typ:'gap', s}]; Lx.i = 0; Lx.total = 1; showLessonTask(); await warte(500);"),
    ("lektion-schreiben", "openLevel(0); await warte(300); startLesson();"
     " const w = CATEGORIES[0].words.find(x => typable(x));"
     " Lx.queue = [{typ:'type', w, pool: CATEGORIES[0].words}]; Lx.i = 0; Lx.total = 1; showLessonTask();"
     " await warte(500);"),
    ("test", "Lx=null; openLevel(3); await warte(400); startTest(); await warte(900);"),
    ("einstellungen", "Lx=null; showSettings(); await warte(800);"),
    # Das Profil mit der Leiste der Erfolge (14.11.2026, vorher auf der Startseite)
    ("profil", "showKonto(); await warte(600);"),
    # und die ganze Wand dahinter: die Zahl auf offenen Abzeichen lag bei
    # 4,3 : 1 (Pruefbericht 1.4, S19)
    ("erfolge", "showErfolge(); await warte(600);"),
    ("geschichte", "openStory(3); await warte(800); stilleBitte();"),
    ("laden", "showLaden(); await warte(800);"),
    # der Reiter mit den Kostuemen: Tragen, Preis und Vollversion (17.10.2026)
    ("laden-kostueme", "ladenReiter = 'kopf'; renderLaden(); await warte(500);"),
]


@pytest.fixture(scope="module")
def seite_basis(tmp_path_factory):
    import barrierefreiheit_richten
    import demo_bauen
    ziel = str(tmp_path_factory.mktemp("demo") / "site")
    demo_bauen.main(["--ziel", ziel])
    pfad = os.path.join(ziel, "index.html")
    html = io.open(pfad, encoding="utf-8", newline="").read()
    # In der ganzen App suchen (app_quelle): seit 1.5 kann der Stil in css/ stehen.
    import app_quelle
    if barrierefreiheit_richten.KENNUNG not in app_quelle.lesen(ziel):
        neu, fehler = barrierefreiheit_richten.anwenden(html)
        assert not fehler, fehler
        io.open(pfad, "w", encoding="utf-8", newline="").write(neu)

    class Leise(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *args):
            pass

    # Dateiserver statt ThreadingTCPServer: dessen Warteschlange von 5 lehnte
    # beim Start Drachenteile ab (22.10.2026, siehe conftest.py).
    srv = Dateiserver(("127.0.0.1", 0), functools.partial(Leise, directory=ziel))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield "http://127.0.0.1:%d" % srv.server_address[1]
    srv.shutdown()


# Den Browser stellt tests_e2e/conftest.py (eine Playwright-Sitzung fuer
# alle Tests - zwei Sitzungen im selben Prozess vertraegt die Sync-API nicht).


@pytest.mark.parametrize("sprache,schema", [("en", "light"), ("de", "light"), ("en", "dark")])
def test_keine_ernsten_verstoesse(seite_basis, browser, sprache, schema):
    import bilder_playwright
    kontext = browser.new_context(viewport={"width": 390, "height": 844}, locale=sprache, color_scheme=schema)
    seite = kontext.new_page()
    js = lambda code: seite.evaluate(  # noqa: E731
        "async () => { const warte = ms => new Promise(r => setTimeout(r, ms)); " + code + " }")
    # Stand auf einer leeren Seite desselben Ursprungs setzen (siehe conftest.py,
    # Seite.starten): die laufende App wuerde ihn beim Wegnavigieren ueberschreiben.
    seite.goto(seite_basis + "/leer")
    js("localStorage.clear(); localStorage.setItem('zmaj_stand', %s); "
       "localStorage.setItem('zmaj_einwilligung', JSON.stringify({wahl:'nein',stand:1,zeit:new Date().toISOString()})); "
       "localStorage.setItem('zmaj_sprache', %s); return 1"
       % (json.dumps(bilder_playwright.lernstand()), json.dumps(sprache)))
    seite.goto(seite_basis + "/index.html?neu=%d" % time.time())
    seite.wait_for_function("typeof openLevel === 'function' && typeof Lx !== 'undefined'", timeout=30000)
    seite.wait_for_timeout(6000)       # Vorspann und Drache
    js(io.open(os.path.join(WURZEL, "store", "bilder_machen", "antworte.js"), encoding="utf-8").read())
    seite.add_script_tag(path=AXE)
    funde = []
    try:
        for name, code in ANSICHTEN:
            js(code + " return 1")
            assert seite.evaluate("document.documentElement.lang") == sprache
            # Eine kurze Meldung, die gerade ein- oder ausblendet, ist halb
            # durchsichtig und haette fuer axe zu wenig Kontrast (12.12.2026)
            seite.wait_for_function("""() => [...document.querySelectorAll('.kurznote, .meldenote')]
                .every(e => ['0', '1'].includes(getComputedStyle(e).opacity))""", timeout=10000)
            verstoesse = seite.evaluate("""async () => (await axe.run(document, {resultTypes:['violations']}))
                .violations.filter(v => v.impact === 'serious' || v.impact === 'critical')
                .map(v => v.id + ' (' + v.impact + '): ' + v.nodes.map(n => n.target.join(' ')).join(', '))""")
            funde += ["%s/%s %s" % (sprache, name, v) for v in verstoesse]
    finally:
        kontext.close()
    assert not funde, "\n".join(funde)


@pytest.mark.parametrize("schema", ["light", "dark"])
def test_konto_anlegen(browser, basis, cloud_html, heute_stand, schema):
    """Das Anlegen-Formular der Pflicht-Anmeldung nach einem Tipp auf
    "Konto anlegen", bei dem noch etwas fehlt (29.10.2026): Haken in Gruen,
    Fehlendes in Rot, "nicht deine E-Mail" mit Kreuz, die rote Zeile
    darunter. Das alles steht auf dem Seitengrund, nicht auf einer Karte -
    mit --good-text/--bad-text waren es dort 3,4:1, und keine Ansicht oben
    rief das Formular auf. Geprueft auf allen neun Sektionsgruenden, denn
    die Anmeldeseite traegt die Farbe der Sektion, in der man gerade ist."""
    from test_anmeldung import _gelernt, _starten
    kontext = browser.new_context(viewport={"width": 384, "height": 854}, locale="de-DE",
                                  color_scheme=schema, service_workers="block", reduced_motion="reduce")
    seite = Seite(kontext.new_page(), basis)
    funde = []
    try:
        _starten(seite, cloud_html, stand=_gelernt(heute_stand))
        seite.page.click("#anmMail")
        seite.page.click("#kontoWechsel")
        seite.page.fill("#kontoMail", "ajdin.probe@probe.example")
        seite.page.fill("#kontoPw", "ajdin.probe1")
        seite.page.click("#kontoSenden")
        # Alle drei Farben sind da, sonst prueft axe hier nichts.
        assert seite.js("""() => { const k = document.getElementById('kontoRegeln');
            return ['ok', 'fehlt', 'nein'].map(c => k.querySelectorAll('span.' + c).length > 0)
              .concat(document.getElementById('kontoNote').classList.contains('no')); }""") == [True] * 4
        seite.page.add_script_tag(path=AXE)
        for sek in "123456789":
            seite.js("(s) => { document.documentElement.dataset.sek = s; }", sek)
            seite.page.wait_for_timeout(50)
            verstoesse = seite.js("""async () => (await axe.run('#profileView', {resultTypes:['violations']}))
                .violations.filter(v => v.impact === 'serious' || v.impact === 'critical')
                .map(v => v.id + ' (' + v.impact + '): ' + v.nodes.map(n => n.target.join(' ')).join(', '))""")
            funde += ["%s/sek%s %s" % (schema, sek, v) for v in verstoesse]
        assert seite.fehler == []
    finally:
        kontext.close()
    assert not funde, "\n".join(funde)
