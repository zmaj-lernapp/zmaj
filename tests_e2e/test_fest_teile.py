# -*- coding: utf-8 -*-
"""Fest-Teile mit festen Plaetzen und das Winterbild im Festband (2.2).

Ostern, Bajram und Halloween sind noch aus (Ajdins Ja fehlt). Der Test
schaltet Ostern nur bei sich ein, mit zwei eigenen Teilen."""
import json

import pytest

TEIL = "../../icon-256.png"
DATEN = {
    "teile": {"korb": {"datei": TEIL, "breite": 12}, "geist": {"datei": TEIL, "breite": 10, "schwebt": True}},
    # c0 bis c5 sind A1: ein Teil am Rand, eines mitten auf dem Weg
    "karte": {"c%d" % k: [["korb", 8, 50], ["geist", 50, 50], ["gibtsnicht", 5, 5]] for k in range(6)},
    "sektionen": {"1": [["korb", 12, 98]]},
    "ziele": [["korb", 80, 40]],
    "band": [["geist", 60, 98]],
}


def _seite(browser, basis, breite, heute_stand, fest):
    from conftest import Seite
    ctx = browser.new_context(viewport={"width": breite, "height": 800}, device_scale_factor=1, reduced_motion="reduce", locale="de-DE")
    seite = Seite(ctx.new_page(), basis)
    geholt = []
    ctx.route("**/karten/fest/*.json", lambda r: (geholt.append(r.request.url), r.fulfill(json=DATEN)))
    seite.starten(stand=heute_stand())
    seite.js("() => { const v = document.getElementById('vorspann'); if(v) v.click(); }")
    seite.page.wait_for_function("() => !document.getElementById('vorspann') && WELT", timeout=15000)
    seite.js("(f) => { festHeute = () => f; homeMode = 'words'; showHome(); }", fest)
    return ctx, seite, geholt


@pytest.mark.parametrize("fest", ["weihnachten", "ostern", "bajram", "halloween"])
def test_ohne_freigabe_keine_teile(browser, basis, heute_stand, fest):
    ctx, seite, geholt = _seite(browser, basis, 360, heute_stand, fest)
    try:
        assert seite.js("() => Object.keys(FESTE).filter(f => FESTE[f].plaetze)") == []
        seite.js("() => karteOeffnen(weltSektionen()[0].s.id)")
        seite.page.wait_for_timeout(300)
        assert geholt == [] and seite.js("() => document.querySelectorAll('.fteil, .ffeld').length") == 0
    finally:
        ctx.close()


@pytest.mark.parametrize("breite", [320, 412, 820])
def test_teile_liegen_fest_und_verdecken_nichts(browser, basis, heute_stand, breite):
    ctx, seite, geholt = _seite(browser, basis, breite, heute_stand, "ostern")
    try:
        seite.js("() => { FESTE.ostern.plaetze = true; showHome(); }")
        seite.page.wait_for_function("() => document.querySelector('#heuteKnopf .fteil')", timeout=10000)
        # Startseite: je eines, auch nach mehrmaligem Zeichnen
        seite.js("() => { showHome(); showHome(); }")
        assert seite.js("""() => ['#heuteKnopf', '#pfad .festgruss', '#sektionKarten'].map(q =>
            document.querySelector(q).querySelectorAll('.fteil').length)""") == [1, 1, 1]
        assert len(geholt) == 1, geholt
        seite.js("() => karteOeffnen(weltSektionen()[0].s.id)")
        seite.page.wait_for_function("() => [...document.querySelectorAll('#karteFeld .fteil')].length && document.querySelector('#karteFeld .station').offsetHeight")
        seite.js("() => document.querySelectorAll('#karteFeld .fteil').forEach(i => { i.loading = 'eager'; })")
        seite.page.wait_for_function("() => [...document.querySelectorAll('#karteFeld .fteil')].every(i => i.naturalWidth)")
        seite.js("() => weltNachLayout()")
        d = seite.js("""() => { const r = e => e.getBoundingClientRect(), feld = document.getElementById('karteFeld');
            const kreise = [...feld.querySelectorAll('.station, .kschild, #zmajHome')].map(r).filter(q => q.width);
            const t = [...feld.querySelectorAll('.fteil')];
            const sicht = t.filter(e => getComputedStyle(e).visibility === 'visible');
            return {alle: t.length, sicht: sicht.length, tippbar: sicht.filter(e => getComputedStyle(e).pointerEvents !== 'none').length,
              stoert: sicht.filter(e => { const a = r(e); return kreise.some(q => a.right > q.left && a.left < q.right && a.bottom > q.top && a.top < q.bottom); }).length,
              lage: t.filter(e => e.style.left === '8%').map(e => { const a = r(e), s = r(e.closest('.kstueck'));
                return [(a.left + a.width / 2 - s.left) / s.width, (a.bottom - s.top) / s.height, a.width / s.width]; })}; }""")
        assert d["alle"] == 12, d            # unbekannte Namen fallen weg
        assert d["sicht"] >= 1 and d["stoert"] == 0 and d["tippbar"] == 0, d
        assert all(abs(x - .08) < .01 and abs(y - .5) < .01 and abs(b - .12) < .01 for x, y, b in d["lage"]), d
        # Fest vorbei: alles wieder weg
        seite.js("() => { festHeute = () => ''; karteSchliessen(); showHome(); }")
        assert seite.js("() => document.querySelectorAll('.fteil').length") == 0
    finally:
        ctx.close()


def test_ohne_datei_bleibt_die_karte(browser, basis, heute_stand):
    ctx, seite, _ = _seite(browser, basis, 360, heute_stand, "ostern")
    try:
        ctx.unroute("**/karten/fest/*.json")
        ctx.route("**/karten/fest/*.json", lambda r: r.abort())
        seite.js("() => { FESTE.ostern.plaetze = true; showHome(); karteOeffnen(weltSektionen()[0].s.id); }")
        seite.page.wait_for_timeout(300)
        assert seite.js("() => [document.querySelectorAll('.fteil').length, document.querySelectorAll('#karteFeld .station').length > 5]") == [0, True]
    finally:
        ctx.close()


@pytest.mark.parametrize("breite", [320, 412])
def test_weihnachtsband_mit_winterbild(browser, basis, heute_stand, breite):
    ctx, seite, _ = _seite(browser, basis, breite, heute_stand, "weihnachten")
    try:
        d = seite.js("""async () => { const g = document.querySelector('#pfad .festgruss'), z = getComputedStyle(g).backgroundImage;
            const u = z.match(/url\\("([^"]+)"\\)/), a = await fetch(u[1]), b = await a.blob();
            const q = g.getBoundingClientRect(), t = [...g.querySelectorAll(':scope > div > *')].map(e => e.getBoundingClientRect()), f = g.querySelector('.fzmaj').getBoundingClientRect();
            return {url: u[1], ok: a.ok, kb: b.size / 1024, drin: t.every(e => e.left >= q.left && e.bottom <= q.bottom), frei: g.querySelector('b').scrollWidth <= g.querySelector('b').clientWidth, zmaj: f.right <= q.right + 1}; }""")
        assert d["url"].endswith("karten/fest_weihnachten.webp") and d["ok"], json.dumps(d)
        assert d["kb"] < 150 and d["drin"] and d["frei"] and d["zmaj"], d
    finally:
        ctx.close()
