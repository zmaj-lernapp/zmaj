# -*- coding: utf-8 -*-
"""Der Laden im echten Browser: ein Doppeltipp kauft nur einmal.

Pruefbericht 1.3, G9. Ein schneller Doppeltipp auf Herz kostete 200 statt 100
Muenzen und gab zwei Leben, beim Serienschutz ebenso. Beim Zierrat wurde
gekauft und mit dem zweiten Tipp sofort wieder abgenommen (seit 14.12.2026
zieht der Laden nichts mehr an, das geht in der Garderobe im Profil). Die Sperre sitzt in
den Klick-Horchern, nicht in kaufe() und trage(), denn die rufen andere Stellen
direkt und bewusst nacheinander auf (test_haut_alle.py). Geklickt wird deshalb
mit der Maus an dieselbe Stelle, wie ein Finger es taete: renderLaden() zeichnet
den Knopf nach dem ersten Tipp neu.
"""
import time

import pytest
from conftest import Seite

ZUSTAND = """() => ({m: muenzen(), leben: lives.anzahl, schutz: schutz.anzahl,
                    besitz: [...besitz], getragen: getragenRoh()})"""
SPERRE_VORBEI_MS = 450


def _laden(seite, heute_stand, **mehr):
    seite.starten(stand=heute_stand(muenzen_ges=2000, **mehr))
    # Der Vorspann liegt ueber allem und nimmt den ersten Mausklick sonst selbst an
    seite.js("() => document.getElementById('vorspann').click()")
    seite.page.wait_for_function("() => !document.getElementById('vorspann')", timeout=15000)
    seite.js("() => { festHeute = () => ''; showLaden(); }")
    seite.page.wait_for_selector("#ladenWaren .ware")


def test_farben_zeigen_den_ganzen_drachen(seite, heute_stand):
    """Ajdin 20.12.2026: "Meine Frau meinte das beim Shop wenn man den skin kaufen
    möchte nicht nur den Kopf sondern den ganzen Körper sieht". Jede Farbe im
    Laden zeigt maskottchen/ganz/<farbe>.webp ueber die Breite der Kachel, und
    das Bild laedt; die Garderobe behaelt die Koepfe."""
    _laden(seite, heute_stand)
    seite.page.locator('#ladenWaren button[data-wahl="farbe"]').click()
    m = seite.js("""async () => Promise.all([...document.querySelectorAll('#ladenWaren .ware.farbteil')].map(async e => {
      const b = getComputedStyle(e, '::before'), r = e.getBoundingClientRect();
      const da = await fetch('maskottchen/ganz/' + e.dataset.w + '.webp').then(x => x.ok, () => false);
      return {id: e.dataset.w, bild: b.backgroundImage, b: parseFloat(b.width), h: parseFloat(b.height), kachel: r.width, da}; }))""")
    assert len(m) >= 9, m
    for w in m:
        assert ("maskottchen/ganz/%s.webp" % w["id"]) in w["bild"] and w["da"], w
        assert w["h"] >= 120 and w["b"] >= w["kachel"] - 30, ("Bild nicht ueber die Kachel", w)
    k = seite.js("() => ZIERRAT.filter(w => w.gruppe === 'farbe').map(w => kopfBild(w.id))")
    assert k and all(x.endswith("/kopf_froh.webp") for x in k), k


def _doppeltipp(seite, knopf):
    # seit dem 19.12.2026 steht alles auf einer Seite - Herz und Schutz unten
    seite.page.locator(knopf).scroll_into_view_if_needed()
    k = seite.page.locator(knopf).bounding_box()
    x, y = k["x"] + k["width"] / 2, k["y"] + k["height"] / 2
    seite.page.mouse.click(x, y)
    seite.page.mouse.click(x, y)
    seite.page.wait_for_timeout(100)


def test_doppeltipp_auf_herz_kauft_einmal(seite, heute_stand):
    _laden(seite, heute_stand, leben={"anzahl": 2, "zeit": int(time.time() * 1000)})
    vorher = seite.js(ZUSTAND)
    _doppeltipp(seite, 'button[data-ware="herz"]')
    z = seite.js(ZUSTAND)
    assert (z["m"], z["leben"]) == (vorher["m"] - 100, vorher["leben"] + 1), (vorher, z)
    # Wer danach mit Absicht noch einmal kauft, kommt durch
    seite.page.wait_for_timeout(SPERRE_VORBEI_MS)
    seite.page.locator('button[data-ware="herz"]').click()
    z = seite.js(ZUSTAND)
    assert (z["m"], z["leben"]) == (vorher["m"] - 200, vorher["leben"] + 2), (vorher, z)
    assert seite.fehler == []


def test_doppeltipp_auf_serienschutz_kauft_einmal(seite, heute_stand):
    _laden(seite, heute_stand, schutz={"anzahl": 0, "zeit": 0})
    vorher = seite.js(ZUSTAND)
    preis = seite.js("() => VERBRAUCH.find(w => w.id === 'schutz').preis")
    _doppeltipp(seite, 'button[data-ware="schutz"]')
    z = seite.js(ZUSTAND)
    assert (z["m"], z["schutz"]) == (vorher["m"] - preis, vorher["schutz"] + 1), (vorher, z)
    assert seite.fehler == []


def test_doppeltipp_auf_zierrat_kauft_einmal_und_zieht_nicht_an(seite, heute_stand):
    """Ajdin 14.12.2026: "beim laden kann man nur kaufen". Der Doppeltipp
    kauft einmal und zieht nichts an; wo der Preis stand, steht die Marke
    "Gekauft" (kein Knopf), darunter der Weg in die Garderobe. Dort zieht
    auch ein Doppeltipp nur einmal an, ein Tipp mit Absicht wieder aus."""
    _laden(seite, heute_stand)
    ware = seite.js("""() => { ladenReiter = GRUPPEN.find(g => g.id !== 'vorrat').id; renderLaden();
        return document.querySelector('#ladenWaren button[data-ware]').dataset.ware; }""")
    vorher = seite.js(ZUSTAND)
    preis = seite.js("(id) => ZIERRAT.find(w => w.id === id).preis", ware)
    _doppeltipp(seite, '#ladenWaren button[data-ware="%s"]' % ware)
    z = seite.js(ZUSTAND)
    assert z["m"] == vorher["m"] - preis, (vorher, z)
    assert ware in z["besitz"] and ware not in z["getragen"], z
    zeile = seite.js("""(id) => { const w = document.querySelector('#ladenWaren .ware[data-w="' + id + '"]');
        return [w.querySelector('.kaufmarke').textContent, [...w.querySelectorAll('button')].map(b => b.dataset.garderobe),
                document.querySelector('.kurznote') && document.querySelector('.kurznote').textContent]; }""", ware)
    assert zeile == [seite.js("() => t('laden.gekauft_kurz')"), [ware],
                     seite.js("() => t('laden.anziehen_hinweis')")], zeile

    # Zur Garderobe: das Profil geht auf, die Kachel steht da, noch nicht an
    seite.page.wait_for_timeout(SPERRE_VORBEI_MS)
    seite.page.locator('#ladenWaren button[data-garderobe="%s"]' % ware).click()
    seite.page.wait_for_function("() => sichtbar('kontoView')")
    kachel = '#garderobe .gstueck[data-anziehen="%s"]' % ware
    seite.page.locator(kachel).scroll_into_view_if_needed()
    assert seite.page.locator(kachel).get_attribute("aria-pressed") == "false"
    seite.page.wait_for_timeout(SPERRE_VORBEI_MS)
    _doppeltipp(seite, kachel)
    z = seite.js(ZUSTAND)
    assert ware in z["getragen"] and z["m"] == vorher["m"] - preis, z
    assert seite.page.locator(kachel).get_attribute("aria-pressed") == "true"
    # Ein Tipp mit Absicht zieht es aus
    seite.page.wait_for_timeout(SPERRE_VORBEI_MS)
    seite.page.locator(kachel).click()
    z = seite.js(ZUSTAND)
    assert ware in z["besitz"] and ware not in z["getragen"], z
    assert seite.fehler == []


def test_bereiche_als_kacheln_leben_zuerst(seite, heute_stand):
    """Ajdin 19.12.2026, nachdem er die App seiner Frau gezeigt hatte: "sie
    findet den laden noch zu unübersichtlich hätte ich jetzt nicht gesagt das
    man Kleidung kaufen kann hätte sie niemals es gefunden". Danach stand alles
    auf einer Seite, und man musste lange rollen. Ajdin 20.12.2026 zu v16m:
    "mach es doch so das es die verschiedenen bereiche sichtbar anklickbar
    sind weil so muss man lange runterscrollen und mach die leben als ersten
    nach oben". Jetzt: oben sechs Kacheln ohne Bild ("die Kategorien ohne
    bilder"), drei nebeneinander, Leben
    ("Auffuellen") zuerst und beim Oeffnen gewaehlt, alle ohne Rollen zu
    sehen. Ein Tipp zeigt den Bereich, die erste Ware ohne Rollen, der Fokus
    bleibt auf der Kachel, und ueber alle Bereiche fehlt keine Ware."""
    _laden(seite, heute_stand)
    m = seite.js("""() => {
      const box = document.getElementById('ladenWaren'), k = [...box.querySelectorAll(':scope > .ladenwahl > .wahl')];
      const r = k.map(b => b.getBoundingClientRect());
      return {wahl: k.map(b => b.dataset.wahl),
              gedrueckt: k.filter(b => b.getAttribute('aria-pressed') === 'true').map(b => b.dataset.wahl),
              mitBild: k.filter(b => b.querySelector('i, img')).map(b => b.dataset.wahl),
              reihe: Math.abs(r[0].top - r[2].top) < 1 && r[1].left > r[0].right && r[3].top > r[0].bottom,
              unten: Math.max(...r.map(x => x.bottom)), innen: innerHeight, scrollY,
              erste: box.querySelector('.ware').dataset.w, liste: !!document.getElementById('ladenWahl')};
    }""")
    assert m["wahl"] == ["vorrat", "kopf", "brille", "hals", "farbe", "effekt"], m
    assert m["gedrueckt"] == ["vorrat"] and m["erste"] == "herz", m
    assert m["mitBild"] == [] and m["reihe"] and not m["liste"], m
    assert m["scrollY"] == 0 and m["unten"] <= m["innen"], ("Kacheln nicht ohne Rollen zu sehen", m)
    waren = set()
    for g in m["wahl"][1:] + m["wahl"][:1]:
        seite.page.locator('#ladenWaren button[data-wahl="%s"]' % g).click()
        z = seite.js("""() => { const box = document.getElementById('ladenWaren'), w = box.querySelector('.ware'), r = w.getBoundingClientRect();
          return {gedrueckt: [...box.querySelectorAll('.wahl[aria-pressed="true"]')].map(b => b.dataset.wahl),
                  fokus: document.activeElement.dataset.wahl || document.activeElement.tagName,
                  titel: box.querySelector(':scope > .ladenteil').dataset.teil, unten: r.bottom, innen: innerHeight, scrollY,
                  waren: [...box.querySelectorAll('.ware[data-w]')].map(x => x.dataset.w)}; }""")
        assert z["gedrueckt"] == [g] and z["fokus"] == g and z["titel"] == g, (g, z)
        assert z["scrollY"] == 0 and z["unten"] <= z["innen"], ("erste Ware nicht ohne Rollen zu sehen", g, z)
        waren.update(z["waren"])
    assert sorted(waren) == sorted(seite.js("() => [...ZIERRAT, ...VERBRAUCH].map(w => w.id)"))
    assert seite.fehler == []


def test_jede_ware_zeigt_ihr_bild(seite, heute_stand):
    """Ajdin 13.12.2026: "Lass beim laden statt die einkauftueten zb den Schal
    zu sehen sein damit man weiss was man holt". Jede Ware traegt ihr gemaltes
    Stueck (Farben: Zmajs Kopf in der Farbe), das Bild laedt, und die Tuete
    (frueher symbole/laden.webp) steht an keiner Ware mehr."""
    _laden(seite, heute_stand)
    fehlt = seite.js("""async () => { const aus = [];
      for(const g of GRUPPEN){ ladenReiter = g.id; renderLaden();
        for(const w of document.querySelectorAll('#ladenWaren .ware')){
          const st = getComputedStyle(w, '::before');
          const m = st.backgroundImage.match(/url\\("?([^")]+)"?\\)/);
          if(!m){ aus.push(g.id + ':' + w.dataset.w + ' ohne Bild'); continue; }
          if(/laden\\.webp/.test(m[1])) aus.push(g.id + ':' + w.dataset.w + ' zeigt die Tuete');
          const i = new Image(); i.src = m[1];
          try{ await i.decode(); }catch(e){ aus.push(g.id + ':' + w.dataset.w + ' laedt nicht'); }
          if(getComputedStyle(w, '::before').display === 'none') aus.push(g.id + ':' + w.dataset.w + ' unsichtbar');
        } }
      return aus; }""")
    assert fehlt == [], fehlt
    assert seite.fehler == []


def test_schutz_im_laden_springt_zum_schutz(seite, heute_stand):
    """Ajdin 13.12.2026: "Wenn man Schutz im Laden drueckt dann soll man auch
    dahin geleitet werden nicht einfach zum laden". Aus dem Flammenblatt geht
    es in den Vorrat, der Serienschutz steht in der Mitte und leuchtet auf -
    auch wenn vorher ein anderer Reiter offen war."""
    _laden(seite, heute_stand)
    seite.js("() => { ladenReiter = 'kopf'; homeMode = 'words'; showHome(); flammeAuf(); }")
    seite.page.click("#flammeLaden")
    seite.page.wait_for_function("() => sichtbar('shopView') && !!document.querySelector('#ladenWaren .ware.hervor')")
    z = seite.js("""() => { const w = document.querySelector('#ladenWaren .ware.hervor'), r = w.getBoundingClientRect();
      return {reiter: ladenReiter, ware: w.dataset.w, sichtbar: r.top >= 0 && r.bottom <= innerHeight}; }""")
    assert z == {"reiter": "vorrat", "ware": "schutz", "sichtbar": True}, z
    assert seite.fehler == []


# Jedes Wort auf den sechs Kacheln: steht es in einer Zeile und ganz in der Kachel?
WAHL_WORTE = """() => [...document.querySelectorAll('#ladenWaren .wahl > span')].map(s => {
  const n = s.firstChild, k = s.parentElement.getBoundingClientRect(), w = [];
  for(const m of n.data.matchAll(/\\S+/g)){ const g = document.createRange();
    g.setStart(n, m.index); g.setEnd(n, m.index + m[0].length);
    const r = [...g.getClientRects()];
    w.push([m[0], new Set(r.map(x => Math.round(x.top))).size, Math.max(...r.map(x => x.right)) - k.right]); }
  return {w, grad: parseFloat(getComputedStyle(s).fontSize), links: k.left, oben: k.top}; })"""


@pytest.mark.parametrize("breite,prozent", [(320, 100), (320, 130), (360, 130), (360, 200)])
def test_namen_der_bereiche_brechen_nicht_im_wort(browser, basis, heute_stand, breite, prozent):
    """Durchsicht 2.2 (24.12.2026): bei grosser Systemschrift stand auf der
    ersten Kachel "Auffuell/en", auf Schwedisch noch bei 360 Punkten
    "Pafyllnin/g". Jetzt wird die Schrift in allen sechs gleich kleiner, bis
    das laengste Wort passt; drei nebeneinander bleiben es, und bei normaler
    Schrift aendert sich nichts."""
    ctx = browser.new_context(viewport={"width": breite, "height": 780}, locale="de-DE", service_workers="block",
                              device_scale_factor=2, is_mobile=True, has_touch=True, reduced_motion="reduce")
    try:
        ctx.add_init_script("""document.addEventListener('DOMContentLoaded', () => {
          document.documentElement.style.cssText += ';text-size-adjust:%d%%;-webkit-text-size-adjust:%d%%'; });"""
                            % (prozent, prozent))
        seite = Seite(ctx.new_page(), basis)
        for sprache in ("de", "en", "tr", "sv", "nl", "nb", "da", "fr"):
            seite.starten(sprache=sprache, stand=heute_stand())
            seite.js("() => document.fonts.ready.then(() => { stilleBitte(); showLaden(); })")
            m = seite.js(WAHL_WORTE)
            assert len(m) == 6 and len({round(k["oben"]) for k in m}) == 2, (sprache, m)
            for k in m:
                for wort, zeilen, ueber in k["w"]:
                    assert zeilen == 1 and ueber <= 0, (sprache, wort, m)
            assert len({k["grad"] for k in m}) == 1, (sprache, "ungleich gross", m)
            if prozent == 100:
                assert not seite.js("() => [...document.querySelectorAll('#ladenWaren .wahl > span')].some(s => s.style.fontSize)"), sprache
        assert seite.fehler == []
    finally:
        ctx.close()
