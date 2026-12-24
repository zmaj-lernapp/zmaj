# -*- coding: utf-8 -*-
"""Sichern bei jedem Verlassen (2.1, 23.12.2026) - im echten Browser.

Ajdin am 08.12.2026: "Bei jedem Verlassen der App hochladen, hoechstens alle
10 Minuten, nur bei Aenderung", und vorher die Schreib-Luecke schliessen: Bis
2.0 schrieb die App ohne zu pruefen, ob seit dem Nachsehen ein anderes Geraet
geschrieben hatte. Geprueft wird hier (Zahlen und Konten erfunden):
  - Zwei echte Browser schreiben im selben Augenblick: der zweite merkt es,
    liest neu, fuehrt zusammen und schreibt noch einmal. Nichts geht verloren.
    Mit jeder Antwort, die Firestore dafuer geben koennte.
  - Schreibt staendig jemand dazwischen, hoert es nach drei Versuchen auf.
  - Kein Netz, abgelehntes Schreiben (400, 403, 404, 409, 429, 500, 503):
    still, hoechstens vier Versuche, der naechste Tag holt es nach.
  - Ein Geraet mit dem Cloud-Code von 2.0 (git show) neben einem mit 2.1, in
    beide Richtungen, und das Update von 2.0 auf 2.1 am selben Tag.
  - Der Takt: zehn Minuten, auch mit zurueckgestellter Uhr; das Schreiben nach
    dem Lernen zaehlt nicht mit; hoechstens 30 Versuche am Tag.
  - "Zu viel" (429) bremst das Geraet sieben Tage auf den Takt von 2.0.
  - Auf einem anderen Geraet geloeschtes Konto: die Sicherung kommt nicht
    wieder.
  - Verlassen ohne Lernen schreibt nichts, auch am naechsten Tag nicht.
Firebase beantwortet firebase_attrappe.py, kein Byte verlaesst den Rechner.
"""
import copy
import datetime
import subprocess

import pytest
from conftest import WURZEL, Seite
from firebase_attrappe import UID, Attrappe, dok_pfad, wege
from test_cloud_nachsehen import (ANMELDEN, BEREIT, LERNEN_UND_ENDE, MERKER, OHNE_DROSSEL, STILL, TOKEN, VORN, WEG,
                                  _a_schreibt, _fertig, _im_dok, _starten, _uhr)

DOK = dok_pfad()
# Der letzte Stand der Cloud-Dateien vor 2.1: so liegt 2.0 im Store
# (cloud_adapter.js und vollversion.js sind seitdem bis zum 23.12.2026
# unveraendert).
FASSUNG_20 = "af69586"
LERNEN = "(w) => { known.add(w); saveProgress(); }"
ABGLEICH = "async (anlass) => await cloudAbgleich(anlass)"
HAT = "(w) => known.has(w)"
# Das Schreiben anhalten, bis der Test es freigibt - so liegt das andere
# Geraet genau zwischen Nachsehen und Schreiben.
ANHALTEN = """() => { const echt = window.fetch; window.__los = null;
    window.fetch = async (url, o) => {
        if(o && o.method === 'PATCH' && !window.__durch) await new Promise(r => { window.__los = r; });
        return echt(url, o); }; }"""
LOS = "() => { window.__durch = true; window.__los(); }"


@pytest.fixture
def zweites(browser, basis):
    ctx = browser.new_context(viewport={"width": 360, "height": 640}, locale="de-DE", service_workers="block")
    yield Seite(ctx.new_page(), basis)
    ctx.close()


@pytest.fixture(scope="session")
def cloud_20():
    """cloud_stand.js, cloud_adapter.js und vollversion.js (ruft beim Laden in
    cloud_stand.js hinein) von 2.0 aus dem Git-Verlauf. Fehlt er (flacher Klon
    im CI), wird uebersprungen."""
    teile = {}
    for name in ("cloud_stand.js", "cloud_adapter.js", "vollversion.js"):
        try:
            roh = subprocess.run(["git", "-C", WURZEL, "show", "%s:web/js/%s" % (FASSUNG_20, name)],
                                 capture_output=True, check=True).stdout
        except (OSError, subprocess.CalledProcessError):
            pytest.skip("2.0 (%s) ist nicht im Git-Verlauf" % FASSUNG_20)
        # currentDocument steht dort nur beim Feedback, nicht bei der Sicherung.
        assert b"currentDocument.updateTime" not in roh and b"CLOUD_ABSTAND_MS" not in roh
        teile[name] = roh
    return teile


def _mit_20(seite, teile):
    """Dieses Geraet bekommt den Cloud-Code von 2.0."""
    def liefern(roh):
        return lambda route: route.fulfill(status=200, content_type="text/javascript; charset=utf-8", body=roh)
    for name, roh in teile.items():
        seite.page.route("**/js/" + name, liefern(roh))


def _update(seite, teile):
    """Und jetzt das Update auf 2.1."""
    for name in teile:
        seite.page.unroute("**/js/" + name)


def _anmelden(seite, cloud_html, attrappe, stand, uhr=None):
    if uhr:
        _uhr(seite, *uhr)
    _starten(seite, cloud_html, attrappe, stand)
    assert seite.js(ANMELDEN) is True
    seite.js(OHNE_DROSSEL)


def _woerter(attrappe):
    return set(_im_dok(attrappe)["gewusst"])


def _arten(attrappe):
    return [a for a, _ in wege(attrappe)]


def _merker_setzen(seite, felder):
    seite.js("""(f) => { const m = cloudMerker(); Object.assign(m, f);
                         localStorage.setItem('zmaj_cloud', JSON.stringify(m)); }""", felder)


# ------------------------------------------ zwei Geraete im selben Augenblick ---

@pytest.mark.parametrize("art", [None, (400, "FAILED_PRECONDITION"), (409, "ALREADY_EXISTS"), (409, "ABORTED"),
                                 (412, "FAILED_PRECONDITION"), (404, "NOT_FOUND")],
                         ids=["ueblich", "400", "409", "409_abgebrochen", "412", "404"])
def test_zwei_geraete_schreiben_im_selben_augenblick(seite, zweites, heute_stand, cloud_html, art):
    """B hat nachgesehen und will schreiben, da schreibt A. Bis 2.0 war das
    Wort von A danach aus der Cloud verschwunden."""
    attrappe = Attrappe()
    a, b = zweites, seite
    _anmelden(b, cloud_html, attrappe, heute_stand())
    _anmelden(a, cloud_html, attrappe, heute_stand())
    b.js(VORN)
    _fertig(b)
    b.js(LERNEN, "probe:von-b")
    a.js(LERNEN, "probe:von-a")
    attrappe.konflikt_art = art
    b.js(ANHALTEN)
    b.js(WEG)
    b.page.wait_for_function("() => !!window.__los")
    a.js(WEG)
    _fertig(a)
    assert "probe:von-a" in _woerter(attrappe) and "probe:von-b" not in _woerter(attrappe)
    attrappe.anfragen.clear()
    masken = len(attrappe.masken)
    b.js(LOS)
    _fertig(b)
    # Abgelehnt, nachsehen, den ganzen Stand holen, noch einmal schreiben.
    assert _arten(attrappe) == ["PATCH", "GET", "GET", "PATCH"]
    assert attrappe.masken[masken:] == [["rev"], None]
    assert [s["abgelehnt"] for s in attrappe.schreiben[-2:]] == [art[1] if art else "FAILED_PRECONDITION", None]
    assert {"probe:von-a", "probe:von-b"} <= _woerter(attrappe)
    assert b.js(HAT, "probe:von-a") is True
    m = b.js(MERKER)
    assert m["rev"] == attrappe.dok["rev"]["stringValue"] and "offen" not in m
    assert m["versuche"]["n"] == 2 and m["versuche"]["f"] == 0
    # A sieht beim Zurueckkommen, was B gelernt hat - still, ohne Meldung.
    a.js(VORN)
    _fertig(a)
    assert a.js(HAT, "probe:von-b") is True
    assert a.js(STILL) == b.js(STILL) == {"fehler": False, "karte": False, "pfad": True, "merker": True}
    assert a.fehler == [] and b.fehler == []


def test_zwei_geraete_melden_sich_im_selben_augenblick_an(seite, zweites, heute_stand, cloud_html):
    """Dasselbe beim allerersten Schreiben: Beide sehen, dass es noch keine
    Sicherung gibt. Der zweite darf die des ersten nicht ersetzen."""
    attrappe = Attrappe()
    a, b = zweites, seite
    _starten(b, cloud_html, attrappe, heute_stand())
    _starten(a, cloud_html, attrappe, heute_stand())
    b.js(LERNEN, "probe:von-b")
    a.js(LERNEN, "probe:von-a")
    b.js(ANHALTEN)
    b.js("() => { window.__an = null; (%s)().then(x => { window.__an = x; }); }" % ANMELDEN)
    b.page.wait_for_function("() => !!window.__los")
    assert a.js(ANMELDEN) is True
    b.js(LOS)
    b.page.wait_for_function("() => window.__an !== null && !cloudLaeuft")
    assert b.js("() => window.__an") is True
    assert [s["abgelehnt"] for s in attrappe.schreiben] == [None, "ALREADY_EXISTS", None]
    assert {"probe:von-a", "probe:von-b"} <= _woerter(attrappe)
    assert b.js(HAT, "probe:von-a") is True
    assert a.fehler == [] and b.fehler == []


@pytest.mark.parametrize("anlass", ["ende", "pause", "vorn", "abmelden"])
def test_dazwischen_geschrieben_bei_jedem_anlass(seite, heute_stand, cloud_html, anlass):
    attrappe = Attrappe()
    _anmelden(seite, cloud_html, attrappe, heute_stand())
    seite.js(LERNEN, "probe:hier")
    attrappe.vor_schreiben = [lambda: _a_schreibt(attrappe, "probe:dort", "dort.1")]
    assert seite.js(ABGLEICH, anlass) == "gespeichert"
    assert {"probe:hier", "probe:dort"} <= _woerter(attrappe)
    assert seite.js(HAT, "probe:dort") is True
    assert seite.fehler == []


def test_staendig_dazwischen_hoert_nach_drei_versuchen_auf(seite, heute_stand, cloud_html):
    """Schreibt jedesmal jemand dazwischen, ist nach CLOUD_KONFLIKTE
    Wiederholungen Schluss. Ueberschrieben wird nie, und das eigene kommt beim
    naechsten Anlass hoch."""
    attrappe = Attrappe()
    _anmelden(seite, cloud_html, attrappe, heute_stand())
    seite.js(LERNEN, "probe:hier")
    attrappe.anfragen.clear()
    attrappe.vor_schreiben = [lambda i=i: _a_schreibt(attrappe, "probe:dort%d" % i, "dort.%d" % i) for i in range(3)]
    assert seite.js(ABGLEICH, "pause") == "fehler"
    assert _arten(attrappe).count("PATCH") == 3
    dort = {"probe:dort0", "probe:dort1", "probe:dort2"}
    assert dort <= _woerter(attrappe) and "probe:hier" not in _woerter(attrappe)
    assert seite.js(MERKER)["versuche"]["f"] == 3
    assert seite.js(ABGLEICH, "vorn") == "gespeichert"
    assert dort | {"probe:hier"} <= _woerter(attrappe)
    assert seite.js(MERKER)["versuche"]["f"] == 0
    # Beim Abmelden dasselbe: drei Versuche, dann "fehler" und nicht endlos.
    seite.js(LERNEN, "probe:zuletzt")
    attrappe.anfragen.clear()
    attrappe.vor_schreiben = [lambda i=i: _a_schreibt(attrappe, "probe:dort%d" % i, "dort.%d" % i) for i in range(5, 9)]
    assert seite.js(ABGLEICH, "abmelden") == "fehler"
    assert _arten(attrappe).count("PATCH") == 3
    assert seite.fehler == []


# ------------------------------------------- kein Netz, abgelehnt, verloren ---

def test_ohne_netz_kostet_es_keinen_versuch(seite, heute_stand, cloud_html):
    """Schon das Nachsehen scheitert: kein Schreibversuch, keine zehn Minuten,
    keine Meldung. Mit Netz holt die naechste Rueckkehr alles nach."""
    attrappe = Attrappe()
    _anmelden(seite, cloud_html, attrappe, heute_stand())
    attrappe.abbruch = True
    for i in range(6):
        seite.js(LERNEN, "probe:offline%d" % i)
        seite.js(WEG)
        _fertig(seite)
        seite.js(VORN)
        _fertig(seite)
    m = seite.js(MERKER)
    assert not {"versuche", "offen", "zuletzt", "tag"} & set(m), m
    assert seite.js(STILL) == {"fehler": False, "karte": False, "pfad": True, "merker": True}
    attrappe.abbruch = False
    seite.js(VORN)
    _fertig(seite)
    assert {"probe:offline%d" % i for i in range(6)} <= _woerter(attrappe)
    assert seite.fehler == []


@pytest.mark.parametrize("nein", [(400, "INVALID_ARGUMENT"), (403, "PERMISSION_DENIED"), (404, "NOT_FOUND"),
                                  (409, "ABORTED"), (429, "RESOURCE_EXHAUSTED"), (500, "INTERNAL"),
                                  (503, "UNAVAILABLE")], ids=lambda n: str(n[0]))
def test_abgelehntes_schreiben_hoert_nach_vier_versuchen_auf(seite, heute_stand, cloud_html, nein):
    attrappe = Attrappe()
    tag1 = datetime.date.today()
    _anmelden(seite, cloud_html, attrappe, heute_stand(), uhr=(tag1, 9))
    vorher = attrappe.dok
    attrappe.schreib_fehler = [nein] * 50
    attrappe.anfragen.clear()
    masken = len(attrappe.masken)
    for i in range(6):
        seite.js(LERNEN, "probe:nein%d" % i)
        seite.js(WEG)
        _fertig(seite)
        seite.js(VORN)
        _fertig(seite)
    assert _arten(attrappe).count("PATCH") == 4
    assert attrappe.masken[masken:].count(None) == 0            # nie der ganze Stand
    assert attrappe.dok == vorher
    m = seite.js(MERKER)
    assert m["versuche"]["f"] == 4 and len(m["offen"]) == 4
    assert seite.js(STILL) == {"fehler": False, "karte": False, "pfad": True, "merker": True}
    # Geht es wieder, holt es der naechste Tag nach.
    attrappe.schreib_fehler = []
    _uhr(seite, tag1 + datetime.timedelta(days=1), 9)
    assert seite.js(ABGLEICH, "vorn") == "gespeichert"
    assert {"probe:nein%d" % i for i in range(6)} <= _woerter(attrappe)
    m = seite.js(MERKER)
    assert m["versuche"]["f"] == 0 and "offen" not in m
    assert seite.fehler == []


def test_antwort_verloren_ist_kein_fremdes_schreiben(seite, heute_stand, cloud_html):
    """Das Schreiben kam an, nur die Antwort nicht (Android beendet die App).
    Bis 2.0 galt der Stand dann als fremd: Er kam ganz herunter, und ein hier
    inzwischen weggenommener Stern kam aus der eigenen Sicherung zurueck."""
    attrappe = Attrappe()
    tag1 = datetime.date.today()
    _anmelden(seite, cloud_html, attrappe, heute_stand(), uhr=(tag1, 9))
    eigen = seite.js("() => 'w:' + CATEGORIES[0].words[0].id")
    seite.js("(k) => { stern = {[k]: {z: Date.now(), r: 0}}; saveProgress(); }", eigen)
    attrappe.schreib_abbruch = "angekommen"
    assert seite.js(ABGLEICH, "pause") == "fehler"
    assert eigen in _im_dok(attrappe)["stern"]
    attrappe.schreib_abbruch = None
    seite.js("() => { stern = {}; saveProgress(); }")
    attrappe.anfragen.clear()
    assert seite.js(ABGLEICH, "vorn") == "gelesen"             # erkannt, und die zehn Minuten laufen
    assert _arten(attrappe) == ["GET"] and attrappe.masken[-1] == ["rev"]
    assert seite.js("() => Object.keys(stern)") == []
    _uhr(seite, tag1, 9, 10)
    assert seite.js(ABGLEICH, "pause") == "gespeichert"
    assert _im_dok(attrappe)["stern"] == {}
    # Abmelden gleich nach einer verlorenen Antwort: schon oben, nichts zu tun.
    seite.js(LERNEN, "probe:zuletzt")
    attrappe.schreib_abbruch = "angekommen"
    assert seite.js(ABGLEICH, "abmelden") == "fehler"
    attrappe.schreib_abbruch = None
    attrappe.anfragen.clear()
    assert seite.js(ABGLEICH, "abmelden") == "unveraendert"
    assert _arten(attrappe) == ["GET"]
    assert seite.fehler == []


# --------------------------------------------------------- 2.0 neben 2.1 ---

def test_20_schreibt_dazwischen_und_21_merkt_es(seite, zweites, heute_stand, cloud_html, cloud_20):
    attrappe = Attrappe()
    neu, alt = seite, zweites
    _mit_20(alt, cloud_20)
    _anmelden(neu, cloud_html, attrappe, heute_stand())
    _anmelden(alt, cloud_html, attrappe, heute_stand())
    assert alt.js("() => [typeof cloudGeschrieben, typeof cloudAbgleich]") == ["undefined", "function"]
    neu.js(VORN)
    _fertig(neu)
    neu.js(LERNEN, "probe:neu")
    alt.js(LERNEN, "probe:alt")
    neu.js(ANHALTEN)
    neu.js(WEG)
    neu.page.wait_for_function("() => !!window.__los")
    alt.js(WEG)
    _fertig(alt)
    assert attrappe.schreiben[-1]["query"] == "mask.fieldPaths=rev"      # 2.0: ohne Vorbedingung
    neu.js(LOS)
    _fertig(neu)
    assert [s["abgelehnt"] for s in attrappe.schreiben[-2:]] == ["FAILED_PRECONDITION", None]
    assert {"probe:neu", "probe:alt"} <= _woerter(attrappe)
    alt.js(VORN)
    _fertig(alt)
    assert alt.js(HAT, "probe:neu") is True
    assert neu.fehler == [] and alt.fehler == []


def test_20_ueberschreibt_21_und_21_bringt_es_wieder_hoch(seite, zweites, heute_stand, cloud_html, cloud_20):
    """Die andere Richtung kann nur 2.1 heilen: 2.0 schreibt blind. Was es
    ueberschreibt, liegt noch auf dem Geraet mit 2.1 und kommt beim naechsten
    Oeffnen nach zehn Minuten wieder hoch."""
    attrappe = Attrappe()
    tag1 = datetime.date.today()
    neu, alt = seite, zweites
    _mit_20(alt, cloud_20)
    _anmelden(neu, cloud_html, attrappe, heute_stand(), uhr=(tag1, 9))
    _anmelden(alt, cloud_html, attrappe, heute_stand(), uhr=(tag1, 9))
    neu.js(VORN)
    _fertig(neu)
    alt.js(LERNEN, "probe:alt")
    neu.js(LERNEN, "probe:neu")
    alt.js(ANHALTEN)
    alt.js(WEG)
    alt.page.wait_for_function("() => !!window.__los")
    neu.js(WEG)
    _fertig(neu)
    assert "probe:neu" in _woerter(attrappe)
    alt.js(LOS)
    _fertig(alt)
    assert "probe:neu" not in _woerter(attrappe)               # die Luecke von 2.0
    assert neu.js(ABGLEICH, "vorn") == "zusammengefuehrt"
    assert neu.js(HAT, "probe:alt") is True
    _uhr(neu, tag1, 9, 10)
    assert neu.js(ABGLEICH, "vorn") == "gespeichert"
    assert {"probe:neu", "probe:alt"} <= _woerter(attrappe)
    assert neu.fehler == [] and alt.fehler == []


def _stern_blind_ueberschrieben(seite, cloud_html, heute_stand, attrappe):
    """Dieses Geraet hat schon einmal zusammengefuehrt (seine Listen sind
    sortiert), markiert ein Wort und sichert es. Dann schreibt 2.0 seinen
    alten Stand darueber, ohne selbst etwas Neues zu haben. Gibt den Stern
    zurueck, der jetzt nur noch hier ist."""
    _anmelden(seite, cloud_html, attrappe, heute_stand())
    seite.js("() => { CLOUD_ABSTAND_MS = 0; }")
    _a_schreibt(attrappe, "probe:dort", "dort.1")
    assert seite.js(ABGLEICH, "vorn") == "zusammengefuehrt"
    seite.js(ABGLEICH, "pause")
    alt = copy.deepcopy(attrappe.dok)
    stern = seite.js("() => 'w:' + CATEGORIES[0].words[0].id")
    seite.js("(k) => { stern = {[k]: {z: Date.now(), r: 0}}; saveProgress(); }", stern)
    assert seite.js(ABGLEICH, "pause") == "gespeichert"
    assert stern in _im_dok(attrappe)["stern"]
    alt["rev"] = {"stringValue": "zwei-null.1"}
    attrappe.dok = alt
    return stern


@pytest.mark.parametrize("anlass", ["vorn", "pause", "ende", "abmelden"])
def test_20_ueberschreibt_blind_ohne_etwas_neues(seite, heute_stand, cloud_html, anlass):
    """Prueferbefund 24.12.2026: Aenderte das Einarbeiten hier nichts, hielt
    sich der Stand danach fuer gesichert. Der Stern kam nicht wieder hoch, und
    Abmelden leerte das Geraet."""
    attrappe = Attrappe()
    stern = _stern_blind_ueberschrieben(seite, cloud_html, heute_stand, attrappe)
    assert seite.js(ABGLEICH, "vorn") == "zusammengefuehrt"
    assert stern not in _im_dok(attrappe)["stern"]
    assert seite.js(ABGLEICH, anlass) == "gespeichert"
    assert stern in _im_dok(attrappe)["stern"]
    assert seite.js(ABGLEICH, "abmelden") == "unveraendert"       # und jetzt ist Ruhe
    assert seite.fehler == []


def test_20_ueberschreibt_blind_und_das_schreiben_scheitert(seite, heute_stand, cloud_html):
    """Dasselbe beim Abmelden selbst: Das Einarbeiten klappt, das Schreiben
    danach nicht. Der zweite Versuch darf nicht "unveraendert" sagen."""
    attrappe = Attrappe()
    stern = _stern_blind_ueberschrieben(seite, cloud_html, heute_stand, attrappe)
    attrappe.schreib_fehler = [(503, "UNAVAILABLE")]
    assert seite.js(ABGLEICH, "abmelden") == "fehler"
    assert seite.js(ABGLEICH, "abmelden") == "gespeichert"
    assert stern in _im_dok(attrappe)["stern"]
    assert seite.fehler == []


def test_kaputte_sicherung_wird_ersetzt(seite, heute_stand, cloud_html):
    """Hat ein anderes Geraet etwas Unlesbares geschrieben, ist hier alles noch
    da und geht wieder hoch, auch ohne neue Aenderung."""
    attrappe = Attrappe()
    _anmelden(seite, cloud_html, attrappe, heute_stand())
    seite.js("() => { CLOUD_ABSTAND_MS = 0; }")
    seite.js(LERNEN, "probe:hier")
    assert seite.js(ABGLEICH, "pause") == "gespeichert"
    attrappe.dok = {"daten": {"stringValue": "kaputt"}, "rev": {"stringValue": "kaputt.1"}}
    assert seite.js(ABGLEICH, "vorn") == "zusammengefuehrt"
    assert seite.js(ABGLEICH, "vorn") == "gespeichert"
    assert "probe:hier" in _woerter(attrappe)
    assert seite.fehler == []


def test_update_von_20_auf_21_am_selben_tag(seite, heute_stand, cloud_html, cloud_20):
    """2.0 hat heute schon alles verbraucht (m.tag, m.ende, vier Versuche).
    Nach dem Update sichert das naechste Verlassen trotzdem, mit dem alten
    Merker im Geraetespeicher. Den ganzen Stand laedt es dabei seit dem
    24.12.2026 genau einmal, siehe cloudStandVerloren()."""
    attrappe = Attrappe()
    tag1 = datetime.date.today()
    _mit_20(seite, cloud_20)
    _anmelden(seite, cloud_html, attrappe, heute_stand(), uhr=(tag1, 9))
    assert seite.js(LERNEN_UND_ENDE, "probe:lektion") == "gespeichert"
    seite.js(LERNEN, "probe:mittags")
    assert seite.js(ABGLEICH, "pause") == "gespeichert"
    seite.js(LERNEN, "probe:abends")
    assert seite.js(ABGLEICH, "pause") == "nichts"               # 2.0: heute schon
    _merker_setzen(seite, {"versuche": {"tag": tag1.isoformat(), "n": 4}})
    seite.js("() => { cloudLaeuft = true; }")
    _update(seite, cloud_20)
    masken = len(attrappe.masken)
    seite.page.reload()
    seite.page.wait_for_function(BEREIT, timeout=30000)
    seite.page.wait_for_function("() => typeof cloudGeschrieben === 'function' && !cloudLaeuft && !!cloudMerker().zuletzt")
    assert "probe:abends" in _woerter(attrappe)
    assert attrappe.masken[masken:].count(None) == 1
    assert seite.js(MERKER)["versuche"] == {"tag": tag1.isoformat(), "n": 5, "f": 0}
    assert seite.fehler == []


# -------------------------------------------------------------- der Takt ---

def test_zehn_minuten_takt(seite, heute_stand, cloud_html):
    attrappe = Attrappe()
    tag1 = datetime.date.today()
    _anmelden(seite, cloud_html, attrappe, heute_stand(), uhr=(tag1, 9))
    # Gleich nach dem Lernen, und die zweite Lektion gleich beim Verlassen:
    # das Schreiben nach dem Lernen zaehlt nicht fuer die zehn Minuten.
    assert seite.js(LERNEN_UND_ENDE, "probe:lektion1") == "gespeichert"
    assert seite.js(LERNEN_UND_ENDE, "probe:lektion2") == "nichts"
    assert seite.js(ABGLEICH, "pause") == "gespeichert"
    assert "probe:lektion2" in _woerter(attrappe)
    # Neun Minuten spaeter: noch nicht, und ganz ohne Anfrage.
    seite.js(LERNEN, "probe:neun")
    _uhr(seite, tag1, 9, 9)
    attrappe.anfragen.clear()
    assert seite.js(ABGLEICH, "pause") == "nichts"
    assert attrappe.anfragen == []
    # Zehn Minuten: ja, mit einem Lesen (nur rev) und einem Schreiben.
    _uhr(seite, tag1, 9, 10)
    assert seite.js(ABGLEICH, "pause") == "gespeichert"
    assert _arten(attrappe) == ["GET", "PATCH"] and attrappe.masken[-1] == ["rev"]
    assert "probe:neun" in _woerter(attrappe)
    # Nichts Neues: auch nach einer Stunde keine Anfrage.
    _uhr(seite, tag1, 10, 30)
    attrappe.anfragen.clear()
    assert seite.js(ABGLEICH, "pause") == "unveraendert"
    assert attrappe.anfragen == []
    # Blieb etwas liegen, holt es das naechste Oeffnen nach.
    seite.js(LERNEN, "probe:liegengeblieben")
    assert seite.js(ABGLEICH, "vorn") == "gespeichert"
    # Die Uhr geht zwei Stunden zurueck: das sperrt nichts.
    seite.js(LERNEN, "probe:zurueck")
    _uhr(seite, tag1, 8, 30)
    assert seite.js(ABGLEICH, "pause") == "gespeichert"
    assert "probe:zurueck" in _woerter(attrappe)
    assert seite.fehler == []


def test_hoechstens_dreissig_versuche_am_tag(seite, heute_stand, cloud_html):
    attrappe = Attrappe()
    tag1 = datetime.date.today()
    _anmelden(seite, cloud_html, attrappe, heute_stand(), uhr=(tag1, 0))
    seite.js("() => { CLOUD_ABSTAND_MS = 0; }")
    vorher = len(attrappe.schreiben)
    for i in range(33):
        seite.js(LERNEN, "probe:oft%d" % i)
        assert seite.js(ABGLEICH, "pause") == ("gespeichert" if i < 30 else "nichts"), i
    assert len(attrappe.schreiben) - vorher == 30
    assert seite.js(LERNEN_UND_ENDE, "probe:noch-eine") == "nichts"
    assert seite.js(ABGLEICH, "vorn") == "gelesen"              # nachsehen geht weiter
    # Abmelden schreibt immer, sonst waere das Letzte weg.
    assert seite.js(ABGLEICH, "abmelden") == "gespeichert"
    assert {"probe:oft32", "probe:noch-eine"} <= _woerter(attrappe)
    _uhr(seite, tag1 + datetime.timedelta(days=1), 0)
    seite.js(LERNEN, "probe:morgen")
    assert seite.js(ABGLEICH, "pause") == "gespeichert"
    assert seite.fehler == []


def test_zu_viel_bremst_sieben_tage(seite, heute_stand, cloud_html):
    """429: Das Tageskontingent aller Lernenden ist weg. Dieses Geraet schreibt
    dann sieben Tage lang wieder wie 2.0, einmal am Tag beim Verlassen."""
    attrappe = Attrappe()
    tag1 = datetime.date.today()
    _anmelden(seite, cloud_html, attrappe, heute_stand(), uhr=(tag1, 9))
    attrappe.schreib_fehler = [(429, "RESOURCE_EXHAUSTED")]
    seite.js(LERNEN, "probe:eins")
    assert seite.js(ABGLEICH, "pause") == "fehler"
    assert seite.js(ABGLEICH, "vorn") == "gespeichert"          # heute noch keins gelungen
    seite.js(LERNEN, "probe:zwei")
    _uhr(seite, tag1, 12)
    assert seite.js(ABGLEICH, "pause") == "nichts"
    assert seite.js(LERNEN_UND_ENDE, "probe:lektion") == "gespeichert"    # das nach dem Lernen bleibt
    _uhr(seite, tag1 + datetime.timedelta(days=6), 9)
    seite.js(LERNEN, "probe:tag6")
    assert seite.js(ABGLEICH, "pause") == "gespeichert"
    seite.js(LERNEN, "probe:tag6b")
    _uhr(seite, tag1 + datetime.timedelta(days=6), 12)
    assert seite.js(ABGLEICH, "pause") == "nichts"
    # Nach sieben Tagen wieder alle zehn Minuten.
    _uhr(seite, tag1 + datetime.timedelta(days=7), 9)
    assert seite.js(ABGLEICH, "pause") == "gespeichert"
    seite.js(LERNEN, "probe:tag7")
    _uhr(seite, tag1 + datetime.timedelta(days=7), 9, 10)
    assert seite.js(ABGLEICH, "pause") == "gespeichert"
    # Ein Zeitpunkt weit in der Zukunft (verstellte Uhr) bremst nicht.
    _merker_setzen(seite, {"sparen": 4102444800000})
    seite.js(LERNEN, "probe:tag7b")
    _uhr(seite, tag1 + datetime.timedelta(days=7), 9, 20)
    assert seite.js(ABGLEICH, "pause") == "gespeichert"
    assert seite.fehler == []


# ------------------------------------------------- geloescht, nichts gelernt ---

def test_geloeschtes_konto_kommt_nicht_wieder(seite, heute_stand, cloud_html):
    """Das Konto wurde auf einem anderen Geraet geloescht. Dieses hat noch
    einen gueltigen Ausweis (bis zu einer Stunde) und legte die Sicherung
    damit wieder an. Jetzt holt es vorher einen frischen, bekommt keinen und
    ist abgemeldet."""
    attrappe = Attrappe()
    _anmelden(seite, cloud_html, attrappe, heute_stand())
    seite.js(LERNEN, "probe:danach")
    attrappe.doks.pop(UID)
    attrappe.token_fehler = "USER_NOT_FOUND"
    attrappe.anfragen.clear()
    seite.js(WEG)
    _fertig(seite)
    assert wege(attrappe) == [("GET", DOK), ("POST", TOKEN)]
    assert UID not in attrappe.doks and seite.js(MERKER) is None
    assert seite.js(HAT, "probe:danach") is True                 # der Lernstand bleibt auf dem Geraet
    assert seite.fehler == []


def test_dokument_weg_konto_da_wird_neu_angelegt(seite, heute_stand, cloud_html):
    attrappe = Attrappe()
    _anmelden(seite, cloud_html, attrappe, heute_stand())
    seite.js(LERNEN, "probe:danach")
    attrappe.doks.pop(UID)
    attrappe.anfragen.clear()
    seite.js(WEG)
    _fertig(seite)
    assert wege(attrappe) == [("GET", DOK), ("POST", TOKEN), ("PATCH", DOK)]
    assert "probe:danach" in _woerter(attrappe)
    assert seite.fehler == []


@pytest.mark.parametrize("leben, soll", [(5, [0, 0, 0, 0]), (2, [0, 1, 1, 1])], ids=["voll", "zwei"])
def test_verlassen_ohne_lernen_schreibt_nicht(seite, heute_stand, cloud_html, leben, soll):
    """Hin und her, neu starten, am naechsten Tag nur hineinsehen: nichts
    gelernt, nichts geschrieben. Einzige Ausnahme sind nachgewachsene Leben
    (alle zwei Stunden eins): Die stehen im Stand und gehen einmal mit hoch,
    danach ist wieder Ruhe."""
    attrappe = Attrappe()
    tag1 = datetime.date.today()
    _uhr(seite, tag1, 9)
    ms = int(datetime.datetime.combine(tag1, datetime.time(9, 0)).timestamp() * 1000)
    _anmelden(seite, cloud_html, attrappe, heute_stand(leben={"anzahl": leben, "zeit": ms}))
    n = len(attrappe.schreiben)
    fp = "() => { const s = standAlsObjekt(); delete s.leben; return JSON.stringify(s); }"
    vorher = seite.js(fp)
    for (tag, stunde), mehr in zip(((0, 10), (0, 15), (1, 9), (1, 20)), soll):
        _uhr(seite, tag1 + datetime.timedelta(days=tag), stunde)
        seite.js(WEG)
        _fertig(seite)
        seite.js(VORN)
        _fertig(seite)
        seite.page.reload()
        seite.page.wait_for_function(BEREIT, timeout=30000)
        _fertig(seite)
        seite.js(OHNE_DROSSEL)
        seite.js(WEG)
        _fertig(seite)
        assert len(attrappe.schreiben) == n + mehr, (tag, stunde)
        assert seite.js(fp) == vorher
        seite.js(VORN)
        _fertig(seite)
    assert seite.fehler == []
