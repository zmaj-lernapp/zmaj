# -*- coding: utf-8 -*-
"""Die Startseite als eine durchgehende Weltkarte (Design 1.6, 12.12.2026).

Ajdin: "es soll nur eine karte sein die immer weiter geht ohne abbruch wie
bei candy crush" und "dieser weg muss unendlich weit gehen". Alle Sektionen
haengen als gemalte Stuecke untereinander, das erste Level ganz unten.
Geprueft im echten Browser, hell und dunkel:
  - je Level eine Station, mit dem richtigen Zustand (fertig, jetzt, zu);
  - je Sektion ein Schild, je 8 Level ein Kartenstueck;
  - Stationen liegen auf dem Sandweg und weit genug auseinander;
  - Tag-Karte hell, Nacht-Karte dunkel;
  - das Band zeigt die Sektion, die gerade zu sehen ist;
  - Station antippen oeffnet das Level, eine gesperrte sagt, was davor kommt;
  - Band und Schild oeffnen kein Blatt mehr (14.12.2026), das Schild der
    gesperrten Stufe startet den Sprung-Test;
  - Kreise liegen nie unter einem anderen Kartenstueck, Schild oder Zmaj;
  - Zmaj steht nur auf dem Level von Weitermachen (seit 14.12.2026 auf
    dem Kreis statt daneben), mittig, mindestens 64 Punkte gross, die
    Nummer frei;
  - unten auf A2, B1, B2 geht es zurueck zur Stufe davor, auf dem echten
    oberen Ende der Stufe davor (kein Spiegelbild, keine Unschaerfe mehr);
    A1 endet mit dem untersten Stueck, alles ueber Weitermachen;
  - die Zuruecktaste im Level fuehrt zurueck auf die Karte, nach anderer
    Breite stehen Zmaj und Schilder neu (Pruefung 14.12.2026);
  - Flamme, Herz und "Heute" oeffnen ihr Blatt mit den echten Werten.
Mit ZMAJ_KARTE_BILDER=ordner legt der Test dort Bildschirmfotos ab.
"""
import os

import pytest

from conftest import Seite

BILDER = os.environ.get("ZMAJ_KARTE_BILDER")

STATIONEN = """() => [...document.querySelectorAll('#karteFeld .station')].map(b => {
  const r = b.getBoundingClientRect();
  return {art: ['fertig', 'jetzt', 'zu'].find(k => b.classList.contains(k)), i: +b.dataset.i, x: (r.left + r.right) / 2,
          y: (r.top + r.bottom) / 2 + scrollY, w: r.width}; })"""
BAND = """() => { const b = document.getElementById('karteBand'), n = b.querySelector('.kname');
  const r = b.getBoundingClientRect();
  return {hoch: r.height, text: b.textContent, voll: n.scrollWidth <= n.clientWidth + 1,
          name: n.textContent}; }"""
# Wo Zmaj und die Station von Weitermachen stehen, und der freie Bereich
# zwischen Band und Weitermachen (alles in Bildschirmpunkten)
LAGE = """() => { const f = rectFaktor(), s = karteSicht(), z = document.getElementById('zmajHome');
  const st = document.querySelector('#karteFeld .station[data-i="' + firstOpen() + '"]');
  const r = z.getBoundingClientRect(), q = st ? st.getBoundingClientRect() : null;
  return {sicht: [s.oben, s.unten], zmaj: [r.top * f, r.bottom * f], zmaj_bei: z.parentElement.classList[0] || z.parentElement.id,
          station: q && [q.top * f, q.bottom * f], aufkarte: document.getElementById('karteFeld').contains(z)}; }"""
# Schilder ueber keinem Kreis; Zmaj (sein Umriss ohne die leeren Raender
# des Bildes: Kopf, Fluegel, Bauch und Fuesse, gemessen am 14.12.2026) ueber
# keinem anderen Kreis, keinem Schild und keiner Karte oben - nur auf
# seiner eigenen Station (.mitzmaj)
UEBERLAPP = """() => { const st = [...document.querySelectorAll('#karteFeld .station')].map(b => [b.dataset.i, b.getBoundingClientRect(), b]);
  const ue = (a, b, m) => a.left < b.right + m && a.right > b.left - m && a.top < b.bottom + m && a.bottom > b.top - m;
  const imKreis = (t, k) => { const cx = (k.left + k.right) / 2, cy = (k.top + k.bottom) / 2, rad = k.width / 2;
    const dx = Math.max(t.left - cx, 0, cx - t.right), dy = Math.max(t.top - cy, 0, cy - t.bottom); return dx * dx + dy * dy < rad * rad; };
  const out = [];
  for(const s of document.querySelectorAll('#karteFeld .kschild')){ const r = s.getBoundingClientRect();
    for(const [i, k] of st) if(ue(r, k, 2)) out.push(['schild', s.dataset.sid, i]); }
  const z = document.querySelector('#karteFeld #zmajHome');
  if(z){ const r = z.getBoundingClientRect();
    const teile = [[.34, .15, .66, .32], [.06, .32, .93, .62], [.15, .62, .85, .93]].map(([l, o, re, u]) =>
      ({left: r.left + r.width * l, right: r.left + r.width * re, top: r.top + r.height * o, bottom: r.top + r.height * u}));
    for(const [i, k, b] of st) if(!b.classList.contains('mitzmaj') && teile.some(t => imKreis(t, k))) out.push(['zmaj', i]);
    for(const s of document.querySelectorAll('#karteFeld .kschild, #karteFeld .kweiter-stufe, #karteFeld .kbald')){
      const q = s.getBoundingClientRect(); if(teile.some(t => ue(t, q, 0))) out.push(['zmaj', s.className]); } }
  return out; }"""
# Zmaj auf seiner Station (14.12.2026, Ajdin: "Lass zmaj auf dem levelpunkt
# stehen anstatt daneben passt glaube ich bessrr"): waagrecht ueber der
# Mitte des Kreises, die Fuesse (93 % seines Bildes) im oberen Teil des
# Kreises, darunter die Nummer frei; seine Groesse in CSS-Punkten
AUF = """() => { const z = document.getElementById('zmajHome'), b = document.querySelector('#karteFeld .station.mitzmaj');
  if(!b || !document.getElementById('karteFeld').contains(z)) return null;
  const r = z.getBoundingClientRect(), k = b.getBoundingClientRect(), fuss = r.top + r.height * .929;
  const t = document.createRange(); t.selectNodeContents(b); const n = t.getBoundingClientRect();
  return {i: +b.dataset.i, jetzt: b.classList.contains('jetzt'), mitte: (r.left + r.right) / 2 - (k.left + k.right) / 2,
          fuss: (fuss - k.top) / k.height, nummer: n.top - fuss, gross: z.offsetWidth,
          andere: document.querySelectorAll('#karteFeld .mitzmaj').length}; }"""


def _auf(seite, i=None):
    """Zmaj steht auf der Station von Weitermachen"""
    a = seite.js(AUF)
    assert a and a["jetzt"] and a["andere"] == 1, a
    if i is not None:
        assert a["i"] == i, a
    assert abs(a["mitte"]) <= 13, a              # mittig (hoechstens 12 Punkte versetzt)
    assert 0.05 <= a["fuss"] <= 0.45, a          # die Fuesse auf dem oberen Teil des Kreises
    assert a["nummer"] >= 0, a                   # die Nummer darunter frei
    assert a["gross"] >= 64, a
    return a
# Jede Station im freien Bereich: trifft ein Tipp auf ihre Mitte und knapp
# innerhalb ihres Randes sie selbst? An den Naehten der Kartenstuecke fehlte
# bis zum 14.12.2026 die untere Haelfte (das naechste Stueck lag darueber).
VERDECKT = """() => { const out = [], s = karteSicht(), f = rectFaktor();
  for(const b of document.querySelectorAll('#karteFeld .station')){
    const r = b.getBoundingClientRect(), cx = (r.left + r.right) / 2, cy = (r.top + r.bottom) / 2, h = r.height / 2 * .8;
    for(const [dx, dy] of [[0, 0], [0, h], [0, -h], [h, 0], [-h, 0]]){
      const y = (cy + dy) * f; if(y < s.oben + 2 || y > s.unten - 2) continue;
      const e = document.elementFromPoint(cx + dx, cy + dy);
      if(!e || !(e === b || b.contains(e))){ out.push([b.dataset.i, Math.round(dy), e && (e.className || e.tagName)]); break; } } }
  return out; }"""
BILD = """() => [...document.querySelectorAll('#karteFeld .kbild')].filter(i => i.offsetParent)
  .map(i => i.getAttribute('src'))"""
# Farbe der Karte unter jeder Station: auf dem Sandweg hell und warm
SAND = """async () => { const out = [];
  for(const st of [...document.querySelectorAll('#karteFeld .kstueck')].slice(-3)){
    const img = [...st.querySelectorAll('.kbild')].find(i => i.offsetParent);
    img.loading = 'eager'; await img.decode();
    const c = document.createElement('canvas'), r = st.getBoundingClientRect();
    c.width = Math.round(r.width); c.height = Math.round(r.height);
    const x = c.getContext('2d'); x.drawImage(img, 0, 0, c.width, c.height);
    for(const b of st.querySelectorAll('.station')){
      const l = parseFloat(b.style.left), px = (st.classList.contains('spiegel') ? 100 - l : l) / 100 * c.width, py = parseFloat(b.style.top) / 100 * c.height;
      const d = x.getImageData(Math.round(px) - 2, Math.round(py) - 2, 5, 5).data;
      let R = 0, G = 0, B = 0; for(let k = 0; k < d.length; k += 4){ R += d[k]; G += d[k+1]; B += d[k+2]; }
      out.push([R / 25, G / 25, B / 25]); } }
  return out; }"""


def _seite(browser, basis, breite, hoehe, dunkel=False):
    ctx = browser.new_context(viewport={"width": breite, "height": hoehe}, locale="de-DE",
                              service_workers="block", reduced_motion="reduce",
                              color_scheme="dark" if dunkel else "light")
    return ctx, Seite(ctx.new_page(), basis)


def _karte_da(seite):
    seite.js("() => { const v = document.getElementById('vorspann'); if(v) v.click(); }")
    seite.page.wait_for_function("() => !document.getElementById('vorspann')", timeout=15000)
    seite.js("() => { homeMode = 'words'; showHome(); }")
    # Design 1.6 Stufe 5: die Startseite zeigt die Sektionen als Bildkarten,
    # ein Tipp auf eine offene Karte oeffnet die Weltkarte dort
    seite.page.wait_for_function("() => document.querySelector('#sektionKarten .node:not(.locked)')", timeout=10000)
    seite.page.click("#sektionKarten .node:not(.locked)")
    seite.page.wait_for_function("() => document.querySelectorAll('#karteFeld .station').length > 0", timeout=10000)
    try:
        _bilder_da(seite)
    except Exception:
        raise AssertionError(seite.js("""() => [...document.querySelectorAll('#karteFeld .kbild')].map(i => {
            const r = i.getBoundingClientRect();
            return [i.getAttribute('src'), !!i.offsetParent, Math.round(r.top), Math.round(r.bottom), i.complete, i.naturalWidth]; })"""))


def _bilder_da(seite):
    seite.page.wait_for_function("() => [...document.querySelectorAll('#karteFeld .kbild')]"
                                 ".filter(i => { const r = i.getBoundingClientRect(); return i.offsetParent && r.bottom > 0 && r.top < innerHeight; })"
                                 ".every(i => i.complete && i.naturalWidth)", timeout=10000)


def _foto(seite, name):
    if BILDER:
        os.makedirs(BILDER, exist_ok=True)
        seite.page.screenshot(path=os.path.join(BILDER, name + ".png"))


def _ids(seite):
    return seite.js("() => CATEGORIES.map(c => c.id)")


@pytest.mark.parametrize("dunkel", [False, True], ids=["hell", "dunkel"])
def test_welt_mit_stationen(browser, basis, heute_stand, dunkel):
    ctx, seite = _seite(browser, basis, 412, 915, dunkel)
    try:
        seite.starten(stand=heute_stand())
        ids = _ids(seite)
        seite.starten(stand=heute_stand(bestanden=ids[:4]))
        _karte_da(seite)
        # Seit dem 12.12.2026 abends zeigt die Karte nur den Reiter der
        # offenen Sektion, als ein durchgehendes Band (karten/band)
        soll = seite.js("""() => { const st = document.getElementById('karteFeld').dataset.stufe;
            const s = weltSektionen().filter(x => x.st === st);
            return {level: s.reduce((a, x) => a + x.levels.length, 0), sektionen: s.length,
                    stuecke: s.reduce((a, x) => a + weltFolge(bandStuecke(karteNr(x.s.id)), x.levels.length).length, 0),
                    erste: s[0].levels.length, stufe: st}; }""")
        assert soll["stufe"] == "A1", soll
        st = seite.js(STATIONEN)
        assert len(st) == soll["level"], (len(st), soll)
        assert seite.js("() => document.querySelectorAll('#karteFeld .kstueck').length") == soll["stuecke"]
        assert seite.js("() => document.querySelectorAll('#karteFeld .kschild').length") == soll["sektionen"]
        arten = {s["i"]: s["art"] for s in st}
        assert [arten[i] for i in range(4)] == ["fertig"] * 4 and arten[4] == "jetzt", arten
        assert all(arten[i] == "zu" for i in range(5, soll["erste"])), arten
        # Der Weg geht nach oben weiter: jedes Level hoeher als das davor
        y = [s["y"] for s in sorted(st, key=lambda s: s["i"])]
        assert all(a > b for a, b in zip(y, y[1:])), y[:20]
        # Abstand zum Nachbarn auf dem Weg: die Kreise beruehren sich nicht
        for a, b in zip(sorted(st, key=lambda s: s["i"]), sorted(st, key=lambda s: s["i"])[1:]):
            d = ((a["x"] - b["x"]) ** 2 + (a["y"] - b["y"]) ** 2) ** .5
            assert d >= a["w"] + 6, (a, b, d)   # nie ueberlappend
        # Auf dem Sandweg: hell, warm (rot ueber blau)
        winter = seite.js("() => weltWinter()")   # im Dezember liegt Schnee auf dem Weg
        for r, g, b in seite.js(SAND):
            if dunkel:     # die Nacht-Karte: der Weg bleibt heller als die Wiese
                assert r + g + b > 200, (r, g, b)
            elif winter:
                assert r + g + b > 450, (r, g, b)
            else:
                assert r > 170 and r - b > 25, (r, g, b)
        band = seite.js(BAND)
        assert band["hoch"] < 60 and band["voll"], band
        assert "A1" in band["text"] and "4 / %d" % soll["erste"] in band["text"], band
        bilder = seite.js(BILD)
        assert bilder and all(b.startswith("karten/band/") for b in bilder), bilder
        assert all(("/nacht/" in b) == dunkel or "/winter/" in b for b in bilder), bilder
        # Weitermachen und Reiter stehen unten, ueber nichts
        unten = seite.js("""() => ['weiterKnopf', 'modeWords', 'modeStories', 'modeTopf'].map(id => {
            const r = document.getElementById(id).getBoundingClientRect(); return [r.top, r.bottom]; })""")
        assert all(o > 700 and u <= 915 for o, u in unten), unten
        # Die aktuelle Station ist zu sehen, nicht unter Kopf oder Knopf
        jetzt = seite.js("() => document.querySelector('#karteFeld .station.jetzt').getBoundingClientRect().top")
        assert 120 < jetzt < 915 - 160, jetzt
        # 14.12.2026: die Sektion ist angefangen - Level 5 steht mitten
        # zwischen Band und Weitermachen, Zmaj darauf (Ajdin: "ich finde es
        # gut das zmaj da steht wo man gerade ist")
        lage = seite.js(LAGE)
        assert abs(lage["station"][0] + lage["station"][1] - lage["sicht"][0] - lage["sicht"][1]) / 2 < 30, lage
        assert lage["zmaj_bei"] == "kstueck", lage
        assert lage["sicht"][0] <= lage["zmaj"][0] and lage["zmaj"][1] <= lage["sicht"][1], lage
        _auf(seite, 4)
        assert seite.js(UEBERLAPP) == []
        # Ganz oben fuehrt ein Knopf zum naechsten Reiter (gesperrt: Schloss)
        seite.js("() => window.scrollTo(0, 0)")
        oben = seite.js("() => { const k = document.querySelector('#karteFeld .kweiter-stufe'); return k && [k.dataset.stufe, k.classList.contains('zu')]; }")
        assert oben == ["A2", True], oben
        _foto(seite, "app_welt_%s" % ("dunkel" if dunkel else "hell"))
        assert seite.fehler == [] and seite.fremd == []
    finally:
        ctx.close()


def test_station_antippen(browser, basis, heute_stand):
    ctx, seite = _seite(browser, basis, 360, 800)
    try:
        seite.starten(stand=heute_stand())
        _karte_da(seite)
        seite.page.click("#karteFeld .station.zu[data-i=\"1\"]")
        seite.page.wait_for_function("() => (document.querySelector('.kurznote.an') || {}).textContent")
        assert "Level 1" in seite.js("() => document.querySelector('.kurznote').textContent")
        seite.page.click("#karteFeld .station.jetzt")
        seite.page.wait_for_function("() => sichtbar('levelView')")
        assert seite.js("() => catIdx") == 0
        assert seite.fehler == []
    finally:
        ctx.close()


def test_wieder_offen_startseite(browser, basis, heute_stand):
    """Ajdin 12.12.2026: "wenn man die app oeffnet lass immer den
    startbildschirm starten nicht direkt in der sektion". Nach mehr als
    einer Minute im Hintergrund schliesst sich die Karte, nach kurzer Zeit
    nicht."""
    ctx, seite = _seite(browser, basis, 360, 800)
    try:
        seite.starten(stand=heute_stand())
        _karte_da(seite)
        weg = """(ms) => { Object.defineProperty(document, 'hidden', {configurable: true, get: () => true});
            document.dispatchEvent(new Event('visibilitychange')); weltWegSeit -= ms;
            Object.defineProperty(document, 'hidden', {configurable: true, get: () => false});
            document.dispatchEvent(new Event('visibilitychange')); return karteOffen; }"""
        assert seite.js(weg, 5000) is True
        assert seite.js(weg, 61000) is False
        assert not seite.js("() => document.body.classList.contains('kartaKarte')")
        assert seite.fehler == []
    finally:
        ctx.close()


@pytest.mark.parametrize("dunkel", [False, True], ids=["hell", "dunkel"])
def test_band_und_schild(browser, basis, heute_stand, dunkel):
    """Seit dem 14.12.2026 gibt es das Blatt mit der Liste der Sektionen
    nicht mehr (Ajdin: "die soll raus dafür ist ja die neue Welt ja gebaut
    worden um das zu ersetzen"). Das Band zeigt nur, wo man ist; ein Tipp
    aufs Schild holt den Anfang der Sektion ueber Weitermachen; das Schild
    einer gesperrten Stufe startet den Sprung-Test."""
    ctx, seite = _seite(browser, basis, 412, 915, dunkel)
    try:
        seite.starten(stand=heute_stand())
        _karte_da(seite)
        assert seite.js("() => !document.getElementById('sektionsBlatt') && !document.getElementById('sections') && !document.getElementById('reiterLeiste')")
        assert seite.js("() => document.querySelectorAll('#karteBand i').length") == 0
        seite.page.click("#karteBand")
        assert not seite.page.is_visible(".kblatt-huelle")
        assert seite.js("() => karteOffen") is True
        # Das Schild der zweiten Sektion: ihr Anfang knapp ueber Weitermachen,
        # gesperrt mit der kurzen Meldung, was davor kommt
        sid = seite.js("() => weltSektionen()[1].s.id")
        seite.js("(sid) => document.querySelector('.kschild[data-sid=\"' + sid + '\"]').scrollIntoView({block: 'start'})", sid)
        seite.page.click('.kschild[data-sid="%s"]' % sid)
        assert not seite.page.is_visible(".kblatt-huelle")
        assert seite.js("() => offeneSektion") == sid
        seite.page.wait_for_function("() => (document.querySelector('.kurznote.an') || {}).textContent")
        unten = seite.js("""(sid) => { const s = document.querySelector('.kschild[data-sid="' + sid + '"]').getBoundingClientRect();
            return [s.bottom, document.getElementById('weiterKnopf').getBoundingClientRect().top]; }""", sid)
        assert 0 <= unten[1] - unten[0] <= 60, unten
        _foto(seite, "app_welt_schild_%s" % ("dunkel" if dunkel else "hell"))
        # Ein gesperrter Reiter: das Schild bietet den Sprung-Test an und
        # startet ihn gleich, ohne Blatt dazwischen
        seite.js("() => karteOeffnen(weltSektionen().find(x => x.st === 'A2').s.id)")
        assert seite.js("() => document.getElementById('karteFeld').dataset.stufe") == "A2"
        seite.page.wait_for_selector("#karteFeld .kschild-sprung")
        seite.js("() => document.querySelector('#karteFeld .kschild-sprung').scrollIntoView({block: 'center'})")
        seite.page.click("#karteFeld .kschild-sprung")
        seite.page.wait_for_function("() => sichtbar('einstufungView')")
        assert seite.js("() => !!Sx && Sx.qs.length > 0")
        assert seite.fehler == []
    finally:
        ctx.close()


@pytest.mark.parametrize("groesse", [(412, 915, False), (360, 780, True), (800, 1280, True)], ids=["412", "360dunkel", "tablet"])
def test_naehte_zmaj_zurueck(browser, basis, heute_stand, groesse):
    """Ajdins Fotos vom 14.12.2026, alles frei (Sandbox): Kreise an den
    Naehten halb abgeschnitten, Zmaj in A2 bei 31 und in B2 bei 129 statt
    bei seinem Level, ein Schild ueber Level 15. Jetzt: jeder Kreis ganz zu
    sehen, kein Schild und kein Zmaj darauf, Zmaj nur auf der Karte mit dem
    Level von Weitermachen. Ganz unten geht es zur Stufe davor ("Lass es
    auch möglich sein das man auch in der welt zurück zum vorherigen gehen
    kann also von B1 zu A2 zb")."""
    breite, hoehe, dunkel = groesse
    ctx, seite = _seite(browser, basis, breite, hoehe, dunkel)
    try:
        seite.starten(stand=heute_stand())
        ids = _ids(seite)
        seite.starten(stand=heute_stand(bestanden=ids[:14]))
        seite.js("() => { const v = document.getElementById('vorspann'); if(v) v.click(); }")
        seite.page.wait_for_function("() => !document.getElementById('vorspann')", timeout=15000)
        seite.js("() => { SANDBOX = true; homeMode = 'words'; showHome(); }")
        davor = {"A2": "A1", "B1": "A2", "B2": "B1"}
        for st in ["A1", "A2", "B1", "B2"]:
            seite.js("(st) => karteOeffnen(weltSektionen().find(x => x.st === st).s.id)", st)
            assert seite.js("() => document.getElementById('karteFeld').dataset.stufe") == st
            lage = seite.js(LAGE)
            if st == "A1":      # Level 15 ist dran: Zmaj darauf, beides zu sehen
                assert lage["zmaj_bei"] == "kstueck" and lage["station"], (st, lage)
                assert lage["sicht"][0] <= lage["zmaj"][0] and lage["zmaj"][1] <= lage["sicht"][1], (st, lage)
                _auf(seite, 14)
            else:               # auf den anderen Karten kein Zmaj
                assert not lage["aufkarte"], (st, lage)
            # Die ganze Karte hinunter: kein Kreis verdeckt, nichts darauf
            hoch, ih = seite.js("() => [document.documentElement.scrollHeight, innerHeight]")
            verdeckt = []
            for y in range(0, hoch, max(200, ih // 3)):
                seite.js("(y) => window.scrollTo({top: y, behavior: 'instant'})", y)
                verdeckt += seite.js(VERDECKT)
            assert verdeckt == [], (st, verdeckt[:10])
            assert seite.js(UEBERLAPP) == [], st
            # Ganz unten: zurueck zur Stufe davor, ueber Weitermachen
            seite.js("() => window.scrollTo({top: document.documentElement.scrollHeight, behavior: 'instant'})")
            zurueck = seite.js("""() => { const k = document.querySelector('#karteFeld .kzurueck-stufe'); if(!k) return null;
                const r = k.getBoundingClientRect(), w = document.getElementById('weiterKnopf').getBoundingClientRect();
                const e = document.elementFromPoint((r.left + r.right) / 2, (r.top + r.bottom) / 2);
                return {stufe: k.dataset.stufe, luft: w.top - r.bottom, hoch: r.height, frei: !!e && k.contains(e)}; }""")
            # Kein Spiegelbild und keine Unschaerfe mehr (Ajdin 14.12.2026:
            # "Ganz unten bei der welt ist es verschwomen und fehlerhaft")
            unscharf = seite.js("""() => { const out = [];
                for(const e of document.querySelectorAll('#karteFeld, #karteFeld *')) for(const p of [null, '::before', '::after']){
                  const c = getComputedStyle(e, p), m = c.transform.match(/^matrix\\(([^)]*)\\)/);
                  if((c.backdropFilter || 'none') !== 'none' || /blur/.test(c.filter) || (m && +m[1].split(',')[3] < 0))
                    out.push([e.className, p]); }
                return out; }""")
            assert unscharf == [], (st, unscharf)
            boden = seite.js("""() => { const b = document.querySelector('#karteFeld .kboden'); if(!b) return null;
                const i = [...b.querySelectorAll('.kbild')].find(i => i.offsetParent);
                const r = b.getBoundingClientRect(), s = [...document.querySelectorAll('#karteFeld .kstueck')].pop().getBoundingClientRect();
                return {bild: i && i.getAttribute('src'), naht: (r.top - s.bottom) * rectFaktor()}; }""")
            if st == "A1":      # keine Stufe davor: die Karte endet mit dem untersten Stueck
                assert zurueck is None and boden is None, (zurueck, boden)
                # Ganz unten gerollt: das Schild und Level 1 ueber Weitermachen
                ende = seite.js("""() => { const w = document.getElementById('weiterKnopf').getBoundingClientRect();
                    const s = document.querySelector('#karteFeld .kgrenze.ende .kschild').getBoundingClientRect();
                    const k = document.querySelector('#karteFeld .station[data-i="0"]').getBoundingClientRect();
                    const f = document.getElementById('karteFeld').getBoundingClientRect();
                    return {schild: w.top - s.bottom, level1: s.top - k.bottom, karte: f.bottom - w.bottom}; }""")
                assert 4 <= ende["schild"] <= 40 and ende["level1"] >= 0 and ende["karte"] >= 0, ende
                continue
            # Seit v16j (14.12.2026) unten wie oben ein weisser Uebergang:
            # kein Bild der Stufe davor, der Boden schliesst an das unterste Stueck an
            assert boden and boden["bild"] is None and abs(boden["naht"]) <= 2, (st, boden)
            assert zurueck["stufe"] == davor[st] and zurueck["frei"], (st, zurueck)
            assert 4 <= zurueck["luft"] <= 60 and zurueck["hoch"] >= 48, (st, zurueck)
            if st == "B1":
                _foto(seite, "app_welt_zurueck_%d" % breite)
                seite.page.click("#karteFeld .kzurueck-stufe")
                assert seite.js("() => document.getElementById('karteFeld').dataset.stufe") == "A2"
                # Die Karte davor an ihrem oberen Ende, "Weiter mit B1" zu sehen
                oben = seite.js("""() => { const k = document.querySelector('#karteFeld .kende .kweiter-stufe').getBoundingClientRect();
                    return [k.top, k.bottom, innerHeight, scrollY]; }""")
                assert oben[3] < 5 and oben[1] > 0 and oben[0] < oben[2], oben
        assert seite.fehler == []
    finally:
        ctx.close()


def test_zuruecktaste_und_breite(browser, basis, heute_stand):
    """Pruefung 14.12.2026: Die Zuruecktaste im Level (von der Karte aus)
    vergass die Karte - man landete auf der Startseite statt an derselben
    Stelle der Karte, in der Lektion tat der erste Druck nichts. Und nach
    einer anderen Breite (Handy gedreht, geteilter Bildschirm) stand Zmaj
    auf einem Kreis, weil seine Abstaende in Punkten gerechnet sind."""
    ctx, seite = _seite(browser, basis, 800, 1280)
    try:
        seite.starten(stand=heute_stand())
        ids = _ids(seite)
        seite.starten(stand=heute_stand(bestanden=ids[:4]))
        _karte_da(seite)
        y = seite.js("() => scrollY")
        seite.page.click("#karteFeld .station.jetzt")
        seite.page.wait_for_function("() => sichtbar('levelView')")
        seite.js("() => zurueckTaste()")
        seite.page.wait_for_function("() => sichtbar('pfad')")
        assert seite.js("() => [karteOffen, document.body.classList.contains('kartaKarte')]") == [True, True]
        assert abs(seite.js("() => scrollY") - y) < 5
        # In der Lektion fragt schon der erste Druck, ob man abbricht
        seite.page.click("#karteFeld .station.jetzt")
        seite.page.wait_for_function("() => sichtbar('levelView')")
        seite.page.click("#btnLesson")
        seite.page.wait_for_function("() => sichtbar('lesson')")
        seite.js("() => zurueckTaste()")
        assert seite.js("() => [karteOffen, typeof frageSchliessen === 'function']") == [True, True]
        seite.js("() => frageSchliessen()")
        # Alles frei, Level 15 dran: von 800 auf 412 Punkte Breite
        seite.starten(stand=heute_stand(bestanden=ids[:14]))
        seite.js("() => { const v = document.getElementById('vorspann'); if(v) v.click(); }")
        seite.page.wait_for_function("() => !document.getElementById('vorspann')", timeout=15000)
        seite.js("() => { SANDBOX = true; homeMode = 'words'; showHome(); }")
        seite.js("() => karteOeffnen(weltSektionen().find(x => x.st === 'A1').s.id)")
        assert seite.js(UEBERLAPP) == []
        seite.page.set_viewport_size({"width": 412, "height": 915})
        seite.page.wait_for_function("() => innerWidth === 412")
        seite.page.wait_for_timeout(300)
        assert seite.js(LAGE)["zmaj_bei"] == "kstueck"
        assert seite.js(UEBERLAPP) == []
        _auf(seite, 14)
        # Schon neu ausgerichtet: noch einmal rechnen aendert nichts mehr
        stelle = "() => { const z = document.getElementById('zmajHome'); return [z.style.left, z.style.top]; }"
        jetzt = seite.js(stelle)
        seite.js("() => weltNachLayout()")
        assert seite.js(stelle) == jetzt
        assert seite.fehler == []
    finally:
        ctx.close()


@pytest.mark.parametrize("dunkel", [False, True], ids=["hell", "dunkel"])
def test_flamme_herz_heute(browser, basis, heute_stand, dunkel):
    import datetime
    ctx, seite = _seite(browser, basis, 412, 915, dunkel)
    try:
        heute = datetime.date.today()
        tage = [(heute - datetime.timedelta(days=k)).isoformat() for k in range(1, 6)]
        seite.starten(stand=heute_stand(tage=tage, schutz={"anzahl": 1, "zeit": 0}))
        _karte_da(seite)
        seite.js("() => { lives = {anzahl: 3, zeit: Date.now() - 30 * 60000}; renderLives(); }")
        # Flamme: Serie und Schutz aus dem Stand
        assert seite.js("() => document.querySelector('#kopfFlamme b').textContent") == "5"
        seite.page.click("#kopfFlamme")
        blatt = seite.js("() => document.querySelector('.kblatt-huelle .kblatt').innerText")
        assert "5 Tage" in blatt and "Serienschutz" in blatt and "von 2" in blatt, blatt
        assert seite.js("() => document.querySelectorAll('.kwoche div').length") == 7
        _foto(seite, "app_stufe1_flamme_%s" % ("dunkel" if dunkel else "hell"))
        seite.page.click(".kabdunkeln", position={"x": 20, "y": 20})
        assert not seite.page.is_visible(".kblatt-huelle")
        # Herz: 3 von 5, naechstes Leben
        seite.page.click("#livesKnopf")
        blatt = seite.js("() => document.querySelector('.kblatt-huelle .kblatt').innerText")
        assert "3 von 5 Leben" in blatt and "Nächstes Leben" in blatt, blatt
        assert seite.js("() => document.querySelectorAll('.kherzen img.leer').length") == 2
        _foto(seite, "app_stufe1_herz_%s" % ("dunkel" if dunkel else "hell"))
        seite.page.click("#herzLaden")
        seite.page.wait_for_function("() => sichtbar('shopView')")
        # Heute: die drei Tagesaufgaben - seit 12.12.2026 nur auf der
        # Startseite zwischen Zmaj und Weitermachen, auf der Karte nicht
        seite.js("() => { homeMode = 'words'; showHome(); }")
        assert not seite.page.is_visible("#heuteKnopf")
        seite.js("() => karteSchliessen()")
        # Seit 13.12.2026 offen: drei Zeilen mit Balken, kein Blatt mehr
        # (Ajdin: "mach die Ziele auf das man die wieder direkt sieht")
        assert seite.js("() => document.querySelectorAll('#heuteKnopf li').length") == 3
        assert seite.js("() => document.querySelectorAll('#heuteKnopf .kz-balken').length") == 3
        assert seite.js("() => !!document.querySelector('#heuteKnopf .kz-kopf img[src=\"symbole/ziele.webp\"]')")
        assert seite.fehler == []
    finally:
        ctx.close()


def test_b2_mit_vielen_leveln_je_stueck(browser, basis, heute_stand):
    """B2 Teil 3 (23.12.2026): bis zu 14 Level je gemaltem Stueck. Vorher
    lagen an den Naehten zwei Kreise aufeinander, und jede Wiederholung
    begann wieder beim ersten Stueck, mit zwei harten Bildkanten. Seit dem
    Abend desselben Tages hat jede Sektion genug eigene Stuecke: kein Bild
    kommt zweimal, nirgends laeuft eines ins Leere aus (Ajdin sah das als
    "schwarze Uebergaenge")."""
    for breite in (320, 360, 412):
        ctx, seite = _seite(browser, basis, breite, 800)
        try:
            seite.starten(stand=heute_stand())
            seite.js("() => { const v = document.getElementById('vorspann'); if(v) v.click(); }")
            seite.page.wait_for_function("() => !document.getElementById('vorspann')", timeout=15000)
            for fest in ("", "weihnachten"):
                seite.js("(f) => { festHeute = () => f; SANDBOX = true; homeMode = 'words'; showHome(); }", fest)
                seite.js("() => karteOeffnen(weltSektionen().find(x => x.st === 'B2').s.id)")
                nah = seite.js("""() => { const p = [...document.querySelectorAll('#karteFeld .station')].map(b => {
                    const r = b.getBoundingClientRect(); return [b.dataset.i, r.left, r.top, r.width]; });
                    const out = []; p.forEach((a, i) => p.slice(i + 1).forEach(b => {
                      if(Math.hypot(a[1] - b[1], a[2] - b[2]) < a[3]) out.push([a[0], b[0]]); })); return out; }""")
                assert nah == [], (breite, fest, nah)
            je = seite.js("""() => weltSektionen().filter(x => x.st === 'B2').map(x =>
                document.querySelectorAll('#karteFeld .kstueck.naht[data-sid="' + x.s.id + '"]').length)""")
            assert je == [0] * 9, je
            # von unten nach oben die Reihenfolge aus band.json, jedes Stueck einmal
            ks = seite.js("() => [...document.querySelectorAll('#karteFeld .kstueck')].reverse().map(e => +e.dataset.k)")
            assert len(ks) == len(set(ks)), ks
            for unten, neu, oben in ((37, 58, 38), (41, 59, 42), (43, 60, 44), (47, 61, 48), (50, 62, 51), (51, 63, 52)):
                assert ks[ks.index(unten):ks.index(unten) + 3] == [unten, neu, oben], ks
        finally:
            ctx.close()


@pytest.mark.parametrize("fest, dunkel", [("weihnachten", False), ("", False), ("", True)], ids=["winter", "tag", "nacht"])
def test_schilder_frei_auf_allen_breiten(browser, basis, heute_stand, fest, dunkel):
    """Jede Kartenfassung hat ihren eigenen Wegverlauf, jede Breite andere
    Abstaende: nie ein Schild oder Zmaj auf einem Kreis (17.12.2026: in A2
    lag auf 360 Punkten im Winter ein Schild auf Level 34)."""
    fehler = []
    for breite in (320, 360, 393, 412, 600):
        ctx, seite = _seite(browser, basis, breite, 800, dunkel)
        try:
            seite.starten(stand=heute_stand())
            ids = _ids(seite)
            seite.starten(stand=heute_stand(bestanden=ids[:14]))
            seite.js("() => { const v = document.getElementById('vorspann'); if(v) v.click(); }")
            seite.page.wait_for_function("() => !document.getElementById('vorspann')", timeout=15000)
            seite.js("(f) => { festHeute = () => f; SANDBOX = true; homeMode = 'words'; showHome(); }", fest)
            for st in ["A1", "A2", "B1", "B2"]:
                seite.js("(st) => karteOeffnen(weltSektionen().find(x => x.st === st).s.id)", st)
                fehler += [(breite, st, f) for f in seite.js(UEBERLAPP)]
        finally:
            ctx.close()
    assert fehler == []
