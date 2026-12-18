# -*- coding: utf-8 -*-
"""Aufgabenkarte auf Daumenhoehe (18.12.2026).

Ajdin zu Frage 4 (Karte und Antworten sassen oben, darunter viel Platz
frei): "versuch doch mal das dieser Kasten sich verschiebt je nach dem ob
die tastatur kommt oder nicht es sollte schon daumen hoehe sein". Seitdem
(karta.css "Daumenhoehe", start.js tastatur und bogenPlatz):
  - die Karte steht unten, ihre Unterkante 82 Punkte ueber dem Rand,
    direkt ueber Pruefen bzw. Weiter, bei jeder Aufgabe an derselben
    Stelle; der freie Platz liegt darueber,
  - ist sie hoeher als der Platz (kleines Handy, langer Satzbau), steht
    sie oben, und die Seite rollt wie bisher,
  - kommt der Bogen, gleitet sie mit ihm hoch, bis alle Antworten (mit der
    gewaehlten) bzw. das Feld ueber ihm stehen; die naechste Aufgabe steht
    wieder unten,
  - geht die Tastatur auf, rueckt sie mit hoch (Android mit adjustResize:
    die Seite wird niedriger; iOS und Android ohne: nur visualViewport),
    geht sie zu, wieder herunter.
Gemessen in Bildschirmpunkten (getBoundingClientRect), am Tablet mal GROSS.
Dass Level-Test und Einstufung genauso stehen, prueft test_layout_test.py,
die Tastatur am Feld test_tastatur_feld.py.
"""
import pytest
from conftest import Seite

UNTEN = 82          # 12 Rand + 52 Pruefen + 18 Luft (karta.css, Daumenhoehe)

HELFER = r"""
() => {
  const c0 = CATEGORIES[0];
  const w = c0.words.find(x => typable(x) && x.de.length <= 14 && x.bs.length <= 10 && x.bs.length >= 4) || c0.words[0];
  const alle = CATEGORIES.flatMap(c => c.words).filter(x => typable(x));
  const lang = alle.slice().sort((a, b) => b.de.length - a.de.length)[0];
  const luecken = SENTENCES.filter(x => x.text.indexOf('___') >= 0);
  const gap = luecken.find(x => x.kat === c0.id) || luecken[0];
  const kach = SATZBAU.slice().sort((a, b) => satzKacheln(b.bs).length - satzKacheln(a.bs).length);
  const kachKurz = SATZBAU.find(s => satzKacheln(s.bs).length === 4) || SATZBAU[0];
  let gram = null;
  for(const c of CATEGORIES){ const u = (GRAMMAR[c.id] || {}).uebungen || []; const g = u.find(x => x.optionen.length >= 3); if(g){ gram = g; break; } }
  window.__aufgabe = fall => ({
    intro: {typ: 'intro', w, neu: true},
    mc: {typ: 'mc', w, pool: c0.words},
    mcrev: {typ: 'mcrev', w, pool: c0.words},
    listen: {typ: 'listen', w, pool: c0.words},
    speak: {typ: 'speak', w},
    type: {typ: 'type', w, pool: c0.words},
    type_lang: {typ: 'type', w: lang, pool: c0.words},
    gap: {typ: 'gap', s: gap},
    kacheln: {typ: 'kacheln', s: kachKurz},
    kacheln_lang: {typ: 'kacheln', s: kach[0]},
    gram: {typ: 'gram', g: gram},
  })[fall];
  return !!(w && lang && gap && kachKurz && kach[0] && gram);
}
"""

# Eine Aufgabe als erste der Lektion (bzw. des Tests, der Einstufung)
ZEIGEN = r"""
async ([ort, fall]) => {
  const warte = ms => new Promise(r => setTimeout(r, ms));
  stilleBitte();
  const task = __aufgabe(fall);
  if(task.typ === 'speak') canSpeak = true;
  lives = {anzahl: LEBEN_MAX, zeit: 0};
  if(ort === 'lektion'){
    openLevel(0); startLesson(); await warte(50);
    Lx.queue[0] = task; Lx.i = 0; Lx.results = [];
    showLessonTask();
  } else if(ort === 'test'){
    CATEGORIES[0].words.forEach(x => known.add(x.id));
    openLevel(0); startTest(); await warte(50);
    Tx.qs[0] = task; Tx.i = 0; Tx.results = []; Tx.right = 0;
    showTestQ();
  } else {
    baueEinstufung('etwas');
    Ex.qs[0] = task; Ex.i = 0;
    einstufungStarten();
  }
  await document.fonts.ready; await warte(400);
  document.getAnimations().forEach(a => { try{ a.finish(); }catch(e){} });
  return true;
}
"""

# Antworten, richtig oder falsch, und warten, bis der Bogen steht und die
# Karte mit ihm hochgeglitten ist
ANTWORT = r"""
async ([fall, richtig]) => {
  const warte = ms => new Promise(r => setTimeout(r, ms));
  // #lBody ist in der Lektion display:contents (karta.css): ueber die Seite der Aufgabe suchen
  const sec = [...document.querySelectorAll('#lesson, #test, #einstufungView > section')].find(s => s.getClientRects().length && s.querySelector(':scope > .card'));
  const body = sec.querySelector('#lBody, #tBody, #eBody');
  const task = __aufgabe(fall);
  const q = s => body.querySelector(s);
  if(task.typ === 'type' || task.typ === 'gap'){
    q('#xIn').value = richtig ? (task.typ === 'gap' ? task.s.answer : task.w.bs).split(' / ')[0] : 'xqxqxq';
    q('#xCheck').click();
    if(!richtig){ await warte(50); const c = q('#xCheck'); if(!q('.weiterbox') && c) c.click(); }
  } else if(task.typ === 'kacheln'){
    const soll = satzKacheln(task.s.bs);
    for(const k of (richtig ? soll : soll.slice().reverse())){
      const b = [...body.querySelectorAll('#xBank .opt:not(.platz)')].find(o => o.textContent === k);
      if(b) b.click();
      await warte(30);
    }
    await warte(300); q('#xCheck').click();
  } else {
    const soll = task.typ === 'gram' ? task.g.richtig : (task.typ === 'mcrev' ? task.w.de : task.w.bs);
    const alle = [...body.querySelectorAll('.options .opt')];
    const b = richtig ? alle.find(o => o.textContent === soll) : alle.reverse().find(o => o.textContent !== soll);
    b.click();
  }
  const ende = Date.now() + 6000;
  while(!q('.weiterbox')){ if(Date.now() > ende) throw new Error('kein Weiter bei ' + fall); await warte(20); }
  await warte(900);
  document.getAnimations().forEach(a => { try{ a.finish(); }catch(e){} });
  await warte(100);
  return true;
}
"""

MESSEN = r"""
() => {
  const r = e => { if(!e || !e.getClientRects().length) return null; const b = e.getBoundingClientRect(); return {o: b.top, u: b.bottom}; };
  const sec = [...document.querySelectorAll('#lesson, #test, #einstufungView > section')].find(s => s.getClientRects().length && s.querySelector(':scope > .card'));
  const karte = sec.querySelector(':scope > .card');
  const body = karte.querySelector('#lBody, #tBody, #eBody');
  const q = s => body.querySelector(s);
  // was ueber dem Bogen stehen muss: alle Antworten (mit der gewaehlten und
  // der richtigen), sonst das Feld, die Kachelzeile oder die Blase - wie
  // bogenPlatz() in start.js
  const wahl = q('.opt.wrong, .opt.right');
  const ziel = wahl ? r(wahl.closest('.options'))
             : r(q('.kachelzeile, .type-input, .blank-input, .mic') || q('.blase'));
  const f = document.activeElement;
  return {innen: innerHeight, vv: window.visualViewport ? visualViewport.height : innerHeight, scrollY,
          scrollH: document.documentElement.scrollHeight, G: GROSS, sec: r(sec), karte: r(karte),
          bogen: r(q('.antwortfeld')), ziel, feld: r(q('#xIn')),
          blase: r(q('.blase')), fokus: !!(f && f.matches && f.matches('.type-input, .blank-input')),
          klassen: document.body.className.match(/tastatur\S*/g) || []};
}
"""


def _oeffnen(browser, basis, stand, breite, hoehe):
    ctx = browser.new_context(viewport={"width": breite, "height": hoehe}, device_scale_factor=2,
                              is_mobile=True, has_touch=True, locale="de-DE", service_workers="block")
    s = Seite(ctx.new_page(), basis)
    s.starten(stand=stand)
    s.js("() => { const v = document.getElementById('vorspann'); if(v) v.click(); }")
    assert s.js(HELFER), "keine passende Aufgabe in den Daten"
    return ctx, s


def _daumen(m):
    """Wo die Unterkante der Karte steht, wenn sie unten steht."""
    return m["innen"] - UNTEN * m["G"]


@pytest.mark.parametrize("breite, hoehe", [
    pytest.param(412, 915, id="412x915"), pytest.param(390, 844, id="390x844"),
    pytest.param(360, 800, id="360x800"), pytest.param(768, 1024, id="ipad_hoch")])
def test_karte_steht_unten_bei_jeder_aufgabe(browser, basis, heute_stand, breite, hoehe):
    """Jede Art von Aufgabe: Unterkante direkt ueber Pruefen bzw. Weiter, an
    derselben Stelle, darueber freier Platz, und nichts rollt."""
    ctx, s = _oeffnen(browser, basis, heute_stand(), breite, hoehe)
    try:
        probleme = []
        for fall in ("intro", "mc", "mcrev", "listen", "speak", "type", "gap", "gram", "kacheln"):
            s.js(ZEIGEN, ["lektion", fall])
            m = s.js(MESSEN)
            if abs(m["karte"]["u"] - _daumen(m)) > 1:
                probleme.append("%s: Unterkante %.1f statt %.1f" % (fall, m["karte"]["u"], _daumen(m)))
            if m["karte"]["o"] - m["sec"]["o"] < 20:
                probleme.append("%s: kein freier Platz ueber der Karte (%s)" % (fall, m))
            if m["scrollH"] > hoehe + 1:
                probleme.append("%s: die Seite rollt (%s)" % (fall, m["scrollH"]))
        assert probleme == [], "\n".join(probleme)
        # Level-Test und Einstufung nutzen dieselbe Regel
        for ort in ("test", "einstufung"):
            s.js(ZEIGEN, [ort, "mc"])
            m = s.js(MESSEN)
            assert abs(m["karte"]["u"] - _daumen(m)) <= 1, (ort, m)
        assert s.fehler == []
    finally:
        ctx.close()


def test_kleines_handy_karte_oben_wenn_zu_hoch(browser, basis, heute_stand):
    """320 x 568: was passt, steht unten; der lange Satzbau ist hoeher als
    der Platz und steht oben wie bisher - die Seite rollt wie vorher, nicht
    mehr."""
    ctx, s = _oeffnen(browser, basis, heute_stand(), 320, 568)
    try:
        s.js(ZEIGEN, ["lektion", "mc"])
        m = s.js(MESSEN)
        assert abs(m["karte"]["u"] - _daumen(m)) <= 1, m
        assert m["scrollH"] <= 568 + 1, m
        s.js(ZEIGEN, ["lektion", "kacheln_lang"])
        m = s.js(MESSEN)
        assert abs(m["karte"]["o"] - m["sec"]["o"]) <= 1, ("Karte nicht oben", m)
        assert m["karte"]["u"] > _daumen(m), m
        # oben steht sie unter dem Rand der Lektion wie bisher (10 Punkte)
        assert m["sec"]["o"] == pytest.approx(10, abs=1), m
        assert s.fehler == []
    finally:
        ctx.close()


@pytest.mark.parametrize("breite, hoehe", [
    pytest.param(412, 915, id="412x915"), pytest.param(360, 800, id="360x800"),
    pytest.param(320, 568, id="320x568")])
def test_bogen_deckt_die_wahl_nicht(browser, basis, heute_stand, breite, hoehe):
    """Richtig und falsch geantwortet (falsch ist der Bogen am hoechsten:
    Loesung, Erklaerung). Alle Antworten bzw. das Feld stehen ueber ihm -
    auch nach einer richtigen Antwort in der oberen Reihe die untere (lag
    in der ersten Fassung vom 18.12.2026 darunter). Wo die Luft ueber der
    Karte reicht, waechst sie nach oben und ihre Unterkante bleibt; sonst
    rollt die Seite wie bisher."""
    ctx, s = _oeffnen(browser, basis, heute_stand(), breite, hoehe)
    try:
        probleme = []
        for fall, richtig in [(f, r) for f in ("mc", "mcrev", "listen", "gram", "type", "gap", "kacheln")
                              for r in (True, False)]:
            s.js(ZEIGEN, ["lektion", fall])
            vor = s.js(MESSEN)
            s.js(ANTWORT, [fall, richtig])
            m = s.js(MESSEN)
            fall = "%s %s" % (fall, "richtig" if richtig else "falsch")
            if not m["bogen"] or not m["ziel"]:
                probleme.append("%s: kein Bogen oder nichts gewaehlt (%s)" % (fall, m))
                continue
            luft = m["bogen"]["o"] - m["ziel"]["u"]
            if luft < 6:
                probleme.append("%s: Bogen deckt die Antwort (%.1f)" % (fall, luft))
            if m["ziel"]["o"] < 0:
                probleme.append("%s: Antwort oben aus dem Bild (%s)" % (fall, m["ziel"]))
            # nur wenn sie unten stand: oben (320 x 568, Satzbau) waechst sie
            # wie bisher nach unten, wenn die Kacheln in zwei Reihen liegen
            unten = abs(vor["karte"]["u"] - _daumen(vor)) <= 1
            if unten and m["scrollY"] < 1 and abs(m["karte"]["u"] - vor["karte"]["u"]) > 1:
                probleme.append("%s: Unterkante rutscht (%.1f -> %.1f)" % (fall, vor["karte"]["u"], m["karte"]["u"]))
        assert probleme == [], "\n".join(probleme)
        assert s.fehler == []
    finally:
        ctx.close()


FOLGE = r"""
async (faelle) => {
  const warte = ms => new Promise(r => setTimeout(r, ms));
  stilleBitte();
  lives = {anzahl: LEBEN_MAX, zeit: 0};
  openLevel(0); startLesson(); await warte(50);
  Lx.queue = faelle.map(f => __aufgabe(f)); Lx.i = 0; Lx.results = []; Lx.total = Lx.queue.length;
  showLessonTask();
  await document.fonts.ready; await warte(400);
  return true;
}
"""


def test_unterkante_bleibt_von_aufgabe_zu_aufgabe(browser, basis, heute_stand):
    """Eine Lektion durchspielen, mal richtig, mal falsch: nach jedem Weiter
    steht die naechste Karte wieder unten, nichts bleibt vom Hochgleiten."""
    faelle = ["mc", "gram", "type", "mcrev", "kacheln", "listen", "gap"]
    richtig = [False, False, True, True, False, True, True]
    ctx, s = _oeffnen(browser, basis, heute_stand(), 412, 915)
    try:
        s.js(FOLGE, faelle)
        unterkanten = []
        for n, fall in enumerate(faelle):
            assert s.js("() => Lx.i") == n
            m = s.js(MESSEN)
            unterkanten.append(round(m["karte"]["u"], 1))
            s.js(ANTWORT, [fall, richtig[n]])
            if n == len(faelle) - 1:
                break
            s.page.wait_for_timeout(300)   # WEITER_NACH: erst dann horcht Weiter
            s.js("() => document.querySelector('#lBody .weiterbox .btn').click()")
            s.page.wait_for_function("(n) => Lx.i === n && !document.querySelector('#lBody .weiterbox')", arg=n + 1, timeout=8000)
            s.page.wait_for_timeout(400)
            assert s.js("() => document.querySelector('#lesson .card').style.getPropertyValue('--bogen-hoch')") == ""
        soll = 915 - UNTEN
        assert all(abs(u - soll) <= 1 for u in unterkanten), unterkanten
        assert s.fehler == []
    finally:
        ctx.close()


# Nur visualViewport wird kleiner (iOS, Android ohne adjustResize): die Seite
# bleibt so hoch, die Tastatur liegt darueber
VV = r"""
(h) => {
  const v = window.visualViewport;
  if(h) Object.defineProperty(v, 'height', {configurable: true, get: () => h});
  else delete v.height;
  v.dispatchEvent(new Event('resize'));
  return v.height;
}
"""


@pytest.mark.parametrize("art", ["adjustResize", "visualViewport"])
@pytest.mark.parametrize("fall", ["type", "gap"])
def test_karte_rueckt_mit_der_tastatur(browser, basis, heute_stand, art, fall):
    """Ajdins Handy (412 x 915, mit Tastatur 505): die Karte rueckt mit der
    Tastatur hoch und das Feld steht darueber; geht sie zu, steht die Karte
    wieder unten. Nach Pruefen mit offener Tastatur und dem Schliessen
    bleibt das Feld ueber dem Bogen (bogenPlatz misst neu)."""
    breite, hoehe, mit = 412, 915, 505
    ctx, s = _oeffnen(browser, basis, heute_stand(), breite, hoehe)

    def auf():
        if art == "adjustResize":
            # vh/svh bleiben in der WebView gross - --lh haelt die alte Hoehe
            s.js("(h) => document.getElementById('lesson').style.setProperty('--lh', h + 'px')", hoehe)
            s.page.set_viewport_size({"width": breite, "height": mit})
        else:
            s.js(VV, mit)
        s.page.wait_for_timeout(600)

    def zu():
        if art == "adjustResize":
            s.page.set_viewport_size({"width": breite, "height": hoehe})
        else:
            s.js(VV, 0)
        s.page.wait_for_timeout(700)

    try:
        s.js(ZEIGEN, ["lektion", fall])
        m = s.js(MESSEN)
        assert abs(m["karte"]["u"] - (hoehe - UNTEN)) <= 1, m
        s.js("() => document.querySelector('#lBody #xIn').focus()")
        auf()
        m = s.js(MESSEN)
        assert m["fokus"], ("Feld hat den Fokus verloren", m)
        assert m["vv"] == pytest.approx(mit, abs=1), m
        ziel = m["blase"] if fall == "gap" else m["feld"]
        assert 0 <= ziel["o"] and ziel["u"] <= mit - 10 + 0.5, ("Feld nicht ueber der Tastatur", m)
        assert m["karte"]["u"] <= mit, ("Karte nicht mitgerueckt", m)
        if m["scrollY"] < 1:
            assert abs(m["karte"]["u"] - (mit - UNTEN)) <= 1, m
        zu()
        m = s.js(MESSEN)
        assert abs(m["karte"]["u"] - (hoehe - UNTEN)) <= 1 and m["scrollY"] < 1, ("Karte nicht wieder unten", m)
        assert m["klassen"] == [], m

        # Pruefen bei offener Tastatur, dann geht sie zu
        s.js("() => document.querySelector('#lBody #xIn').focus()")
        auf()
        s.js(ANTWORT, [fall, False])
        zu()
        m = s.js(MESSEN)
        assert m["bogen"], m
        assert m["ziel"]["u"] <= m["bogen"]["o"] - 6, ("Bogen deckt das Feld nach dem Schliessen", m)
        assert m["ziel"]["o"] >= 0, m
        assert s.fehler == []
    finally:
        ctx.close()
