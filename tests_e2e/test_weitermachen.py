# -*- coding: utf-8 -*-
"""Weitermachen-Knopf: das erste nicht bestandene Level (Ajdins Regel, 01.11.2026).

Ajdin am 01.11.2026: "ich bin level 10 das heisst level 1 bis 9 hab ich
fertig und wenn ich zb auf level 8 kurz eine lektion mache soll der knopf
trotzdem bei level 10 bleiben" und "wenn ein neues level dazu kommt wegen
einen update ... bin level 10 und es kommt ein neues level 5 hinzu dann
springt der button auf level 5 und erst wenn es fertig ist springt er
wieder auf level 10". Geprueft wird im echten Browser:
  - genau seine zwei Beispiele, auch nach dem Neuladen;
  - nach der Einstufung: das erste offene ab dem Einstieg, Lektionen davor
    aendern nichts;
  - bestanden: eins weiter; ganz am Ende das letzte Level;
  - der Lernpfad markiert dasselbe Level als "Jetzt dran".
Die Pruefungen ohne Browser stehen in tests/test_weitermachen.py.
"""
import datetime

KNOPF = """() => { homeMode = 'words'; showHome(); const k = document.getElementById('weiterKnopf');
  return k.style.display === 'none' ? null : k.textContent.trim(); }"""
LEVEL = "() => CATEGORIES.map(c => c.id)"
NAME = "(i) => t('btn.weitermachen') + ' · ' + CATEGORIES[i].label"
# Die Nummern im Kreis der Level, die der Lernpfad als "Jetzt dran" markiert -
# seit dem 14.12.2026 die Stationen der Weltkarte (die Liste ist weg)
JETZT = """async () => { homeMode = 'words'; showHome(); await weltHolen(); karteZeichnen();
  return [...document.querySelectorAll('#karteFeld .station.jetzt')].map(n => n.textContent.trim()); }"""


def _ids(seite, heute_stand):
    seite.starten(stand=heute_stand())
    return seite.js(LEVEL)


def _knopf_zeigt(seite, i):
    assert seite.js(KNOPF) == seite.js(NAME, i), (seite.js(KNOPF), i)


def _lektion_in(seite, i):
    """Eine ganze Lektion im Level i, ueber den Lernpfad zurueck."""
    seite.js("(i) => openLevel(i)", i)
    seite.page.click("#btnLesson")
    seite.durchspielen("lBody", "Lx")
    assert seite.js("() => !!document.getElementById('lMore')"), "kein Ergebnisschirm"
    seite.page.click("#lPfad")


WEITER_KNOPF = "() => document.getElementById('tNext').textContent"


def _test_bestehen(seite, i):
    seite.js("(i) => { catIdx = i; cur().words.forEach(w => known.add(w.id)); openLevel(i); startTest(); }", i)
    seite.durchspielen("tBody", "Tx")
    assert seite.js("(i) => passed.has(levelNach(i).id)", i)


def test_weiter_nach_dem_test_ueberspringt_bestandene_level(seite, heute_stand):
    """Pruefbericht 1.3, G3: nach dem letzten eingeschobenen Level (102) stand
    "Weiter zu Level 103", und das war laengst bestanden. Dran ist Level 130.
    Seit den Stufen-Reitern (13.11.2026) zaehlt die Nummer je Reiter (levelNummer)."""
    ids = _ids(seite, heute_stand)
    seite.starten(stand=heute_stand(bestanden=ids[:101] + ids[102:129]))
    _test_bestehen(seite, 101)
    assert seite.js(WEITER_KNOPF) == seite.js("() => t('test.weiter_level', {n: levelNummer(129)})")
    seite.page.click("#tNext")
    assert seite.js("() => [catIdx, passed.has(cur().id), document.getElementById('levelHome').style.display]") == [
        129, False, "block"]
    assert seite.fehler == []


def test_weiter_nach_dem_test_sonst_wie_bisher(seite, heute_stand):
    ids = _ids(seite, heute_stand)
    # Der Nachfolger ist offen: eins weiter
    seite.starten(stand=heute_stand(bestanden=ids[:3]))
    _test_bestehen(seite, 3)
    assert seite.js(WEITER_KNOPF) == seite.js("() => t('test.weiter_level', {n: 5})")
    seite.page.click("#tNext")
    assert seite.js("() => catIdx") == 4
    # Dahinter ist alles bestanden: ebenfalls eins weiter, auch wenn das bestanden ist
    seite.starten(stand=heute_stand(bestanden=ids[:50] + ids[51:]))
    _test_bestehen(seite, 50)
    assert seite.js(WEITER_KNOPF) == seite.js("() => t('test.weiter_level', {n: levelNummer(51)})")
    seite.page.click("#tNext")
    assert seite.js("() => catIdx") == 51
    assert seite.fehler == []


def test_weiter_im_zahnarzt_teil_bleibt_im_teil(seite, heute_stand):
    seite.starten(stand=heute_stand(zahnarzt={"an": True, "z": 1000}))
    za = seite.js("() => zaLevel().map(c => c.id)")
    n = seite.js("() => CATEGORIES.length")
    # Level 1 bis 3 des Teils bestanden bis auf das zweite, das letzte offen
    seite.starten(stand=heute_stand(bestanden=[za[0], za[2]], zahnarzt={"an": True, "z": 1000}))
    _test_bestehen(seite, n + 1)
    assert seite.js(WEITER_KNOPF) == seite.js("() => t('test.weiter_level', {n: 4})")
    seite.page.click("#tNext")
    assert seite.js("() => [imZa(), cur().id]") == [True, za[3]]
    assert seite.fehler == []


def test_ajdins_beispiel_level_8_ueben_knopf_bleibt_bei_10(seite, heute_stand):
    ids = _ids(seite, heute_stand)
    seite.starten(stand=heute_stand(bestanden=ids[:9]))
    _knopf_zeigt(seite, 9)
    assert seite.js(JETZT) == ["10"]
    _lektion_in(seite, 7)
    assert seite.js("() => document.getElementById('weiterKnopf').textContent.trim()") == seite.js(NAME, 9)
    _knopf_zeigt(seite, 9)
    # Der Knopf oeffnet Level 10
    seite.page.click("#weiterKnopf")
    assert seite.js("() => [catIdx, sichtbar('levelView'), sichtbar('levelHome')]") == [9, True, True]
    seite.neu_laden()
    _knopf_zeigt(seite, 9)
    assert seite.js(JETZT) == ["10"]
    assert seite.fehler == []


def test_abgebrochene_lektion_im_alten_level_aendert_nichts(seite, heute_stand):
    ids = _ids(seite, heute_stand)
    seite.starten(stand=heute_stand(bestanden=ids[:9]))
    seite.js("() => { openLevel(2); startLesson(); lektionVerlassen(); }")
    _knopf_zeigt(seite, 9)
    seite.neu_laden()
    _knopf_zeigt(seite, 9)
    assert seite.fehler == []


def test_neues_level_5_durch_update_erst_dorthin_dann_zurueck_zu_10(seite, heute_stand):
    """Level 5 ist nicht bestanden, als haette ein Update es eingeschoben:
    der Knopf zeigt auf Level 5, Level 10 bleibt offen. Erst wenn Level 5
    bestanden ist, zeigt er wieder auf Level 10."""
    ids = _ids(seite, heute_stand)
    luecke = [x for n, x in enumerate(ids[:9]) if n != 4]
    seite.starten(stand=heute_stand(bestanden=luecke))
    _knopf_zeigt(seite, 4)
    assert seite.js(JETZT) == ["5"]
    assert seite.js("() => isUnlocked(9)") is True
    # Eine Lektion in Level 5 macht es noch nicht fertig
    _lektion_in(seite, 4)
    _knopf_zeigt(seite, 4)
    # Bestanden (Level-Test): zurueck zu Level 10, auch nach dem Neuladen
    seite.js("async () => { passed.add(CATEGORIES[4].id); await saveProgress(); }")
    _knopf_zeigt(seite, 9)
    assert seite.js(JETZT) == ["10"]
    seite.neu_laden()
    _knopf_zeigt(seite, 9)
    assert seite.fehler == []


def test_bestanden_geht_eins_weiter(seite, heute_stand):
    ids = _ids(seite, heute_stand)
    seite.starten(stand=heute_stand(bestanden=ids[:9]))
    seite.js("() => { passed.add(CATEGORIES[9].id); }")
    _knopf_zeigt(seite, 10)
    assert seite.fehler == []


def test_nach_der_einstufung_ab_dem_einstieg(seite, heute_stand):
    ids = _ids(seite, heute_stand)
    eingestuft = {"einstufung": {"tag": datetime.date.today().isoformat(), "wahl": "gut", "bis": ids[10]}}
    seite.starten(stand=eingestuft)
    _knopf_zeigt(seite, 10)
    seite.starten(stand=dict(eingestuft, bestanden=[ids[10], ids[11]]))
    _knopf_zeigt(seite, 12)
    # Die uebersprungenen Level vor dem Einstieg holen den Knopf nicht zurueck
    _lektion_in(seite, 3)
    _knopf_zeigt(seite, 12)
    assert seite.fehler == []


def test_eingestuft_aber_von_vorn_gelernt(seite, heute_stand):
    """Ajdins Test-App am 01.11.2026: eingestuft auf Level 65, aber Level 1
    bis 9 bestanden. Der Knopf zeigt Level 10, nicht Level 65 - der bleibt
    trotzdem offen. Nachueben in Level 8 aendert nichts. Wer dann ab dem
    Einstieg etwas besteht, lernt wieder dort weiter."""
    ids = _ids(seite, heute_stand)
    ein = min(64, len(ids) - 3)
    # reiter: eingestuft mit den Stufen-Reitern - vorher eingestuft holen die zwei
    # Grundwort-Level den Knopf zurueck (tests_e2e/test_reiter.py)
    stand = {"einstufung": {"tag": datetime.date.today().isoformat(), "wahl": "alles", "bis": ids[ein], "reiter": True},
             "bestanden": ids[:9]}
    seite.starten(stand=stand)
    _knopf_zeigt(seite, 9)
    assert seite.js(JETZT) == ["10"]
    assert seite.js("(i) => isUnlocked(i)", ein) is True
    _lektion_in(seite, 7)
    _knopf_zeigt(seite, 9)
    # Ein eingeschobenes Level 5 gilt auch hier
    seite.starten(stand=dict(stand, bestanden=[x for n, x in enumerate(ids[:9]) if n != 4]))
    _knopf_zeigt(seite, 4)
    # Ab dem Einstieg etwas bestanden: dort geht es weiter
    seite.starten(stand=dict(stand, bestanden=ids[:9] + [ids[ein]]))
    _knopf_zeigt(seite, ein + 1)
    assert seite.fehler == []


def test_neuer_nutzer_und_ganz_am_ende(seite, heute_stand):
    ids = _ids(seite, heute_stand)
    _knopf_zeigt(seite, 0)
    # Alles bestanden: das letzte Level
    seite.starten(stand=heute_stand(bestanden=ids))
    _knopf_zeigt(seite, len(ids) - 1)
    assert seite.fehler == []


def test_name_passt_auf_den_knopf(seite, heute_stand):
    """Ajdin 24.12.2026, Variante A: oben "Weitermachen", darunter der Name.
    Vorher waren auf 360 Punkten 331 von 409 Namen abgeschnitten."""
    seite.starten(stand=heute_stand())
    zu_lang = seite.js("""async () => { await document.fonts.ready; const raus = [], u = document.querySelector('#weiterKnopf .wk-u');
      for(const c of CATEGORIES){ u.classList.remove('klein'); u.textContent = c.label;
        if(u.scrollWidth > u.clientWidth + 1) u.classList.add('klein');
        if(u.scrollWidth > u.clientWidth + 1) raus.push(c.label); }
      return raus; }""")
    assert len(zu_lang) <= 3, zu_lang
    assert seite.js("() => document.getElementById('weiterKnopf').getBoundingClientRect().height") == 60
    assert seite.fehler == []


def test_halloween_schrift_ist_lesbar(seite, heute_stand):
    """Im hellen Design stand dunkelgraue Schrift auf den dunklen Karten."""
    seite.starten(stand=heute_stand())
    seite.js("() => { localStorage.setItem('zmaj_fest_probe', 'halloween'); localStorage.setItem('zmaj_design', 'light'); }")
    seite.neu_laden()
    schwach = seite.js("""() => { const z = s => { const c = document.createElement('canvas').getContext('2d'); c.fillStyle = s; c.fillRect(0, 0, 1, 1); return c.getImageData(0, 0, 1, 1).data; };
      const L = c => { const v = [0, 1, 2].map(i => { const x = c[i] / 255; return x <= .04045 ? x / 12.92 : ((x + .055) / 1.055) ** 2.4; }); return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]; };
      const raus = []; let n = 0; for(const k of [...document.querySelectorAll('#sektionKarten .node')].slice(0, 3)){ const g = L(z(getComputedStyle(k).backgroundColor));
        for(const e of k.querySelectorAll('.tipp, .state, .label, .titel')){ if(!e.offsetHeight) continue; n++; const v = L(z(getComputedStyle(e).color)), q = (Math.max(v, g) + .05) / (Math.min(v, g) + .05);
          if(q < 4.5) raus.push([e.className, q]); } }
      return {fest: document.body.dataset.fest, n, raus}; }""")
    assert schwach["fest"] == "halloween" and schwach["n"] > 5 and schwach["raus"] == [], schwach
