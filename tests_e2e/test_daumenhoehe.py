# -*- coding: utf-8 -*-
"""Aufgabenkarte oben, wie in 1.5 (19.12.2026).

Vorgeschichte: vom 18.12.2026 an (afe8381) stand die Karte unten auf
Daumenhoehe, ihre Unterkante 82 Punkte ueber dem Rand (Ajdin zu Frage 4:
"versuch doch mal das dieser Kasten sich verschiebt je nach dem ob die
tastatur kommt oder nicht es sollte schon daumen hoehe sein"). Seine Fotos
zu v16k am 19.12.2026: darueber lag oft die halbe Seite leer, und der Bogen
deckte die Uebersetzung im Lueckensatz und den Wortvorrat im Satzbau.
Ajdin: "bitte mach den Kasten weiter oben das ist zu niedrig am meisten bei
den neuen Wörtern ... mach zmaj größer", und auf die Frage, ob die Antworten
dann nicht mehr ganz unten auf Daumenhoehe stehen: "mit die nicht ganz unten
sondern so mittig vom handy da kommt man ohne probleme noch mit dem daumen
hin nimm ein beispiel bei duolingo".

Bis zum Mittag (karta.css "Oben, Antworten in der Mitte", start.js zmajGroesse,
bogenPlatz und tastatur):
  - die Karte steht oben, hoechstens OBEN Punkte unter dem Rand,
  - Zmaj waechst in den freien Platz (hoechstens 1,8-mal), bis die Antworten
    bei rund 44 % der Hoehe beginnen. Auf Ajdins Handy (411 x 914) liegen sie
    zwischen 35 und 60 %, und Zmaj ist deutlich groesser als vorher
    (damals 110 bis 150) - nie so gross, dass Pruefen oder Weiter etwas deckt,
  - kommt der Bogen, steht alles, was die Karte zeigt, ueber ihm: Zmaj gibt
    Platz ab, notfalls rollt die Seite (kleines Handy),
  - geht die Tastatur auf, ist Zmaj hoechstens so gross wie in der Regel und
    das Feld steht darueber; geht sie zu, waechst er wieder,
  - der Geschafft-Schirm hat kein Loch mehr zwischen den Werten und dem
    Knopf (test_geschafft_ohne_loch).

Mittags am 19.12.2026, nachdem Ajdin die App seiner Frau gezeigt hatte:
"mach es doch so wie beim jetzigen Update das springt mir zu viel und da
ist noch zu fett". Seitdem wie in 1.5, nur in den neuen Farben:
  - die Karte steht oben, Zmaj ist in jeder Aufgabe gleich gross (--zm,
    0,11 x Hoehe, 80 bis 100 Punkte; nur der lange Satzbau auf schmalen
    Handys hat seine eigene Regel), auf Ajdins Handy 100,
  - Pruefen und Weiter stehen in der Karte direkt unter den Antworten,
    Ueberspringen darunter; fest unten steht nur noch der Bogen,
  - kommt der Bogen, steht alles, was die Karte zeigt, ueber ihm,
  - geht die Tastatur auf, stehen Feld und Pruefen ueber ihr, Zmaj wird
    hoechstens kleiner; geht sie zu, steht alles wie vorher.
Gemessen in Bildschirmpunkten (getBoundingClientRect), am Tablet mal GROSS.
Die Tastatur am Feld prueft auch test_tastatur_feld.py, den Level-Test
test_layout_test.py.
"""
import pytest
from conftest import Seite

OBEN = 24           # so weit unter dem Rand steht die Karte hoechstens (10 Rand der Lektion)
# Zmaj auf Ajdins Handy (411 x 914) seit dem 19.12.2026 mittags, in jeder
# Aufgabe (karta.css --zm). Bis dahin je nach Aufgabe 110 bis 150, morgens
# gewachsen bis zum 1,8-fachen.
ZMAJ_411 = 146.24     # 0,16 x 914 (seit 20.12.2026, vorher 100)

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

# Antworten, richtig oder falsch, und warten, bis der Bogen steht und Zmaj
# bzw. die Seite fertig geglitten ist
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
  } else if(task.typ === 'speak'){
    // nachgebauter Erkenner (SR beim Oeffnen): hoert das Wort richtig oder ein anderes
    window.__sr.plan = [[richtig ? task.w.bs : 'xqxqxq']];
    q('.mic').click();
  } else {
    const soll = task.typ === 'gram' ? task.g.richtig : (task.typ === 'mcrev' ? task.w.de : task.w.bs);
    const alle = [...body.querySelectorAll('.options .opt')];
    const b = richtig ? alle.find(o => o.textContent === soll) : alle.reverse().find(o => o.textContent !== soll);
    b.click();
  }
  const ende = Date.now() + 8000;
  while(!q('.weiterbox')){ if(Date.now() > ende) throw new Error('kein Weiter bei ' + fall); await warte(20); }
  await warte(900);
  document.getAnimations().forEach(a => { try{ a.finish(); }catch(e){} });
  await warte(100);
  return true;
}
"""

# Was gemessen wird. "unten" ist das unterste sichtbare Stueck der Karte
# (Blase mit Uebersetzung, Antworten, Wortvorrat, Feld, Mikrofon mit dem
# Gehoerten, Ueberspringen) - hier unabhaengig von start.js nachgebaut.
# "antw": wo die Antworten beginnen (Auswahl, Satzzeile, Feld, Mikrofon; in
# der Luecke das Feld im Satz, beim neuen Wort die Blase).
MESSEN = r"""
() => {
  const r = e => { if(!e || !e.getClientRects().length) return null; const b = e.getBoundingClientRect(); return {o: b.top, u: b.bottom, h: b.height}; };
  const sec = [...document.querySelectorAll('#lesson, #test, #einstufungView > section')].find(s => s.getClientRects().length && s.querySelector(':scope > .card'));
  const karte = sec.querySelector(':scope > .card');
  const body = karte.querySelector('#lBody, #tBody, #eBody');
  const q = s => body.querySelector(s);
  let unten = null, wer = '';
  [...karte.children, ...body.children].forEach(e => {
    if(e === body || e.classList.contains('antwortfeld')) return;
    const cs = getComputedStyle(e);
    if(cs.position === 'fixed' || cs.display === 'none' || cs.display === 'contents' || cs.visibility === 'hidden') return;
    const b = r(e);
    if(b && b.h >= 1 && (!unten || b.u > unten.u)){ unten = b; wer = String(e.className || e.id || e.tagName); }
  });
  const antw = q(':scope > :is(.options:not(.kachelbank), .kachelzeile, .type-input, .mic)') || q('.blank-input') || q(':scope > .blase');
  const k = q(':scope > .row:not([hidden]) > :is(#xCheck, #xNext)');
  const knopf = k && k.getClientRects().length ? r(k) : null;
  // das Unterste ueber Pruefen/Weiter (ohne die Zeile selbst und Ueberspringen)
  let inhalt = null;
  [...karte.children, ...body.children].forEach(e => {
    if(e === body || e.classList.contains('antwortfeld') || e.matches('.row, .skip')) return;
    const cs = getComputedStyle(e);
    if(cs.position === 'fixed' || cs.display === 'none' || cs.display === 'contents' || cs.visibility === 'hidden') return;
    const b = r(e);
    if(b && b.h >= 1 && (!inhalt || b.u > inhalt.u)) inhalt = b;
  });
  const f = document.activeElement, z = karte.querySelector(':scope > .zmaj.mini');
  return {innen: innerHeight, vv: window.visualViewport ? visualViewport.height : innerHeight, scrollY,
          scrollH: document.documentElement.scrollHeight, G: GROSS, sec: r(sec), karte: r(karte),
          zmaj: z && getComputedStyle(z).visibility !== 'hidden' ? r(z) : null,
          antw: r(antw), unten, wer, knopf, inhalt, knopfFest: !!(k && getComputedStyle(k.parentElement).position === 'fixed'),
          bogen: r(q('.antwortfeld')), feld: r(q('#xIn')),
          blase: r(q('.blase')), fokus: !!(f && f.matches && f.matches('.type-input, .blank-input')),
          klassen: document.body.className.match(/tastatur\S*/g) || [],
          zmWeg: karte.style.getPropertyValue('--zm-weg'), zmFrei: karte.style.getPropertyValue('--zm-frei'),
          platz: sec.style.getPropertyValue('--bogen-platz')};
}
"""

# Nachgebauter Spracherkenner fuer "Sprich das Wort" (vor dem Laden: ton.js
# merkt sich SpeechRecognition beim Start)
SR = r"""
window.__sr = {plan: []};
window.SpeechRecognition = class {
  start(){
    const a = window.__sr.plan.shift();
    setTimeout(() => { if(this.onstart) this.onstart();
      setTimeout(() => { if(Array.isArray(a) && this.onresult) this.onresult({results: [a.map(t => ({transcript: t}))]}); if(this.onend) this.onend(); }, 20); }, 10);
  }
  stop(){} abort(){}
};
"""


def _oeffnen(browser, basis, stand, breite, hoehe, sr=False):
    ctx = browser.new_context(viewport={"width": breite, "height": hoehe}, device_scale_factor=2,
                              is_mobile=True, has_touch=True, locale="de-DE", service_workers="block")
    if sr:
        ctx.add_init_script(SR)
    s = Seite(ctx.new_page(), basis)
    s.starten(stand=stand)
    s.js("() => { const v = document.getElementById('vorspann'); if(v) v.click(); }")
    assert s.js(HELFER), "keine passende Aufgabe in den Daten"
    return ctx, s


def _oben(m):
    """Die Karte steht oben: hoechstens OBEN Punkte unter dem Rand."""
    return m["karte"]["o"] <= OBEN * m["G"] + 0.5


FAELLE = ("intro", "mc", "mcrev", "listen", "speak", "type", "type_lang", "gap", "gram", "kacheln", "kacheln_lang")


@pytest.mark.parametrize("breite, hoehe", [
    pytest.param(411, 914, id="411x914"), pytest.param(390, 844, id="390x844"),
    pytest.param(360, 800, id="360x800"), pytest.param(768, 1024, id="ipad_hoch")])
def test_karte_oben_wie_in_1_5(browser, basis, heute_stand, breite, hoehe):
    """Jede Art von Aufgabe: die Karte oben, nichts rollt, alles mit 10
    Punkten Luft ueber dem Rand. Pruefen bzw. Weiter steht in der Karte
    direkt unter den Antworten (hoechstens 30 Punkte Abstand), nicht fest
    unten. Zmaj ist in jeder Aufgabe gleich gross - nur der lange Satzbau
    darf eigene Regeln haben -, auf Ajdins Handy 100 Punkte."""
    ctx, s = _oeffnen(browser, basis, heute_stand(), breite, hoehe)
    try:
        probleme = []
        groessen = {}
        for ort, fall in [("lektion", f) for f in FAELLE] + [("test", "mc"), ("einstufung", "mc")]:
            s.js(ZEIGEN, [ort, fall])
            m = s.js(MESSEN)
            wo = "%s %s" % (ort, fall)
            if not _oben(m):
                probleme.append("%s: Karte nicht oben (%.1f)" % (wo, m["karte"]["o"]))
            if m["scrollH"] > hoehe + 1:
                probleme.append("%s: die Seite rollt (%s)" % (wo, m["scrollH"]))
            if m["unten"]["u"] > hoehe - 10 * m["G"]:
                probleme.append("%s: %s unter dem Rand (%.1f)" % (wo, m["wer"], m["unten"]["u"]))
            if m["knopf"] is not None:
                if m["knopfFest"]:
                    probleme.append("%s: Pruefen/Weiter steht fest unten statt in der Karte" % wo)
                luecke = m["knopf"]["o"] - m["inhalt"]["u"]
                if not 0 <= luecke <= 30 * m["G"]:
                    probleme.append("%s: Pruefen/Weiter nicht direkt unter den Antworten (%.1f)" % (wo, luecke))
            if fall != "kacheln_lang":
                groessen[wo] = m["zmaj"]["h"]
            if (breite, hoehe) == (411, 914) and abs(m["zmaj"]["h"] - ZMAJ_411) > 0.5:
                probleme.append("%s: Zmaj %.1f statt %d" % (wo, m["zmaj"]["h"], ZMAJ_411))
        if max(groessen.values()) - min(groessen.values()) > 0.5:
            probleme.append("Zmaj springt: %s" % groessen)
        assert probleme == [], "\n".join(probleme)
        assert s.fehler == []
    finally:
        ctx.close()


def test_kleines_handy(browser, basis, heute_stand):
    """320 x 568: auch hier oben. Was passt, steht frei von Pruefen; der lange
    Satzbau ist hoeher als der Platz - dort waechst Zmaj nicht, und die
    Seite rollt wie bisher, nicht mehr."""
    ctx, s = _oeffnen(browser, basis, heute_stand(), 320, 568)
    try:
        for fall in ("mc", "type", "gap", "kacheln"):
            s.js(ZEIGEN, ["lektion", fall])
            m = s.js(MESSEN)
            assert _oben(m) and m["sec"]["o"] == pytest.approx(10, abs=1), (fall, m)
            if m["scrollH"] <= 568 + 1:
                assert m["unten"]["u"] <= 568 - 10, (fall, m)
            if m["knopf"] is not None:
                assert m["inhalt"]["u"] <= m["knopf"]["o"], (fall, m)
        s.js(ZEIGEN, ["lektion", "kacheln_lang"])
        m = s.js(MESSEN)
        assert _oben(m), m
        assert m["zmFrei"] == "", ("Zmaj waechst, obwohl kein Platz ist", m)
        assert s.fehler == []
    finally:
        ctx.close()


@pytest.mark.parametrize("breite, hoehe", [
    pytest.param(411, 914, id="411x914"), pytest.param(360, 800, id="360x800"),
    pytest.param(320, 568, id="320x568")])
def test_bogen_deckt_nichts(browser, basis, heute_stand, breite, hoehe):
    """Richtig und falsch geantwortet (falsch ist der Bogen am hoechsten:
    Loesung, Erklaerung). Alles, was die Karte zeigt - auch die Uebersetzung
    im Lueckensatz und der Wortvorrat im Satzbau (Ajdins Fotos zu v16k) -
    steht mindestens 6 Punkte ueber dem Bogen, und die Antworten stehen
    nicht oben aus dem Bild. Auf Ajdins Handy rollt dafuer nichts: Zmaj
    gibt den Platz ab."""
    ctx, s = _oeffnen(browser, basis, heute_stand(), breite, hoehe, sr=True)
    try:
        probleme = []
        # Sprechen nur richtig: ein falsch gehoertes Wort laesst die Aufgabe
        # offen (noch einmal sprechen), erst Ueberspringen holt den Bogen
        faelle = [(f, r) for f in ("mc", "mcrev", "listen", "gram", "type", "gap", "kacheln", "kacheln_lang")
                  for r in (True, False)] + [("speak", True)]
        for fall, richtig in faelle:
            s.js(ZEIGEN, ["lektion", fall])
            s.js(ANTWORT, [fall, richtig])
            m = s.js(MESSEN)
            wo = "%s %s" % (fall, "richtig" if richtig else "falsch")
            if not m["bogen"]:
                probleme.append("%s: kein Bogen (%s)" % (wo, m))
                continue
            luft = m["bogen"]["o"] - m["unten"]["u"]
            # Passt die Karte von den Antworten bis unten nicht zwischen den
            # Rand und den Bogen (nur am 320er-Handy, langer Satzbau), muessen
            # wenigstens die Antworten ganz darueber stehen (start.js bogenZiel)
            zu_hoch = m["unten"]["u"] - m["antw"]["o"] + 20 > m["bogen"]["o"]
            if zu_hoch and (breite, hoehe) == (320, 568):
                luft = m["bogen"]["o"] - m["antw"]["u"]
            if luft < 6:
                probleme.append("%s: Bogen deckt %s (%.1f)" % (wo, m["wer"], luft))
            if m["antw"]["o"] < 0:
                probleme.append("%s: Antwort oben aus dem Bild (%s)" % (wo, m["antw"]))
            if (breite, hoehe) == (411, 914) and (m["scrollY"] >= 1 or not _oben(m)):
                probleme.append("%s: die Seite rollt (%s)" % (wo, m["scrollY"]))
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


def test_naechste_aufgabe_wieder_oben_mit_ganzem_zmaj(browser, basis, heute_stand):
    """Eine Lektion durchspielen, mal richtig, mal falsch: nach jedem Weiter
    steht die naechste Karte wieder oben, Zmaj ist so gross wie in jeder
    Aufgabe, und nichts bleibt vom Bogen (kein Rand, kein Abzug, nicht
    gerollt)."""
    faelle = ["mc", "gram", "type", "mcrev", "kacheln", "listen", "gap", "kacheln_lang"]
    richtig = [False, False, True, True, False, True, True, False]
    ctx, s = _oeffnen(browser, basis, heute_stand(), 411, 914)
    try:
        s.js(FOLGE, faelle)
        for n, fall in enumerate(faelle):
            assert s.js("() => Lx.i") == n
            m = s.js(MESSEN)
            assert _oben(m) and m["scrollY"] < 1, (fall, m)
            assert m["zmWeg"] == "" and m["platz"] == "", (fall, m)
            assert m["zmaj"]["h"] == pytest.approx(ZMAJ_411, abs=0.5), (fall, m["zmaj"])
            s.js(ANTWORT, [fall, richtig[n]])
            if n == len(faelle) - 1:
                break
            s.page.wait_for_timeout(300)   # WEITER_NACH: erst dann horcht Weiter
            s.js("() => document.querySelector('#lBody .weiterbox .btn').click()")
            s.page.wait_for_function("(n) => Lx.i === n && !document.querySelector('#lBody .weiterbox')", arg=n + 1, timeout=8000)
            s.page.wait_for_timeout(400)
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
def test_tastatur_feld_und_pruefen_sichtbar(browser, basis, heute_stand, art, fall):
    """Ajdins Handy (411 x 914, mit Tastatur 505): geht die Tastatur auf, ist
    Zmaj hoechstens so gross wie vorher, und Feld und Pruefen (seit dem
    19.12.2026 mittags wieder in der Karte direkt darunter) stehen ueber
    ihr. Geht sie zu, steht alles wieder wie vorher. Nach Pruefen mit
    offener Tastatur und dem Schliessen bleibt alles ueber dem Bogen
    (bogenPlatz misst neu)."""
    breite, hoehe, mit = 411, 914, 505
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
        vor = s.js(MESSEN)
        assert _oben(vor) and vor["zmaj"]["h"] == pytest.approx(ZMAJ_411, abs=0.5), vor
        s.js("() => document.querySelector('#lBody #xIn').focus()")
        auf()
        m = s.js(MESSEN)
        assert m["fokus"], ("Feld hat den Fokus verloren", m)
        assert m["vv"] == pytest.approx(mit, abs=1), m
        ziel = m["blase"] if fall == "gap" else m["feld"]
        assert 0 <= ziel["o"] and ziel["u"] <= mit - 10 + 0.5, ("Feld nicht ueber der Tastatur", m)
        assert m["zmaj"] is None or m["zmaj"]["h"] <= vor["zmaj"]["h"] + 0.5, ("Zmaj zu gross ueber der Tastatur", m)
        assert m["knopf"] and m["knopf"]["u"] <= mit + 0.5 and m["knopf"]["o"] >= ziel["u"], ("Pruefen nicht zu sehen", m)
        zu()
        m = s.js(MESSEN)
        assert _oben(m) and m["scrollY"] < 1, ("Karte nicht wieder oben", m)
        assert m["klassen"] == [], m
        assert m["zmaj"]["h"] == pytest.approx(vor["zmaj"]["h"], abs=1), ("Zmaj nicht wieder so gross", vor, m)
        assert m["antw"]["o"] == pytest.approx(vor["antw"]["o"], abs=1), (vor, m)

        # Pruefen bei offener Tastatur, dann geht sie zu
        s.js("() => document.querySelector('#lBody #xIn').focus()")
        auf()
        s.js(ANTWORT, [fall, False])
        zu()
        m = s.js(MESSEN)
        assert m["bogen"], m
        assert m["unten"]["u"] <= m["bogen"]["o"] - 6, ("Bogen deckt %s nach dem Schliessen" % m["wer"], m)
        assert m["antw"]["o"] >= 0, m
        assert s.fehler == []
    finally:
        ctx.close()


# ---------------------------------------------------------------------------
# Geschafft (19.12.2026): Ajdin zu v16k: "auf dem letzten bild mit geschafft
# ist irgendwie ein fetter Balken wo nichts ist das muss auch behoben werden"
# - zwischen den Werten und "Noch eine Lektion" lagen rund 130 Punkte leer,
# der Knopf stand ganz unten (margin-top:auto). Jetzt folgt er direkt, die
# Gruppe steht senkrecht in der Mitte, Zmaj ist ab 760 Punkten groesser.
# ---------------------------------------------------------------------------
GESCHAFFT = r"""
async ([art]) => {
  const warte = ms => new Promise(r => setTimeout(r, ms));
  stilleBitte();
  lives = {anzahl: LEBEN_MAX, zeit: 0};
  if(art === 'lektion'){
    openLevel(0); startLesson(); await warte(50);
    Lx.results = Array.from({length: 14}, (x, i) => i < 10); Lx.right = 10;
    CATEGORIES[0].words.slice(0, 6).forEach(w => Lx.newWords.add(w.id));
    Lx.i = Lx.queue.length;
    lessonEnd();
  } else {
    CATEGORIES[0].words.forEach(x => known.add(x.id));
    openLevel(0); startTest(); await warte(50);
    const ok = art === 'test_ok';
    Tx.results = Tx.qs.map((x, i) => ok ? true : i < 3); Tx.right = Tx.results.filter(Boolean).length; Tx.i = Tx.qs.length;
    showTestResult();
  }
  await document.fonts.ready; await warte(1800);
  document.getAnimations().forEach(a => { try{ a.finish(); }catch(e){} });
  await warte(100);
  const body = [...document.querySelectorAll('#lBody, #tBody, #eBody')].find(b => b.getClientRects().length && b.querySelector(':scope > .result-big'));
  const karte = body.closest('.card');
  const R = e => e.getBoundingClientRect();
  const row = body.querySelector(':scope > .row:not(.schmal)');
  let vor = row.previousElementSibling; while(vor && !vor.getClientRects().length) vor = vor.previousElementSibling;
  const knoepfe = [...body.querySelectorAll(':scope > .row .btn')].filter(b => b.getClientRects().length).map(R);
  const kids = [...body.children].filter(e => e.getClientRects().length);
  return {H: innerHeight, G: GROSS, scrollH: document.documentElement.scrollHeight, vor: vor.className,
          zmaj: R(body.querySelector('.celebrate .zmaj')).height,
          luecke: Math.min(...knoepfe.map(b => b.top)) - R(vor).bottom,
          knopfU: Math.max(...knoepfe.map(b => b.bottom)),
          oben: R(kids[0]).top - R(karte).top, unten: R(karte).bottom - R(kids[kids.length - 1]).bottom};
}
"""


@pytest.mark.parametrize("breite, hoehe", [
    pytest.param(411, 914, id="411x914"), pytest.param(360, 800, id="360x800"),
    pytest.param(360, 640, id="360x640"), pytest.param(768, 1024, id="ipad_hoch")])
def test_geschafft_ohne_loch(browser, basis, heute_stand, breite, hoehe):
    """Lektion geschafft, Test bestanden und nicht bestanden: der grosse
    Knopf hoechstens 40 Punkte unter dem, was davor steht (vorher bis zu
    385), alle Knoepfe im Bild, die Luft oben und unten gleich verteilt,
    auf Ajdins Handy Zmaj mindestens 240 Punkte gross (vorher 200)."""
    ctx, s = _oeffnen(browser, basis, heute_stand(), breite, hoehe)
    try:
        probleme = []
        for art in ("lektion", "test_ok", "test_no"):
            m = s.js(GESCHAFFT, [art])
            G = m["G"]
            if not 0 <= m["luecke"] <= 40 * G:
                probleme.append("%s: %.1f Punkte zwischen %s und dem Knopf" % (art, m["luecke"], m["vor"]))
            if m["scrollH"] <= hoehe + 1:
                if m["knopfU"] > hoehe + 0.5:
                    probleme.append("%s: Knopf unter dem Rand (%.1f)" % (art, m["knopfU"]))
                if abs(m["oben"] - m["unten"]) > 24 * G:
                    probleme.append("%s: Luft oben %.1f, unten %.1f" % (art, m["oben"], m["unten"]))
            if (breite, hoehe) == (411, 914) and m["zmaj"] < 240:
                probleme.append("%s: Zmaj nur %.1f" % (art, m["zmaj"]))
        assert probleme == [], "\n".join(probleme)
        assert s.fehler == []
    finally:
        ctx.close()


BLASE = r"""
() => {
  const sec = [...document.querySelectorAll('#lesson, #test')].find(s => s.getClientRects().length);
  const b = sec.querySelector('.blase'), g = b.querySelector(':scope > .big'), k = b.querySelector(':scope > .listen');
  const r = document.createRange(); r.selectNodeContents(g);
  const a = b.getBoundingClientRect(), t = r.getBoundingClientRect(), l = k.getBoundingClientRect();
  const karte = sec.querySelector(':scope > .card').getBoundingClientRect();
  const getroffen = document.elementFromPoint((t.left + t.right) / 2, (t.top + t.bottom) / 2);
  return {breite: a.width, wort: t.width, knopf: l.width, hoehe: a.height,
          mitte: (t.left + t.right - a.left - a.right) / 2, rand: a.right - l.right,
          rechts: l.left >= t.right - 1, senkrecht: Math.abs((l.top + l.bottom - a.top - a.bottom) / 2),
          bild: getComputedStyle(k.querySelector('img') || k).display !== 'none',
          antippbar: !!getroffen && getroffen.closest('.listen') === k,
          blase: (a.left + a.right - karte.left - karte.right) / 2};
}
"""


@pytest.mark.parametrize("breite,hoehe", [(360, 800), (411, 914)])
def test_blase_nur_so_breit_wie_das_wort(browser, basis, heute_stand, breite, hoehe):
    """20.12.2026, Ajdins Foto zu v16n („Drago mi je“): „die sprechblase ist
    zu breit und das wort ist nicht mittig“ (links ein Ausgleich von 56 px).
    v16o: Lautsprecher darunter, "zu dick". v16p: Knopf unsichtbar. Ajdin zu
    v16p: "Mach doch den sprechknopf rein aber mach es rechts neben dem Satz
    oder Wort". Ajdin zu v16q: "Ne ist nicht in der mitte mach den
    sprechknopf unabhaengig vom wort mach den mittig rechts hin". Seitdem:
    das Wort genau in der Mitte der Blase, der Lautsprecher rechts am Rand und
    senkrecht in der Mitte, Antippen des Wortes spricht weiter."""
    ctx, s = _oeffnen(browser, basis, heute_stand(), breite, hoehe)
    try:
        probleme = []
        for wort in ("Drago mi je", "kahva / kafa", "da"):
            s.js("""(b) => { const w = CATEGORIES.flatMap(c => c.words).find(x => x.bs === b); if(!w) return;
              const alt = window.__aufgabeAlt || __aufgabe; window.__aufgabeAlt = alt;
              window.__aufgabe = f => { const t = alt(f); if(t.w) t.w = w; return t; }; }""", wort)
            for ort, fall in (("lektion", "intro"), ("lektion", "mcrev"), ("test", "mcrev")):
                s.page.evaluate(ZEIGEN, [ort, fall])
                m = s.js(BLASE)
                lage = "%s %s %s: %s" % (wort, ort, fall, {k: round(v, 1) if isinstance(v, float) else v for k, v in m.items()})
                # links und rechts je Knopf + 6 Abstand + 8 Rand, 4 Linie; das Wortfeld ist bis 6 px breiter als die Schrift
                if m["breite"] > max(230.5, m["wort"] + 2 * (m["knopf"] + 6 + 8) + 4 + 8):
                    probleme.append("zu breit, " + lage)
                if fall == "mcrev" and m["hoehe"] > 64:
                    probleme.append("zu dick, " + lage)
                if not m["rechts"] or m["rand"] > 14 or m["senkrecht"] > 2 or not m["bild"]:
                    probleme.append("Lautsprecher nicht rechts mittig, " + lage)
                if not m["antippbar"]:
                    probleme.append("Wort nicht antippbar, " + lage)
                if abs(m["mitte"]) > 1.5 or abs(m["blase"]) > 1.5:
                    probleme.append("nicht mittig, " + lage)
        assert probleme == [], "\n".join(probleme)
        assert s.fehler == []
    finally:
        ctx.close()


@pytest.mark.parametrize("breite,hoehe", [(360, 800), (411, 914)])
def test_weiter_oben_im_bogen(browser, basis, heute_stand, breite, hoehe):
    """20.12.2026, Ajdin zu v16p: Richtig/Falsch wieder unten wie vorher, "nur
    mach die Reihenfolge anders das der weiter Knopf oben als erstes ist dann
    die Erklaerung". Weiter ist das erste im Bogen, der Bogen liegt unten.
    Zu v16q: "irgendwie sieht der richtig Knopf komisch aus mach die worte
    mittiger genau so wie der falsch Knopf": die Texte darin stehen mittig."""
    ctx, s = _oeffnen(browser, basis, heute_stand(), breite, hoehe)
    try:
        probleme = []
        for fall, klick in (("mcrev", "richtig"), ("mcrev", "falsch"), ("mc", "falsch")):
            s.page.evaluate(ZEIGEN, ["lektion", fall])
            s.js("""(k) => { const o = [...document.querySelectorAll('#lBody .opt')];
              const r = o.find(x => x.dataset.ok === '1' || x.classList.contains('richtig')); (k === 'richtig' && r ? r : o[o.length - 1]).click(); }""", klick)
            s.page.wait_for_timeout(450)
            m = s.js("""() => { const u = document.querySelector('#lBody > .antwortfeld'), w = u.querySelector('.weiterbox .btn'), f = u.querySelector('.feedback');
              const a = u.getBoundingClientRect(), mx = (a.left + a.right) / 2;
              const text = el => { const r = document.createRange(); r.selectNodeContents(el); return r.getBoundingClientRect(); };
              const k = text(f.querySelector('.rmkopf')), ls = [...u.querySelectorAll('.loesung :is(.lbs, .lde)')].map(text),   // ohne den Hoeren-Knopf am Rand (23.12.2026)
                    l = {left: Math.min(...ls.map(q => q.left)), right: Math.max(...ls.map(q => q.right))};
              return {erstes: u.firstElementChild.classList.contains('weiterbox'), weiterUeber: w.getBoundingClientRect().bottom <= f.getBoundingClientRect().top,
                      unten: Math.abs(a.bottom - innerHeight), fest: getComputedStyle(u).position,
                      kopf: Math.round((k.left + k.right) / 2 - mx), loesung: Math.round((l.left + l.right) / 2 - mx)}; }""")
            lage = "%s %s: %s" % (fall, klick, m)
            if not m["erstes"] or not m["weiterUeber"] or m["unten"] > 1 or m["fest"] != "fixed":
                probleme.append(lage)
            # Ajdin zu v16q: "mach die worte mittiger", zu v16r: "es muss weiter nach links" -
            # der Text der Kopfzeile genau mittig (der Kreis haengt links davor), die Loesung auch
            if abs(m["kopf"]) > 2 or abs(m["loesung"]) > 2:
                probleme.append("nicht mittig, " + lage)
        assert probleme == [], "\n".join(probleme)
        assert s.fehler == []
    finally:
        ctx.close()
