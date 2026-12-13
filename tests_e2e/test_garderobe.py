# -*- coding: utf-8 -*-
"""Die Garderobe im Profil und der Laden nur zum Kaufen (Design 1.6).

Ajdin am 14.12.2026: "Mach bei dem Benutzer teil auch unten eine Garderobe
die skins und Kleidung die man schon gekauft hat und beim laden kann man nur
kaufen". Hier im echten Browser:
  - die Garderobe zeigt genau, was man hat (und Blau, die Grundfarbe), das
    Getragene ist gedrueckt, Zmaj steht darueber im Aufzug;
  - ein Tipp zieht an, noch einer aus; aus jeder Gruppe nur ein Stueck;
    Blau legt die Farbe ab; gespeichert wird wie bisher unter zmaj_getragen;
  - leer: ein Satz und der Weg in den Laden, Zurueck fuehrt wieder her;
  - die Stuecke der Vollversion nur mit unlimited();
  - die Muenz-Kachel fuehrt in den Laden, Zurueck ins Profil;
  - die Kopfknoepfe liegen im Profil nicht ueber den Karten, und im Profil
    steht kein Emoji mehr.
"""
import re

ZUSTAND = """() => ({getragen: getragenRoh(), farbe: getrageneFarbe(), teile: getrageneTeile(),
                    gespeichert: localStorage.getItem('zmaj_getragen'), besitz: [...besitz], m: muenzen()})"""
KACHELN = """() => [...document.querySelectorAll('#garderobe .gstueck')]
    .map(k => [k.dataset.anziehen, k.getAttribute('aria-pressed')])"""
SPERRE_VORBEI_MS = 450


def _profil(seite, heute_stand, getragen="", **stand):
    seite.starten(stand=heute_stand(**stand))
    seite.js("""(g) => { festHeute = () => ''; setzeGetragen(g ? g.split(',') : []);
        renderLives(); drachenNeu(); showKonto(); }""", getragen)
    seite.page.wait_for_selector("#garderobe")


def _tippen(seite, stueck):
    seite.page.wait_for_timeout(SPERRE_VORBEI_MS)        # sonst zaehlt es als Doppeltipp, siehe ladenTipp()
    k = seite.page.locator('#garderobe .gstueck[data-anziehen="%s"]' % stueck)
    k.scroll_into_view_if_needed()
    k.click()


def test_zeigt_was_man_hat_und_was_man_traegt(seite, heute_stand):
    _profil(seite, heute_stand, "kappe,gruen", besitz=["kappe", "fes", "schal_bih", "gruen"], muenzen_ges=900)
    assert seite.js(KACHELN) == [["", "false"], ["gruen", "true"], ["kappe", "true"], ["fes", "false"],
                                 ["schal_bih", "false"]]
    # Ueberschriften der Gruppen wie die Reiter im Laden, nur Gruppen mit Stuecken
    assert seite.js("() => [...document.querySelectorAll('#garderobeInhalt h3')].map(h => h.textContent)") == \
        seite.js("() => ['farbe', 'kopf', 'hals'].map(g => t(GRUPPEN.find(x => x.id === g).titel))")
    # Jede Kachel mit Bild und Namen
    leer = seite.js("""() => [...document.querySelectorAll('#garderobe .gstueck')].filter(k =>
        !getComputedStyle(k.querySelector('.gbild')).backgroundImage.startsWith('url(') || !k.textContent.trim()).length""")
    assert leer == 0
    # Zmaj darueber im Aufzug, die Profilkarte mit dem gruenen Kopf
    seite.page.wait_for_function("""() => { const e = document.querySelector('#garderobeBuehne .zmaj-anim');
        return !!(e && e._anim && e._anim.isLoaded && !e._laedt); }""", timeout=30000)
    assert seite.js("() => document.querySelector('#garderobeBuehne .zmaj-anim')._stand") == \
        seite.js("() => zierratSchluessel(['kappe'], 'gruen')")
    assert seite.js("() => document.getElementById('profilBild').getAttribute('src')").endswith("haut/gruen/kopf_froh.webp")
    assert seite.fehler == []


def test_antippen_zieht_an_und_aus(seite, heute_stand):
    _profil(seite, heute_stand, besitz=["kappe", "fes", "schal_bih", "gruen", "rosa"], muenzen_ges=900)
    vorher = seite.js(ZUSTAND)
    _tippen(seite, "kappe")
    _tippen(seite, "schal_bih")
    _tippen(seite, "rosa")
    z = seite.js(ZUSTAND)
    assert sorted(z["teile"]) == ["kappe", "schal_bih"] and z["farbe"] == "rosa", z
    assert sorted(z["gespeichert"].split(",")) == ["kappe", "rosa", "schal_bih"], z
    # Aus einer Gruppe nur eins: der Fes schiebt die Kappe herunter, Gruen die Rosa
    _tippen(seite, "fes")
    _tippen(seite, "gruen")
    z = seite.js(ZUSTAND)
    assert sorted(z["teile"]) == ["fes", "schal_bih"] and z["farbe"] == "gruen", z
    # Noch einmal auf den Fes: aus. Blau: die Farbe ab.
    _tippen(seite, "fes")
    _tippen(seite, "")
    z = seite.js(ZUSTAND)
    assert z["teile"] == ["schal_bih"] and z["farbe"] == "", z
    assert dict(seite.js(KACHELN)) == {"": "true", "gruen": "false", "rosa": "false", "kappe": "false",
                                       "fes": "false", "schal_bih": "true"}
    # Anziehen kostet nichts und kauft nichts
    assert (z["m"], z["besitz"]) == (vorher["m"], vorher["besitz"])
    # Und bleibt nach dem Neustart
    seite.neu_laden()
    assert seite.js("() => [getrageneTeile(), getrageneFarbe()]") == [["schal_bih"], ""]
    assert seite.fehler == []


def test_leer_fuehrt_in_den_laden_und_zurueck(seite, heute_stand):
    _profil(seite, heute_stand, muenzen_ges=900)
    assert seite.js(KACHELN) == []
    assert seite.page.locator("#garderobe .gleer").inner_text() == seite.js("() => t('garderobe.leer')")
    seite.page.locator("#garderobeLaden").click()
    seite.page.wait_for_function("() => sichtbar('shopView')")
    seite.page.locator("#btnBack").click()
    seite.page.wait_for_function("() => sichtbar('kontoView')")
    # Die Garderobe steht wieder im Bild (ganz nach oben nur, wenn die Seite so lang ist)
    oben = seite.js("""() => { const r = document.getElementById('garderobe').getBoundingClientRect();
        return r.top >= 0 && r.top < 60 || r.top >= 0 && r.bottom <= innerHeight; }""")
    assert oben
    assert seite.fehler == []


def test_vollversion_nur_mit_unlimited(seite, heute_stand):
    voll = ["krone_gross", "monokel", "umhang", "gold", "silber", "kupfer", "galaxie", "funkeln"]
    _profil(seite, heute_stand, "gold,umhang", besitz=["kappe"])
    ids = [k[0] for k in seite.js(KACHELN)]
    assert not [i for i in ids if i in voll], ids
    assert seite.js("() => [getrageneTeile(), getrageneFarbe()]") == [[], ""]
    seite.js("() => { premium = true; showKonto(); }")
    ids = [k[0] for k in seite.js(KACHELN)]
    assert all(i in ids for i in voll), ids
    assert dict(seite.js(KACHELN))["gold"] == "true" and dict(seite.js(KACHELN))["umhang"] == "true"
    _tippen(seite, "monokel")
    assert "monokel" in seite.js("() => getrageneTeile()")
    assert seite.page.locator("#profilVoll").is_visible()
    assert seite.fehler == []


def test_laden_nur_kaufen_mit_weg_in_die_garderobe(seite, heute_stand):
    _profil(seite, heute_stand, besitz=["kappe"], muenzen_ges=2000)
    seite.js("() => { ladenReiter = 'kopf'; showLaden(); }")
    assert seite.page.locator("#ladenWaren [data-tragen]").count() == 0
    zeile = '#ladenWaren .ware[data-w="kappe"]'
    assert seite.page.locator(zeile + " .kaufmarke").inner_text().strip() == seite.js("() => t('laden.gekauft_kurz')")
    # Die Marke ist kein Knopf; der einzige Knopf der Zeile fuehrt in die Garderobe
    assert seite.js("(s) => [...document.querySelectorAll(s + ' button')].map(b => b.dataset.garderobe)", zeile) == ["kappe"]
    seite.page.locator(zeile + " button[data-garderobe]").click()
    seite.page.wait_for_function("() => sichtbar('kontoView')")
    k = seite.js("""() => { const k = document.querySelector('#garderobe .gstueck[data-anziehen="kappe"]'),
        r = k.getBoundingClientRect(); return [document.activeElement === k, r.top >= 0 && r.bottom <= innerHeight]; }""")
    assert k == [True, True], k
    # Zurueck fuehrt in den Laden, in denselben Reiter, und von dort wie vorher heim
    seite.page.locator("#btnBack").click()
    seite.page.wait_for_function("() => sichtbar('shopView')")
    assert seite.js("() => [ladenReiter, document.activeElement.dataset.garderobe]") == ["kopf", "kappe"]
    seite.page.locator("#btnBack").click()
    seite.page.wait_for_function("() => !sichtbar('shopView')")
    assert seite.fehler == []


def test_muenzen_im_profil_fuehren_in_den_laden(seite, heute_stand):
    _profil(seite, heute_stand, muenzen_ges=1234)
    assert seite.page.locator("#pzMuenzZahl").inner_text() == seite.js("() => String(muenzen())")
    seite.page.locator("#pzMuenzen").click()
    seite.page.wait_for_function("() => sichtbar('shopView')")
    seite.page.locator("#btnBack").click()
    seite.page.wait_for_function("() => sichtbar('kontoView')")
    assert seite.fehler == []



def test_muenzen_vor_der_anmeldung_lassen_zurueck_stehen(seite, heute_stand):
    """Pruefung 14.12.2026: Ist die Anmeldung faellig, zeigt showLaden() statt
    des Ladens die Anmeldung. Der Tipp auf die Muenzen setzte trotzdem
    "Zurueck ins Profil" - auf der Anmeldeseite stand dann ein falsches Zurueck."""
    _profil(seite, heute_stand, muenzen_ges=1234)
    seite.js("""() => { window.__vorher = backTarget; window.__gezeigt = 0;
        anmeldungFaellig = () => true; anmeldungZeigen = () => { window.__gezeigt++; }; }""")
    seite.page.locator("#pzMuenzen").click()
    assert seite.js("() => [sichtbar('shopView'), window.__gezeigt, backTarget === window.__vorher]") == [False, 1, True]
    assert seite.fehler == []


# Wo ein Text umbricht: das Zeichen vor jeder neuen Zeile. Erlaubt sind nur
# Leerzeichen, weiches Trennzeichen und Bindestrich - nie mitten im Wort.
BRUECHE = """(n) => { const t = n.firstChild, r = document.createRange(), aus = [];
    let oben = null;
    for(let i = 0; i < t.length; i++){
      r.setStart(t, i); r.setEnd(t, i + 1);
      const q = [...r.getClientRects()].filter(x => x.width).pop();   // am Umbruch kann es zwei Rechtecke geben
      if(!q) continue;
      const y = Math.round(q.top);
      if(oben !== null && y > oben + 2 && !' \\u00ad-'.includes(t.data[i - 1])) aus.push(t.data.slice(0, i) + '|');
      oben = y;
    }
    return aus; }"""

def test_lange_namen_und_kaufhinweis_decken_nichts_zu(seite, heute_stand):
    """Pruefung 14.12.2026: "reeksbescherming" (nl) und "rekkebeskyttelse"
    (nb) brachen in der Lernserie mitten im Wort um; der Hinweis nach dem
    Kauf deckte eine weit unten gekaufte Zeile 3 s lang halb zu."""
    for sprache in ("nl", "nb", "da", "fr"):
        seite.starten(stand=heute_stand(muenzen_ges=900, besitz=["kappe"], schutz={"anzahl": 2, "zeit": 0}),
                      sprache=sprache)
        seite.js("() => { festHeute = () => ''; showKonto(); }")
        seite.page.wait_for_selector("#serieKasten .pzname")
        seite.page.wait_for_timeout(300)
        namen = seite.js("(s) => [...document.querySelectorAll(s)].map(n => [n.textContent, (%s)(n)])" % BRUECHE,
                         "#serieKasten .pzname")
        assert not [n for n, b in namen if b], (sprache, namen)
        # "Vers la garde-robe ›": nur an Leerzeichen umbrechen, der Pfeil am letzten Wort
        seite.js("() => { ladenReiter = 'kopf'; showLaden(); }")
        verweis = seite.js("""(s) => { const k = document.querySelector(s), z = document.createRange();
            z.selectNodeContents(k.firstChild); const r = [...z.getClientRects()].pop(),
            p = k.querySelector('span').getBoundingClientRect();
            return [(%s)(k), Math.abs(r.top - p.top) < r.height && p.left >= r.right - 1]; }""" % BRUECHE,
                           '#ladenWaren .ware[data-w="kappe"] .garderobeverweis')
        assert verweis == [[], True], (sprache, verweis)
    _profil(seite, heute_stand, muenzen_ges=9000)
    ware = seite.js("""() => { ladenReiter = 'kopf'; showLaden();
        const k = [...document.querySelectorAll('#ladenWaren button[data-ware]')].pop();
        window.scrollTo(0, document.documentElement.scrollHeight); return k.dataset.ware; }""")
    seite.page.wait_for_timeout(SPERRE_VORBEI_MS)
    seite.page.locator('#ladenWaren button[data-ware="%s"]' % ware).click()
    seite.page.wait_for_selector(".kurznote")
    zu = seite.js("""(id) => { const z = document.querySelector('#ladenWaren .ware[data-w="' + id + '"]').getBoundingClientRect(),
        n = document.querySelector('.kurznote').getBoundingClientRect();
        return [z.top < innerHeight / 2, n.bottom > z.top && n.top < z.bottom]; }""", ware)
    assert zu == [False, False], zu
    assert seite.fehler == []

EMOJI = re.compile("[\U0001F300-\U0001FAFF☀-➿⭐⭕⌚-⏿]")


def test_kopfknoepfe_ueber_keiner_karte_und_kein_emoji(seite, heute_stand):
    """Auf Ajdins Fotos lagen Laden, Zmaj-Kopf und Zahnrad ueber der Karte
    "Erfolge" - die Knoepfe standen fest, die Seite rollte darunter durch."""
    _profil(seite, heute_stand, "kappe", besitz=["kappe", "fes", "trikot", "gruen"], muenzen_ges=900)
    for y in (0, 120, 400, 900):
        seite.js("(y) => window.scrollTo(0, y)", y)
        seite.page.wait_for_timeout(50)
        ueber = seite.js("""() => {
            const knoepfe = [...document.querySelectorAll('header button, header a')].filter(b => b.offsetParent)
                .map(b => b.getBoundingClientRect()).filter(r => r.bottom > 0);
            const karten = [...document.querySelectorAll('#kontoView .profilkarte, #kontoView .section, #kontoView .erfolgleiste')]
                .filter(k => k.offsetParent).map(k => k.getBoundingClientRect());
            return knoepfe.filter(b => karten.some(k => b.bottom > k.top + 1 && b.top < k.bottom - 1
                && b.right > k.left && b.left < k.right)).length; }""")
        assert ueber == 0, "bei %d px liegt ein Kopfknopf ueber einer Karte" % y
    text = seite.js("() => document.getElementById('kontoView').innerText")
    assert not EMOJI.findall(text), EMOJI.findall(text)
    assert seite.fehler == []
