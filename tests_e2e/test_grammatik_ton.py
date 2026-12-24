# -*- coding: utf-8 -*-
"""Grammatik-Antworten mit Ton (16.11.2026, Offen-Liste 6b) - im echten Browser.

Nach einer Grammatik-Uebung spricht die App die richtige Antwort, wenn sie bosnisch ist
und audioDatei() eine Aufnahme findet. 93 Antworten hatten keine und blieben auf dem
Handy still; Emir hat sie gesprochen (ton_nur_emir.json, w8956 bis w9048). Die Web-Demo
hat die Aufnahmen von Emir nicht, sie liegen nur in der Huelle. Die Tests tragen die
Eintraege aus ton_nur_emir.json deshalb selbst in AUDIO ein, wie app_bauen.emir_drueber()
es fuer die App tut, und schreiben mit, welche Datei abgespielt wuerde (wie
tests_e2e/test_zahlen.py). Daten und Nummern prueft tests/test_grammatik_ton.py.
Dahinter stehen seit dem 16.11.2026 die Woerter der B1-Lesetexte (w9049 bis w9871,
tests_e2e/test_geschichtenwoerter_ton.py).
"""
import io
import json
import os

WURZEL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ERSTE, LETZTE = 8956, 9048


def _emir():
    with io.open(os.path.join(WURZEL, "ton_nur_emir.json"), encoding="utf-8") as f:
        return {e["key"]: e["datei"] for e in json.load(f)["toene"]}


def _nummer(datei):
    import ton_bauen                          # conftest.py legt WURZEL in sys.path
    return ton_bauen.dateinummer(datei)       # auch fuenfstellig (w10059), 21.11.2026


# Wie in der App aus dem Store: die Emir-Aufnahmen stehen in AUDIO; abgespielt wird
# nichts, nur mitgeschrieben - ueber WebAudio (pufferSpielen) oder den spieler (spieleDatei).
VORBEREITEN = """(emir) => {
  emir.forEach(([k, d]) => AUDIO.set(k, d));
  window.__gespielt = [];
  spieleDatei = (datei, fertig) => { window.__gespielt.push(datei); if(fertig) setTimeout(fertig, 0); return Promise.resolve(); };
  pufferSpielen = (text) => {
    const d = audioDatei(text), p = d && puffer.get(d);
    if(!p || !p.buf) return false;
    window.__gespielt.push(d); return true;
  };
}"""

# Jede Uebung: ist die Antwort bosnisch, und welche Datei faende audioDatei()?
ALLE = """() => {
  const raus = [];
  Object.keys(GRAMMAR).forEach(id => (GRAMMAR[id].uebungen || []).forEach(u =>
    raus.push({id, richtig: u.richtig, bs: gramAntwortBosnisch(u.richtig), datei: audioDatei(u.richtig)})));
  return raus;
}"""

# Eine Grammatik-Uebung in eine frische Lektion legen und richtig beantworten:
# welche Datei kommt danach?
ANTWORTEN = """async ([lektion, richtig]) => {
  const g = GRAMMAR[lektion].uebungen.find(u => u.richtig === richtig);
  if(!g) throw new Error('keine Uebung ' + richtig);
  openLevel(0); startLesson();
  Lx.queue = [{typ: 'gram', g}]; Lx.i = 0; Lx.total = 1; Lx.results = []; Lx.right = 0;
  showLessonTask();
  window.__gespielt = [];
  const body = document.getElementById('lBody');
  const knopf = [...body.querySelectorAll('#xOpts .opt')].find(b => b.textContent === richtig);
  if(!knopf) throw new Error('kein Knopf ' + richtig);
  knopf.click();
  const warten = async () => { const ende = Date.now() + 3000;
    while(!window.__gespielt.length && Date.now() < ende) await new Promise(r => setTimeout(r, 15)); };
  await warten();
  const raus = {ok: Lx.results[0], datei: window.__gespielt[0] || null, lang: knopf.lang,
                luecke: String(g.frage || '').indexOf('___') >= 0};
  // Seit 28.11.2026: bei einer Luecke der ganze Satz, dazu ein Hoeren-Knopf in der Loesung.
  const gl = gramLoesung(g);
  raus.satz = gl ? gl[0] : null;
  raus.satzDatei = raus.satz ? audioDatei(raus.satz) : null;
  const hoeren = body.querySelector('.loesung .satzton');
  raus.knopf = !!hoeren;
  if(hoeren){ window.__gespielt = []; hoeren.click(); await warten(); raus.knopfDatei = window.__gespielt[0] || null; }
  return raus;
}"""


def test_jede_bosnische_antwort_findet_ihre_aufnahme(seite, heute_stand):
    """In der Web-Demo bleiben die 93 still (index.json unveraendert), mit den Emir-
    Eintraegen wie in der App findet jede bosnische Antwort eine Datei. Die drei
    deutschen Antworten zum Geschlecht spricht die App nie."""
    emir = _emir()
    seite.starten(stand=heute_stand())
    vorher = seite.js(ALLE)
    bosnisch = [u for u in vorher if u["bs"]]
    assert len(vorher) == 175 and len(bosnisch) == 172, (len(vorher), len(bosnisch))
    assert sorted(u["richtig"] for u in vorher if not u["bs"]) == ["männlich (on)", "sächlich (ono)", "weiblich (ona)"]
    neu = {d for d in emir.values() if ERSTE <= _nummer(d) <= LETZTE}
    assert not [u for u in vorher if u["datei"] in neu]                 # die Demo kennt sie nicht
    assert len([u for u in bosnisch if not u["datei"]]) >= 94
    seite.js(VORBEREITEN, [[k, d] for k, d in emir.items()])
    nachher = seite.js(ALLE)
    assert [u["richtig"] for u in nachher if u["bs"] and not u["datei"]] == []
    assert len({u["datei"] for u in nachher if u["datei"] in neu}) == 93
    assert seite.fehler == []


def test_nach_der_antwort_spricht_emir(seite, heute_stand):
    """Wie beim Handytest aus EINBAU.md: „___ ideš?“ -> Kuda, die Konjugation „Ja sam
    umoran.“, der Instrumental „bratom“, dazu Ko (Fassung C2) und plačem (K2).
    Seit 28.11.2026 spricht eine Luecke den ganzen Satz (tests/test_gram_saetze_ton.py):
    Ajdin: „bei ko je to sagt zmaj nur ko“ - jetzt kommt „Ko je to?“ (w10095), und
    der Hoeren-Knopf in der Loesung spielt denselben Satz."""
    emir = _emir()
    seite.starten(stand=heute_stand())
    seite.js(VORBEREITEN, [[k, d] for k, d in emir.items()])
    lektionen = seite.js("""(texte) => texte.map(t => Object.keys(GRAMMAR).find(id =>
        (GRAMMAR[id].uebungen || []).some(u => u.richtig === t)) || null)""",
                         ["Kuda", "Ja sam umoran.", "bratom", "Ko", "plačem"])
    assert None not in lektionen, lektionen
    luecken = 0
    for lektion, (richtig, key) in zip(lektionen, [("Kuda", "kuda"), ("Ja sam umoran.", "ja sam umoran."),
                                                    ("bratom", "bratom"), ("Ko", "ko"), ("plačem", "plačem")]):
        r = seite.js(ANTWORTEN, [lektion, richtig])
        assert r["ok"] is True and r["lang"] == "bs", (richtig, r)
        assert ERSTE <= _nummer(emir[key]) <= LETZTE, (richtig, emir[key])
        if r["luecke"]:
            luecken += 1
            assert r["satzDatei"] and r["datei"] == r["satzDatei"] != emir[key], (richtig, r)
            assert r["knopf"] and r["knopfDatei"] == r["satzDatei"], (richtig, r)
        else:
            # Seit 23.12.2026 auch ohne Luecke nochmal zu hoeren (Ajdin: ueberall)
            assert r["datei"] == emir[key] and r["knopf"] and r["knopfDatei"] == emir[key], (richtig, r)
        if richtig == "Ko":
            assert r["satz"] == "Ko je to?" and r["datei"] == emir["ko je to?"] == "w10095.mp3", r
    assert luecken >= 3, luecken
    assert seite.fehler == []


# Jede Uebung einmal zeigen und richtig beantworten: Knoepfe davor und danach.
ALLE_KNOEPFE = """async () => {
  sound = () => {}; const gesagt = []; spaeterSprechen = x => { gesagt.push(x); };
  let gespielt = []; speak = x => { gespielt.push(x); };
  const raus = [], body = document.getElementById('lBody');
  for(const id of Object.keys(GRAMMAR)) for(const g of GRAMMAR[id].uebungen || []){
    openLevel(0); startLesson();
    Lx.queue = [{typ: 'gram', g}]; Lx.i = 0; Lx.total = 1; Lx.results = []; Lx.right = 0;
    showLessonTask();
    const vor = body.querySelectorAll('.listen').length;
    gesagt.length = 0; gespielt = [];
    [...body.querySelectorAll('#xOpts .opt')].find(b => b.textContent === g.richtig).click();
    const k = body.querySelectorAll('.listen');
    if(k.length === 1) k[0].click();
    raus.push({frage: g.frage, richtig: g.richtig, bs: gramAntwortBosnisch(g.richtig), vor, nach: k.length,
               inLoesung: k.length === 1 && !!k[0].closest('.loesung'), gesagt: gesagt.slice(), gespielt,
               lbs: (body.querySelector('.loesung .lbs') || {}).textContent || null});
  }
  return raus;
}"""


def test_jede_bosnische_antwort_laesst_sich_nochmal_hoeren(seite, heute_stand):
    """Ajdin 22.12.2026: nach der Antwort ueberall nochmal hoeren. In der App
    hat jede der 172 bosnischen Antworten genau einen Knopf, er spielt
    dasselbe wie das Vorlesen, und vor der Antwort gibt es keinen. Bei den drei
    deutschen Antworten zum Geschlecht spielt er seit dem 24.12.2026 das Wort
    aus der Frage."""
    seite.starten(stand=heute_stand())
    seite.js(VORBEREITEN, [[k, d] for k, d in _emir().items()])
    alle = seite.js(ALLE_KNOEPFE)
    assert len(alle) == 175 and [u for u in alle if u["vor"]] == []
    bosnisch = [u for u in alle if u["bs"]]
    assert len(bosnisch) == 172
    schlecht = [u for u in bosnisch if u["nach"] != 1 or not u["inLoesung"] or u["gespielt"] != u["gesagt"] or not u["gespielt"]]
    assert schlecht == [], (len(schlecht), schlecht[:5])
    assert [(u["nach"], u["gespielt"], u["gesagt"]) for u in alle if not u["bs"]] == [(1, [w], []) for w in ("kuća", "grad", "selo")]
    assert seite.fehler == []
