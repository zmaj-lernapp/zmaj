# -*- coding: utf-8 -*-
"""Die Linkseite links.html im echten Browser (31.10.2026).

Gebaut von seite_bauen.py in einen Probeordner, ausgeliefert vom
Dateiserver der Suite, im Handyformat (360 x 640). Google Play beantwortet
der Test selbst (page.route) - kein Byte verlaesst den Rechner.

Geprueft wird:
  - ?von=tiktok, ?von=instagram, ?von=youtube: Alle acht Knoepfe zeigen auf
    den Play-Link mit genau diesem Kanal (Form wie tests/test_linkseite.py),
    ohne ?von= und bei einem unbekannten Wert auf "linkseite" (bis
    12.11.2026 "web"). Ein Tipp auf den Knopf fuehrt wirklich dorthin.
  - Ohne JavaScript: englischer Text, der Link fuer "linkseite", keine
    Sprachknoepfe (ohne Skript taeten sie nichts).
  - Die Sprache des Browsers gilt, eine fehlende wird Englisch, Norwegisch
    ("no") wird bokmaal.
  - Nichts in localStorage, keine Cookies, keine Anfrage an fremde Server,
    keine Fehler in der Konsole (auch keine Verstoesse gegen die
    Content-Security-Policy).
  - Im Handyformat steht der Knopf ohne Scrollen da, und die Seite ist nicht
    breiter als der Bildschirm - hell wie dunkel eingestellt.
  - Seit dem Umbau am selben Abend (Ajdin: "playstore insta tiktok und yt
    grosse buttons und datenschutz usw sehr kleine buttons"): Bei 390 x 844
    stehen Googles Abzeichen in der Sprache der Seite und drei gleich breite
    Knoepfe (Instagram, TikTok, YouTube) ohne Scrollen da. Kontakt,
    Impressum, Datenschutz und Nutzungsbedingungen sind klein, aber
    mindestens 13 px und 24 px hoch. Die Sprache ist die erste aus der Liste
    des Handys, die es auf der Seite gibt.
  - Seit 01.11.2026 (Ajdin: "nur das google play button ist zu gross"): Das
    Abzeichen steht mittig ueber den Knoepfen, sichtbar 56 bis 64 px hoch
    und damit etwa so hoch wie sie, mit dem Freiraum, den Google verlangt
    (ein Viertel der Hoehe ringsum), und vom Abzeichen ist nichts
    abgeschnitten.
  - Seit 20.11.2026 die Fassung mit App Store (APP_STORE_LIVE): Auf dem
    iPhone und iPad steht Apples Abzeichen vorn, auf Android nur Googles
    (Apple will sein Abzeichen in jeder Reihe zuerst), am Rechner und ohne
    Skript beide mit Apple zuerst. Beide tragen den Kanal
    (ct= bei Apple), beide mit dem verlangten Freiraum, und der App Store
    beantwortet der Test ebenfalls selbst.
"""
import functools
import http.server
import json
import re
import threading

import pytest
from conftest import Dateiserver

playwright = pytest.importorskip("playwright.sync_api")

PLAY = re.compile(r"^https://play\.google\.com/")
APPLE = re.compile(r"^https://apps\.apple\.com/")


def _links_server(tmp_path_factory, app_store):
    """Die Seiten wie online: mit Formular (erfundener Zugang), auf Wunsch
    in der Fassung mit App Store."""
    import huelle
    import seite_bauen
    import sprachen

    ordner = tmp_path_factory.mktemp("linkseite")
    privat = ordner / "huelle"
    privat.mkdir()
    (privat / "cloud_zugang.json").write_text(
        json.dumps({"projekt": "zmaj-probe", "schluessel": "AIza" + "Probe" * 7}), encoding="utf-8")
    ziel = ordner / "seite"
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(seite_bauen, "ZIEL", str(ziel))
        mp.setattr(seite_bauen, "APP_STORE_ZIEL", str(ziel))
        mp.setattr(huelle, "ordner", lambda *a, **k: str(privat))
        mp.setattr(sprachen, "KONTAKT_FORMULAR", True)
        mp.setattr(sprachen, "KONTAKT_STAND", "31.10.2026")
        seite_bauen.main(app_store)
    assert (ziel / "links.html").exists()

    class Leise(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *args):
            pass

    srv = Dateiserver(("127.0.0.1", 0), functools.partial(Leise, directory=str(ziel)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        yield "http://127.0.0.1:%d" % srv.server_address[1]
    finally:
        srv.shutdown()
        srv.server_close()


@pytest.fixture(scope="module")
def links_basis(tmp_path_factory):
    yield from _links_server(tmp_path_factory, False)


@pytest.fixture(scope="module")
def links_basis_appstore(tmp_path_factory):
    yield from _links_server(tmp_path_factory, True)


class Linkseite:
    def __init__(self, browser, basis, locale="en-US", skript=True, farben="dark",
                 groesse=(360, 640), sprachen=None, ua=None, touch=None):
        weiter = {"user_agent": ua} if ua else {}
        self.ctx = browser.new_context(viewport={"width": groesse[0], "height": groesse[1]}, locale=locale,
                                       java_script_enabled=skript, color_scheme=farben,
                                       service_workers="block", **weiter)
        self.page = self.ctx.new_page()
        if sprachen is not None:
            # Die Sprachliste des Handys, wie navigator.languages sie meldet.
            self.page.add_init_script("Object.defineProperty(navigator, 'languages', {get: () => %s});"
                                      % json.dumps(sprachen))
        if touch is not None:
            # Wie viele Finger der Bildschirm meldet (iPad im Mac-Gewand).
            self.page.add_init_script("Object.defineProperty(navigator, 'maxTouchPoints', {get: () => %d});"
                                      % touch)
        self.basis = basis
        self.fehler, self.konsole, self.fremd, self.play, self.apple = [], [], [], [], []
        self.page.on("pageerror", lambda e: self.fehler.append(str(e)))
        self.page.on("console", lambda m: self.konsole.append(m.text) if m.type == "error" else None)
        self.page.on("request", lambda r: None if r.url.startswith(basis) or PLAY.match(r.url)
                     or APPLE.match(r.url) else self.fremd.append(r.url))
        self.page.route(PLAY, self._play)
        self.page.route(APPLE, self._apple)

    def _play(self, route, request):
        self.play.append(request.url)
        route.fulfill(status=200, content_type="text/html", body="<!doctype html><title>Play</title>")

    def _apple(self, route, request):
        self.apple.append(request.url)
        route.fulfill(status=200, content_type="text/html", body="<!doctype html><title>App Store</title>")

    def oeffnen(self, von=None):
        self.page.goto(self.basis + "/links.html" + ("?von=" + von if von is not None else ""))

    def knoepfe(self):
        return self.page.eval_on_selector_all("a.play", "l => l.map(a => a.href)")

    def sichtbar(self):
        return self.page.eval_on_selector_all(
            "section[data-sprache]", "l => l.filter(s => !s.hidden).map(s => s.dataset.sprache)")

    def sauber(self):
        assert self.fehler == [], self.fehler
        assert self.konsole == [], self.konsole
        assert self.fremd == [], self.fremd

    def zu(self):
        self.ctx.close()


@pytest.fixture
def linkseite(browser, links_basis):
    seiten = []

    def oeffnen(**k):
        s = Linkseite(browser, links_basis, **k)
        seiten.append(s)
        return s
    yield oeffnen
    for s in seiten:
        s.zu()


@pytest.mark.parametrize("von,quelle", [("tiktok", "tiktok"), ("instagram", "instagram"),
                                        ("youtube", "youtube"), ("TikTok", "tiktok"),
                                        (None, "linkseite"), ("", "linkseite"), ("facebook", "linkseite"),
                                        ("tiktok2", "linkseite"), ("web", "linkseite"),
                                        ("linkseite", "linkseite"),
                                        ("instagram%26utm_medium%3Dx", "linkseite")])
def test_kanal_aus_von(linkseite, von, quelle):
    import seite_bauen
    s = linkseite()
    s.oeffnen(von)
    assert s.knoepfe() == [seite_bauen.play_link(quelle)] * 8
    # Woertlich, wie Ajdin den Link bekommen hat (12.11.2026).
    assert s.knoepfe()[0].endswith("&referrer=utm_source%%3D%s%%26utm_medium%%3Dbio" % quelle)
    assert s.sichtbar() == ["en"]
    s.sauber()


def test_tipp_fuehrt_zu_google_play(linkseite):
    import seite_bauen
    s = linkseite()
    s.oeffnen("tiktok")
    s.page.click('section[data-sprache="en"] a.play')
    s.page.wait_for_url(PLAY)
    assert s.play == [seite_bauen.play_link("tiktok")]
    assert s.page.url == seite_bauen.play_link("tiktok")


def test_ohne_javascript(linkseite):
    import seite_bauen
    s = linkseite(skript=False, locale="de-DE")
    s.oeffnen("instagram")
    assert s.knoepfe() == [seite_bauen.play_link("linkseite")] * 8
    assert s.page.is_visible('section[data-sprache="en"] a.play')
    assert not s.page.is_visible('section[data-sprache="de"]')
    assert not s.page.is_visible(".sprachen")
    assert s.page.is_visible('[data-fuss="en"] a[href="impressum.html"]')
    assert s.page.eval_on_selector('section[data-sprache="en"] a.play img',
                                   "i => i.complete && i.naturalWidth") == 646
    s.page.click('section[data-sprache="en"] a.play')
    s.page.wait_for_url(PLAY)
    assert s.play == [seite_bauen.play_link("linkseite")]


@pytest.mark.parametrize("locale,soll", [("de-DE", "de"), ("tr-TR", "tr"), ("hr-HR", "en"),
                                         ("no-NO", "nb"), ("fr-FR", "fr")])
def test_sprache_des_browsers(linkseite, locale, soll):
    s = linkseite(locale=locale)
    s.oeffnen("youtube")
    assert s.sichtbar() == [soll]
    assert s.page.evaluate("document.documentElement.lang") == soll
    assert s.page.is_visible('[data-fuss="%s"]' % soll)
    assert s.page.is_visible(".sprachen")
    s.page.click('.sprachen button[data-sprache="sv"]')
    assert s.sichtbar() == ["sv"]
    s.sauber()


@pytest.mark.parametrize("farben", ["light", "dark"])
def test_handyformat_ohne_speicher(linkseite, farben):
    s = linkseite(farben=farben)
    s.oeffnen("tiktok")
    knopf = s.page.locator('section[data-sprache="en"] a.play').bounding_box()
    assert knopf["y"] >= 0 and knopf["y"] + knopf["height"] <= 640, knopf
    # Nicht mehr so breit wie der Bildschirm (01.11.2026), aber gut treffbar.
    assert 56 <= knopf["height"] <= 64 and knopf["width"] >= 180, knopf
    assert s.page.evaluate("document.documentElement.scrollWidth") <= 360
    # Dunkel wie alle Seiten, auch wenn das Handy hell eingestellt ist.
    hinten = s.page.evaluate("getComputedStyle(document.body).backgroundColor")
    assert hinten == "rgb(11, 21, 51)", hinten
    assert s.page.evaluate("localStorage.length") == 0
    assert s.page.evaluate("document.cookie") == ""
    assert s.ctx.cookies() == []
    s.sauber()


@pytest.mark.parametrize("liste,soll", [(["bs-BA", "tr-TR", "en-US"], "tr"), (["hr-HR", "de-AT"], "de"),
                                        (["nn-NO"], "nb"), (["hr-HR", "sr-RS"], "en"), ([], "en")])
def test_erste_passende_sprache_des_handys(linkseite, liste, soll):
    """Nicht nur die erste Sprache zaehlt: Wer Bosnisch und Tuerkisch
    eingestellt hat, bekommt Tuerkisch statt Englisch."""
    s = linkseite(locale=(liste or ["en-US"])[0], sprachen=liste)
    s.oeffnen("tiktok")
    assert s.sichtbar() == [soll]
    assert s.page.is_visible('[data-fuss="%s"]' % soll)
    s.sauber()


@pytest.mark.parametrize("locale,code", [("de-DE", "de"), ("en-US", "en"), ("tr-TR", "tr")])
def test_vier_grosse_knoepfe(linkseite, locale, code):
    import seite_bauen
    import sprachen
    s = linkseite(locale=locale, groesse=(390, 844))
    s.oeffnen("instagram")
    assert s.sichtbar() == [code]
    m = s.page.evaluate("""() => {
      const box = e => { const r = e.getBoundingClientRect(); return {x: r.x, y: r.y, b: r.width, h: r.height}; };
      const play = document.querySelector('section:not([hidden]) a.play');
      const bild = play.querySelector('img');
      return {play: box(play), img: box(bild), bio: box(document.querySelector('section:not([hidden]) .bio')),
              src: bild.getAttribute('src'), breit: bild.naturalWidth, fertig: bild.complete,
              profile: [...document.querySelectorAll('.profile a')].map(a => Object.assign(box(a), {href: a.href})),
              klein: [...document.querySelectorAll('footer [data-fuss]:not([hidden]) a')].map(a => Object.assign(box(a),
                     {schrift: parseFloat(getComputedStyle(a).fontSize), text: a.textContent}))};
    }""")
    # Googles Abzeichen in der Sprache der Seite, geladen.
    assert m["src"] == "google-play-%s.png" % code and m["fertig"] and m["breit"] == 646, m
    # Das sichtbare Abzeichen in der Datei (646 x 250): das englische mit
    # 41 px durchsichtigem Rand ringsum, die uebrigen nur oben und unten
    # 29 px. a.play ist genau so gross - nichts vom Abzeichen abgeschnitten.
    play, img = m["play"], m["img"]
    seite, oben = (41 / 646, 41 / 250) if code in seite_bauen.ABZEICHEN_MIT_RAND else (0, 29 / 250)
    abz = {"x": img["x"] + img["b"] * seite, "y": img["y"] + img["h"] * oben,
           "b": img["b"] * (1 - 2 * seite), "h": img["h"] * (1 - 2 * oben)}
    for k in ("x", "y", "b", "h"):
        assert abs(abz[k] - play[k]) < 0.5, (k, abz, play)
    # Ajdin am 01.11.2026: "nur das google play button ist zu gross" -
    # etwa so hoch wie die Knoepfe darunter, mittig, mit Googles Freiraum
    # (ein Viertel der Hoehe ringsum).
    assert 56 <= play["h"] <= 64, play
    frei = play["h"] / 4
    assert play["y"] - (m["bio"]["y"] + m["bio"]["h"]) >= frei, (m["bio"], play)
    assert m["profile"][0]["y"] - (play["y"] + play["h"]) >= frei, (play, m["profile"][0])
    assert play["x"] >= frei and play["x"] + play["b"] <= 390 - frei, play
    # Darunter Instagram, TikTok, YouTube, gleich breit, das Abzeichen
    # mittig darueber, alle vier ohne Scrollen sichtbar.
    adressen = dict(seite_bauen.SOZIAL)
    assert [p["href"] for p in m["profile"]] == [adressen[n] for n in ("Instagram", "TikTok", "YouTube")]
    for p in m["profile"]:
        assert abs(p["b"] - m["profile"][0]["b"]) < 1 and p["b"] >= 300, p
        assert abs((p["x"] + p["b"] / 2) - (play["x"] + play["b"] / 2)) < 1, (p, play)
        assert p["h"] >= 60 and p["y"] + p["h"] <= 844, p
        assert abs(p["h"] - play["h"]) <= 12, (p, play)
    # Klein, aber lesbar und treffbar.
    assert [a["text"] for a in m["klein"]][1] == sprachen.texte(code)["set.impressum"]
    assert len(m["klein"]) == 4
    for a in m["klein"]:
        assert a["schrift"] >= 13 and a["h"] >= 24, a
        assert a["y"] > m["profile"][-1]["y"], a
    assert s.page.evaluate("document.documentElement.scrollWidth") <= 390
    s.sauber()


# Die Fassung mit App Store (20.11.2026). Kennungen wie auf echten Geraeten.
IPHONE = ("Mozilla/5.0 (iPhone; CPU iPhone OS 18_1 like Mac OS X) AppleWebKit/605.1.15 "
          "(KHTML, like Gecko) Version/18.1 Mobile/15E148 Safari/604.1")
IPAD = ("Mozilla/5.0 (iPad; CPU OS 17_6 like Mac OS X) AppleWebKit/605.1.15 "
        "(KHTML, like Gecko) Version/17.6 Mobile/15E148 Safari/604.1")
MAC = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 "
       "(KHTML, like Gecko) Version/18.1 Safari/605.1.15")
ANDROID = ("Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 "
           "(KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36")
WINDOWS = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
           "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")


@pytest.fixture
def linkseite_appstore(browser, links_basis_appstore):
    seiten = []

    def oeffnen(**k):
        s = Linkseite(browser, links_basis_appstore, **k)
        seiten.append(s)
        return s
    yield oeffnen
    for s in seiten:
        s.zu()


def _reihe(s):
    """Die Abzeichen der sichtbaren Abteilung in der Reihenfolge auf dem
    Bildschirm, mit Link, Groesse und ob das Bild geladen ist. Die Bilder
    der anfangs versteckten Sprachen laedt der Browser erst beim Zeigen
    (loading="lazy") - darauf wird gewartet."""
    # Selbst abgefragt: wait_for_function mit Text braucht eval, und das
    # verbietet die Content-Security-Policy der Seite.
    for _ in range(100):
        if s.page.evaluate("() => [...document.querySelectorAll('section:not([hidden]) .stores img')]"
                           ".every(i => i.complete && i.naturalWidth > 0)"):
            break
        s.page.wait_for_timeout(50)
    return s.page.evaluate("""() => [...document.querySelectorAll('section:not([hidden]) .stores > a')].map(a => {
      const r = a.getBoundingClientRect(), i = a.querySelector('img');
      return {art: a.className, href: a.href, x: r.x, y: r.y, b: r.width, h: r.height,
              src: i.getAttribute('src'), geladen: i.complete && i.naturalWidth > 0};
    }).sort((p, q) => p.y - q.y)""")


@pytest.mark.parametrize("name,ua,touch,erst", [
    ("iphone", IPHONE, None, "appstore"), ("ipad", IPAD, None, "appstore"),
    ("ipad-als-mac", MAC, 5, "appstore"), ("android", ANDROID, None, "play"),
    ("mac", MAC, 0, "appstore"), ("windows", WINDOWS, None, "appstore")])
def test_app_store_reihenfolge_nach_geraet(linkseite_appstore, name, ua, touch, erst):
    import seite_bauen
    s = linkseite_appstore(ua=ua, touch=touch, locale="de-DE")
    s.oeffnen("tiktok")
    assert s.sichtbar() == ["de"]
    reihe = _reihe(s)
    # Auf Android Google Play allein: Apple verlangt sein Abzeichen zuerst,
    # sobald mehrere dastehen.
    assert [a["art"] for a in reihe] == (["appstore", "play"] if erst == "appstore" else ["play"]), name
    links = {a["art"]: a["href"] for a in reihe}
    if erst == "appstore":
        assert links["appstore"] == seite_bauen.app_store_link("tiktok") == \
            "https://apps.apple.com/app/id6834527008?ct=tiktok"
    else:
        assert s.page.locator("a.appstore").count() == 0
    assert links["play"] == seite_bauen.play_link("tiktok")
    # In jeder Sprache dieselbe Reihenfolge und derselbe Kanal.
    alle = s.page.evaluate("""() => [...document.querySelectorAll('.stores')].map(d =>
      [...d.children].map(a => a.className + ' ' + a.href))""")
    assert len(alle) == 8
    for st in alle:
        assert [x.split()[0] for x in st] == [a["art"] for a in reihe]
        assert all(x.endswith("tiktok") or x.endswith("tiktok%26utm_medium%3Dbio") for x in st), st
    s.sauber()


@pytest.mark.parametrize("ua", [IPHONE, WINDOWS])
def test_app_store_im_handyformat(linkseite_appstore, ua):
    """Beide Abzeichen geladen, gleich hoch (das tuerkische etwas flacher,
    nie breiter als Googles), Apples mindestens 40 px, ein Viertel der
    Hoehe Freiraum zwischen ihnen und ringsum, nichts breiter als der
    Bildschirm, und ein Tipp fuehrt in den Store."""
    import seite_bauen
    for locale, code in (("en-US", "en"), ("tr-TR", "tr"), ("fr-FR", "fr")):
        s = linkseite_appstore(ua=ua, locale=locale, groesse=(360, 740))
        s.oeffnen("instagram")
        assert s.sichtbar() == [code]
        reihe = _reihe(s)
        assert all(a["geladen"] for a in reihe), reihe
        apple = next(a for a in reihe if a["art"] == "appstore")
        play = next(a for a in reihe if a["art"] == "play")
        assert apple["src"] == "app-store-%s.svg" % code
        breite, hoehe = seite_bauen.apple_abzeichen(code)
        assert abs(apple["h"] - hoehe) < 1.5 and abs(apple["b"] - breite) < 1, apple
        assert 40 <= apple["h"] <= play["h"] + 0.5 and apple["b"] <= play["b"] + 0.5, (apple, play)
        oben, unten = reihe
        assert unten["y"] - (oben["y"] + oben["h"]) >= max(apple["h"], play["h"]) / 4, reihe
        for a in reihe:
            assert a["x"] >= a["h"] / 4 and a["x"] + a["b"] <= 360 - a["h"] / 4, a
            assert a["y"] + a["h"] <= 740, a
        assert s.page.evaluate("document.documentElement.scrollWidth") <= 360
        s.sauber()
    s.page.click("section:not([hidden]) a.appstore")
    s.page.wait_for_url(APPLE)
    assert s.apple == [seite_bauen.app_store_link("instagram")]


def test_app_store_ohne_javascript(linkseite_appstore):
    import seite_bauen
    s = linkseite_appstore(skript=False, ua=ANDROID, locale="de-DE")
    s.oeffnen("youtube")
    reihe = _reihe(s)
    assert s.sichtbar() == ["en"]
    assert [a["art"] for a in reihe] == ["appstore", "play"]
    assert [a["href"] for a in reihe] == [seite_bauen.app_store_link("linkseite"), seite_bauen.play_link("linkseite")]
    assert all(a["geladen"] for a in reihe)
    assert s.page.is_visible('[data-fuss="en"] .zeichen')
    s.sauber()


def test_app_store_startseite_unveraendert(linkseite_appstore):
    """index.html hat keinen Store-Knopf; sie oeffnet sich in der Fassung
    mit App Store ohne Fehler, wie bisher."""
    s = linkseite_appstore(ua=IPHONE)
    s.page.goto(s.basis + "/index.html")
    assert s.page.locator("a.appstore, a.play, .stores").count() == 0
    assert s.page.evaluate("document.documentElement.scrollWidth") <= 360
    s.sauber()


def test_android_im_handyformat(linkseite_appstore):
    """Android: nur Googles Abzeichen, und ein Tipp fuehrt zu Google Play
    mit dem Kanal."""
    import seite_bauen
    s = linkseite_appstore(ua=ANDROID, locale="de-DE", groesse=(360, 740))
    s.oeffnen("instagram")
    reihe = _reihe(s)
    assert [a["art"] for a in reihe] == ["play"] and reihe[0]["geladen"]
    assert reihe[0]["y"] + reihe[0]["h"] <= 740
    assert s.page.evaluate("document.documentElement.scrollWidth") <= 360
    s.sauber()
    s.page.click("section:not([hidden]) a.play")
    s.page.wait_for_url(PLAY)
    assert s.play == [seite_bauen.play_link("instagram")] and s.apple == []
