# -*- coding: utf-8 -*-
"""Nach jeder Antwort laesst es sich noch einmal hoeren (2.2, 24.12.2026).

Ajdin: "das man auch nachdem man die antwort abgegeben hat nochmal die
moeglichkeit hat das zmaj das wort oder den satz spricht ... aber nicht
ueberall". Aussehen und Stelle des Knopfs prueft test_luecke_hoeren_auswahl.py.
Hier geht jede Uebung der App einmal durch, mit den Aufnahmen wie in der App aus
dem Store, abwechselnd richtig und falsch beantwortet: Vorher ist nichts zu
hoeren, was die Loesung verraet, nachher steht genau ein Knopf da, und er
spielt die richtige Loesung. Lektion, Beim Zahnarzt, Wiederholen, Markiert,
Level-Test und Einstufung zeichnen alle mit renderTask().
Fragen zu Geschichten haben keinen: Die Antworten sind in der Sprache der App,
und fuer die 25 bosnischen Zitate in den Fragen gibt es bis auf eines keine
eigene Aufnahme. Das Vorlesen des ganzen Textes steht darueber.
"""
import io
import json
import os

import pytest

WURZEL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

VORBEREITEN = """(emir) => {
  emir.forEach(([k, d]) => AUDIO.set(k, d));
  window.__speak = []; speak = x => { window.__speak.push(x); };
  spaeterSprechen = () => {};
}"""

# Eine Uebung zeichnen, beantworten, den Knopf druecken. Jede fuer sich in
# einem eigenen Feld, ohne Lektion drumherum - so passen alle in einen Lauf.
PROBE = """(aufgaben) => {
  const feld = document.createElement('div'); document.body.appendChild(feld);
  const raus = [];
  aufgaben.forEach(({task, richtig, satz}, i) => {
    feld.innerHTML = ''; window.__speak = [];
    renderTask(task, feld, () => {});
    const vor = feld.querySelectorAll('.listen').length;
    const ok = i % 2 === 0;
    if(task.typ === 'gap'){
      feld.querySelector('#xIn').value = ok ? richtig : 'qqqqqq'; feld.querySelector('#xCheck').click();
    } else if(task.typ === 'kacheln'){
      feld.querySelector('.kachel').click(); feld.querySelector('#xCheck').click();
    } else {
      [...feld.querySelectorAll('#xOpts .opt')].find(b => (b.textContent === richtig) === ok).click();
    }
    const k = feld.querySelectorAll('.loesung .satzton');
    window.__speak = [];
    if(k.length === 1) k[0].click();
    raus.push({frage: (task.g && task.g.frage) || (task.s && (task.s.text || task.s.bs)), vor, knoepfe: k.length,
               spielt: window.__speak.slice(), satz, lbs: (feld.querySelector('.loesung .lbs') || {}).textContent});
  });
  feld.remove();
  return raus;
}"""


def _emir():
    with io.open(os.path.join(WURZEL, "ton_nur_emir.json"), encoding="utf-8") as f:
        return [[e["key"].lower(), e["datei"]] for e in json.load(f)["toene"]]


def _pruefen(liste, anzahl):
    schlecht = [x for x in liste if x["vor"] or x["knoepfe"] != 1 or x["spielt"] != [x["satz"]]]
    assert schlecht == [] and len(liste) >= anzahl, (len(schlecht), schlecht[:5], len(liste))


def test_jede_luecke_und_jeder_satz_mit_kacheln(seite, heute_stand):
    seite.starten(stand=heute_stand())
    seite.js(VORBEREITEN, _emir())
    luecken = seite.js("""() => SENTENCES.map(s => { const v = s.zahl ? zahlZiehen(s) : undefined, f = zahlFassung(s, v);
        return {task: {typ: 'gap', s, v}, richtig: f.answer.split(' / ')[0], satz: f.text.replace('___', f.answer)}; })""")
    _pruefen(seite.js(PROBE, luecken), 300)
    # Zwei Kacheln koennen genuegen: dann ist eine allein noch falsch, der Knopf steht trotzdem da.
    kacheln = seite.js("""() => SATZBAU.map(s => { const v = s.zahl ? zahlZiehen(s) : undefined;
        return {task: {typ: 'kacheln', s, v}, satz: zahlFassung(s, v).bs}; })""")
    _pruefen(seite.js(PROBE, kacheln), 350)
    assert seite.fehler == []


@pytest.mark.parametrize("sprache", ["de", "en", "tr", "sv", "nl", "nb", "da", "fr"])
def test_jede_grammatik_uebung(seite, heute_stand, sprache):
    """Auch "Welches Geschlecht hat ...?": Die Antwort ist kein Bosnisch, dort
    spricht Zmaj das Wort aus der Frage."""
    seite.starten(stand=heute_stand(), sprache=sprache)
    seite.js(VORBEREITEN, _emir())
    aufgaben = seite.js("""() => Object.values(GRAMMAR).flatMap(g => g.uebungen || []).map(g => ({
        task: {typ: 'gram', g}, richtig: g.richtig, satz: gramSatz(g) ||
            (gramAntwortBosnisch(g.richtig) ? eigenerTon(g.richtig, g.ton) : null)}))""")
    ohne = [a for a in aufgaben if a["satz"] is None]
    assert len(ohne) == 3
    for a in ohne:
        a["satz"] = next(w for w in ("kuća", "grad", "selo") if w in a["task"]["g"]["frage"])
    raus = seite.js(PROBE, aufgaben)
    _pruefen(raus, 175)
    assert sorted(x["lbs"] for x in raus if x["satz"] in ("kuća", "grad", "selo") and x["lbs"] == x["satz"]) == ["grad", "kuća", "selo"]
    assert seite.fehler == []
