# -*- coding: utf-8 -*-
"""Die Funde aus der App-Durchsicht vom 24.12.2026, die 2.2 behebt
(Release/App_Durchsicht_2026-12-24.md, Nummern in Klammern):

  Speichern scheitert ohne Meldung (3), Fenster ohne Rolle, Fokus und Escape
  (4), Reiter-Namen und Kopf bei grosser Schrift (9, 12), der Herz-Knopf
  verliert den Fokus (10), keine Hauptueberschrift und kein Fokus beim
  Ansichtswechsel (11), der Umweg ueber /api/daten beim Start (14).
"""
import pytest

SPRACHEN = ["de", "en", "tr", "sv", "nl", "nb", "da", "fr"]

VOLL = """() => { Storage.prototype.setItem = function(){
  throw new DOMException('voll', 'QuotaExceededError'); }; }"""
# Der Vorspann liegt ueber allem, vorher kommt keine Meldung
VORSPANN_WEG = "vorspannFort && !document.getElementById('vorspann')"


@pytest.fixture
def app(seite, heute_stand):
    seite.starten(stand=heute_stand())
    seite.page.wait_for_function(VORSPANN_WEG, timeout=15000)
    yield seite
    assert not seite.fehler, seite.fehler


# ---------- (3) Speichern scheitert ----------

def test_voller_speicher_meldet_sich_einmal(app):
    app.js(VOLL)
    assert app.js("saveProgress()") is False
    note = app.page.locator(".kurznote")
    note.wait_for()
    assert note.inner_text() == app.js("t('stand.nicht_gespeichert')")
    assert note.get_attribute("role") == "status"
    # hoechstens einmal je Start
    app.js("document.querySelector('.kurznote').remove()")
    assert app.js("saveProgress()") is False
    assert note.count() == 0


def test_volles_speichern_wartet_bis_man_die_meldung_sieht(app):
    """Verdeckt (visibilitychange beim Weglegen) oder unter einem Fenster
    waere die eine Meldung verschenkt: sie kommt dann beim naechsten Mal."""
    app.js(VOLL)
    app.js("""() => { Object.defineProperty(document, 'hidden', {value: true, configurable: true});
              return saveProgress(); }""")
    assert app.page.locator(".kurznote").count() == 0
    app.js("() => { delete document.hidden; frage('Titel', 'Text', 'Ja', 'Nein'); return saveProgress(); }")
    assert app.page.locator(".kurznote").count() == 0
    app.js("frageSchliessen()")
    app.js("saveProgress()")
    app.page.locator(".kurznote").wait_for()


def test_gelungenes_speichern_bleibt_still(app):
    assert app.js("saveProgress()") is True
    assert app.page.locator(".kurznote").count() == 0


# ---------- (4) Fenster ----------

FENSTER = [
    ("frage", "frage('Titel', 'Text', 'Ja', 'Nein')"),
    ("frageWort", "frageWort('Titel', 'Text')"),
    ("widerruf", "widerrufZeigen()"),
    ("rechtstext", "rechtstextZeigen('agb')"),
    ("erinnerung", "zeigeBenFrage()"),
    ("bewertung", "zeigeBewertung()"),
    ("vorschlag", "zeigeVorschlag()"),
    ("wegmarke", "zeigeWegmarke(MEILENSTEINE[0])"),
    ("einstufung", "einstufungWahl()"),
    ("geschenk", "zeigeGeschenk()"),
    ("flamme", "flammeAuf()"),
    ("herz", "herzAuf()"),
]
OBEN = "document.querySelector('.nachfrage, .einwilligung, .werbung, .kblatt-huelle')"


def _name(app):
    """Der Name, den ein Bildschirmleser zum Fenster vorliest."""
    return app.js("""() => {
      const f = document.querySelector('[role="dialog"], [role="alertdialog"]');
      if(!f || f.getAttribute('aria-modal') !== 'true') return null;
      const n = f.getAttribute('aria-label') ||
        (f.getAttribute('aria-labelledby') || '').split(' ').map(i => (document.getElementById(i) || {}).textContent || '').join(' ');
      return n.trim();
    }""")


@pytest.mark.parametrize("name,auf", FENSTER, ids=[f[0] for f in FENSTER])
def test_fenster_hat_rolle_fokus_und_escape(app, name, auf):
    app.js("showSettings()")
    app.page.wait_for_timeout(50)
    app.page.locator("#btnSettings").focus()
    app.js("() => { %s; }" % auf)
    app.page.wait_for_timeout(120)
    assert _name(app), "ohne Rolle, aria-modal oder Namen"
    drin = OBEN + ".contains(document.activeElement)"
    assert app.js(drin), "Fokus nicht im Fenster"
    # Tabulator bleibt darin, vorwaerts und rueckwaerts
    for taste in ["Tab"] * 8 + ["Shift+Tab"] * 8:
        app.page.keyboard.press(taste)
        assert app.js(drin), "%s fuehrt hinaus" % taste
    app.page.keyboard.press("Escape")
    app.page.wait_for_timeout(50)
    assert app.js("!" + OBEN), "Escape schliesst nicht"
    assert app.js("frageSchliessen === null")
    assert app.js("document.activeElement.id") == "btnSettings", "Fokus kommt nicht zurueck"


def test_escape_bei_der_frage_heisst_nein(app):
    app.js("() => { window.__antwort = 'offen'; frage('T', 'x', 'Ja', 'Nein').then(a => { window.__antwort = a; }); }")
    app.page.keyboard.press("Escape")
    app.page.wait_for_function("window.__antwort !== 'offen'")
    assert app.js("window.__antwort") is False


def test_enter_bestaetigt_kein_fenster_aus_versehen(app):
    """Der Fokus liegt auf dem Fenster, nicht auf seinem Ja-Knopf: ein
    Fenster, das von selbst kommt, nimmt eine schon laufende Taste nicht an."""
    app.js("() => { window.__antwort = 'offen'; frage('T', 'x', 'Ja', 'Nein').then(a => { window.__antwort = a; }); }")
    app.page.wait_for_timeout(50)
    app.page.keyboard.press("Enter")
    app.page.keyboard.press("Space")
    app.page.wait_for_timeout(50)
    assert app.js("window.__antwort") == "offen"


def test_rechtstext_ueber_dem_fenster_darunter(app):
    """Zwei Ebenen: Escape schliesst nur die obere, der Fokus geht zurueck in
    die untere."""
    app.js("() => { widerrufZeigen(); }")
    app.page.wait_for_timeout(50)
    app.page.locator("#widZu").focus()
    app.js("() => { rechtstextZeigen('agb'); }")
    app.page.wait_for_timeout(50)
    app.page.keyboard.press("Escape")
    app.page.wait_for_timeout(50)
    assert app.page.locator(".rechtsebene").count() == 0
    assert app.page.locator(".nachfrage").count() == 1
    assert app.js("document.activeElement.id") == "widZu"
    app.page.keyboard.press("Escape")
    assert app.page.locator(".nachfrage").count() == 0


def test_escape_uebergeht_werbung_und_einwilligung(app):
    """Beide lassen sich auch mit der Zurueck-Taste nicht wegdruecken."""
    app.js("() => { zeigeEinwilligung(); }")
    app.page.wait_for_timeout(50)
    app.page.keyboard.press("Escape")
    assert app.page.locator(".einwilligung").count() == 1
    assert _name(app)
    assert app.js(OBEN + ".contains(document.activeElement)")


def test_programm_holt_den_fokus_nicht_hinter_das_fenster(app):
    app.js("() => { frage('T', 'x', 'Ja', 'Nein'); }")
    app.page.wait_for_timeout(50)
    app.js("document.getElementById('btnSettings').focus()")
    assert app.js(OBEN + ".contains(document.activeElement)")


def test_wegmarke_nennt_auch_die_zahl(app):
    app.js("() => { zeigeWegmarke(MEILENSTEINE[0]); }")
    app.page.wait_for_timeout(50)
    assert _name(app).startswith(str(app.js("MEILENSTEINE[0].ziel")))


def test_pflicht_update_behaelt_den_fokus(app):
    """Es liegt ueber der Einwilligung, auch wenn die erst danach kommt."""
    app.js("() => { updSperreZeigen(); }")
    app.page.wait_for_timeout(50)
    app.js("() => { zeigeEinwilligung(); }")
    app.page.wait_for_timeout(50)
    app.page.locator("#updJetzt").focus()
    assert app.js("document.activeElement.id") == "updJetzt"
    app.page.keyboard.press("Escape")
    assert app.page.locator(".updsperre").count() == 1


# ---------- (10) Herz-Knopf ----------

def test_herz_knopf_bleibt_beim_neuzeichnen_stehen(app):
    app.js("() => { window.__k = document.getElementById('livesKnopf'); __k.focus(); renderLives(); }")
    assert app.js("document.activeElement === __k && __k.isConnected")
    # auch wenn sich die Zahl aendert, und die Anzeige stimmt trotzdem
    app.js("() => { lives.anzahl = 2; lives.zeit = Date.now(); renderLives(); }")
    assert app.js("document.activeElement === __k && __k.isConnected")
    assert app.js("__k.querySelector('b').textContent") == "2"
    app.js("() => { lives.anzahl = 0; lives.zeit = Date.now(); renderLives(); }")
    assert app.js("__k.isConnected && __k.getAttribute('aria-expanded')") == "true"
    assert app.js("document.querySelector('#livesBar .info').textContent") == app.js("lebenText(0)")
    app.js("() => { lives.anzahl = 3; renderLives(); }")
    assert app.js("document.querySelector('#livesBar .info')") is None
    app.page.locator("#livesKnopf").click()
    app.page.locator(".kblatt").wait_for()


# ---------- (11) Ueberschrift und Fokus ----------

WEGE = [
    ("lernpfad", "homeMode='words'; showHome()", "t('tab.lernpfad')"),
    ("geschichten", "homeMode='stories'; showHome()", "t('tab.geschichten')"),
    ("wiederholen", "homeMode='topf'; showHome()", "t('tab.wiederholen')"),
    ("laden", "showLaden()", "t('laden.titel')"),
    ("einstellungen", "showSettings()", "t('btn.einstellungen')"),
    ("profil", "showKonto()", "t('set.profil')"),
    ("erfolge", "showErfolge()", "t('erfolg.titel')"),
    ("level", "openLevel(0)", "t('level.zaehler', {i: levelNummer(0), n: levelAnzahl(0)})"),
]


@pytest.mark.parametrize("name,weg,titel", WEGE, ids=[w[0] for w in WEGE])
def test_jede_ansicht_hat_eine_hauptueberschrift(app, name, weg, titel):
    app.js("() => { %s; }" % weg)
    app.page.wait_for_timeout(50)
    texte = app.js("""() => [...document.querySelectorAll('h1')]
        .filter(h => h.getClientRects().length).map(h => h.textContent.trim())""")
    assert texte == [app.js(titel)]


def test_fokus_wandert_mit_der_ansicht(app):
    app.page.locator("#btnSettings").focus()
    app.page.keyboard.press("Enter")
    app.page.wait_for_timeout(80)
    # Der Knopf steht noch da: der Fokus bleibt
    assert app.js("document.activeElement.id") == "btnSettings"
    app.js("openLevel(0)")
    app.page.wait_for_timeout(50)
    app.page.locator("#btnLesson").focus()
    app.js("() => { homeMode='words'; showHome(); }")
    app.page.wait_for_timeout(80)
    assert app.js("document.activeElement.id") == "ansichtTitel"


def test_ueberschrift_ist_nicht_zu_sehen(app):
    k = app.page.locator("#ansichtTitel").bounding_box()
    assert k["width"] <= 1 and k["height"] <= 1
    assert app.js("""() => { document.getElementById('ansichtTitel').focus();
        return getComputedStyle(document.getElementById('ansichtTitel')).outlineStyle; }""") == "none"


# ---------- (9, 12) Grosse Schrift ----------
# So stellt Chrome die grosse Systemschrift des Handys nach (wie test_reiter.py)

@pytest.fixture
def gross(browser, basis, heute_stand):
    """Oeffnet die App bei 360 px mit grosser Systemschrift."""
    from conftest import Seite
    offen = []

    def auf(sprache, prozent):
        ctx = browser.new_context(viewport={"width": 360, "height": 780}, locale="de-DE",
                                  device_scale_factor=2, is_mobile=True, has_touch=True)
        offen.append(ctx)
        ctx.add_init_script("""document.addEventListener('DOMContentLoaded', () => {
          document.documentElement.style.cssText += ';text-size-adjust:%d%%;-webkit-text-size-adjust:%d%%'; });"""
                            % (prozent, prozent))
        s = Seite(ctx.new_page(), basis)
        s.starten(sprache=sprache, stand=heute_stand())
        s.page.wait_for_function(VORSPANN_WEG, timeout=15000)
        s.js("document.fonts.ready.then(() => true)")
        return s
    yield auf
    for ctx in offen:
        ctx.close()


REITER = """() => { return [...document.querySelectorAll('#pfad > .mode button')].filter(b => !b.hidden).map(b => {
    const s = b.querySelector('[data-t]'), r = b.getBoundingClientRect(), k = s.getBoundingClientRect(), g = document.createRange();
    g.selectNodeContents(s); const z = g.getBoundingClientRect();
    return {text: s.textContent, fehlt: Math.max(s.scrollWidth - s.clientWidth, z.width - k.width),
            raus: Math.max(r.left - z.left, z.right - r.right),
            grad: parseFloat(getComputedStyle(s).fontSize), hoch: k.height}; }); }"""


@pytest.mark.parametrize("prozent", [130, 200])
@pytest.mark.parametrize("sprache", SPRACHEN)
def test_reiter_namen_stehen_ganz_da(gross, sprache, prozent):
    r = gross(sprache, prozent).js(REITER)
    assert not [x for x in r if x["fehlt"] > 0.5 or x["raus"] > 0.5], r


@pytest.mark.parametrize("breite,hoehe", [(360, 780), (800, 1280)])
def test_reiter_bleiben_bei_normaler_schrift_wie_sie_sind(browser, basis, heute_stand, breite, hoehe):
    """Auch auf dem Tablet, wo die Seite vergroessert ist (GROSS)."""
    from conftest import Seite
    ctx = browser.new_context(viewport={"width": breite, "height": hoehe}, locale="de-DE",
                              is_mobile=True, has_touch=True)
    try:
        s = Seite(ctx.new_page(), basis)
        for sprache in SPRACHEN:
            s.starten(sprache=sprache, stand=heute_stand())
            s.js("document.fonts.ready.then(() => { reiterEng(); })")
            grade = s.js("[...document.querySelectorAll('#pfad > .mode [data-t]')].map(n => n.style.fontSize)")
            assert grade == ["", "", ""], (sprache, grade)
    finally:
        ctx.close()


RAND = """() => { const w = document.documentElement.clientWidth;
  return {seite: document.documentElement.scrollWidth - w,
    raus: [...document.querySelectorAll('header *, main *')].filter(e => {
      if(e.closest('.nurleser') || !e.getClientRects().length) return false;
      const r = e.getBoundingClientRect(); return r.width > 1 && r.right > w + 0.5; })
      .slice(0, 5).map(e => e.tagName + '#' + e.id + '.' + e.className + ' ' + Math.round(e.getBoundingClientRect().right - w))}; }"""


@pytest.mark.parametrize("sprache", SPRACHEN)
def test_nichts_ragt_bei_doppelter_schrift_hinaus(gross, sprache):
    s = gross(sprache, 200)
    # Dreistellige Serie: dann ist der Kopf zweizeilig, und "Zurueck" steht aus
    s.js("""() => { for(let i = 0; i < 130; i++) days.add(new Date(Date.now() - i * 864e5).toISOString().slice(0, 10)); }""")
    raus = {}
    for weg in ("showLaden()", "showKonto()", "showErfolge()", "showSettings()"):
        s.js("() => { %s; }" % weg)
        s.page.wait_for_timeout(120)
        m = s.js(RAND)
        if m["seite"] > 0 or [x for x in m["raus"] if x.startswith(("BUTTON#btnBack", "SPAN#.abzstand"))]:
            raus[weg] = m
    assert not raus, raus


# ---------- (14) Start ----------

def _anfragen(browser, basis, heute_stand, huelle):
    from conftest import Seite
    ctx = browser.new_context(viewport={"width": 360, "height": 640}, locale="de-DE")
    if huelle:
        ctx.add_init_script("window.Capacitor = {isNativePlatform: () => true, getPlatform: () => 'android', Plugins: {}};")
    s = Seite(ctx.new_page(), basis)
    pfade = []
    s.page.on("request", lambda r: pfade.append(r.url[len(basis):]))
    s.starten(stand=heute_stand())
    ergebnis = [p for p in pfade if p.startswith("/api/")]
    fehler, plattform = list(s.fehler), s.js("PLATTFORM")
    ctx.close()
    assert not fehler, fehler
    return ergebnis, plattform


def test_huelle_fragt_keinen_server(browser, basis, heute_stand):
    api, plattform = _anfragen(browser, basis, heute_stand, True)
    assert plattform == "android"
    assert api == []


def test_browser_fragt_den_server_weiter(browser, basis, heute_stand):
    api, plattform = _anfragen(browser, basis, heute_stand, False)
    assert plattform == "web"
    assert [p for p in api if p.startswith("/api/daten")]
