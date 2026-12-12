# -*- coding: utf-8 -*-
"""Der Laden im echten Browser: ein Doppeltipp kauft nur einmal.

Pruefbericht 1.3, G9. Ein schneller Doppeltipp auf Herz kostete 200 statt 100
Muenzen und gab zwei Leben, beim Serienschutz ebenso. Beim Zierrat wurde
gekauft und mit dem zweiten Tipp sofort wieder abgenommen. Die Sperre sitzt in
den Klick-Horchern, nicht in kaufe() und trage(), denn die rufen andere Stellen
direkt und bewusst nacheinander auf (test_haut_alle.py). Geklickt wird deshalb
mit der Maus an dieselbe Stelle, wie ein Finger es taete: renderLaden() zeichnet
den Knopf nach dem ersten Tipp neu.
"""
import time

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


def _doppeltipp(seite, knopf):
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


def test_doppeltipp_auf_zierrat_kauft_und_laesst_ihn_an(seite, heute_stand):
    _laden(seite, heute_stand)
    ware = seite.js("""() => { ladenReiter = GRUPPEN.find(g => g.id !== 'vorrat').id; renderLaden();
        return document.querySelector('#ladenWaren button[data-ware]').dataset.ware; }""")
    vorher = seite.js(ZUSTAND)
    preis = seite.js("(id) => ZIERRAT.find(w => w.id === id).preis", ware)
    _doppeltipp(seite, '#ladenWaren button[data-ware="%s"]' % ware)
    z = seite.js(ZUSTAND)
    assert z["m"] == vorher["m"] - preis, (vorher, z)
    assert ware in z["besitz"] and ware in z["getragen"], z
    # Ein Tipp mit Absicht nimmt es ab
    seite.page.wait_for_timeout(SPERRE_VORBEI_MS)
    seite.page.locator('#ladenWaren button[data-tragen="%s"]' % ware).click()
    z = seite.js(ZUSTAND)
    assert ware in z["besitz"] and ware not in z["getragen"], z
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
