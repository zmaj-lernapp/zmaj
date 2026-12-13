# -*- coding: utf-8 -*-
"""Zurueck aus einem Level landet dort im Lernpfad, wo man war.

Pruefbericht 1.3, G11: showView() scrollt nach oben, wer weit unten in einer
langen Sektion lernte, musste nach jedem Zurueck neu hinunterscrollen. Oben
oeffnet der Lernpfad weiterhin, wenn man von anderswo kommt, siehe den
Kommentar bei LERNPFAD in index.html.

Seit dem 14.12.2026 gibt es das Sektionsblatt mit der Liste nicht mehr
(Ajdin: "die soll raus dafür ist ja die neue Welt ja gebaut worden um das zu
ersetzen"). Die Level stehen als Stationen auf der Weltkarte; zurueck aus
Level, Lektion oder Test steht die Karte wieder an derselben Stelle. Von
anderswo oeffnet sie bei der aktuellen Station.
"""
import pytest


@pytest.fixture
def lernpfad(browser, basis, heute_stand):
    """Weltkarte auf 360 Punkten, an Tun und Lassen (B1, Sektion 2) geoeffnet."""
    from conftest import Seite
    ctx = browser.new_context(viewport={"width": 360, "height": 640}, locale="de-DE", service_workers="block")
    seite = Seite(ctx.new_page(), basis)
    seite.starten(stand=heute_stand())
    ids = seite.js("() => CATEGORIES.map(c => c.id)")
    seite.starten(stand=heute_stand(bestanden=ids[:129]))
    seite.js("() => document.getElementById('vorspann').click()")
    seite.page.wait_for_function("() => !document.getElementById('vorspann')", timeout=15000)
    seite.js("() => { homeMode = 'words'; showHome(); karteOeffnen('tunlassen'); }")
    seite.page.wait_for_function("() => document.querySelectorAll('#karteFeld .station').length > 0")
    yield seite
    ctx.close()


# Wo die Weltkarte steht, oder None, wenn sie nicht offen ist
STELLE = """() => document.body.classList.contains('kartaKarte') ? Math.round(scrollY) : null"""


JETZT_IM_BILD = """() => { const s = document.querySelector('#karteFeld .station.jetzt');
  const r = s.getBoundingClientRect(), m = (r.top + r.bottom) / 2; return m >= 169 && m <= innerHeight - 189; }"""


def _level_antippen(seite, weg=6):
    """Tippt ein offenes Level weit weg von der aktuellen Station an und gibt
    die Stelle der Karte davor zurueck."""
    i = seite.js("(weg) => firstOpen() - weg", weg)
    k = seite.page.locator('#karteFeld .station[data-i="%d"]' % i)
    if seite.js(STELLE) is None:
        seite.js("() => karteOeffnen('tunlassen')")
    # Die Stationen kommen beim Oeffnen mit einer kurzen Bewegung herein;
    # erst wenn sie steht, ist "die Stelle" eindeutig
    seite.js("""() => Promise.all(document.getAnimations()
        .filter(a => a.effect.getComputedTiming().iterations !== Infinity).map(a => a.finished.catch(() => 0)))""")
    k.evaluate("e => e.scrollIntoView({block: 'center'})")
    vorher = seite.js(STELLE)
    assert vorher > 1000, vorher
    k.click()
    assert seite.js("() => [sichtbar('levelView'), scrollY]") == [True, 0]
    return vorher


def _wieder_da(seite, vorher):
    """Wieder auf der Karte, an derselben Stelle (scrollY ist gebrochen,
    auf einen Punkt genau)."""
    pfad, y = seite.js("() => [sichtbar('pfad'), (%s)()]" % STELLE)
    assert pfad and y is not None and abs(y - vorher) <= 1, (y, vorher)


def test_zurueck_aus_dem_level(lernpfad):
    vorher = _level_antippen(lernpfad)
    lernpfad.page.locator("#btnBack").click()
    _wieder_da(lernpfad, vorher)
    assert lernpfad.fehler == []


def test_zurueck_nach_der_lektion(lernpfad):
    vorher = _level_antippen(lernpfad)
    lernpfad.page.click("#btnLesson")
    lernpfad.durchspielen("lBody", "Lx")
    lernpfad.page.click("#lPfad")
    _wieder_da(lernpfad, vorher)
    assert lernpfad.fehler == []


def test_zurueck_nach_dem_test(lernpfad):
    vorher = _level_antippen(lernpfad)
    lernpfad.js("() => { cur().words.forEach(w => known.add(w.id)); showLevelHome(); startTest(); }")
    lernpfad.durchspielen("tBody", "Tx")
    lernpfad.page.click("#tBack")
    pfad, y = lernpfad.js("() => [sichtbar('pfad'), (%s)()]" % STELLE)
    assert pfad and abs(y - vorher) < 40, (y, vorher)     # das Level ist jetzt bestanden: Karte etwas anders
    assert lernpfad.fehler == []


def test_blaettern_im_level_behaelt_die_stelle(lernpfad):
    vorher = _level_antippen(lernpfad)
    lernpfad.page.click("#navPrev")
    assert lernpfad.js("() => scrollY") == 0
    lernpfad.page.locator("#btnBack").click()
    _wieder_da(lernpfad, vorher)
    assert lernpfad.fehler == []


def test_von_anderswo_oeffnet_der_lernpfad_oben(lernpfad):
    # Ueber die Einstellungen zurueck: die Karte bei der aktuellen Station,
    # nicht bei dem Level von vorhin
    vorher = _level_antippen(lernpfad)
    lernpfad.js("() => showSettings()")
    lernpfad.js("() => showHome()")
    pfad, y = lernpfad.js("() => [sichtbar('pfad'), (%s)()]" % STELLE)
    assert pfad and y is not None and abs(y - vorher) > 200, (y, vorher)
    assert lernpfad.js(JETZT_IM_BILD)
    # Reiter wechseln, auch direkt nach einem Level - zurueck auf der Karte,
    # dann mit "Lernpfad" oben links auf die Startseite
    _level_antippen(lernpfad)
    lernpfad.page.locator("#btnBack").click()
    lernpfad.page.locator("#btnBack").click()
    assert lernpfad.js("() => karteOffen") is False
    lernpfad.page.click("#modeStories")
    assert lernpfad.js("() => scrollY") == 0
    # Design 1.6 Stufe 5 (13.12.2026): der Lernpfad oeffnet wieder oben, mit
    # den Sektionen als Bildkarten; die Weltkarte geht erst mit einem Tipp
    # auf eine Karte auf, dann bei deren aktueller Station
    lernpfad.page.click("#modeWords")
    assert lernpfad.js("() => [sichtbar('pfad'), scrollY, document.body.classList.contains('kartaKarte')]") == [True, 0, False]
    lernpfad.page.click("#sektionKarten .node.current")
    lernpfad.page.wait_for_function("() => document.querySelector('#karteFeld .station.jetzt')")
    assert lernpfad.js(JETZT_IM_BILD)
    assert lernpfad.fehler == []
