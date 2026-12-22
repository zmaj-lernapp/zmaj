# -*- coding: utf-8 -*-
"""Die Altersgruppe aus dem Google- oder Apple-Konto (js/alter.js, 22.12.2026).

Das Handy stellt hier ein nachgebautes ZmajAlter. window.probe haelt fest,
was die Seite an die Plugins und ins Netz gibt. Geprueft wird:
  - die Zuordnung der Grenzen, auch die von Apple mit offenem Rand,
  - unter 13: Karte ueber allem, keine Werbung, kein Cloud-Abgleich,
    Erinnerungen abgesagt, Zurueck schliesst die App,
  - 13 bis 17: npa immer an, keine Frage nach Einwilligung oder Tracking,
  - 18+, kein Signal, Fehler, haengendes oder fehlendes Plugin: wie immer,
  - gemerkt wird nur bei Minderjaehrigen, und nur auf dem Geraet,
  - das Alter geht an niemanden, auch nicht als Kennzeichen ans Werbe-SDK.
"""
import json
import re

import pytest

HANDY = r"""
(() => {
  const A = %s;
  window.probe = {aufrufe: [], netz: [], offen: [], antwort: A};
  const merk = (n, o) => { window.probe.aufrufe.push([n, o === undefined ? null : o]); };
  const f = window.fetch;
  window.fetch = function(u, o){ window.probe.netz.push(String(u && u.url || u) + ' ' + String(o && o.body || '')); return f.apply(this, arguments); };
  window.open = u => { window.probe.offen.push(u); return null; };
  const P = {
    AdMob: {
      requestConsentInfo: async o => { merk('requestConsentInfo', o);
        return {status: 'REQUIRED', canRequestAds: true, isConsentFormAvailable: true, privacyOptionsRequirementStatus: 'REQUIRED'}; },
      showConsentForm: async () => { merk('showConsentForm');
        return {status: 'OBTAINED', canRequestAds: true, isConsentFormAvailable: true, privacyOptionsRequirementStatus: 'REQUIRED'}; },
      initialize: async o => { merk('initialize', o); },
      trackingAuthorizationStatus: async () => ({status: 'notDetermined'}),
      requestTrackingAuthorization: async () => { merk('requestTrackingAuthorization'); },
      prepareInterstitial: async o => { merk('prepareInterstitial', o); },
      addListener: async () => ({remove(){}}),
    },
    ZmajEinwilligung: { stand: async () => ({bekannt: true, personalisiert: true}) },
    App: { addListener: () => {}, getInfo: async () => ({id: 'de.smartdragon.zmaj'}),
           exitApp: () => merk('exitApp'), minimizeApp: () => merk('minimizeApp') },
    LocalNotifications: { cancel: async o => merk('cancel', o.notifications.length),
      schedule: async () => merk('schedule'), checkPermissions: async () => ({display: 'granted'}),
      requestPermissions: async () => ({display: 'granted'}), getPending: async () => ({notifications: []}),
      createChannel: async () => {}, addListener: async () => ({remove(){}}) },
  };
  if(A !== 'fehlt') P.ZmajAlter = { abfragen: o => { merk('abfragen', o);
    const a = window.probe.antwort;
    if(a === 'haengt') return new Promise(() => {});
    if(a === 'wirft') return Promise.reject(new Error('kaputt'));
    return Promise.resolve(a); } };
  window.Capacitor = {getPlatform: () => '%s', isNativePlatform: () => true, Plugins: P};
})();
"""
KIND = {"ok": True, "unten": 0, "oben": 12}
JUGEND = {"ok": True, "unten": 13, "oben": 15}
ERWACHSEN = {"ok": True, "unten": 18}
FEHLER = {"ok": False, "fehler": -3}


def _start(seite, heute_stand, antwort, plattform="android", gemerkt=None, sprache="de"):
    # Die Demo laeuft ohne Werbung, der App-Bau mit.
    def mit_werbung(r):
        daten = r.fetch().json()
        daten["werbung_laeuft"] = True
        r.fulfill(status=200, content_type="application/json; charset=utf-8", body=json.dumps(daten))
    seite.page.route("**/app/inhalt/*.json", mit_werbung)

    def mit_schalter(r):
        html, n = re.subn(r"(const WERBUNG_AN\s*=\s*)false", r"\1true", r.fetch().text())
        assert n == 1
        r.fulfill(status=200, content_type="text/html; charset=utf-8", body=html)
    seite.page.route("**/app/index.html", mit_schalter)
    seite.page.add_init_script(HANDY % (json.dumps(antwort), plattform))
    if gemerkt:
        # Nur beim ersten Laden: spaetere Starts lesen, was die App gemerkt hat.
        seite.page.add_init_script(
            "if(!sessionStorage.getItem('g')){ sessionStorage.setItem('g','1');"
            " localStorage.setItem('zmaj_alter', '%s'); }" % gemerkt)
    seite.starten(stand=heute_stand(), sprache=sprache, leeren=not gemerkt)


def _fertig(seite):
    seite.page.wait_for_function("() => updWerbungDurch", timeout=25000)


def _namen(seite):
    return [n for n, _ in seite.js("() => window.probe.aufrufe")]


def _karte(seite):
    return seite.js("() => !!document.querySelector('.alterssperre')")


def _nichts_verraten(seite):
    """Weder das Netz noch ein anderes Plugin erfaehrt etwas vom Alter."""
    for name, o in seite.js("() => window.probe.aufrufe"):
        if name != "abfragen":
            text = json.dumps(o or {})
            assert "UnderAge" not in text and "ChildDirected" not in text and "alter" not in text, (name, o)
    for zeile in seite.js("() => window.probe.netz"):
        assert "zmaj_alter" not in zeile and "gesperrt" not in zeile and "jugend" not in zeile, zeile[:300]
    assert "zmaj_alter" not in seite.js("() => JSON.stringify(standAlsObjekt())")


FAELLE = [
    (KIND, "gesperrt"), ({"ok": True, "oben": 12}, "gesperrt"), ({"ok": True, "oben": 13}, "gesperrt"),
    ({"ok": True, "unten": 0, "oben": 13}, "gesperrt"),
    (JUGEND, "jugend"), ({"ok": True, "unten": 16, "oben": 17}, "jugend"),
    ({"ok": True, "unten": 13, "oben": 18}, "jugend"), ({"ok": True, "unten": 13, "oben": 13}, "jugend"),
    ({"ok": True, "unten": 13}, "jugend"), ({"ok": True, "unten": 10, "oben": 15}, "jugend"),
    (ERWACHSEN, ""), ({"ok": True, "unten": 21, "oben": 99}, ""),
    ({"ok": True, "grund": "keine_pflicht"}, ""), ({"ok": True, "grund": "nicht_geprueft"}, ""),
    ({"ok": True, "unten": "12", "oben": "x"}, ""),
    (FEHLER, None), (None, None), ({}, None),
]


def test_zuordnung(seite, heute_stand):
    seite.starten(stand=heute_stand())
    for antwort, soll in FAELLE:
        assert seite.js("r => alterEinordnen(r)", antwort) == soll, antwort
    # Im Browser ohne Plugin aendert sich nichts.
    assert not _karte(seite) and seite.js("() => [alterGruppe, localStorage.getItem('zmaj_alter')]") == ["", None]


@pytest.mark.parametrize("plattform", ["android", "ios"])
def test_unter_13_gesperrt(seite, heute_stand, plattform):
    _start(seite, heute_stand, KIND, plattform)
    seite.page.wait_for_selector(".alterssperre", timeout=15000)
    _fertig(seite)
    namen = _namen(seite)
    assert not {"requestConsentInfo", "showConsentForm", "initialize", "prepareInterstitial",
                "requestTrackingAuthorization", "schedule"} & set(namen), namen
    assert "cancel" in namen
    assert seite.js("() => [werbungErlaubt(false), werbungErlaubt(true), werbungPersonalisiert()]") == [False] * 3
    assert seite.js("async () => await cloudAbgleich('start', {})") == "nichts"
    assert seite.js("() => localStorage.getItem('zmaj_alter')") == "gesperrt"
    # Die Karte liegt ueberall obenauf und deckt.
    assert seite.js("""() => [[5,5],[innerWidth/2,innerHeight-5],[innerWidth-5,innerHeight/2]]
        .every(([x,y]) => document.elementFromPoint(x,y).closest('.alterssperre'))""")
    text = seite.page.inner_text(".alterssperre")
    assert "13" in text and "{" not in text
    assert ("Apple" in text, "Google" in text) == ((True, False) if plattform == "ios" else (False, True))
    seite.page.click("#alterKontakt")
    assert seite.js("() => window.probe.offen") == ["https://zmaj-lernapp.github.io/kontakt.html"]
    seite.js("() => zurueckTaste()")
    seite.page.wait_for_function("() => window.probe.aufrufe.some(a => a[0] === 'exitApp')")
    _nichts_verraten(seite)
    assert seite.fehler == []


def test_einspruch_hebt_die_sperre_auf(seite, heute_stand):
    _start(seite, heute_stand, KIND)
    seite.page.wait_for_selector(".alterssperre", timeout=15000)
    _fertig(seite)
    seite.page.click("#alterNochmal")          # nichts geaendert: bleibt
    seite.page.wait_for_function("() => !document.getElementById('alterNochmal').disabled")
    assert _karte(seite)
    seite.js("a => { window.probe.antwort = a; }", ERWACHSEN)
    seite.page.click("#alterNochmal")
    seite.page.wait_for_function("() => !document.querySelector('.alterssperre')")
    seite.page.wait_for_function("() => window.probe.aufrufe.some(a => a[0] === 'initialize')")
    assert seite.js("() => localStorage.getItem('zmaj_alter')") is None
    assert seite.fehler == []


@pytest.mark.parametrize("plattform", ["android", "ios"])
def test_13_bis_17(seite, heute_stand, plattform):
    _start(seite, heute_stand, JUGEND, plattform)
    _fertig(seite)
    assert not _karte(seite)
    namen = _namen(seite)
    assert "initialize" in namen
    assert not {"showConsentForm", "requestTrackingAuthorization"} & set(namen), namen
    # Auch wer frueher Ja gesagt hat, bekommt nur npa.
    seite.js("async () => { setzePersonalisiert(true); await interstitialVorladen(); showSettings(); }")
    laden = [o for n, o in seite.js("() => window.probe.aufrufe") if n == "prepareInterstitial"]
    assert laden and all(o["npa"] is True for o in laden)
    assert seite.js("() => document.getElementById('setWerbungBox').offsetParent") is None
    _nichts_verraten(seite)
    assert seite.fehler == []


@pytest.mark.parametrize("antwort", [ERWACHSEN, {"ok": True, "grund": "keine_pflicht"}, FEHLER,
                                     "wirft", "fehlt", {"ok": True, "grund": "zu_alt"}])
def test_alles_wie_immer(seite, heute_stand, antwort):
    _start(seite, heute_stand, antwort, "ios")
    _fertig(seite)
    assert not _karte(seite)
    namen = _namen(seite)
    assert {"showConsentForm", "initialize", "requestTrackingAuthorization"} <= set(namen), namen
    assert seite.js("() => [WERBUNG_AN, werbungErlaubt(false)]") == [True, True]
    assert seite.js("() => [alterGruppe, localStorage.getItem('zmaj_alter'), werbungPersonalisiert()]") == ["", None, True]
    _nichts_verraten(seite)
    assert seite.fehler == []


def test_haengendes_plugin_haelt_nichts_auf(seite, heute_stand):
    _start(seite, heute_stand, "haengt")
    _fertig(seite)
    assert not _karte(seite) and "initialize" in _namen(seite)


def test_ohne_netz_gilt_das_gemerkte(seite, heute_stand):
    _start(seite, heute_stand, FEHLER, gemerkt="gesperrt")
    seite.page.wait_for_selector(".alterssperre", timeout=15000)
    assert seite.js("() => localStorage.getItem('zmaj_alter')") == "gesperrt"


def test_neue_antwort_loescht_das_gemerkte(seite, heute_stand):
    _start(seite, heute_stand, ERWACHSEN, gemerkt="gesperrt")
    _fertig(seite)
    assert not _karte(seite) and seite.js("() => localStorage.getItem('zmaj_alter')") is None
    assert "initialize" in _namen(seite)


def test_antwort_nach_der_frist_wirkt(seite, heute_stand):
    _start(seite, heute_stand, ERWACHSEN)
    _fertig(seite)
    seite.js("a => { window.probe.antwort = a; return alterPruefen(); }", JUGEND)
    assert seite.js("() => [alterGruppe, werbungPersonalisiert(), interstitialBereit()]") == ["jugend", False, False]
    seite.js("a => { window.probe.antwort = a; return alterPruefen(); }", KIND)
    assert _karte(seite)


@pytest.mark.parametrize("sprache", ["de", "en", "tr", "sv", "nl", "nb", "da", "fr"])
def test_karte_passt_auf_kleine_handys(seite, heute_stand, sprache):
    seite.page.set_viewport_size({"width": 320, "height": 568})
    _start(seite, heute_stand, KIND, sprache=sprache)
    seite.page.wait_for_selector(".alterssperre", timeout=15000)
    m = seite.js("""() => { const b = document.querySelector('.alterssperre .nachfragebox');
        const k = document.getElementById('alterKontakt'); k.scrollIntoView();
        const r = k.getBoundingClientRect();
        return [b.scrollWidth <= b.clientWidth, r.bottom <= innerHeight, r.width > 0, b.innerText]; }""")
    assert m[:3] == [True, True, True] and "alter." not in m[3] and "{" not in m[3], m
