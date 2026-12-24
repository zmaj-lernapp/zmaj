# -*- coding: utf-8 -*-
"""Ein Abo auf beiden Geraeten (2.2, 24.12.2026) - im echten Browser.

Wer bei Google kauft, hat mit demselben Zmaj-Konto auch auf dem iPhone die
Vollversion, und umgekehrt (web/js/abo_konto.js). Den Pruefdienst (Ordner
zmaj-abo-dienst) spielt Dienst unten nach, Firebase firebase_attrappe.py und
die Huelle PLUGIN. Kein Byte verlaesst den Rechner. Der Dienst selbst hat
seine eigenen Tests.
"""
import json
import time

import pytest
from firebase_attrappe import CLIENT, PROJEKT, SCHLUESSEL, Attrappe, wege
from test_anmeldung import PLUGIN, _starten, _t
from test_ios import VERBOTEN

ADRESSE = "https://abo.probe.test"
UID = "uidAbo"
TAG = 86400000
SPRACHEN = ("de", "en", "tr", "sv", "nl", "nb", "da", "fr")

ABO_PLUGIN = PLUGIN + r"""
(() => {
  const ss = window.sessionStorage;
  const merk = n => ss.setItem('probe_abo', (ss.getItem('probe_abo') || '') + n + ' ');
  const an = () => ss.getItem('probe_aktiv') === '1';
  window.Capacitor.getPlatform = () => 'PLATTFORM';
  window.Capacitor.isNativePlatform = () => true;
  window.Capacitor.Plugins.ZmajAbo = {
    stand: async () => ({bekannt: ss.getItem('probe_stumm') !== '1', aktiv: an(), gesperrt: false,
                         plan: an() ? 'jahr' : null, probe: false}),
    preise: async () => { merk('preise'); return {ok: true, plaene: [
      {plan: 'monat', preis: '2,99 €', micros: 2990000, waehrung: 'EUR'},
      {plan: 'jahr', preis: '19,99 €', micros: 19990000, waehrung: 'EUR'}]}; },
    kaufen: async () => { merk('kaufen'); return {ok: true}; },
    verwalten: async () => { merk('verwalten'); return {ok: true}; },
    wiederherstellen: async () => ({ok: true, aktiv: an()}),
    addListener: (n, f) => { (window.__horcher = window.__horcher || {})[n] = f; return {remove(){}}; },
    BELEG
  };
})();
"""
BELEG = """beleg: async () => { merk('beleg');
      return an() ? {store: 'PLATTFORM' === 'ios' ? 'apple' : 'google', beleg: 'beleg-probe'} : {}; },"""


class Dienst:
    """Der Pruefdienst: wer hat bis wann ein Abo. fehler ist ein Status, mit
    dem er alles beantwortet, 'weg' heisst keine Verbindung."""

    def __init__(self, firebase):
        self.firebase, self.abos, self.anfragen, self.fehler = firebase, {}, [], None

    def __call__(self, route, request):
        kopf = {"Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "authorization, content-type",
                "Access-Control-Allow-Methods": "GET, POST, DELETE, OPTIONS"}
        if request.method == "OPTIONS":
            return route.fulfill(status=204, headers=kopf)
        weg = request.url[len(ADRESSE):]
        daten = json.loads(request.post_data) if request.post_data else None
        self.anfragen.append((request.method, weg, daten))

        def antwort(status, was):
            route.fulfill(status=status, headers=kopf, content_type="application/json", body=json.dumps(was))
        if self.fehler == "weg":
            return route.abort()
        uid = self.firebase.id_uid.get(request.headers.get("authorization", "")[len("Bearer "):])
        if self.fehler or not uid:
            return antwort(self.fehler or 401, {"fehler": "probe"})
        if weg == "/v1/konto":
            self.abos.pop(uid, None)
            return antwort(200, {"ok": True})
        if weg == "/v1/kauf":
            self.abos[uid] = {"bis": _jetzt() + 30 * TAG, "store": daten["store"]}
        a = self.abos.get(uid)
        return antwort(200, dict(a, aktiv=True) if a else {"aktiv": False, "bis": None, "store": None})

    def wege(self):
        return [(m, w) for m, w, _ in self.anfragen]


def _jetzt():
    return int(time.time() * 1000)


@pytest.fixture(scope="session")
def abo_html(wurzelordner, tmp_path_factory):
    """Wie cloud_html, dazu die Adresse des Pruefdienstes - eingesetzt wie beim Bauen."""
    import os
    import shutil

    import app_bauen
    ordner = tmp_path_factory.mktemp("aboprobe")
    kopie = ordner / "index.html"
    shutil.copyfile(os.path.join(wurzelordner, "app", "index.html"), str(kopie))
    zugang = ordner / "cloud_zugang.json"
    zugang.write_text(json.dumps({"projekt": PROJEKT, "schluessel": SCHLUESSEL, "client": CLIENT,
                                  "abo_dienst": ADRESSE}), encoding="utf-8")
    assert app_bauen.cloud_einsetzen(str(kopie), str(zugang)) is True
    assert ("const ABO_DIENST = '%s';" % ADRESSE).encode() in kopie.read_bytes()
    return kopie.read_bytes()


def _app(seite, html, stand, plattform="ios", abo=None, aktiv=False, angemeldet=True, sprache="de",
         beleg=True, vorher=""):
    """Die App starten. abo: was der Dienst fuer dieses Konto schon weiss."""
    firebase = Attrappe()
    firebase.konto_anlegen("probe@beispiel.test", "Geheim-123", uid=UID)
    dienst = Dienst(firebase)
    if abo:
        dienst.abos[UID] = abo
    seite.page.route(ADRESSE + "/**", dienst)
    seite.page.add_init_script(ABO_PLUGIN.replace("BELEG", BELEG if beleg else "").replace("PLATTFORM", plattform))
    merker = {"art": "passwort", "uid": UID, "token": "r-" + UID, "email": "probe@beispiel.test"}
    los = "() => { %s %s %s }" % (
        "localStorage.setItem('zmaj_cloud', JSON.stringify(%s));" % json.dumps(merker) if angemeldet else "",
        "sessionStorage.setItem('probe_aktiv', '1');" if aktiv else "", vorher)
    _starten(seite, html, stand=stand, attrappe=firebase, sprache=sprache, vorbereiten=los, plugin=False)
    seite.page.wait_for_function("() => !document.getElementById('vorspann') || (document.getElementById('vorspann').click(), false)")
    return dienst


def _ruhig(seite):
    """Alles, was beim Start unterwegs ist, zu Ende laufen lassen."""
    seite.page.wait_for_function("() => !cloudLaeuft")
    seite.js("async () => { await vollAbgleichen(); while(aboKontoLauf) await aboKontoLauf; }")


def _einstellungen(seite):
    seite.js("() => showSettings()")
    seite.page.wait_for_function("() => document.getElementById('setVollBox').style.display === ''")
    _ruhig(seite)
    return seite.js("""() => ({premium, stand: document.getElementById('setVollStand').textContent,
        an: document.getElementById('swVoll').getAttribute('aria-checked') === 'true',
        verwalten: document.getElementById('aboVerwalten').offsetParent !== null
                   || document.getElementById('aboVerwalten').parentElement.style.display !== 'none'
                      && document.getElementById('aboVerwalten').style.display !== 'none',
        voll: localStorage.getItem('zmaj_voll'),
        konto: JSON.parse(localStorage.getItem('zmaj_abo_konto') || 'null')})""")


def _wieder_da(seite):
    seite.js("() => document.dispatchEvent(new Event('visibilitychange'))")
    _ruhig(seite)


# ------------------------------------------------------------------ aus ---

@pytest.mark.parametrize("aktiv", [False, True])
def test_ohne_adresse_wie_2_1(seite, heute_stand, cloud_html, aktiv):
    """Ohne Adresse: angemeldet, mit und ohne eigenes Abo, sogar mit einem
    untergeschobenen Eintrag. Kein Aufruf von beleg(), keine Anfrage, nichts
    Neues im Speicher, und nur der eigene Store zaehlt."""
    falsch = json.dumps({"uid": UID, "bis": _jetzt() + TAG, "store": "google"})
    d = _app(seite, cloud_html, heute_stand(), aktiv=aktiv,
             vorher="localStorage.setItem('zmaj_abo_konto', '%s');" % falsch)
    z = _einstellungen(seite)
    assert z["premium"] is aktiv and z["voll"] == ("1" if aktiv else "0"), z
    assert z["stand"] == (_t(seite, "voll.aktiv") if aktiv else "") and z["verwalten"] is aktiv, z
    _wieder_da(seite)
    assert seite.js("() => [ABO_DIENST_AN, aboWoanders(), kontoAboLaeuft()]") == [False, False, False]
    assert "beleg" not in (seite.js("() => sessionStorage.getItem('probe_abo')") or "")
    if not aktiv:
        seite.page.click("#swVoll")
        seite.page.wait_for_selector("#aboKauf")
    assert d.anfragen == [] and not [u for u in seite.fremd if "abo.probe" in u]
    assert seite.fehler == []


# ----------------------------------------------------- vom anderen Geraet ---

@pytest.mark.parametrize("sprache", SPRACHEN)
def test_iphone_kennt_abo_von_google(seite, heute_stand, abo_html, sprache):
    """Vollversion ohne Kaufknopf und ohne "Abo verwalten", ein Satz, wo es
    verwaltet wird - und kein Wort von Google (Apple 3.1.1)."""
    bis = _jetzt() + 20 * TAG
    d = _app(seite, abo_html, heute_stand(), abo={"bis": bis, "store": "google"}, sprache=sprache)
    z = _einstellungen(seite)
    assert z["premium"] and z["an"] and not z["verwalten"], z
    assert z["voll"] == "0" and z["konto"] == {"uid": UID, "bis": bis, "store": "google"}, z
    assert z["stand"] == _t(seite, "voll.aktiv") + ". " + _t(seite, "voll.woanders"), z
    assert not VERBOTEN.search(seite.js("() => document.getElementById('settingsView').innerText"))
    seite.js("() => document.getElementById('swVoll').click()")
    seite.page.wait_for_timeout(200)
    assert not seite.js("() => document.querySelector('.nachfrage')")
    assert "verwalten" not in (seite.js("() => sessionStorage.getItem('probe_abo')") or "")
    assert seite.js("() => unlimited()") is True
    assert ("POST", "/v1/kauf") not in d.wege()
    breit = seite.js("() => { const b = document.getElementById('setVollBox'); return b.scrollWidth > b.clientWidth; }")
    assert breit is False
    assert seite.fehler == []


def test_android_kennt_abo_von_apple(seite, heute_stand, abo_html):
    _app(seite, abo_html, heute_stand(), plattform="android", abo={"bis": _jetzt() + TAG, "store": "apple"})
    z = _einstellungen(seite)
    assert z["premium"] and not z["verwalten"] and z["voll"] == "0", z


def test_ausfall_und_offline_nehmen_nichts_weg(seite, heute_stand, abo_html):
    """Dienst weg, 503, 429, Unsinn: es bleibt, was war - bis "laeuft bis"."""
    d = _app(seite, abo_html, heute_stand(), abo={"bis": _jetzt() + TAG, "store": "google"})
    assert _einstellungen(seite)["premium"]
    for fehler in ("weg", 503, 429, 401, 500):
        d.fehler = fehler
        vorher = len(d.anfragen)
        seite.js("() => aboKontoNachsehen(true)")
        assert len(d.anfragen) > vorher and seite.js("() => premium") is True, fehler
    d.fehler = "weg"
    seite.neu_laden()
    _ruhig(seite)
    assert seite.js("() => premium") is True
    # Die Uhr laeuft weiter: nach "laeuft bis" ist auch ohne Antwort Schluss.
    seite.js("() => { const n = Date.now; Date.now = () => n() + 2 * 86400000; }")
    _wieder_da(seite)
    assert seite.js("() => [premium, kontoAboLaeuft()]") == [False, False]
    assert seite.fehler == []


def test_klares_nein_beendet_es(seite, heute_stand, abo_html):
    """Erstattet oder abgelaufen: der Dienst sagt nein, dann ist es vorbei."""
    d = _app(seite, abo_html, heute_stand(), abo={"bis": _jetzt() + TAG, "store": "google"})
    assert _einstellungen(seite)["premium"]
    d.abos.clear()
    seite.js("() => aboKontoNachsehen(true)")
    z = _einstellungen(seite)
    assert not z["premium"] and z["konto"] is None and not z["an"], z


@pytest.mark.parametrize("wert", [
    '{"uid": "anderer", "bis": %d}' % (_jetzt() + TAG), '{"uid": "%s", "bis": "morgen"}' % UID,
    '{"uid": "%s", "bis": 9e15}' % UID, "[]", "kaputt", '{"uid": "%s", "bis": 5}' % UID],
    ids=["fremd", "text", "zu-weit", "liste", "kaputt", "abgelaufen"])
def test_falscher_eintrag_zaehlt_nicht(seite, heute_stand, abo_html, wert):
    """Fremdes Konto, kaputt, zu weit in der Zukunft, abgelaufen."""
    d = _app(seite, abo_html, heute_stand(), vorher="localStorage.setItem('zmaj_abo_konto', '%s');" % wert)
    d.fehler = "weg"
    _ruhig(seite)
    assert seite.js("() => premium") is False
    assert seite.fehler == []


# ------------------------------------------------------- der eigene Store ---

@pytest.mark.parametrize("plattform,store", [("ios", "apple"), ("android", "google")])
def test_eigener_kauf_wird_gemeldet(seite, heute_stand, abo_html, plattform, store):
    d = _app(seite, abo_html, heute_stand(), plattform=plattform, aktiv=True)
    z = _einstellungen(seite)
    assert ("POST", "/v1/kauf", {"store": store, "beleg": "beleg-probe"}) in d.anfragen, d.anfragen
    assert z["premium"] and z["verwalten"] and z["voll"] == "1" and z["stand"] == _t(seite, "voll.aktiv"), z
    # Der Beleg bleibt nirgends liegen, und in der Adresse steht nichts.
    assert "beleg-probe" not in seite.js("() => JSON.stringify(localStorage)")
    assert all("?" not in w for _, w in d.wege())
    vorher = len(d.anfragen)
    for _ in range(3):
        _wieder_da(seite)
    assert len(d.anfragen) == vorher       # nicht bei jeder Rueckkehr


@pytest.mark.parametrize("fehler", ["weg", 401, 409, 422, 503])
def test_eigenes_abo_haengt_nie_am_dienst(seite, heute_stand, abo_html, fehler):
    d = _app(seite, abo_html, heute_stand(), aktiv=True)
    d.fehler = fehler
    seite.js("() => aboKontoNachsehen(true)")
    z = _einstellungen(seite)
    assert z["premium"] and z["verwalten"] and z["voll"] == "1", z
    seite.neu_laden()
    _ruhig(seite)
    assert seite.js("() => premium") is True
    assert seite.fehler == []


def test_alte_huelle_ohne_beleg(seite, heute_stand, abo_html):
    d = _app(seite, abo_html, heute_stand(), aktiv=True, beleg=False)
    z = _einstellungen(seite)
    assert z["premium"] and z["voll"] == "1" and set(d.wege()) == {("GET", "/v1/stand")}, d.anfragen


def test_eigenes_abo_endet_konto_abo_bleibt(seite, heute_stand, abo_html):
    """Hier gekuendigt, im anderen Store laeuft eins: die Vollversion bleibt."""
    d = _app(seite, abo_html, heute_stand(), aktiv=True)
    _ruhig(seite)
    d.abos[UID] = {"bis": _jetzt() + TAG, "store": "google"}
    seite.js("() => sessionStorage.removeItem('probe_aktiv')")
    z = _einstellungen(seite)
    assert z["premium"] and z["voll"] == "0" and not z["verwalten"], z
    d.abos.clear()
    seite.js("() => aboKontoNachsehen(true)")
    assert seite.js("() => premium") is False


def test_store_antwortet_nicht(seite, heute_stand, abo_html):
    """Der eigene Store schweigt (kein Play Store): das Konto zaehlt trotzdem."""
    _app(seite, abo_html, heute_stand(), plattform="android", abo={"bis": _jetzt() + TAG, "store": "apple"},
         vorher="sessionStorage.setItem('probe_stumm', '1');")
    _ruhig(seite)
    assert seite.js("() => premium") is True


# ------------------------------------------------------------ kein zweiter Kauf ---

def test_vor_dem_kaufkasten_noch_einmal_fragen(seite, heute_stand, abo_html):
    """Eben auf dem anderen Geraet gekauft, die App weiss es noch nicht: der
    Tipp auf den Schalter bringt die Vollversion, nicht den Kaufkasten."""
    d = _app(seite, abo_html, heute_stand())
    assert not _einstellungen(seite)["premium"]
    d.abos[UID] = {"bis": _jetzt() + TAG, "store": "google"}
    seite.page.click("#swVoll")
    seite.page.wait_for_function("() => premium && !aboLaeuft")
    assert not seite.js("() => document.querySelector('.nachfrage')")
    assert _einstellungen(seite)["an"]


@pytest.mark.parametrize("angemeldet", [True, False])
def test_kaufen_geht_auch_ohne_dienst(seite, heute_stand, abo_html, angemeldet):
    """Dienst weg oder gar kein Konto (Apple 5.1.1): der Kaufkasten kommt."""
    d = _app(seite, abo_html, heute_stand(), angemeldet=angemeldet)
    _einstellungen(seite)
    d.fehler = "weg"
    seite.page.click("#swVoll")
    seite.page.wait_for_selector("#aboKauf", timeout=8000)
    if not angemeldet:
        assert d.anfragen == []
    assert seite.fehler == []


def test_spaete_antwort_verhindert_den_zweiten_kauf(seite, heute_stand, abo_html):
    """Der Kaufkasten ist schon offen, dann erst sagt der Dienst ja."""
    d = _app(seite, abo_html, heute_stand())
    _einstellungen(seite)
    seite.page.click("#swVoll")
    seite.page.wait_for_selector("#aboKauf")
    d.abos[UID] = {"bis": _jetzt() + TAG, "store": "google"}
    seite.js("() => aboKontoNachsehen(true)")
    seite.page.click("#aboKauf")
    assert not seite.js("() => document.querySelector('.nachfrage')")
    assert "kaufen" not in seite.js("() => sessionStorage.getItem('probe_abo')")


def test_wiederherstellen_findet_konto_abo(seite, heute_stand, abo_html):
    d = _app(seite, abo_html, heute_stand())
    _einstellungen(seite)
    d.abos[UID] = {"bis": _jetzt() + TAG, "store": "google"}
    seite.js("() => aboWiederherstellen()")
    assert seite.js("() => premium") is True
    assert _t(seite, "voll.wiederhergestellt") in seite.js("() => document.getElementById('settingsView').innerText")


# ----------------------------------------------------- Konto wechseln, loeschen ---

def test_abmelden_nimmt_nur_das_konto_abo(seite, heute_stand, abo_html):
    d = _app(seite, abo_html, heute_stand(), abo={"bis": _jetzt() + TAG, "store": "google"})
    assert _einstellungen(seite)["premium"]
    seite.js("() => cloudAbmelden()")
    assert seite.js("() => [premium, localStorage.getItem('zmaj_abo_konto')]") == [False, None]
    vorher = len(d.anfragen)
    _wieder_da(seite)
    assert len(d.anfragen) == vorher
    assert seite.fehler == []


def test_konto_loeschen_nimmt_den_eintrag_mit(seite, heute_stand, abo_html):
    """Erst der Eintrag beim Dienst, dann Sicherung und Konto."""
    d = _app(seite, abo_html, heute_stand(), abo={"bis": _jetzt() + TAG, "store": "google"})
    _ruhig(seite)
    assert seite.js("() => cloudLoeschen(cloudAdapter(), {passwort: 'Geheim-123'})") is True
    assert UID not in d.abos and d.wege()[-1] == ("DELETE", "/v1/konto")
    assert any("accounts:delete" in p for _, p in wege(d.firebase)), wege(d.firebase)
    assert seite.js("() => [premium, cloudMerker()]") == [False, None]


def test_konto_loeschen_wenn_der_dienst_weg_ist(seite, heute_stand, abo_html):
    """Beim ersten Mal wird nichts geloescht, beim zweiten geht es ohne."""
    d = _app(seite, abo_html, heute_stand(), abo={"bis": _jetzt() + TAG, "store": "google"})
    _ruhig(seite)
    d.fehler = 503
    los = "() => cloudLoeschen(cloudAdapter(), {passwort: 'Geheim-123'})"
    assert seite.js(los) is False
    assert not any("accounts:delete" in p for _, p in wege(d.firebase))
    assert seite.js("() => !!cloudMerker()") is True
    assert seite.js(los) is True
    assert seite.fehler == []
