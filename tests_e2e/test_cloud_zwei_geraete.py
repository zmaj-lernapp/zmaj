# -*- coding: utf-8 -*-
"""Zwei Geraete, ein Konto: was beim Zusammenfuehren nicht wiederkommt und nicht
verschwindet (2.2, 24.12.2026).

Die Restfunde aus der Pruefung von 2.1 (Zahlen und Konten erfunden):
  - Das zweite Geraet verbraucht keinen Serienschutz fuer einen Tag, an dem auf
    dem ersten gelernt wurde.
  - Ein weggenommener Stern und ein geloester Fehler kommen nicht zurueck, auch
    nicht beim Neustart eines Kontos ganz ohne Lernen. Neu markiert oder wieder
    falsch gemacht, gilt das Neuere.
  - Beide Geraete ziehen dieselben drei Tagesaufgaben.
  - Verlor 2.0 den Lernstand und kam danach noch ein Wort dazu, kommt mit dem
    Update alles aus der Cloud zurueck.
  - Jeweils auch neben einem Geraet mit dem Cloud-Code von 2.0.
Firebase beantwortet firebase_attrappe.py, kein Byte verlaesst den Rechner.
"""
import datetime
import itertools
import subprocess

import pytest
from firebase_attrappe import Attrappe
from test_cloud import MISCHEN, _staende
from test_cloud_nachsehen import BEREIT, MERKER, VORN, WEG, _fertig, _im_dok, _uhr
from test_cloud_stand_weg import _beschaedigen, _menge, _mit_viel, _oeffnen
from test_cloud_verlassen import FASSUNG_20, LERNEN, WURZEL, _anmelden, _mit_20, _update, cloud_20, zweites  # noqa: F401

LERNTAG = "() => { markToday(); known.add('probe:' + today()); saveProgress(); }"
SCHUTZ = "() => ({n: schutz.anzahl, frost: frost.size, serie: streak()})"
MARKIERT = "(k) => [!!stern[k], !!topf[k]]"


def _tag(n):
    return datetime.date.today() - datetime.timedelta(days=n)


def _alte_regeln(seite):
    """Diese Seite fuehrt mit der echten Regel aus stand.js von 2.0 zusammen und
    kennt entfernt nicht: Dort liegt es unter den fremden Feldern. Gilt bis zum
    naechsten Laden."""
    try:
        roh = subprocess.run(["git", "-C", WURZEL, "show", FASSUNG_20 + ":web/js/stand.js"],
                             capture_output=True, check=True).stdout.decode("utf-8").replace("\r\n", "\n")
    except (OSError, subprocess.CalledProcessError):
        pytest.skip("2.0 ist nicht im Git-Verlauf")
    ab = roh.index("function standZusammenfuehren(")
    seite.js("""(roh) => { STAND_FELDER.delete('entfernt'); standZusammenfuehren = (0, eval)('(' + roh + ')');
        const echt = standAlsObjekt, nimm = standUebernehmen;
        standAlsObjekt = () => { const s = echt(); delete s.entfernt; return Object.assign(s, standFremd); };
        standUebernehmen = d => { nimm(d); entfernt = {stern: {}, topf: {}}; }; }""", roh[ab:roh.index("\n}\n", ab) + 2])


def _auf(seite):
    seite.page.goto(seite.basis + "/app/index.html")
    seite.page.wait_for_function(BEREIT, timeout=30000)
    seite.page.wait_for_function("() => cloudNachgesehen > 0 && !cloudLaeuft")


def _wege(seite, tag, stunde):
    """Zurueck in die App und eine halbe Stunde spaeter wieder weg."""
    _uhr(seite, tag, stunde)
    seite.js(VORN)
    _fertig(seite)
    _uhr(seite, tag, stunde, 30)
    seite.js(WEG)
    _fertig(seite)


# ------------------------------------------------------------ Serienschutz ---

@pytest.mark.parametrize("anzahl", [1, 2])
@pytest.mark.parametrize("handy_20", [False, True])
def test_zweites_geraet_verbraucht_keinen_schutz(seite, zweites, heute_stand, cloud_html, cloud_20,  # noqa: F811
                                                anzahl, handy_20):
    """Gestern am Handy gelernt, heute zuerst das Tablet auf - auch, wenn das
    Handy noch 2.0 hat."""
    handy, tablet, attrappe = zweites, seite, Attrappe()
    if handy_20:
        _mit_20(handy, cloud_20)
    zeit = 0 if anzahl == 2 else int(datetime.datetime.combine(_tag(5), datetime.time(9)).timestamp() * 1000)
    stand = heute_stand(tage=[_tag(i).isoformat() for i in range(31, 1, -1)], gewusst=["probe:alt"],
                        schutz={"anzahl": anzahl, "zeit": zeit})
    _anmelden(handy, cloud_html, attrappe, stand, uhr=(_tag(2), 18))
    _anmelden(tablet, cloud_html, attrappe, stand, uhr=(_tag(2), 19))
    _uhr(handy, _tag(1), 18)
    handy.js(LERNTAG)
    handy.js(WEG)
    _fertig(handy)
    assert _tag(1).isoformat() in _im_dok(attrappe)["tage"]
    _uhr(tablet, _tag(0), 9)
    _auf(tablet)
    soll = {"n": anzahl, "frost": 1, "serie": 31}
    assert tablet.js(SCHUTZ) == soll
    _uhr(tablet, _tag(0), 9, 30)
    tablet.js(LERNEN, "probe:tablet")
    tablet.js(WEG)
    _fertig(tablet)
    assert _im_dok(attrappe)["schutz"]["anzahl"] == anzahl
    _uhr(handy, _tag(0), 10)
    _auf(handy)
    assert handy.js(SCHUTZ) == soll
    # Hin und her wird es nicht mehr.
    for n in range(3):
        for s in (tablet, handy):
            _wege(s, _tag(0), 11 + n)
            assert s.js(SCHUTZ) == soll
    assert tablet.fehler == [] and handy.fehler == []


def test_schutz_gutschrift_haelt_gegen_die_alten_regeln(seite, zweites, heute_stand, cloud_html, cloud_20):  # noqa: F811
    """Das Handy mit 2.0 hat gestern gelernt, aber nichts hochgeladen. Es fuehrt
    als Erstes zusammen und schreibt den ausgegebenen Schutz wieder hoch."""
    handy, tablet, attrappe = zweites, seite, Attrappe()
    _mit_20(handy, cloud_20)
    zeit = int(datetime.datetime.combine(_tag(5), datetime.time(9)).timestamp() * 1000)
    stand = heute_stand(tage=[_tag(i).isoformat() for i in range(31, 1, -1)], gewusst=["probe:alt"],
                        schutz={"anzahl": 2, "zeit": zeit})
    _anmelden(handy, cloud_html, attrappe, stand, uhr=(_tag(2), 18))
    _anmelden(tablet, cloud_html, attrappe, stand, uhr=(_tag(2), 19))
    _alte_regeln(handy)
    _uhr(handy, _tag(1), 18)
    handy.js(LERNTAG)
    _uhr(tablet, _tag(0), 9)
    _auf(tablet)
    assert tablet.js(SCHUTZ)["n"] == 1
    _uhr(tablet, _tag(0), 9, 30)
    tablet.js(LERNEN, "probe:tablet")
    tablet.js(WEG)
    _fertig(tablet)
    for n in range(3):
        for s in (handy, tablet):
            _uhr(s, _tag(0), 11 + 2 * n)
            s.js(LERNEN, "probe:%d" % n)
            _wege(s, _tag(0), 12 + 2 * n)
    assert [s.js(SCHUTZ) for s in (tablet, handy)] == [{"n": 2, "frost": 1, "serie": 31}] * 2


def test_schutz_gutschrift_regeln(seite, heute_stand):
    seite.starten(stand=heute_stand())
    a, b, _ = _staende(seite)
    g, v = "2026-10-05", "2026-10-04"
    basis = dict(a, tage=["2026-10-01"], frost=[], schutz={"anzahl": 2, "zeit": 10})

    def schutz(x, y):
        m = seite.js(MISCHEN, [x, y])
        assert seite.js(MISCHEN, [y, x])["schutz"] == m["schutz"]
        for z in (x, y, m):                      # noch einmal, und nochmal: nichts dazu
            assert seite.js(MISCHEN, [m, z])["schutz"] == m["schutz"]
        return m["schutz"]

    gelernt = dict(basis, tage=["2026-10-01", g])
    gerettet = dict(basis, frost=[g], schutz={"anzahl": 1, "zeit": 99})
    assert schutz(gelernt, gerettet) == {"anzahl": 2, "zeit": 100}
    # 2.0 hat inzwischen zusammengefuehrt: gleiche Zeit, kleinere Zahl.
    assert schutz(gerettet, dict(gelernt, frost=[g], schutz={"anzahl": 1, "zeit": 99})) == {"anzahl": 2, "zeit": 100}
    # Zwei gerettet, einen davon gelernt: einer zurueck.
    assert schutz(gelernt, dict(basis, frost=[v, g], schutz={"anzahl": 0, "zeit": 99})) == {"anzahl": 1, "zeit": 100}
    # Wirklich ausgelassen: weg bleibt weg.
    assert schutz(basis, gerettet) == {"anzahl": 1, "zeit": 99}
    assert schutz(dict(basis, frost=[g]), gerettet) == {"anzahl": 1, "zeit": 99}
    # Danach auf dem zusammengefuehrten Stand richtig ausgegeben: weg bleibt weg.
    m = seite.js(MISCHEN, [gelernt, gerettet])
    assert schutz(m, dict(m, frost=[g, "2026-10-07"], schutz={"anzahl": 1, "zeit": 500})) == {"anzahl": 1, "zeit": 500}
    # Nie mehr als der Hoechstwert, und kaputte Angaben gelten nicht.
    assert schutz(gelernt, dict(gerettet, schutz={"anzahl": 2, "zeit": 99})) == {"anzahl": 2, "zeit": 100}
    assert schutz(gelernt, dict(gerettet, schutz={"anzahl": "x"})) == {"anzahl": 2, "zeit": 10}
    assert seite.fehler == []


# ------------------------------------------------------- Sterne und Fehler ---

def _markiert_auf_beiden(a, b, heute_stand, cloud_html, attrappe):
    _anmelden(a, cloud_html, attrappe, heute_stand(), uhr=(_tag(3), 8))
    k = a.js("() => 'w:' + CATEGORIES[0].words[0].id")
    a.js("""(k) => { stern[k] = {z: Date.now(), r: 0}; topf[k] = {typ: 'mc', n: 1, z: Date.now()}; saveProgress(); }""", k)
    _uhr(a, _tag(3), 9)
    a.js(WEG)
    _fertig(a)
    _anmelden(b, cloud_html, attrappe, heute_stand(), uhr=(_tag(3), 10))
    assert b.js(MARKIERT, k) == [True, True]
    return k


# Wie in der App: Tipp auf den Stern der Lernkarte, richtige Antwort.
WEGNEHMEN = """(k) => { const b = document.getElementById('lStern'); b.hidden = false; b.dataset.k = k;
    if(stern[k]) b.click();
    topfMerken({typ: 'mc', w: CATEGORIES[0].words[0]}, true); saveProgress(); return [!!stern[k], !!topf[k]]; }"""


def test_weggenommen_bleibt_weg(seite, zweites, heute_stand, cloud_html):  # noqa: F811
    a, b, attrappe = zweites, seite, Attrappe()
    k = _markiert_auf_beiden(a, b, heute_stand, cloud_html, attrappe)
    _uhr(a, _tag(2), 9)
    assert a.js(WEGNEHMEN, k) == [False, False]
    a.js(WEG)
    _fertig(a)
    for n in (2, 1, 0):
        b.js(LERNEN, "probe:b%d" % n)
        for s, stunde in ((b, 12), (a, 14)):
            _wege(s, _tag(n), stunde)
            assert s.js(MARKIERT, k) == [False, False], (n, stunde)
    # Auf b neu markiert und wieder falsch: das Neuere gilt, auf beiden.
    _uhr(b, _tag(0), 16)
    b.js("""(k) => { document.getElementById('lStern').hidden = false; document.getElementById('lStern').dataset.k = k;
                     document.getElementById('lStern').click(); topfMerken({typ: 'mc', w: CATEGORIES[0].words[0]}, false); saveProgress(); }""", k)
    b.js(WEG)
    _fertig(b)
    _wege(a, _tag(0), 17)
    assert a.js(MARKIERT, k) == [True, True]
    assert k not in _im_dok(attrappe)["entfernt"]["stern"] and a.fehler == [] and b.fehler == []


def test_weggenommen_neben_20(seite, zweites, heute_stand, cloud_html, cloud_20):  # noqa: F811
    """b hat die Regeln von 2.0: Es kennt entfernt nicht, fuehrt Sterne und
    Fehler zusammen und schreibt sie wieder hoch. In der App mit 2.2 bleiben sie
    trotzdem weg, und das Feld geht ueber 2.0 nicht verloren."""
    a, b, attrappe = zweites, seite, Attrappe()
    _mit_20(b, cloud_20)
    k = _markiert_auf_beiden(a, b, heute_stand, cloud_html, attrappe)
    _alte_regeln(b)
    _uhr(a, _tag(2), 9)
    assert a.js(WEGNEHMEN, k) == [False, False]
    a.js(WEG)
    _fertig(a)
    for n in (1, 0):
        b.js(LERNEN, "probe:b%d" % n)
        _wege(b, _tag(n), 12)
        assert b.js(MARKIERT, k) == [True, True]              # wie bisher
        d = _im_dok(attrappe)
        assert k in d["stern"] and k in d["entfernt"]["stern"] and k in d["entfernt"]["topf"]
        _wege(a, _tag(n), 14)
        assert a.js(MARKIERT, k) == [False, False], n
        assert a.js("(w) => known.has(w)", "probe:b%d" % n) is True


def test_neues_konto_stern_kommt_nach_dem_neustart_nicht_wieder(seite, heute_stand, cloud_html):
    """Fund 5: Konto ohne ein gelerntes Wort. Der leere Stand gilt beim Start als
    verloren und wird aus der Cloud geholt - der Stern bleibt trotzdem weg."""
    attrappe = Attrappe()
    _anmelden(seite, cloud_html, attrappe, heute_stand(gewusst=[], bestanden=[], gelesen=[], tage=[]))
    k = seite.js("() => 'w:' + CATEGORIES[0].words[0].id")
    seite.js("(k) => { stern[k] = {z: Date.now(), r: 0}; saveProgress(); }", k)
    assert seite.js("async () => await cloudAbgleich('abmelden')") == "gespeichert"
    attrappe.abbruch = True
    seite.js(WEGNEHMEN, k)
    seite.page.wait_for_function("(k) => !JSON.parse(localStorage.getItem('zmaj_stand')).stern[k]", arg=k)
    seite.page.goto(seite.basis + "/leer")
    attrappe.abbruch = False
    _oeffnen(seite)
    assert seite.js(MARKIERT, k) == [False, False]


def test_entfernt_regeln(seite, heute_stand):
    seite.starten(stand=heute_stand())
    a, b, _ = _staende(seite)
    a = dict(a, stern={}, topf={}, entfernt={"stern": {"w:x": 500}, "topf": {"w:x": 500}})
    for z, da in ((499, False), (500, False), (501, True)):
        c = dict(b, stern={"w:x": {"z": z, "r": 0}}, topf={"w:x": {"typ": "mc", "n": 0, "z": z}}, entfernt=None)
        for paar in ([a, c], [c, a]):
            m = seite.js(MISCHEN, paar)
            assert ("w:x" in m["stern"], "w:x" in m["topf"]) == (da, da), z
            assert m["entfernt"] == ({"stern": {}, "topf": {}} if da else a["entfernt"])
            assert seite.js(MISCHEN, [m, c])["stern"] == m["stern"] and seite.js(MISCHEN, [m, m]) == m
            for k in ("gewusst", "bestanden", "gelesen", "tage"):
                assert set(m[k]) == set(a[k]) | set(b[k])
    # Staende von vor 2.2 und Unsinn: leer, nie ein Fehler.
    for roh in (None, 5, "x", [], {"stern": 3}, {"stern": {"w:x": "y", "zz": 5, "w:z": -1}, "topf": []}):
        assert seite.js("(r) => entferntPruefen(r)", roh) == {"stern": {}, "topf": {}}
    # Eine etwas vorgehende Uhr wird gekuerzt, eine falsche gilt nicht, und je Liste bleiben die neuesten.
    assert seite.js("""() => { const j = Date.now(), e = entferntPruefen({stern: {'w:x': j + 6e5, 'w:y': j + 4e8}}).stern;
        return e['w:x'] <= Date.now() && !('w:y' in e); }""")
    # Umbenanntes zieht mit.
    assert seite.js("""() => { const alt = Object.keys(UMBENANNT).find(k => !wortNachId(k) && wortNachId(UMBENANNT[k])), neu = 'w:' + UMBENANNT[alt];
        entfernt = {stern: {['w:' + alt]: 5, [neu]: 3}, topf: {'w:gibtsnicht': 4}}; altenFortschrittUmschreiben();
        return [entfernt.stern[neu], Object.keys(entfernt.stern).length, entfernt.topf]; }""") == [5, 1, {"w:gibtsnicht": 4}]
    assert seite.js("""() => { const s = {}; for(let i = 1; i <= 400; i++) s['w:' + i] = i;
        const l = Object.keys(entferntPruefen({stern: s}).stern); return [l.length, l[0], l[l.length - 1]]; }""") == [300, "w:400", "w:101"]
    # Einmal durch den Geraetespeicher und die Sicherungsdatei.
    assert seite.js("""() => { standUebernehmen({entfernt: {stern: {'w:x': 7}, topf: {}}});
        return [standAlsObjekt().entfernt, sicherungPlausibel(standAlsObjekt()).entfernt]; }""") == [{"stern": {"w:x": 7}, "topf": {}}] * 2
    assert seite.fehler == []


# ----------------------------------------------------------- Tagesaufgaben ---

ZIELE = "() => questsHeute().map(q => [q.id, q.ziel])"


def test_beide_ziehen_dieselben_tagesaufgaben(seite, zweites, heute_stand, cloud_html):  # noqa: F811
    a, b, attrappe = zweites, seite, Attrappe()
    tage = {s: [] for s in "ab"}
    for name, s in (("a", a), ("b", b)):
        s.page.goto(s.basis + "/leer")
        _anmelden(s, cloud_html, attrappe, heute_stand(), uhr=(_tag(6), 8))
        s.js("(id) => { localStorage.setItem('zmaj_id', id); localStorage.removeItem('zmaj_ziele'); }", "geraet-" + name)
        heute = s.js(ZIELE)
        # Am Tag der Anmeldung wechseln sie nicht: noch die des Geraets.
        assert heute == s.js("""() => { const m = localStorage.getItem('zmaj_cloud'); localStorage.removeItem('zmaj_cloud');
            const q = questsHeute().map(q => [q.id, q.ziel]); localStorage.setItem('zmaj_cloud', m); return q; }""")
        for n in range(5, -1, -1):
            _uhr(s, _tag(n), 9)
            tage[name].append(s.js(ZIELE))
    assert tage["a"] == tage["b"] and all(len(t) == 3 for t in tage["a"])
    assert any(x != y for x, y in itertools.pairwise(tage["a"]))          # und jeden Tag neue
    # Auf a geschafft: Die Muenzen kommen auf b mit, und dort steht dasselbe.
    a.js("() => { questsHeute().forEach(q => zaehle(q.id, q.ziel)); saveProgress(); }")
    _uhr(a, _tag(0), 10)
    a.js(WEG)
    _fertig(a)
    _uhr(b, _tag(0), 11)
    b.js(VORN)
    _fertig(b)
    assert b.js("() => [muenzenGes, questsHeute().every(questFertig)]") == [30, True]
    assert "zmaj_ziele" not in str(_im_dok(attrappe)) and a.fehler == [] and b.fehler == []
    # Mit dem Konto geht auch die Zahl daraus.
    assert b.js("""async () => [!!localStorage.getItem('zmaj_ziele'), await cloudLoeschen({loeschen: async () => true}),
        localStorage.getItem('zmaj_ziele')]""") == [True, True, None]


def test_ohne_konto_zieht_weiter_das_geraet(seite, heute_stand):
    seite.starten(stand=heute_stand())
    assert seite.js("() => [questSaat(today()) === geraetId(), localStorage.getItem('zmaj_ziele')]") == [True, None]


# ------------------------------------------------- 2.0 verlor den Lernstand ---

def test_20_verlor_den_stand_und_lernte_ein_wort(seite, heute_stand, cloud_html, cloud_20):  # noqa: F811
    """Fund 6: Der Stand ist nicht mehr leer, nur fast."""
    attrappe = Attrappe()
    soll = _mit_viel(seite, cloud_html, attrappe, heute_stand)
    _beschaedigen(seite, "fehlt")
    seite.js("() => { const m = JSON.parse(localStorage.getItem('zmaj_cloud')); delete m.v22; localStorage.setItem('zmaj_cloud', JSON.stringify(m)); }")
    _mit_20(seite, cloud_20)
    attrappe.abbruch = True
    _oeffnen(seite, abgleich=False)
    seite.js(LERNEN, "probe:danach")
    seite.js(WEG)
    _fertig(seite)
    _update(seite, cloud_20)
    attrappe.abbruch = False
    _oeffnen(seite)
    seite.js(WEG)
    _fertig(seite)
    soll = dict(soll, woerter=soll["woerter"] + 1)
    assert _menge(attrappe) == soll and seite.js("() => known.size") == soll["woerter"]
    assert seite.fehler == []


@pytest.mark.parametrize("geaendert", [False, True])
def test_update_liest_hoechstens_einmal_nach(seite, heute_stand, cloud_html, geaendert):
    """Ein gesunder Stand: Ohne Neues wird nichts gelesen, mit Neuem einmal, und
    das eigene Neue samt Serienschutz bleibt."""
    attrappe = Attrappe()
    _mit_viel(seite, cloud_html, attrappe, heute_stand)
    vorher = len(attrappe.masken)
    # So sah es 2.1 aus: kein v22, und der Fingerabdruck ohne das neue Feld.
    seite.js("""(neu) => { if(neu){ known.add('probe:neu'); schutz = {anzahl: 0, zeit: Date.now()}; saveProgress(); }
        const s = standAlsObjekt(); delete s.entfernt; const m = cloudMerker();
        if(!neu) m.fp = cloudFingerabdruck(s); delete m.v22; localStorage.setItem('zmaj_cloud', JSON.stringify(m)); }""", geaendert)
    seite.page.goto(seite.basis + "/leer")
    seite.page.goto(seite.basis + "/app/index.html")
    seite.page.wait_for_function(BEREIT, timeout=30000)
    seite.page.wait_for_function("() => cloudNachgesehen > 0 && !cloudLaeuft")
    m = seite.js(MERKER)
    assert m["v22"] == 1 and m["rev"] == attrappe.dok["rev"]["stringValue"]
    # Eine Leseanfrage ohne Maske holt den ganzen Stand.
    assert [x for x in attrappe.masken[vorher:] if x is None] == ([None] if geaendert else [])
    if geaendert:
        assert seite.js("() => [known.has('probe:neu'), schutz.anzahl]") == [True, 0]
    masken = len(attrappe.masken)
    _oeffnen(seite)
    assert None not in attrappe.masken[masken:]
    assert seite.fehler == []
