# -*- coding: utf-8 -*-
"""Die Kopfleiste in EINER Zeile (29.10.2026).

Ajdin hat die v109-Testfassung mit Anmeldung auf seinem S21 Ultra
ausprobiert: links das Herz, rechts Laden, "Ich" und Zahnrad - und die
Muenzen ("0 KM") allein in einer zweiten Zeile. "das muss alles auf einer
Leiste sein".

Ursache war der Profilknopf. Seit v109 steht er nach der Anmeldung in der
Leiste, mit Figur UND Namen; vorher blieb er ohne Server versteckt. Damit
passte die Zeile nicht mehr, und kopfEng() schob die Muenzen nach unten
(header.eng). Jetzt traegt er nur die Figur wie Laden und Zahnrad (der Name
steht im title), und Luecken und Polster sind etwas knapper - siehe das CSS
bei header in web/index.html.

Geprueft wird angemeldet und nicht angemeldet, mit 0 bis 99 999 Muenzen,
Leben als Zahl, ohne Leben und unbegrenzt (Vollversion), auf der
Startseite, in der Levelansicht, in einer Geschichte und im Laden: bei 360,
384 und 412 Punkten Breite steht alles in einer Zeile, nichts ueberlappt,
nichts ragt ueber den Rand. Bei 320 Punkten duerfen die Muenzen in die
zweite Zeile rutschen (der Ausweg von kopfEng() fuer sehr kleine Schirme
und grosse Schrift) - aber auch dort ueberlappt nichts, und die Seite laesst
sich nicht seitlich schieben.

Wie auf dem Handy ist das Capacitor-Plugin App da, die Zuruecktaste oben
gibt es also nicht (setzeZurueck); die hat das Handy selbst. Mit der Taste
in der Leiste (iPhone, Browser) pruefen es die Tests ganz unten
(16.11.2026, Offen-Liste 9).

Seit dem 14.12.2026 ist die Kopfleiste auf jeder Seite dieselbe: Herzen,
Flamme, Muenzen mit Laden, Profil, Zahnrad - auch im Laden, in den
Einstellungen, im Profil und auf der Wand der Erfolge. Ajdin: "Beim laden
sieht man die streak nicht" und "bei den Einstellungen sind auch nicht alle
oben da also Herzen Streak usw". Am Handy passt sie damit auch bei 320
Punkten in eine Zeile (header.dicht, kopfEng). Flamme, Herzen und Muenzen
tun ueberall dasselbe (test_tipps_ueberall_gleich).
"""
import pytest
from conftest import Seite
from test_anmeldung import PLUGIN, _gelernt, _mail_anmelden, _starten

# Wie auf dem Handy: mit dem Plugin App blendet setzeZurueck() die Taste aus.
HANDY = PLUGIN + "\nwindow.Capacitor.Plugins.App = {};\n"

# Lage der Pillen und Knoepfe im Kopf
KOPF = """() => { const h = document.querySelector('header'), k = h.getBoundingClientRect();
  const teile = [...h.querySelectorAll('.livesbar, .kopfflamme, .muenzbar, .hbtns .back')]
    .filter(e => e.offsetParent && e.getClientRects().length)
    .map(e => { const r = e.getBoundingClientRect();
                return {id: e.id, l: r.left, r: r.right, o: r.top, u: r.bottom}; })
    .sort((a, b) => a.l - b.l);
  const p = document.getElementById('btnProfil');
  return {eng: h.classList.contains('eng'), links: k.left, rechts: k.right, teile,
          zeilen: new Set(teile.map(x => Math.round(x.o))).size,
          seite: document.documentElement.scrollWidth, breit: innerWidth,
          profil: {titel: p.title, text: p.innerText.trim(), breit: p.getBoundingClientRect().width}}; }"""

# Die Ansichten mit Kopfleiste. Seit dem 14.12.2026 auch Einstellungen,
# Profil und die Wand der Erfolge - dort fehlten Herzen, Flamme und Muenzen.
ANSICHTEN = [
    ("start", "homeMode = 'words'; showHome();"),
    ("level", "openLevel(0);"),
    ("geschichte", "openStory(0);"),
    ("laden", "showLaden();"),
    ("einstellungen", "showSettings();"),
    ("profil", "showKonto();"),
    ("erfolge", "showErfolge();"),
]
# Ueberall dieselben Teile in derselben Reihenfolge wie auf der Startseite
LEISTE = ["livesBar", "kopfFlamme", "muenzBar", "btnProfil", "btnSettings"]

# Muenzen und Leben: (Name, Muenzen, Leben, Vollversion)
STAENDE = [
    ("0km", 0, 5, False),
    ("999km", 999, 3, False),
    ("12345km_0leben", 12345, 0, False),
    ("99999km_unbegrenzt", 99999, 5, True),
]

STAND_SETZEN = """([km, leben, voll]) => { muenzenGes = km; muenzenAus = 0;
  lives = {anzahl: leben, zeit: Date.now()}; premium = voll; renderLives(); }"""

# Wie gross ist die Flaeche, die einen Tipp annimmt? Senkrecht und
# waagerecht durch die Mitte abgetastet, in halben Punkten.
TREFFER = """(id) => { const e = document.getElementById(id), r = e.getBoundingClientRect();
  const cx = (r.left + r.right) / 2, cy = (r.top + r.bottom) / 2;
  const trifft = (x, y) => { const z = document.elementFromPoint(x, y); return !!z && (z === e || e.contains(z)); };
  let hoch = 0, breit = 0;
  for(let y = r.top - 20; y <= r.bottom + 20; y += 0.5) if(trifft(cx, y)) hoch += 0.5;
  for(let x = r.left - 20; x <= r.right + 20; x += 0.5) if(trifft(x, cy)) breit += 0.5;
  return {hoch, breit, kreis: [Math.round(r.width), Math.round(r.height)], oben: r.top - 7}; }"""


def _kontext(browser, basis, breite, hoehe, bewegung=False):
    """bewegung: ohne "weniger Bewegung", wie auf den meisten Handys - dann
    laufen auch die Uebergaenge (transition) der Knoepfe."""
    ctx = browser.new_context(viewport={"width": breite, "height": hoehe}, locale="de-DE",
                              service_workers="block",
                              reduced_motion="no-preference" if bewegung else "reduce")
    return ctx, Seite(ctx.new_page(), basis)


def angemeldet(seite, cloud_html, heute_stand):
    """Mit E-Mail angemeldet, wie Ajdin: der Profilknopf steht im Kopf."""
    seite.page.add_init_script(HANDY)
    attrappe = _starten(seite, cloud_html, stand=_gelernt(heute_stand), plugin=False)
    attrappe.konto_anlegen("ich@probe.example", "Geheim#123")
    _mail_anmelden(seite, "ich@probe.example", "Geheim#123")
    seite.page.wait_for_function("() => sichtbar('pfad') && $('btnProfil').style.display === 'inline-block'")
    return attrappe


def ansicht(seite, js, stand):
    seite.js("async () => { stilleBitte(); " + js + " await new Promise(r => setTimeout(r, 200)); }")
    seite.js(STAND_SETZEN, list(stand))
    seite.page.wait_for_function("() => [...document.querySelectorAll('header img.sym')].every(i => i.complete)")
    return seite.js(KOPF)


def trefferflaechen(seite):
    """Pruefung 29.10.2026: Laden, Profil und Zahnrad sind sichtbar 38 x 38,
    zum Tippen aber 42 x 48 (::after); das Herz nimmt Tipps auf der ganzen
    Pille an statt nur auf 49 x 23. Nichts ueberlappt: die Muenzen und
    jeder Knopf bekommen den Tipp auf ihre eigene Mitte."""
    # Seit 12.12.2026 ist der Laden Teil des Muenzknopfs (kein btnShop mehr)
    for knopf in ("btnProfil", "btnSettings"):
        f = seite.js(TREFFER, knopf)
        assert f["kreis"] == [38, 38] and f["oben"] >= 0, (knopf, f)
        assert f["hoch"] >= 47.5 and f["breit"] >= 41.5, (knopf, f)
    f = seite.js(TREFFER, "livesKnopf")
    assert f["hoch"] >= 47.5 and f["breit"] >= 48, f
    assert seite.js("""() => ['muenzBar', 'kopfFlamme', 'btnProfil', 'btnSettings', 'livesKnopf'].every(id => {
        const e = document.getElementById(id), r = e.getBoundingClientRect();
        const z = document.elementFromPoint((r.left + r.right) / 2, (r.top + r.bottom) / 2);
        return z === e || e.contains(z); })""")


def pruefen(k, eine_zeile=True):
    """Eine Zeile (oder bei 320 Punkten hoechstens zwei), nichts
    ueberlappt, nichts ragt ueber den Rand."""
    if eine_zeile:
        assert not k["eng"] and k["zeilen"] == 1, k
    else:
        assert k["zeilen"] <= 2, k
    t = k["teile"]
    for i, a in enumerate(t):
        assert a["l"] >= k["links"] - 0.5 and a["r"] <= k["rechts"] + 0.5, (a, k)
        for b in t[i + 1:]:
            neben = a["r"] <= b["l"] + 0.5 or b["r"] <= a["l"] + 0.5
            ueber = a["u"] <= b["o"] + 0.5 or b["u"] <= a["o"] + 0.5
            assert neben or ueber, ("ueberlappt", a, b, k)
    assert k["seite"] <= k["breit"], k


@pytest.mark.parametrize("breite,hoehe", [(360, 800), (384, 854), (412, 915)])
def test_angemeldet_alles_in_einer_zeile(browser, basis, cloud_html, heute_stand, breite, hoehe):
    ctx, seite = _kontext(browser, basis, breite, hoehe)
    try:
        angemeldet(seite, cloud_html, heute_stand)
        for name, js in ANSICHTEN:
            for stand in STAENDE:
                k = ansicht(seite, js, stand[1:])
                ids = [x["id"] for x in k["teile"]]
                assert ids == LEISTE, (name, stand, ids)
                pruefen(k)
        # Der Profilknopf: nur die Figur, rund wie Laden und Zahnrad, der
        # Name fuer Bildschirmleser im title.
        assert k["profil"] == {"titel": "Profil", "text": "", "breit": 38}, k["profil"]
        # Zum Tippen gross genug, auf der Startseite, im Laden und im Profil.
        for name, js in (ANSICHTEN[0], ANSICHTEN[3], ANSICHTEN[5]):
            ansicht(seite, js, STAENDE[-1][1:])
            trefferflaechen(seite)
        assert seite.fehler == []
    finally:
        ctx.close()


@pytest.mark.parametrize("breite", [360, 412])
def test_ohne_anmeldung_alles_in_einer_zeile(browser, basis, heute_stand, breite):
    """Die Quelle (CLOUD_AN = false) und der Weg "Erst einmal
    weiterlernen": seit 14.11.2026 mit Profilknopf wie angemeldet - im
    Profil stehen die Erfolge, die gibt es auch ohne Konto."""
    ctx, seite = _kontext(browser, basis, breite, 800)
    try:
        seite.page.add_init_script("window.Capacitor = {Plugins: {App: {}}};")
        seite.starten(stand=heute_stand())
        for name, js in ANSICHTEN:
            for stand in STAENDE:
                k = ansicht(seite, js, stand[1:])
                assert [x["id"] for x in k["teile"]] == LEISTE, (name, stand)
                pruefen(k)
        for name, js in (ANSICHTEN[0], ANSICHTEN[3], ANSICHTEN[5]):
            ansicht(seite, js, STAENDE[-1][1:])
            trefferflaechen(seite)
        assert seite.fehler == []
    finally:
        ctx.close()


# Eine lange Serie dazu: die Flammen-Pille ist dann so breit wie moeglich
SERIE_365 = """() => { const d = new Date(); for(let i = 0; i < 365; i++){ days.add(dayKey(d)); d.setDate(d.getDate() - 1); }
  renderLives(); }"""


def test_320_bricht_nicht(browser, basis, cloud_html, heute_stand):
    """Bei 320 Punkten steht am Handy alles in einer Zeile, auf jeder Seite,
    auch mit der Flamme einer dreistelligen Serie (14.12.2026, header.dicht).
    Wird es doch zu eng, duerfen die Muenzen darunter in die Mitte. Kein
    Element faellt weg, nichts ueberlappt, nichts schiebt die Seite."""
    ctx, seite = _kontext(browser, basis, 320, 640)
    try:
        angemeldet(seite, cloud_html, heute_stand)
        seite.js(SERIE_365)
        dicht = 0
        for name, js in ANSICHTEN:
            for stand in STAENDE:
                k = ansicht(seite, js, stand[1:])
                assert [x["id"] for x in k["teile"]] == LEISTE, (name, stand, k)   # Laden steckt im Muenzknopf
                # Bis vier Stellen in einer Zeile, darueber darf es zwei geben
                pruefen(k, eine_zeile=stand[1] < 10000)
                dicht += seite.js("() => document.querySelector('header').classList.contains('dicht')")
        assert dicht > 0
        assert seite.fehler == []
    finally:
        ctx.close()


def test_tipps_ueberall_gleich(browser, basis, cloud_html, heute_stand):
    """14.12.2026: Flamme, Herzen und Muenzen tun auf jeder Seite dasselbe -
    die Flamme oeffnet ihr Blatt (Woche und Serienschutz), das Herz das Blatt
    der Leben, die Muenzen den Laden. Vorher gab es die Flamme nur auf der
    Startseite, und das Herz klappte ausserhalb nur einen Hinweis auf."""
    ctx, seite = _kontext(browser, basis, 412, 915)
    try:
        angemeldet(seite, cloud_html, heute_stand)
        for name, js in ANSICHTEN:
            for knopf, soll in (("#kopfFlamme", "() => !!document.querySelector('.kblatt.flammeblatt')"),
                                ("#livesKnopf", "() => !!document.querySelector('.kblatt.herzblatt')"),
                                ("#muenzBar", "() => sichtbar('shopView')")):
                ansicht(seite, js, STAENDE[1][1:])
                seite.page.click(knopf)
                seite.page.wait_for_function(soll, timeout=3000)
                seite.js("() => blattZu()")
        assert seite.fehler == []
    finally:
        ctx.close()


# ---- Mit Zuruecktaste in der Leiste (16.11.2026, Offen-Liste 9) ----
# Das iPhone hat keine Zuruecktaste, die App zeigt sie dort oben in der
# Leiste wie im Browser (setzeZurueck). Seit dem Profilknopf rutschten mit
# "← Geschichten" oder "← Lernpfad" die Muenzen allein in die zweite Zeile -
# in der Levelansicht bei jeder Breite bis 430, in der Geschichte bei 440
# Punkten noch in de, sv, nb und da (gemessen in allen 8 Sprachen, 11
# Breiten, hell und dunkel; Pruefer der App-Store-Bilder). Jetzt zeigt die
# Taste nur den Pfeil, wenn das Wort nicht passt (header.knapp, kopfEng).
SPRACHEN = ("de", "en", "tr", "sv", "nl", "nb", "da", "fr")

# Die Attrappe der iOS-Huelle gibt es nur im Zweig ios-web (test_ios.py).
# Dort laeuft der Test zusaetzlich als iPhone; sonst im Browser, der die
# Taste genauso zeigt.
try:
    from test_ios import HUELLE as IOS_HUELLE
except ImportError:
    IOS_HUELLE = None

# Gemessen wird erst, wenn im Kopf kein Uebergang mehr laeuft
RUHIG = "() => !document.querySelector('header').getAnimations({subtree: true}).some(a => a instanceof CSSTransition)"

ZURUECK = """() => { const h = document.querySelector('header'), z = document.getElementById('btnBack');
  return {knapp: h.classList.contains('knapp'), text: z.textContent, aria: z.getAttribute('aria-label'),
          breit: z.getBoundingClientRect().width, ueber: z.scrollWidth - z.clientWidth}; }"""


@pytest.mark.parametrize("plattform", ["browser"] + (["ios"] if IOS_HUELLE else []))
@pytest.mark.parametrize("breite,hoehe", [(360, 800), (440, 956)])
def test_mit_zuruecktaste_in_einer_zeile(browser, basis, heute_stand, plattform, breite, hoehe):
    """In allen 8 Sprachen, auf der Startseite, in der Levelansicht, in einer
    Geschichte und im Laden: eine Zeile, nichts ueberlappt, nichts ragt
    heraus. Bei 440 Punkten mit jeder Muenzzahl bis 99 999; bei 360 Punkten
    (kein iPhone ist so schmal, nur der Browser) bis 999 - ab vier Stellen
    gilt dort wie bei 320 der Ausweg header.eng. Wo die Taste nur den Pfeil
    zeigt, ist sie ein runder 38-px-Knopf mit dem Wort im aria-label und
    zum Tippen mindestens 44 x 44 gross; wo das Wort passt, steht es da.
    Ohne "weniger Bewegung": mit gleitender Schrift und gleitendem Polster
    der Taste mass kopfEng() falsch (siehe .hbtns #btnBack im Stil)."""
    ctx, seite = _kontext(browser, basis, breite, hoehe, bewegung=True)
    try:
        if plattform == "ios":
            seite.page.add_init_script(IOS_HUELLE % "ios")
        knapp = 0
        for sprache in SPRACHEN:
            seite.starten(sprache=sprache, stand=heute_stand())
            # Ohne "weniger Bewegung" liegt anfangs der Vorspann ueber allem
            seite.js("() => { const v = document.getElementById('vorspann'); if(v) v.click(); }")
            seite.page.wait_for_function("() => !document.getElementById('vorspann')", timeout=15000)
            for name, js in ANSICHTEN:
                for stand in STAENDE:
                    ansicht(seite, js, stand[1:])
                    # noch einmal messen lassen, wie bei jedem renderLives()
                    seite.page.wait_for_function(RUHIG, timeout=5000)
                    seite.js("() => kopfEng()")
                    seite.page.wait_for_function(RUHIG, timeout=5000)
                    k, z = seite.js(KOPF), seite.js(ZURUECK)
                    fall = (sprache, name, stand[0])
                    soll = LEISTE + ([] if name == "start" else ["btnBack"])
                    eine = breite > 360 or stand[1] < 1000
                    ids = [x["id"] for x in k["teile"]]
                    assert ids == soll if eine else sorted(ids) == sorted(soll), (fall, k)
                    pruefen(k, eine_zeile=eine)
                    if name == "start":
                        assert not z["knapp"], (fall, z)
                        continue
                    # Das Wort bleibt fuer Bildschirmleser, und steht es da,
                    # ist es ganz zu sehen. (Im knappen Kopf reicht die
                    # Tippflaeche ::after rechts heraus, das ist kein Text.)
                    assert z["text"].startswith("← ") and z["aria"] == z["text"], (fall, z)
                    if z["knapp"]:
                        knapp += 1
                        assert round(z["breit"]) == 38, (fall, z)
                    else:
                        assert z["breit"] > 60 and z["ueber"] <= 0, (fall, z)
                    # Wo das Wort passt, bleibt es (wie vor dem 16.11.2026)
                    if breite == 440 and sprache == "en" and name == "geschichte" and stand[1] == 0:
                        assert not z["knapp"], (fall, z)
            # Tippflaechen im knappen Kopf, einmal je Breite (deutsch)
            # Design 1.6 (11.12.2026): die Kopfleiste ohne Kaesten um die Knoepfe
            # hat bei 440 Punkten Platz fuer das ganze Wort, auch mit 12 345
            # Muenzen - seit dem 14.12.2026 auch mit der Flamme auf jeder Seite.
            # Knapp nur noch bei 360.
            if sprache == "de" and breite == 360:
                ansicht(seite, ANSICHTEN[2][1], (999, 5, False))
                seite.page.wait_for_function(RUHIG, timeout=5000)
                assert seite.js(ZURUECK)["knapp"]
                trefferflaechen(seite)
                f = seite.js(TREFFER, "btnBack")
                assert f["kreis"] == [38, 38] and f["hoch"] >= 44 and f["breit"] >= 44, f
                assert seite.js("""() => { const e = document.getElementById('btnBack'), r = e.getBoundingClientRect();
                    const z = document.elementFromPoint((r.left + r.right) / 2, (r.top + r.bottom) / 2);
                    return z === e || e.contains(z); }""")
        assert knapp > 0 or breite > 360
        assert seite.fehler == []
    finally:
        ctx.close()


def test_breiter_schirm_mit_ganzem_wort(browser, basis, heute_stand):
    """Auf breiten Schirmen (PC, Tablet) aendert sich nichts: die Taste
    traegt ihr Wort, auch mit 99 999 Muenzen und den laengsten Woertern
    ("← Læringssporet", "← Fortællinger")."""
    ctx, seite = _kontext(browser, basis, 1024, 768, bewegung=True)
    try:
        for sprache in ("da", "de"):
            seite.starten(sprache=sprache, stand=heute_stand())
            for name, js in ANSICHTEN[1:3]:
                ansicht(seite, js, STAENDE[-1][1:])
                seite.page.wait_for_function(RUHIG, timeout=5000)
                k, z = seite.js(KOPF), seite.js(ZURUECK)
                pruefen(k)
                assert not z["knapp"] and z["breit"] > 100 and z["ueber"] <= 0, (sprache, name, z)
        assert seite.fehler == []
    finally:
        ctx.close()


# So stellt Chrome die grosse Systemschrift des Handys nach (wie test_reiter.py)
GROSSE_SCHRIFT = """document.addEventListener('DOMContentLoaded', () => {
  document.documentElement.style.cssText += ';text-size-adjust:%d%%;-webkit-text-size-adjust:%d%%'; });"""

# Alle Seiten mit Zuruecktaste, je mit drei Muenzstaenden und einer
# dreistelligen Serie, in einem Rutsch gemessen (ohne Rundreise je Fall)
SCHMAL_MESSEN = """async (faelle) => { const lage = %s, aus = [];
  const ruhig = () => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
  for(const [name, js] of faelle){
    stilleBitte(); new Function(js)(); await ruhig();
    for(const km of [0, 700, 99999]){
      muenzenGes = km; muenzenAus = 0; renderLives(); await ruhig();
      const h = document.querySelector('header'), z = document.getElementById('btnBack');
      aus.push({fall: [name, km], k: lage(), knapp: h.classList.contains('knapp'),
                wort: z.scrollWidth - z.clientWidth, breit: z.getBoundingClientRect().width,
                /* Zahl der Leben und der Flamme ganz in ihrer Pille */
                zahlen: ['livesBar', 'kopfFlamme'].map(id => { const e = document.getElementById(id), g = document.createRange();
                  g.selectNodeContents(e); return g.getBoundingClientRect().right - e.getBoundingClientRect().right; })});
    }
  }
  return aus; }""" % KOPF


@pytest.mark.parametrize("breite,prozent", [(320, 100), (340, 100), (320, 130), (360, 130), (390, 130), (360, 200)])
def test_schmal_mit_zuruecktaste_ueberlappt_nichts(browser, basis, heute_stand, breite, prozent):
    """Durchsicht 2.2, Fund 3 (24.12.2026): im zweizeiligen Kopf kam das ganze
    Wort der Zuruecktaste zurueck, und geprueft wurde nur, ob etwas ueber den
    Rand ragt. Das Raster gab vorher nach: bei 320 Punkten lag die Flamme auf
    dem Herz (Daenisch 37 px, die Zahl der Leben war verdeckt), bei grosser
    Schrift noch bei 390. Jetzt weicht dort das Wort dem Pfeil. In allen 8
    Sprachen auf jeder Seite mit Taste ueberlappt nichts, und Leben und Serie
    stehen ganz in ihrer Pille."""
    ctx = browser.new_context(viewport={"width": breite, "height": 780}, locale="de-DE", service_workers="block",
                              device_scale_factor=2, is_mobile=True, has_touch=True, reduced_motion="reduce")
    try:
        ctx.add_init_script(GROSSE_SCHRIFT % (prozent, prozent))
        seite = Seite(ctx.new_page(), basis)
        pfeile = 0
        for sprache in SPRACHEN:
            seite.starten(sprache=sprache, stand=heute_stand())
            seite.js("() => document.fonts.ready.then(() => true)")
            seite.js(SERIE_365)
            for m in seite.js(SCHMAL_MESSEN, [list(a) for a in ANSICHTEN[1:]]):
                fall = (sprache, m["fall"])
                assert sorted(x["id"] for x in m["k"]["teile"]) == sorted(LEISTE + ["btnBack"]), (fall, m)
                pruefen(m["k"], eine_zeile=False)
                assert max(m["zahlen"]) <= 0.5, (fall, "Zahl ragt aus der Pille", m)
                assert m["knapp"] or m["wort"] <= 0, (fall, "Wort abgeschnitten", m)
                pfeile += m["knapp"]
        assert pfeile > 0
        assert seite.fehler == []
    finally:
        ctx.close()
