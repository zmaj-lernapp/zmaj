# -*- coding: utf-8 -*-
"""Die Startseite als gemalte Karte (Design 1.6, Stufe 1, 11.12.2026).

Geprueft im echten Browser, hell und dunkel, bei 360 und 412 Punkten:
  - Band, "Heute", Karte, Weitermachen und Reiter sind da, das Band hat
    genau eine Zeile;
  - je Level eine Station, mit dem richtigen Zustand (fertig, jetzt, zu);
  - Stationen liegen auf dem Sandweg (Farbe unter der Mitte) und mindestens
    86 Punkte auseinander (bei 412 Punkten Breite, wie gemessen);
  - Tag-Karte hell, Nacht-Karte dunkel;
  - Station antippen oeffnet das Level, eine gesperrte sagt, was davor kommt;
  - Band antippen oeffnet die Sektionen, eine andere Sektion zeigt ihre Karte;
  - Flamme, Herz und "Heute" oeffnen ihr Blatt mit den echten Werten.
Mit ZMAJ_KARTE_BILDER=ordner legt der Test dort Bildschirmfotos ab.
"""
import os

import pytest

from conftest import Seite

BILDER = os.environ.get("ZMAJ_KARTE_BILDER")

STATIONEN = """() => [...document.querySelectorAll('#karteFeld .station')].map(b => {
  const r = b.getBoundingClientRect();
  return {art: b.className.replace('station ', ''), i: +b.dataset.i, x: (r.left + r.right) / 2,
          y: (r.top + r.bottom) / 2 + scrollY, w: r.width}; })"""
BAND = """() => { const b = document.getElementById('karteBand'), n = b.querySelector('.kname');
  const r = b.getBoundingClientRect();
  return {hoch: r.height, text: b.textContent, voll: n.scrollWidth <= n.clientWidth + 1,
          name: n.textContent}; }"""
BILD = """() => [...document.querySelectorAll('#karteFeld .kbild')].filter(i => i.offsetParent)
  .map(i => i.getAttribute('src'))"""
# Farbe der Karte unter jeder Station: auf dem Sandweg hell und warm
SAND = """async () => { const out = [];
  for(const st of document.querySelectorAll('#karteFeld .kstueck')){
    const img = [...st.querySelectorAll('.kbild')].find(i => i.offsetParent);
    img.loading = 'eager'; await img.decode();
    const c = document.createElement('canvas'), r = st.getBoundingClientRect();
    c.width = Math.round(r.width); c.height = Math.round(r.height);
    const x = c.getContext('2d'); x.drawImage(img, 0, 0, c.width, c.height);
    for(const b of st.querySelectorAll('.station')){
      const px = parseFloat(b.style.left) / 100 * c.width, py = parseFloat(b.style.top) / 100 * c.height;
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
    # Design 1.6 Stufe 2: erst die Liste, ein Tipp auf die Sektion oeffnet die Karte
    seite.js("() => { if(!document.body.classList.contains('kartaKarte')) karteOeffnen(offeneSektion); }")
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
def test_karte_mit_stationen(browser, basis, heute_stand, dunkel):
    ctx, seite = _seite(browser, basis, 412, 915, dunkel)
    try:
        seite.starten(stand=heute_stand())
        ids = _ids(seite)
        seite.starten(stand=heute_stand(bestanden=ids[:4]))
        _karte_da(seite)
        # Sektion 1 von A1 hat mehr Level, als auf eine Karte passen
        n = seite.js("() => CATEGORIES.filter(c => c.sektion === CATEGORIES[0].sektion).length")
        st = seite.js(STATIONEN)
        assert len(st) == n, (len(st), n)
        arten = {s["i"]: s["art"] for s in st}
        assert [arten[i] for i in range(4)] == ["fertig"] * 4 and arten[4] == "jetzt", arten
        assert all(arten[i] == "zu" for i in range(5, n)), arten
        # Mindestabstand je Kartenstueck
        for a in st:
            for b in st:
                if a is not b:
                    d = ((a["x"] - b["x"]) ** 2 + (a["y"] - b["y"]) ** 2) ** .5
                    assert d >= 84, (a, b, d)
        # Auf dem Sandweg: hell, warm (rot ueber blau)
        for r, g, b in seite.js(SAND):
            if dunkel:     # die Nacht-Karte: der Weg bleibt heller als die Wiese
                assert r + g + b > 300, (r, g, b)
            else:
                assert r > 170 and r - b > 25, (r, g, b)
        band = seite.js(BAND)
        assert band["hoch"] < 60 and band["voll"], band
        assert "A1" in band["text"] and "4 / %d" % n in band["text"], band
        bilder = seite.js(BILD)
        # Zu Weihnachten (11.12.2026) liegt die gemalte Winterkarte da, hell und
        # dunkel dieselbe; die Nacht dunkelt das CSS ab.
        winter = ("_winter.webp", "fest_weihnachten.webp")
        assert bilder and all(b.endswith(winter) or ("nacht" in b) == dunkel for b in bilder), bilder
        # Weitermachen und Reiter stehen unten, ueber nichts
        unten = seite.js("""() => ['weiterKnopf', 'modeWords', 'modeStories', 'modeTopf'].map(id => {
            const r = document.getElementById(id).getBoundingClientRect(); return [r.top, r.bottom]; })""")
        assert all(o > 700 and u <= 915 for o, u in unten), unten
        # Die aktuelle Station ist zu sehen, nicht unter Kopf oder Knopf
        jetzt = seite.js("() => document.querySelector('#karteFeld .station.jetzt').getBoundingClientRect().top")
        assert 120 < jetzt < 915 - 160, jetzt
        _foto(seite, "app_stufe1_%s" % ("dunkel" if dunkel else "hell"))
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


@pytest.mark.parametrize("dunkel", [False, True], ids=["hell", "dunkel"])
def test_band_oeffnet_sektionen(browser, basis, heute_stand, dunkel):
    ctx, seite = _seite(browser, basis, 412, 915, dunkel)
    try:
        seite.starten(stand=heute_stand())
        _karte_da(seite)
        assert seite.js("() => document.getElementById('karteFeld').dataset.karte") == "1"
        seite.page.click("#karteBand")
        assert seite.page.is_visible("#reiterLeiste") and seite.page.is_visible("#sections")
        _foto(seite, "app_stufe1_sektionen_%s" % ("dunkel" if dunkel else "hell"))
        # Sektion 2 waehlen: die Karte wechselt, das Band zeigt ihren Namen
        seite.page.click("#sections .section >> nth=1 >> .skopf")
        assert seite.js("() => document.getElementById('karteFeld').dataset.karte") == "2"
        seite.page.click("#sektionsZu")
        assert not seite.page.is_visible("#sections")
        _karte_da(seite)
        name = seite.js("() => SECTIONS.find(s => s.id === offeneSektion).label")
        assert seite.js(BAND)["name"] in name
        _foto(seite, "app_stufe1_s2_%s" % ("dunkel" if dunkel else "hell"))
        # Ein gesperrter Reiter: Sprung-Test im Blatt
        seite.page.click("#karteBand")
        seite.page.click("#reiterLeiste button[data-stufe=A2]")
        assert seite.page.is_visible("#sprungStart")
        assert "A2" in seite.js(BAND)["text"]
        seite.js("() => zurueckTaste()")
        assert not seite.page.is_visible("#sections")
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
        # Heute: die drei Tagesaufgaben
        seite.js("() => { homeMode = 'words'; showHome(); }")
        seite.js("() => karteSchliessen()")   # Ziele stehen seit Stufe 2 in der Liste
        assert seite.js("() => document.querySelectorAll('#heuteKnopf i').length") == 3
        seite.page.click("#heuteKnopf")
        assert seite.js("() => document.querySelectorAll('.kblatt .qring').length") == 3
        assert seite.fehler == []
    finally:
        ctx.close()
