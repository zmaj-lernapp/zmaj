# -*- coding: utf-8 -*-
"""Die Altersgruppe aus dem Google- oder Apple-Konto (js/alter.js, 22.12.2026).

Das Handy stellt hier ein nachgebautes ZmajAlter. window.probe haelt fest,
was die Seite an die Plugins und ins Netz gibt. Geprueft wird:
  - die Zuordnung der Grenzen, auch die von Apple mit offenem Rand,
  - unter 13: Karte ueber allem, keine Werbung, kein Cloud-Abgleich,
    Erinnerungen abgesagt, Zurueck schliesst die App,
  - 13 bis 17: npa immer an, keine Frage nach Einwilligung oder Tracking,
  - 18+, kein Signal, Fehler, haengendes oder fehlendes Plugin: wie immer,
    auch Lernen und Sichern gehen dabei weiter,
  - gemerkt wird nichts, nach einem Fehler wird neu gefragt,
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


def _start(seite, heute_stand, antwort, plattform="android", sprache="de"):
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
    seite.starten(stand=heute_stand(), sprache=sprache)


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
    assert "alter" not in " ".join(seite.js("() => Object.keys(localStorage)")).lower()
    assert "gesperrt" not in seite.js("() => JSON.stringify(localStorage)")


FAELLE = [
    (KIND, "gesperrt"), ({"ok": True, "oben": 12}, "gesperrt"), ({"ok": True, "unten": 5, "oben": 12}, "gesperrt"),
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
    assert not _karte(seite) and seite.js("() => alterGruppe") == ""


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
    # Mit Anmeldung und offener Gegenprobe: erst die Sperre haelt den Abgleich auf.
    probe = """async an => { const g = alterGruppe; if(an) alterGruppe = '';
        cloudMerkerSetzen({uid: 'u1', art: 'passwort', token: 't'}); let n = 0;
        const zaehlt = new Proxy({}, {get: () => async () => { n++; throw new Error('Probe'); }});
        await cloudAbgleich('start', zaehlt).catch(()=>{});
        if(!an) await cloudAnmelden('neu', zaehlt, {email: 'a@b.c', pw: 'x'});
        alterGruppe = g; return n; }"""
    assert seite.js(probe, False) == 0
    assert seite.js(probe, True) > 0
    # Auch eine eingeschaltete Erinnerung wird nicht geplant.
    for _ in range(4): seite.page.keyboard.press("Tab")
    assert seite.js("() => !!document.activeElement.closest('.alterssperre')")
    seite.js("""() => { window.tasten = 0; document.addEventListener('keydown', () => window.tasten++); }""")
    seite.page.keyboard.press("a")
    assert seite.js("() => window.tasten") == 0
    # Die Karte liegt ueberall obenauf und deckt.
    assert seite.js("""() => [[5,5],[innerWidth/2,innerHeight-5],[innerWidth-5,innerHeight/2]]
        .every(([x,y]) => document.elementFromPoint(x,y).closest('.alterssperre'))""")
    text = seite.page.inner_text(".alterssperre")
    assert "13" in text and "{" not in text
    assert ("Apple" in text, "Google" in text) == ((True, False) if plattform == "ios" else (False, True))
    seite.page.click("#alterKontakt")
    assert seite.js("() => window.probe.offen") == ["https://zmaj-lernapp.github.io/kontakt.html"]
    # Mit altem Konto oder Abo: loeschen und kuendigen geht auch von hier.
    seite.page.click("#alterLoeschen")
    assert seite.js("() => window.probe.offen")[1:] == ["https://zmaj-lernapp.github.io/konto-loeschen.html"]
    abo = seite.page.inner_text("#alterAbo")
    assert ("Google Play" in abo, "Abonnements" in abo) == ((False, True) if plattform == "ios" else (True, False)), abo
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
    # Zwei Starts zugleich fragen nur einmal (das Fenster kaeme sonst doppelt).
    vorher = _namen(seite).count("showConsentForm")
    assert vorher == 1
    seite.js("() => Promise.all([admobStart(), admobStart()])")
    assert _namen(seite).count("showConsentForm") == vorher + 1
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
    assert seite.js("() => [alterGruppe, werbungPersonalisiert()]") == ["", True]
    _nichts_verraten(seite)
    assert seite.fehler == []


def test_haengendes_plugin_haelt_nichts_auf(seite, heute_stand):
    _start(seite, heute_stand, "haengt")
    _fertig(seite)
    assert not _karte(seite) and "initialize" in _namen(seite)


@pytest.mark.parametrize("plattform", ["ios", "android"])
@pytest.mark.parametrize("antwort", ["haengt", "wirft", FEHLER])
def test_ohne_antwort_lernen_und_sichern(seite, cloud_html, heute_stand, plattform, antwort):
    """Die Abfrage scheitert oder antwortet nie (24.12.2026, am echten iPhone
    laesst sie sich vor 2.1 nicht pruefen): Die App geht sofort auf, eine ganze
    Lektion geht, waehrend noch gewartet wird, der Abgleich kommt spaetestens
    nach der Frist, und beim Verlassen wird gesichert."""
    from firebase_attrappe import Attrappe
    from test_cloud_nachsehen import WEG, _im_dok
    from test_cloud_verlassen import _anmelden
    attrappe = Attrappe()
    _anmelden(seite, cloud_html, attrappe, heute_stand())
    seite.page.add_init_script(HANDY % (json.dumps(antwort), plattform))
    vorher = len(attrappe.anfragen)
    seite.neu_laden()
    assert seite.js("() => [typeof alterPlugin(), alterOffen]") == ["object", antwort == "haengt"]
    seite.js("() => { openLevel(0); startLesson(); }")
    seite.durchspielen("lBody", "Lx")
    assert seite.js("() => !!document.querySelector('#lBody .result-big')")
    gelernt = seite.js("() => [...known].sort()")
    assert gelernt and not _karte(seite)
    seite.page.wait_for_function("() => cloudNachgesehen > 0 && !cloudLaeuft", timeout=15000)
    assert len(attrappe.anfragen) > vorher
    seite.js(WEG)
    seite.page.wait_for_function("() => !cloudLaeuft")
    seite.page.wait_for_timeout(300)
    assert sorted(_im_dok(attrappe)["gewusst"]) == gelernt
    assert seite.js("() => [alterGruppe, alterGesperrt(), known.size]") == ["", False, len(gelernt)]
    _nichts_verraten(seite)
    assert seite.fehler == []


def test_nach_einem_fehler_wird_neu_gefragt(seite, heute_stand):
    _start(seite, heute_stand, FEHLER)
    _fertig(seite)
    assert not _karte(seite) and seite.js("() => alterFehler") is True
    seite.js("a => { window.probe.antwort = a; window.dispatchEvent(new Event('online')); }", KIND)
    seite.page.wait_for_selector(".alterssperre")


@pytest.mark.parametrize("spaet", [JUGEND, KIND])
@pytest.mark.parametrize("belohnt", [True, False])
def test_antwort_waehrend_des_ladens(seite, heute_stand, spaet, belohnt):
    """Eine personalisiert angeforderte Anzeige laeuft nicht mehr, wenn die
    Altersgruppe erst waehrend des Ladens kommt. Ohne sie laeuft sie."""
    _start(seite, heute_stand, ERWACHSEN)
    _fertig(seite)
    probe = """async ([a, belohnt]) => { const A = AdMobP; let gezeigt = 0, npa = null;
        const laden = async o => { npa = o.npa; if(a){ window.probe.antwort = a; await alterPruefen(); } };
        A.prepareInterstitial = laden; A.prepareRewardVideoAd = laden;
        A.showInterstitial = async () => { gezeigt++; throw new Error('Probe'); };
        A.showRewardVideoAd = async () => { gezeigt++; return {}; };
        const h = {}; A.addListener = async (n, f) => { h[n] = f; if(n === 'onRewardedVideoAdDismissed') setTimeout(f, 100); return {remove(){}}; };
        interVorrat = 0; if(interLaedt) await interLaedt; interVorrat = 0;
        await admobZeigen(belohnt, null); return [npa, gezeigt]; }"""
    assert seite.js(probe, [None, belohnt]) == [False, 1]
    assert seite.js(probe, [spaet, belohnt]) == [False, 0]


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
        const k = document.getElementById('alterAbo'); k.scrollIntoView();
        const r = k.getBoundingClientRect();
        return [b.scrollWidth <= b.clientWidth, r.bottom <= innerHeight, r.width > 0, b.innerText]; }""")
    assert m[:3] == [True, True, True] and "alter." not in m[3] and "{" not in m[3], m
    assert seite.page.inner_text("#alterLoeschen") and seite.page.inner_text("#alterAbo")


HAENGT_DANN = """(a) => { window.probe.antwort = a;
    Object.defineProperty(document, 'hidden', {configurable: true, get: () => true});
    document.dispatchEvent(new Event('visibilitychange'));
    delete document.hidden; document.dispatchEvent(new Event('visibilitychange')); }"""
FRAGEN = "() => window.probe.aufrufe.filter(x => x[0] === 'abfragen').length"


def test_haengt_beim_start_und_wird_nach_der_rueckkehr_gefragt(seite, heute_stand):
    """Pruefung 2.1, Fund 2 (24.12.2026): Ohne jede Antwort fragte die App bis
    zum naechsten Start nicht wieder. Netz allein reicht nicht, es braucht eine
    Rueckkehr."""
    _start(seite, heute_stand, "haengt")
    _fertig(seite)
    seite.page.wait_for_function("() => alterHaengt && !alterFrage", timeout=15000)
    assert seite.js(FRAGEN) == 1
    seite.js("() => window.dispatchEvent(new Event('online'))")
    assert seite.js(FRAGEN) == 1
    seite.js(HAENGT_DANN, KIND)
    seite.page.wait_for_selector(".alterssperre")
    assert seite.js(FRAGEN) == 2 and seite.js("() => alterHaengt") is False
    assert seite.fehler == []


def test_haengt_weiter_hoechstens_zwei_nachfragen(seite, heute_stand):
    _start(seite, heute_stand, "haengt")
    _fertig(seite)
    for soll in (2, 3, 3, 3):
        seite.page.wait_for_function("() => alterHaengt && !alterFrage", timeout=15000)
        seite.js(HAENGT_DANN, "haengt")
        seite.js(HAENGT_DANN, "haengt")       # waehrend eine laeuft: keine zweite
        assert seite.js(FRAGEN) == soll
    assert not _karte(seite) and seite.fehler == []


def test_erst_fehler_dann_haengt(seite, heute_stand):
    """Auch dann hoechstens zwei Nachfragen, und keine nur wegen des Netzes."""
    _start(seite, heute_stand, {"ok": False})
    _fertig(seite)
    seite.js(HAENGT_DANN, "haengt")
    for soll in (2, 3, 4, 4):
        seite.page.wait_for_function("() => alterHaengt && !alterFrage", timeout=15000)
        seite.js("() => window.dispatchEvent(new Event('online'))")
        assert seite.js(FRAGEN) == soll
        seite.js(HAENGT_DANN, "haengt")


def test_die_spaetere_frage_gilt(seite, heute_stand):
    """Zwei Antworten: Die alte Frage meldet sich erst nach der neuen."""
    _start(seite, heute_stand, ERWACHSEN)
    _fertig(seite)
    assert seite.js("""async ([alt, neu]) => { const los = [];
        window.Capacitor.Plugins.ZmajAlter.abfragen = () => new Promise(f => los.push(f));
        const e = alterPruefen(); alterFrage = null; const z = alterPruefen();
        los[1](neu); await z; los[0](alt); await e; return alterGruppe; }""", [KIND, JUGEND]) == "jugend"
    # Kam auf die neue nichts Brauchbares, gilt die alte.
    assert seite.js("""async ([alt]) => { const los = [];
        window.Capacitor.Plugins.ZmajAlter.abfragen = () => new Promise(f => los.push(f));
        const e = alterPruefen(); alterFrage = null; const z = alterPruefen();
        los[1]({ok: false}); await z; const f = alterFehler; los[0](alt); await e; return [f, alterFehler, alterGruppe]; }""",
                    [KIND]) == [True, False, "gesperrt"]
