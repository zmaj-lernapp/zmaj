# -*- coding: utf-8 -*-
"""Abfrage-Logik der Lektion (17.12.2026), drei Punkte von Ajdin, 13.12.2026.

1. Ein Wort wird erst getippt, wenn es schon einmal richtig beantwortet war
   (Nutzer-Mail vom 12.12.2026: Tippen kam zu früh, die Leben waren weg).
2. Wörter aus früheren Lektionen desselben Levels tragen die Marke
   „Wiederholung“, Sätze aus früheren Leveln „Wiederholung: <Level>“.
3. Zur Wiederholung kommt zuerst, was am längsten nicht dran war: „es muss
   auch eine balance geben sodass jedes wort ungefähr gleich abgefragt wird“.
"""

MITTEN = """(kid) => {
  const i = CATEGORIES.findIndex(c => c.id === kid), c = CATEGORIES[i];
  for(let k = 0; k < i; k++) passed.add(CATEGORIES[k].id);
  openLevel(i);
  c.words.slice(0, 12).forEach(w => known.add(w.id));
  return c.words.length;
}"""


def test_neue_woerter_werden_nie_getippt(seite, heute_stand):
    seite.starten(stand=heute_stand())
    seite.js(MITTEN, "essen")
    erg = seite.js("""() => { let neu = 0, altGetippt = 0; const schlecht = [];
      for(let n = 0; n < 60; n++){ buildLesson();
        Lx.queue.forEach(q => { if(q.typ === 'intro' || !q.w) return;
          if(!known.has(q.w.id)){ neu++; if(q.typ === 'type') schlecht.push(q.w.id);
            if(ersatzAufgabe(q).typ === 'type') schlecht.push('ersatz ' + q.w.id); }
          else if(q.typ === 'type') altGetippt++; }); }
      return {neu, altGetippt, schlecht: schlecht.slice(0, 5)}; }""")
    assert erg["neu"] > 100 and erg["schlecht"] == []
    assert erg["altGetippt"] > 10, "Bekannte Wörter werden weiter auch getippt"


def test_wiederholung_aus_demselben_level_traegt_die_marke(seite, heute_stand):
    seite.starten(stand=heute_stand())
    seite.js(MITTEN, "essen")
    erg = seite.js("""() => { const c = cur(), falsch = []; let wdh = 0, saetze = 0;
      for(let n = 0; n < 40; n++){ buildLesson();
        const neu = Lx.queue.some(q => q.typ === 'intro');
        Lx.queue.forEach(q => {
          if(q.typ === 'intro') return;
          if(q.w){ const alt = known.has(q.w.id), hier = c.words.some(w => w.id === q.w.id);
            if(neu && hier && !!q.wdh !== alt) falsch.push([q.typ, q.w.id, !!q.wdh]);
            if(!hier && !q.rep) falsch.push(['ohne Level', q.w.id]);
            if(q.wdh) wdh++; }
          if(q.s){ const fremd = q.s.kat !== c.id; if(fremd !== !!q.rep) falsch.push([q.typ, q.s.kat, q.rep]); if(fremd) saetze++; } }); }
      return {wdh, saetze, falsch: falsch.slice(0, 5)}; }""")
    assert erg["falsch"] == []
    assert erg["wdh"] > 20

    # Sichtbar: die Marke steht im Titel der Aufgabe, bei einem neuen Wort nicht
    text = seite.js("""() => { startLesson(); const w = cur().words[0], x = cur().words[14];
      const zeig = q => { Lx.queue = [q]; Lx.i = 0; Lx.total = 1; showLessonTask(); return [...document.querySelectorAll('#lBody .rep')].map(e => e.textContent); };
      return [zeig({typ:'mc', w, neu:false, wdh:true}), zeig({typ:'mc', w:x, neu:true})]; }""")
    assert text == [["Wiederholung"], []]


def test_ohne_neue_woerter_steht_die_marke_nicht_ueberall(seite, heute_stand):
    seite.starten(stand=heute_stand())
    seite.js(MITTEN, "essen")
    assert seite.js("() => { cur().words.forEach(w => known.add(w.id)); buildLesson(); return Lx.queue.filter(q => q.wdh).length; }") == 0


def test_am_laengsten_nicht_dran_kommt_zuerst(seite, heute_stand):
    """Viele Lektionen hintereinander: kein bekanntes Wort kommt zweimal,
    bevor alle anderen einmal dran waren."""
    seite.starten(stand=heute_stand())
    seite.js(MITTEN, "essen")
    erg = seite.js("""() => { const c = cur(); c.words.forEach(w => known.add(w.id)); const heute = karteiTag();
      c.words.forEach((w, i) => { kartei.w[w.id] = [3, heute + 50, i % 4 === 0 ? 0 : 5]; });
      const alt = c.words.filter((w, i) => i % 4 === 0).map(w => w.id);
      buildLesson(); const dran = Lx.queue.filter(q => q.w && !q.faellig).map(q => q.w.id);
      const zahl = {}; c.words.forEach(w => { zahl[w.id] = 0; kartei.w[w.id] = [3, heute + 50, 0]; });
      for(let n = 1; n <= 12; n++){ buildLesson(); Lx.queue.filter(q => q.w).forEach(q => { zahl[q.w.id]++; kartei.w[q.w.id] = [3, heute + 50, n]; }); }
      const z = Object.values(zahl);
      return {altDran: alt.filter(id => dran.includes(id)).length, alt: alt.length, plaetze: dran.length, min: Math.min(...z), max: Math.max(...z)}; }""")
    assert erg["altDran"] == min(erg["alt"], erg["plaetze"])
    assert erg["max"] - erg["min"] <= 2, erg
