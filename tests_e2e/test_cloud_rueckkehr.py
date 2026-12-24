# -*- coding: utf-8 -*-
"""Zurueck in der App, waehrend das Sichern vom Verlassen noch haengt (2.1).

Pruefbefund vom 24.12.2026: Handys halten die App im Hintergrund an. War das
Sichern beim Verlassen noch unterwegs, scheitert es erst nach der Rueckkehr.
Bis dahin gab 'vorn' sofort auf (cloudLaeuft), und in dieser Sitzung kam weder
das eigene Neue hoch noch das vom anderen Geraet herunter. Viermal
hintereinander sperrte ausserdem das Schreiben bis zum naechsten Tag.
Dazu: Kam von einer Antwort nur der Kopf an und der Inhalt nie, lief bis zum
Neustart der App kein Abgleich mehr.
Firebase beantwortet firebase_attrappe.py, kein Byte verlaesst den Rechner.
"""
import datetime

import pytest
from firebase_attrappe import Attrappe
from test_cloud_nachsehen import ANMELDEN, MERKER, VORN, WEG, _a_schreibt, _fertig, _starten, _uhr, _warte
from test_cloud_verlassen import ABGLEICH, HAT, LERNEN, _arten, _woerter

HEUTE = datetime.date.today()
# Anfragen dieser Art haengen, bis die App sie selbst abbricht oder ABRISS sie
# scheitern laesst (die Verbindung ist nach dem Aufwachen weg).
HAENGT = """(art) => { window.__echt = window.__echt || window.fetch; window.__ab = null;
    window.fetch = (url, o) => String(url).includes('firestore') && ((o && o.method) || 'GET') === art
        ? new Promise((ja, nein) => { window.__ab = () => nein(new TypeError('Load failed'));
              window.__weiter = () => ja(window.__echt(url, o));
              if(o && o.signal) o.signal.addEventListener('abort', () => nein(new DOMException('x', 'AbortError'))); })
        : window.__echt(url, o); }"""
UNTERWEGS = "() => !!window.__ab"
NETZ_DA = "() => { window.fetch = window.__echt; }"
ABRISS = "() => window.__ab()"
KOMMT_AN = "() => window.__weiter()"
# Der Kopf der Antwort kommt an (das Schreiben auch), ihr Inhalt nie.
OHNE_INHALT = """(art) => { window.__echt = window.__echt || window.fetch;
    window.fetch = async (url, o) => {
        if(!String(url).includes('firestore') || ((o && o.method) || 'GET') !== art) return window.__echt(url, o);
        if(art === 'PATCH') await window.__echt(url, o);
        return new Response(new ReadableStream({start(c){
            if(o && o.signal) o.signal.addEventListener('abort', () => c.error(new DOMException('x', 'AbortError')));
        }}), {status: 200, headers: {'Content-Type': 'application/json'}}); }; }"""
# Die Frist von 60 Sekunden fuer den Inhalt, fuer die Tests verkuerzt.
KURZE_FRIST = """() => { const echt = window.setTimeout;
    window.setTimeout = (f, ms, ...a) => echt(f, ms === 60000 ? 300 : ms, ...a); }"""


@pytest.fixture
def geraet(seite, heute_stand, cloud_html):
    """Angemeldet um 9 Uhr. Die Drossel beim Zurueckkommen bleibt an."""
    attrappe = Attrappe()
    _uhr(seite, HEUTE, 9)
    _starten(seite, cloud_html, attrappe, heute_stand())
    assert seite.js(ANMELDEN) is True
    return seite, attrappe


def _verlassen_und_haengen(seite, art, wort):
    seite.js(HAENGT, art)
    seite.js(LERNEN, wort)
    seite.js(WEG)
    seite.page.wait_for_function(UNTERWEGS)
    seite.js(NETZ_DA)


@pytest.mark.parametrize("art", ["GET", "PATCH"])
def test_rueckkehr_waehrend_das_sichern_haengt(geraet, art):
    seite, attrappe = geraet
    _uhr(seite, HEUTE, 10)
    _verlassen_und_haengen(seite, art, "probe:eigenes")
    _a_schreibt(attrappe, "probe:anderes", "rev-anderes")
    _uhr(seite, HEUTE, 11)
    seite.js(VORN)
    seite.js(ABRISS)
    _warte(seite, lambda: "probe:eigenes" in _woerter(attrappe))
    _fertig(seite)
    assert seite.js(HAT, "probe:anderes") and "probe:anderes" in _woerter(attrappe)
    assert seite.js("() => cloudNachher") is False
    # Genau einmal nachgeholt, danach ist Ruhe.
    attrappe.anfragen.clear()
    seite.page.wait_for_timeout(600)
    assert attrappe.anfragen == []
    assert seite.fehler == []


def test_viermal_haengen_sperrt_das_schreiben_nicht(geraet):
    seite, attrappe = geraet
    for i in range(5):
        _uhr(seite, HEUTE, 10 + i)
        _verlassen_und_haengen(seite, "PATCH", "probe:%d" % i)
        _uhr(seite, HEUTE, 10 + i, 30)
        seite.js(VORN)
        seite.js(ABRISS)
        _warte(seite, lambda: "probe:%d" % i in _woerter(attrappe))
        _fertig(seite)
    assert not (seite.js(MERKER).get("versuche") or {}).get("f")
    assert seite.fehler == []


def test_kommt_das_sichern_doch_an_gibt_es_nichts_nachzuholen(geraet):
    """Kurz weg und wieder da: Das haengende Schreiben klappt, und die Drossel
    beim Zurueckkommen (zwei Minuten) gilt auch fuers Nachholen."""
    seite, attrappe = geraet
    _uhr(seite, HEUTE, 9, 20)
    attrappe.anfragen.clear()
    _verlassen_und_haengen(seite, "PATCH", "probe:eigenes")
    seite.js(VORN)
    seite.js(KOMMT_AN)
    _fertig(seite)
    seite.page.wait_for_timeout(600)
    assert _arten(attrappe) == ["GET", "PATCH"]
    assert "probe:eigenes" in _woerter(attrappe)
    assert seite.fehler == []


def test_wieder_weg_holt_im_hintergrund_nichts_nach(geraet):
    seite, attrappe = geraet
    _uhr(seite, HEUTE, 10)
    _verlassen_und_haengen(seite, "PATCH", "probe:eigenes")
    _uhr(seite, HEUTE, 11)
    seite.js(VORN)
    seite.js(WEG)
    attrappe.anfragen.clear()
    seite.js(ABRISS)
    _fertig(seite)
    seite.page.wait_for_timeout(600)
    assert attrappe.anfragen == [] and seite.js("() => cloudNachher") is False
    # Beim naechsten Zurueckkommen dann.
    seite.js(VORN)
    _warte(seite, lambda: "probe:eigenes" in _woerter(attrappe))
    assert seite.fehler == []


@pytest.mark.parametrize("art", ["GET", "PATCH"])
def test_inhalt_der_antwort_bleibt_aus(geraet, art):
    """Der Abgleich endet mit der Frist, und das naechste Mal klappt es. Ein
    Schreiben, dessen Ja schon da war, gilt als gelungen."""
    seite, attrappe = geraet
    seite.js(KURZE_FRIST)
    seite.js(OHNE_INHALT, art)
    seite.js(LERNEN, "probe:eigenes")
    _uhr(seite, HEUTE, 10)
    assert seite.js(ABGLEICH, "pause") == ("fehler" if art == "GET" else "gespeichert")
    assert seite.js("() => cloudLaeuft") is False
    seite.js(NETZ_DA)
    _uhr(seite, HEUTE, 11)
    seite.js(LERNEN, "probe:danach")
    assert seite.js(ABGLEICH, "vorn") == "gespeichert"
    assert {"probe:eigenes", "probe:danach"} <= _woerter(attrappe)
    assert seite.fehler == []
