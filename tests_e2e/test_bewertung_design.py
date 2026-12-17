# -*- coding: utf-8 -*-
"""Die Bewertungs-Karte nach dem Umbau auf das neue Design (17.12.2026).

Ajdin: prüfen, dass sie noch erscheint. Hier der ganze Weg wie am Handy:
Level-Test bestehen, zurück zur Karte, dann steht die Karte da - nach einer
Anzeige erst später, nach „Nein danke“ nie wieder.
"""
import datetime


def _tage(n):
    h = datetime.date.today()
    return [(h - datetime.timedelta(days=i)).isoformat() for i in range(n)]


def _test_bestehen(seite):
    seite.js("() => { CATEGORIES[0].words.forEach(w => known.add(w.id)); openLevel(0); startTest(); }")
    seite.durchspielen("tBody", "Tx")
    seite.page.wait_for_timeout(300)
    assert seite.js("() => bewertungDran") is True


def test_kommt_nach_bestandenem_test_auf_der_karte(seite, heute_stand):
    seite.starten(stand=heute_stand(tage=_tage(12)))
    _test_bestehen(seite)
    assert seite.js("() => !document.getElementById('bwJa')"), "nie auf dem Ergebnisschirm"
    seite.js("() => { anzeigeZuletzt = 0; document.getElementById('tBack').click(); }")
    seite.page.wait_for_selector("#bwJa", timeout=5000)
    # Knopf im Petrol des neuen Designs, nicht mehr im alten Blau
    assert seite.js("""() => { const p = document.createElement('i'); p.style.backgroundColor = 'var(--k-petrol)'; document.body.appendChild(p);
        const g = getComputedStyle(p).backgroundColor; p.remove(); return getComputedStyle(document.getElementById('bwJa')).backgroundColor === g; }""")
    seite.js("() => document.getElementById('bwNein').click()")
    assert seite.js("() => [!document.getElementById('bwJa'), bewertung.nein, bewertungFaellig()]") == [True, True, False]
    assert seite.fehler == []


def test_wartet_nach_einer_anzeige(seite, heute_stand):
    seite.starten(stand=heute_stand(tage=_tage(12)))
    _test_bestehen(seite)
    seite.js("() => { anzeigeZuletzt = Date.now(); document.getElementById('tBack').click(); }")
    seite.page.wait_for_timeout(1200)
    assert seite.js("() => [!document.getElementById('bwJa'), bewertungDran]") == [True, True]


def test_platzhalter_im_dunkeln_lesbar(seite, heute_stand):
    """Das Feld „Dein Feedback …“ nahm die Vorgabe des Browsers (2,6:1)."""
    seite.page.emulate_media(color_scheme="dark")
    seite.starten(stand=heute_stand())
    k = seite.js("""() => { zeigeVorschlag(); const f = document.getElementById('bwText');
      const hell = c => { const z = c.match(/[\\d.]+/g).slice(0, 3).map(v => { v /= 255; return v <= .03928 ? v/12.92 : ((v+.055)/1.055) ** 2.4; }); return .2126*z[0] + .7152*z[1] + .0722*z[2]; };
      const a = hell(getComputedStyle(f, '::placeholder').color), b = hell(getComputedStyle(f).backgroundColor);
      return (Math.max(a, b) + .05) / (Math.min(a, b) + .05); }""")
    assert k >= 4.5, k
