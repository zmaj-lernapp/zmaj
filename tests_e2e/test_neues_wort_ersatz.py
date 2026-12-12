# -*- coding: utf-8 -*-
"""Ein neues Wort bleibt nicht fuer immer neu (12.12.2026).

Ajdin aus der fertigen App: Level 15 Smalltalk zeigte "25 von 26 Woertern
sitzen", obwohl er alles richtig beantwortete. "Šta radiš?" kam in jeder
Lektion wieder als "Neues Wort", und in der Liste "Woerter dieses Levels"
standen 23 Zeilen, alle mit Haken.

- Ein neues Wort hat in der Lektion die Einfuehrung und genau eine Aufgabe,
  die zaehlt. War sie Hoeren oder Sprechen und wurde uebersprungen, blieb
  das Wort ungewusst. Ebenso, wenn sprechAufgabenRaus() sie herausnahm,
  weil der Erkenner auf dem Handy wiederholt scheiterte. Jetzt kommt eine
  Ersatzaufgabe zum selben Wort (Auswahl oder Schreiben, ersatzAufgabe()
  in web/js/lektion.js).
- Ein Satz, dessen Woerter alle schon eine Zeile haben oder anderswo
  Vokabeln sind, bekam in der Liste keine Zeile. Ungewusst steht er jetzt
  ganz da, mit "?" (wortzeilen() in web/js/start.js).
"""
import pytest

from test_sprechen import ERKENNER, _tippen

ZIEL = "was machst du?:Šta radiš?"
ERSATZ_ARTEN = ("mc", "mcrev", "type")

# Level Smalltalk, alles gewusst ausser ziel, eine Lektion starten. Die Lektion
# hat dann genau ein neues Wort: vorn seine Einfuehrung, irgendwo seine eine
# Aufgabe. Die kommt an Stelle 1 und bekommt die Art typ.
LEKTION = r"""
([ziel, typ]) => {
  const i = CATEGORIES.findIndex(c => c.id === 'smalltalk');
  CATEGORIES[i].words.forEach(w => { if(w.id !== ziel) known.add(w.id); });
  openLevel(i); startLesson();
  const j = Lx.queue.findIndex((q, k) => k > 0 && q.w && q.w.id === ziel);
  if(Lx.queue[0].typ !== 'intro' || Lx.queue[0].w.id !== ziel || j < 0) throw new Error('Lektion anders als erwartet');
  const [a] = Lx.queue.splice(j, 1); a.typ = typ; Lx.queue.splice(1, 0, a);
  return {neu: a.neu, aufgaben: Lx.queue.filter(q => q.w && q.w.id === ziel && q.typ !== 'intro').length,
          intros: Lx.queue.filter(q => q.typ === 'intro').length};
}
"""

# Weiter, bis Aufgabe i steht (eine Einfuehrung wird weggetippt, ein
# Weiter-Knopf nach einer Antwort auch).
BIS_AUFGABE = r"""
async (i) => {
  const body = document.getElementById('lBody');
  const bis = Date.now() + 5000;
  const warte = () => new Promise(r => setTimeout(r, 15));
  while(!(Lx.i === i && body.dataset.i === String(i) && !body.querySelector('.weiterbox'))){
    if(Date.now() > bis) throw new Error('Aufgabe ' + i + ' kommt nicht');
    const w = body.querySelector('.weiterbox .btn'), n = body.querySelector('#xNext');
    if(w) w.click(); else if(n && Lx.i < i) n.click();
    await warte();
  }
}
"""

STAND = r"""
(ziel) => ({n: Lx.queue.length, i: Lx.i, ergebnisse: Lx.results.slice(), skipped: Lx.skipped,
  punkte: document.querySelectorAll('#lBar i').length, uebersprungen: document.querySelectorAll('#lBar i.skip').length,
  zumWort: Lx.queue.map((q, k) => [k, q]).filter(([k, q]) => q.w && q.w.id === ziel && q.typ !== 'intro')
    .map(([k, q]) => ({k, typ: q.typ, ersatz: !!q.ersatz, neu: !!q.neu, retry: !!q.retry})),
  sprechenAb2: Lx.queue.slice(2).filter(q => q.typ === 'speak').length,
  leben: livesNow(), gewusst: known.has(ziel), ende: !!document.getElementById('lMore')})
"""

NACH_DEM_LADEN = r"""
(ziel) => { const c = CATEGORIES.find(k => k.id === 'smalltalk');
  return {gewusst: known.has(ziel), alle: c.words.every(w => known.has(w.id)), test: testAllowed(c)}; }
"""


def _skip(seite):
    seite.js("() => document.querySelector('#lBody #xSkip').click()")


def _zu_ende(seite):
    """Den Rest der Lektion richtig beantworten (conftest.DURCHSPIELEN)."""
    typen = seite.durchspielen("lBody", "Lx")
    e = seite.js(STAND, ZIEL)
    assert e["ende"], e
    return typen, e


@pytest.mark.parametrize("typ", ["listen", "speak"])
def test_uebersprungene_einzige_aufgabe_bekommt_ersatz(seite, heute_stand, typ):
    """Hoeren oder Sprechen uebersprungen: hinten kommt eine Auswahl- oder
    Schreibaufgabe zum selben Wort, mit eigenem Punkt in der Leiste. Richtig
    beantwortet ist das Wort gewusst, auch nach dem Neuladen, und der
    Level-Test geht auf. Das Ueberspringen zaehlt weiter als uebersprungen."""
    seite.starten(stand=heute_stand())
    vorher = seite.js(LEKTION, [ZIEL, typ])
    assert vorher == {"neu": True, "aufgaben": 1, "intros": 1}, vorher
    n = seite.js(STAND, ZIEL)["n"]
    seite.js(BIS_AUFGABE, 1)
    assert seite.page.locator("#lBody #xSkip").count() == 1
    _skip(seite)
    e = seite.js(STAND, ZIEL)
    assert e["n"] == n + 1 and e["i"] == 2 and e["ergebnisse"] == ["intro", "skip"], e
    assert e["punkte"] == n + 1 and e["uebersprungen"] == 1, e
    assert not e["gewusst"], e
    ersatz = e["zumWort"][-1]
    assert ersatz["k"] == n and ersatz["typ"] in ERSATZ_ARTEN and ersatz["ersatz"] and not ersatz["retry"], e
    typen, e = _zu_ende(seite)
    assert typen[-1] == ersatz["typ"], typen
    assert e["ergebnisse"][n] is True and e["gewusst"], e
    # das Ueberspringen bleibt gezaehlt (DURCHSPIELEN ueberspringt dazu die anderen Sprechaufgaben)
    assert e["ergebnisse"][1] == "skip" and e["skipped"] == e["ergebnisse"].count("skip"), e
    assert seite.js("(z) => Lx.newWords.has(z)", ZIEL) is True
    seite.neu_laden()
    assert seite.js(NACH_DEM_LADEN, ZIEL) == {"gewusst": True, "alle": True, "test": True}
    assert seite.fehler == []


def test_falsche_ersatzantwort_kommt_wie_jede_andere_nochmal(seite, heute_stand):
    """Die Ersatzaufgabe ist eine gewoehnliche Aufgabe: falsch beantwortet
    kostet sie ein Leben und kommt einmal als Wiederholung, danach ist das
    Wort gewusst."""
    seite.starten(stand=heute_stand())
    seite.js(LEKTION, [ZIEL, "listen"])
    seite.js(BIS_AUFGABE, 1)
    _skip(seite)
    # Die Ersatzaufgabe als Auswahl gleich jetzt stellen statt am Ende
    seite.js("""() => { const [a] = Lx.queue.splice(Lx.queue.findIndex(q => q.ersatz), 1);
        Lx.queue.splice(Lx.i, 0, {...a, typ: 'mc'}); showLessonTask(); }""")
    seite.js(BIS_AUFGABE, 2)
    leben = seite.js("() => livesNow()")
    seite.js("""(z) => [...document.querySelectorAll('#lBody .opt')].find(o => o.textContent !== wortNachId(z).w.bs).click()""",
             ZIEL)
    seite.js(BIS_AUFGABE, 3)
    e = seite.js(STAND, ZIEL)
    assert e["leben"] == leben - 1 and e["ergebnisse"][2] is False and not e["gewusst"], e
    assert [(a["typ"], a["ersatz"], a["retry"]) for a in e["zumWort"]] == [("listen", False, False),
                                                                          ("mc", True, False), ("mc", True, True)], e
    typen, e = _zu_ende(seite)
    assert e["gewusst"] and e["ergebnisse"][-1] is True and e["n"] == len(e["ergebnisse"]), e
    assert seite.fehler == []


def test_bekanntes_wort_bekommt_keinen_ersatz(seite, heute_stand):
    """Uebersprungen bei einem Wort, das man schon kann: wie bisher keine
    weitere Aufgabe."""
    seite.starten(stand=heute_stand())
    seite.js(LEKTION, [ZIEL, "mc"])
    seite.js(BIS_AUFGABE, 1)
    n = seite.js(r"""() => { const k = Lx.queue.findIndex((q, j) => j > Lx.i && q.w && !q.neu && q.typ !== 'intro');
        Lx.queue.splice(Lx.i, 0, {...Lx.queue[k], typ: 'listen'}); Lx.queue.splice(k + 1, 1);
        showLessonTask(); return Lx.queue.length; }""")
    seite.page.wait_for_function("() => !!document.querySelector('#lBody #xSkip')")
    _skip(seite)
    e = seite.js(STAND, ZIEL)
    assert e["n"] == n and e["ergebnisse"] == ["intro", "skip"], e
    assert seite.js("() => Lx.queue.some(q => q.ersatz)") is False
    assert seite.fehler == []


def test_sprechen_aus_ersetzt_die_aufgabe_des_neuen_worts(seite, heute_stand):
    """Scheitert der Erkenner zweimal an allem (Android), nimmt
    sprechAufgabenRaus() die kommenden Sprechaufgaben heraus - die des neuen
    Worts aber wird an ihrer Stelle zur Ersatzaufgabe. Die anderen gehen wie
    bisher, die Aufgabe, an der es gescheitert ist, bleibt stehen."""
    seite.page.add_init_script(ERKENNER)
    seite.starten(stand=heute_stand())
    seite.js(LEKTION, [ZIEL, "speak"])
    # Vor die Aufgabe des neuen Worts eine Sprechaufgabe zu einem bekannten
    # Wort, dahinter noch eine: [Einfuehrung, Sprechen A, Sprechen neu, Sprechen B, ...]
    seite.js(r"""(ziel) => {
      const bekannt = CATEGORIES.find(c => c.id === 'smalltalk').words.filter(w => w.id !== ziel);
      Lx.queue.splice(1, 0, {typ: 'speak', w: bekannt[0], neu: false});
      Lx.queue.splice(3, 0, {typ: 'speak', w: bekannt[1], neu: false});
      lessonBar(); }""", ZIEL)
    seite.js(BIS_AUFGABE, 1)
    meldung = "Didn't understand, please try again."
    _tippen(seite, meldung, meldung, meldung, meldung)
    assert seite.js("() => canSpeak") is True                 # einmal ist noch kein Muster
    _tippen(seite, meldung, meldung, meldung, meldung)
    assert seite.js("() => canSpeak") is False
    e = seite.js(STAND, ZIEL)
    assert e["i"] == 1 and e["sprechenAb2"] == 0 and e["punkte"] == e["n"], e
    assert len(e["zumWort"]) == 1, e
    ersatz = e["zumWort"][0]
    assert ersatz["k"] == 2 and ersatz["typ"] in ERSATZ_ARTEN and ersatz["ersatz"] and ersatz["neu"], e
    _skip(seite)                                               # die gescheiterte Aufgabe A
    assert seite.js("() => Lx.queue.filter(q => q.ersatz).length") == 1   # A ist kein neues Wort
    typen, e = _zu_ende(seite)
    assert "speak" not in typen and e["ergebnisse"][2] is True and e["gewusst"], (typen, e)
    assert seite.fehler == []


# Die Zeilen der Liste im Level Smalltalk; gewusst: alle Woerter ausser denen in ohne.
ZEILEN = r"""
(ohne) => { const i = CATEGORIES.findIndex(c => c.id === 'smalltalk'), c = CATEGORIES[i];
  known.clear(); c.words.forEach(w => { if(!ohne.includes(w.id)) known.add(w.id); });
  openLevel(i);
  return {zeilen: [...document.querySelectorAll('#wordList > div')].map(z =>
            [z.querySelector('.de').textContent, z.querySelector('.bs').textContent]),
          kopf: document.getElementById('capText').textContent, n: c.words.length,
          ziel: c.words.find(w => w.id === ohne[0]) ? c.words.find(w => w.id === ohne[0]).de : null,
          saetze: c.words.filter(w => !istWort(grundBedeutung(w))).map(w => w.de),
          alle: c.words.map(w => w.id)}; }
"""


def test_wortliste_zeigt_den_ungewussten_satz(seite, heute_stand):
    """Smalltalk, alles gewusst ausser "Šta radiš?": die Liste hat eine Zeile
    mehr, "Was machst du?" mit "?", sonst nur Haken. Gewusst faellt die
    Zeile wieder weg, wie bisher."""
    seite.starten(stand=heute_stand())
    offen = seite.js(ZEILEN, [ZIEL])
    n = offen["n"]
    assert offen["kopf"] == "%d von %d Wörtern sitzen" % (n - 1, n), offen
    assert [z for z in offen["zeilen"] if z[1] == "?"] == [[offen["ziel"], "?"]], offen["zeilen"]
    fertig = seite.js(ZEILEN, [])
    assert fertig["kopf"] == "%d von %d Wörtern sitzen" % (n, n), fertig
    assert [z for z in fertig["zeilen"] if z[1] == "?"] == []
    assert [z for z in fertig["zeilen"] if z[0] == offen["ziel"]] == []
    assert len(fertig["zeilen"]) == len(offen["zeilen"]) - 1
    assert seite.fehler == []


def test_wortliste_ganze_zeile_nur_fuer_saetze_ohne_eigene(seite, heute_stand):
    """Nichts gewusst: dazu kommen genau die Saetze, die gewusst keine Zeile
    haben, je einmal, ganz und mit "?". Saetze mit eigenen Wort-Zeilen
    bleiben zerlegt - dort steht das "?" schon bei ihren Woertern."""
    seite.starten(stand=heute_stand())
    fertig = seite.js(ZEILEN, [])
    leer = seite.js(ZEILEN, [ZIEL] + [x for x in fertig["alle"] if x != ZIEL])
    gewusst_de = [z[0] for z in fertig["zeilen"]]
    dazu = [z for z in leer["zeilen"] if z[0] not in gewusst_de]
    assert all(z[1] == "?" for z in leer["zeilen"]), leer["zeilen"]
    assert len(leer["zeilen"]) == len(fertig["zeilen"]) + len(dazu)
    assert dazu and all(z[0] in leer["saetze"] for z in dazu), dazu
    assert [z for z in dazu if z[0] == leer["ziel"]] == [[leer["ziel"], "?"]], dazu
    assert len(dazu) < len(leer["saetze"]), (len(dazu), len(leer["saetze"]))
    assert seite.fehler == []
