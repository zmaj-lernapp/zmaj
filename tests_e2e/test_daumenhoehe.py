# -*- coding: utf-8 -*-
"""Aufgabenkarte oben, Antworten in der Mitte (19.12.2026).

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

Seitdem (karta.css "Oben, Antworten in der Mitte", start.js zmajGroesse,
bogenPlatz und tastatur):
  - die Karte steht oben, hoechstens OBEN Punkte unter dem Rand,
  - Zmaj waechst in den freien Platz (hoechstens 1,8-mal), bis die Antworten
    bei rund 44 % der Hoehe beginnen. Auf Ajdins Handy (411 x 914) liegen sie
    zwischen 35 und 60 %, und Zmaj ist deutlich groesser als vorher
    (ZMAJ_VORHER) - nie so gross, dass Pruefen oder Weiter etwas deckt,
  - kommt der Bogen, steht alles, was die Karte zeigt, ueber ihm: Zmaj gibt
    Platz ab, notfalls rollt die Seite (kleines Handy),
  - geht die Tastatur auf, ist Zmaj hoechstens so gross wie in der Regel und
    das Feld steht darueber; geht sie zu, waechst er wieder,
  - der Geschafft-Schirm hat kein Loch mehr zwischen den Werten und dem
    Knopf (test_geschafft_ohne_loch).
Gemessen in Bildschirmpunkten (getBoundingClientRect), am Tablet mal GROSS.
Die Tastatur am Feld prueft auch test_tastatur_feld.py, den Level-Test
test_layout_test.py.
"""
import pytest
from conftest import Seite

OBEN = 24           # so weit unter dem Rand steht die Karte hoechstens (10 Rand der Lektion)
# Zmaj auf 411 x 914 bis zum 19.12.2026 (gemessen; karta.css --zm): neues
# Wort, Schreiben und Luecke 150, sonst 130 (mit langen Antworten 110)
ZMAJ_VORHER = {"intro": 150, "type": 150, "type_lang": 150, "gap": 150, "mc": 130, "mcrev": 130,
               "listen": 130, "speak": 130, "gram": 130, "kacheln": 130, "kacheln_lang": 130}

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
  const knopf = k && k.getClientRects().length && getComputedStyle(k.parentElement).position === 'fixed' ? r(k) : null;
  const f = document.activeElement, z = karte.querySelector(':scope > .zmaj.mini');
  return {innen: innerHeight, vv: window.visualViewport ? visualViewport.height : innerHeight, scrollY,
          scrollH: document.documentElement.scrollHeight, G: GROSS, sec: r(sec), karte: r(karte),
          zmaj: z && getComputedStyle(z).visibility !== 'hidden' ? r(z) : null,
          antw: r(antw), unten, wer, knopf, bogen: r(q('.antwortfeld')), feld: r(q('#xIn')),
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
def test_karte_oben_antworten_in_der_mitte(browser, basis, heute_stand, breite, hoehe):
    """Jede Art von Aufgabe: die Karte oben, nichts rollt, Pruefen bzw. Weiter
    deckt nichts (10 Punkte Luft). Auf Ajdins Handy beginnen die Antworten
    bei 35 bis 60 % der Hoehe, und Zmaj ist mindestens 1,3-mal so gross wie
    bis zum 19.12.2026, hoechstens 1,8-mal."""
    ctx, s = _oeffnen(browser, basis, heute_stand(), breite, hoehe)
    try:
        probleme = []
        for ort, fall in [("lektion", f) for f in FAELLE] + [("test", "mc"), ("einstufung", "mc")]:
            s.js(ZEIGEN, [ort, fall])
            m = s.js(MESSEN)
            wo = "%s %s" % (ort, fall)
            if not _oben(m):
                probleme.append("%s: Karte nicht oben (%.1f)" % (wo, m["karte"]["o"]))
            if m["scrollH"] > hoehe + 1:
                probleme.append("%s: die Seite rollt (%s)" % (wo, m["scrollH"]))
            if m["knopf"] is None:
                # Auswahl, Hoeren, Sprechen: ohne Pruefen, alles im Bild
                if m["unten"]["u"] > hoehe - 10 * m["G"]:
                    probleme.append("%s: %s unter dem Rand (%.1f)" % (wo, m["wer"], m["unten"]["u"]))
            elif m["unten"]["u"] > m["knopf"]["o"] - 10 * m["G"]:
                probleme.append("%s: %s reicht an Pruefen/Weiter (%.1f > %.1f)" % (wo, m["wer"], m["unten"]["u"], m["knopf"]["o"]))
            if (breite, hoehe) == (411, 914):
                anteil = m["antw"]["o"] / hoehe
                if not .35 <= anteil <= .60:
                    probleme.append("%s: Antworten beginnen bei %.1f %% (soll 35 bis 60)" % (wo, anteil * 100))
                vorher = ZMAJ_VORHER[fall]
                if not 1.3 * vorher <= m["zmaj"]["h"] <= 1.8 * vorher + 1:
                    probleme.append("%s: Zmaj %.1f (vorher %d)" % (wo, m["zmaj"]["h"], vorher))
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
                assert m["unten"]["u"] <= (m["knopf"]["o"] if m["knopf"] else 568) - 10, (fall, m)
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
    steht die naechste Karte wieder oben, Zmaj ist wieder ganz gross, und
    nichts bleibt vom Bogen (kein Rand, kein Abzug, nicht gerollt)."""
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
            assert m["zmaj"]["h"] >= 1.3 * ZMAJ_VORHER[fall], (fall, m["zmaj"])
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
    Zmaj hoechstens so gross wie in der Regel (150) und das Feld steht ueber
    ihr - mit adjustResize auch Pruefen, direkt unter dem Feld. Geht sie zu,
    steht alles wieder wie vorher, Zmaj so gross wie vorher. Nach Pruefen mit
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
        assert _oben(vor) and vor["zmaj"]["h"] >= 1.3 * ZMAJ_VORHER[fall], vor
        s.js("() => document.querySelector('#lBody #xIn').focus()")
        auf()
        m = s.js(MESSEN)
        assert m["fokus"], ("Feld hat den Fokus verloren", m)
        assert m["vv"] == pytest.approx(mit, abs=1), m
        ziel = m["blase"] if fall == "gap" else m["feld"]
        assert 0 <= ziel["o"] and ziel["u"] <= mit - 10 + 0.5, ("Feld nicht ueber der Tastatur", m)
        assert m["zmaj"] is None or m["zmaj"]["h"] <= ZMAJ_VORHER[fall] + 0.5, ("Zmaj zu gross ueber der Tastatur", m)
        if art == "adjustResize":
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
