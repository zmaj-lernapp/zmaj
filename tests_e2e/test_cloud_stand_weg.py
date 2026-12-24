# -*- coding: utf-8 -*-
"""Der Lernstand auf dem Geraet ist weg, die Anmeldung noch da (2.1, 24.12.2026).

Befund der App-Durchsicht vom 24.12.2026: Fehlt zmaj_stand im Geraetespeicher
oder ist er abgeschnitten, waehrend zmaj_cloud noch da ist, startete die App
leer - und lud den leeren Stand hoch. In der Cloud wurden aus 1.064 Woertern,
40 Leveln und 30 Lerntagen 0, 0 und 0, ohne Meldung. So auch in 2.0: Der
Merker sagte "dieser Stand ist von mir", darum las niemand nach. Geprueft wird
hier (Zahlen und Konten erfunden):
  - Jede Art von Schaden: weg, leer, abgeschnitten, null, Liste, Zahl, ohne
    gewusst. Die Cloud behaelt alles, und das Geraet bekommt es zurueck.
  - Auch am selben Tag nach Lesen und Schreiben, mit einem Schreiben, dessen
    Antwort nie ankam, und wenn heute nicht mehr geschrieben werden darf.
  - Ohne Netz: Was danach gelernt wird, kommt dazu, sobald es wieder da ist.
  - 2.0 hat den leeren Stand schon gespeichert, aber noch nicht hochgeladen,
    dann kommt das Update.
  - Absichtlich leer (Abmelden, Konto loeschen) bleibt leer.
  - Ein neues Konto ohne Lernen schreibt dadurch nicht oefter.
Firebase beantwortet firebase_attrappe.py, kein Byte verlaesst den Rechner.
"""
import json

import pytest
from firebase_attrappe import UID, Attrappe, wege
from test_cloud_nachsehen import BEREIT, DOK, MERKER, STILL, VORN, WEG, _fertig, _im_dok, _tage
from test_cloud_verlassen import HAT, LERNEN, _anmelden, _merker_setzen, _mit_20, _update, _woerter, cloud_20  # noqa: F401

# Acht Level mit allen Woertern, wie nach ein paar Wochen Lernen.
VIEL = """() => { CATEGORIES.slice(0, 8).forEach(c => { passed.add(c.id); c.words.forEach(w => known.add(w.id)); });
                  saveProgress(); return known.size; }"""
MENGE = "() => ({woerter: known.size, level: passed.size, tage: days.size})"
# Was im Geraetespeicher steht: None = der Eintrag fehlt.
SCHADEN = {
    "fehlt": lambda roh: None,
    "leer": lambda roh: "",
    "abgeschnitten": lambda roh: roh[:len(roh) * 2 // 3],
    "null": lambda roh: "null",
    "liste": lambda roh: "[]",
    "zahl": lambda roh: "5",
    "ohne_gewusst": lambda roh: '{"muenzen_ges": 3}',
}


def _menge(attrappe):
    s = _im_dok(attrappe)
    return {"woerter": len(s["gewusst"]), "level": len(s["bestanden"]), "tage": len(s["tage"])}


def _mit_viel(seite, cloud_html, attrappe, heute_stand):
    """Angemeldet, 30 Lerntage, acht Level - und alles in der Cloud."""
    _anmelden(seite, cloud_html, attrappe, heute_stand(tage=_tage(29, 0)))
    n = seite.js(VIEL)
    assert seite.js("async () => await cloudAbgleich('abmelden')") == "gespeichert"
    soll = {"woerter": n, "level": 8, "tage": 30}
    assert n > 60 and _menge(attrappe) == soll == seite.js(MENGE)
    return soll


def _beschaedigen(seite, art):
    """Auf einer leeren Seite desselben Ursprungs - die laufende App
    schriebe ihren Stand beim Verlassen gleich wieder hin."""
    seite.page.goto(seite.basis + "/leer")
    roh = seite.js("() => localStorage.getItem('zmaj_stand')")
    assert json.loads(roh)["gewusst"]
    seite.js("""(x) => { if(x === null) localStorage.removeItem('zmaj_stand');
                         else localStorage.setItem('zmaj_stand', x); }""", SCHADEN[art](roh))
    assert seite.js(MERKER)["uid"] == UID


def _oeffnen(seite, abgleich=True):
    seite.page.goto(seite.basis + "/app/index.html")
    seite.page.wait_for_function(BEREIT, timeout=30000)
    if abgleich:
        seite.page.wait_for_function("() => cloudNachgesehen > 0 && !cloudLaeuft")


@pytest.mark.parametrize("art", list(SCHADEN))
def test_stand_kaputt_cloud_bleibt_und_geraet_bekommt_alles_zurueck(seite, heute_stand, cloud_html, art):
    attrappe = Attrappe()
    soll = _mit_viel(seite, cloud_html, attrappe, heute_stand)
    _beschaedigen(seite, art)
    _oeffnen(seite)
    assert _menge(attrappe) == soll
    assert seite.js(MENGE) == soll
    # Und so steht es auch wieder im Geraetespeicher, nicht nur in der App.
    seite.js(WEG)
    _fertig(seite)
    seite.js(VORN)
    _fertig(seite)
    assert _menge(attrappe) == soll
    auf = seite.js("() => JSON.parse(localStorage.getItem('zmaj_stand'))")
    assert (len(auf["gewusst"]), len(auf["bestanden"]), len(auf["tage"])) == (soll["woerter"], 8, 30)
    m = seite.js(MERKER)
    assert m["rev"] == attrappe.dok["rev"]["stringValue"] and "offen" not in m
    assert seite.js(STILL) == {"fehler": False, "karte": False, "pfad": True, "merker": True}
    assert seite.fehler == []


def test_eigenes_schreiben_ohne_antwort(seite, heute_stand, cloud_html):
    """Das letzte Schreiben kam an, die Antwort nicht (App weggewischt). Sein
    rev steht dann in m.offen und gilt als eigenes - auch dann darf der leere
    Stand die Cloud nicht ersetzen."""
    attrappe = Attrappe()
    soll = _mit_viel(seite, cloud_html, attrappe, heute_stand)
    seite.js(LERNEN, "probe:zuletzt")
    attrappe.schreib_abbruch = "angekommen"
    seite.js(WEG)
    _fertig(seite)
    attrappe.schreib_abbruch = None
    soll = dict(soll, woerter=soll["woerter"] + 1)
    assert _menge(attrappe) == soll and seite.js(MERKER)["offen"]
    _beschaedigen(seite, "fehlt")
    _oeffnen(seite)
    assert _menge(attrappe) == soll == seite.js(MENGE)
    assert seite.fehler == []


def test_darf_heute_nicht_mehr_schreiben(seite, heute_stand, cloud_html):
    """Die Versuche des Tages sind verbraucht: Zurueckholen geht trotzdem,
    denn Lesen ist kein Schreiben."""
    attrappe = Attrappe()
    soll = _mit_viel(seite, cloud_html, attrappe, heute_stand)
    _merker_setzen(seite, {"versuche": {"tag": seite.js("() => today()"), "n": 30, "f": 4}})
    _beschaedigen(seite, "fehlt")
    n = len(attrappe.schreiben)
    _oeffnen(seite)
    assert len(attrappe.schreiben) == n
    assert _menge(attrappe) == soll == seite.js(MENGE)
    assert seite.fehler == []


def test_ohne_netz_weitergelernt(seite, heute_stand, cloud_html):
    """Beim Oeffnen ist kein Netz da. Gelernt wird mit dem leeren Stand, die
    App geht zu und wieder auf - und erst dann kommt das Netz zurueck."""
    attrappe = Attrappe()
    soll = _mit_viel(seite, cloud_html, attrappe, heute_stand)
    _beschaedigen(seite, "abgeschnitten")
    attrappe.abbruch = True
    _oeffnen(seite)
    assert seite.js(MENGE)["woerter"] == 0
    seite.js(LERNEN, "probe:danach")
    seite.js(WEG)
    _fertig(seite)
    _oeffnen(seite)
    assert seite.js(HAT, "probe:danach") is True
    attrappe.abbruch = False
    _oeffnen(seite)
    soll = dict(soll, woerter=soll["woerter"] + 1)
    assert seite.js(MENGE) == soll
    seite.js(WEG)
    _fertig(seite)
    assert _menge(attrappe) == soll and "probe:danach" in _woerter(attrappe)
    assert seite.fehler == []


def test_20_hat_den_leeren_stand_schon_gespeichert(seite, heute_stand, cloud_html, cloud_20):  # noqa: F811
    """Mit 2.0 ging der Stand verloren und wurde leer gespeichert, das
    Hochladen scheiterte noch (kein Netz). Nach dem Update auf 2.1 kommt alles
    aus der Cloud zurueck."""
    attrappe = Attrappe()
    soll = _mit_viel(seite, cloud_html, attrappe, heute_stand)
    _beschaedigen(seite, "fehlt")
    _mit_20(seite, cloud_20)
    attrappe.abbruch = True
    _oeffnen(seite, abgleich=False)
    seite.js(WEG)
    _fertig(seite)
    assert seite.js("() => JSON.parse(localStorage.getItem('zmaj_stand')).gewusst") == []
    _update(seite, cloud_20)
    attrappe.abbruch = False
    _oeffnen(seite)
    assert _menge(attrappe) == soll == seite.js(MENGE)
    assert seite.fehler == []


# ------------------------------------------------------ mit Absicht leer ---

def test_abmelden_leert_das_geraet_und_es_bleibt_leer(seite, heute_stand, cloud_html):
    attrappe = Attrappe()
    soll = _mit_viel(seite, cloud_html, attrappe, heute_stand)
    leer = {"woerter": 0, "level": 0, "tage": 0}
    seite.js("() => showKonto()")
    seite.page.click("#setLogout")
    seite.page.click("#frJa")
    seite.page.wait_for_function("() => sichtbar('profileView') && !abmeldenLaeuft")
    assert seite.js(MENGE) == leer and seite.js(MERKER) is None
    attrappe.anfragen.clear()
    _oeffnen(seite, abgleich=False)
    seite.js(WEG)
    _fertig(seite)
    assert seite.js(MENGE) == leer and seite.js(MERKER) is None
    assert wege(attrappe) == [] and _menge(attrappe) == soll
    assert seite.fehler == []


def test_neues_konto_ohne_lernen_schreibt_nicht_oefter(seite, heute_stand, cloud_html):
    """Ein leerer Stand ist kein verlorener, solange er zu dem passt, was
    zuletzt gesichert wurde."""
    attrappe = Attrappe()
    _anmelden(seite, cloud_html, attrappe, heute_stand(gewusst=[], bestanden=[], gelesen=[], tage=[]))
    n = len(attrappe.schreiben)
    vorher = seite.js(MERKER)
    for _ in range(3):
        attrappe.anfragen.clear()
        _oeffnen(seite)
        assert [a for a, p in wege(attrappe) if p == DOK] == ["GET"]
    assert len(attrappe.schreiben) == n
    nachher = seite.js(MERKER)
    assert (nachher["rev"], nachher["fp"]) == (vorher["rev"], vorher["fp"])
    assert seite.fehler == []
