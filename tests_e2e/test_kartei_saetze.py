# -*- coding: utf-8 -*-
"""Faellige Woerter im Satz (24.12.2026, fuer 2.2).

Eine Testerin hatte Woerter dreimal richtig und vergass sie schnell wieder.
Ajdin: "ja umbauen". Geprueft wird im echten Browser:
  - ein faelliges Wort kommt im Satz, jedes Mal in einem anderen; gibt es nur
    einen, abwechselnd mit dem einzelnen Wort; ohne Satz einzeln;
  - im Satz steht kein Wort, das der Lernende noch nicht hatte; ein
    Beispielsatz (beispielsaetze.py) kommt erst, wenn er selbst gewusst ist;
  - eine Antwort zaehlt fuer genau ein Wort; Kacheln senken es nur, wenn
    seine eigene Kachel fehlte;
  - gebeugte Luecken: vier Antworten, keine zweite richtige, die Antwort
    zaehlt fuers Grundwort;
  - fuenf Plaetze, zwei neue Woerter bei Rueckstand, und quer durch alle
    Level: zehn Wortplaetze, nichts doppelt, nichts Unbekanntes;
  - der zuletzt gezeigte Satz bleibt auf dem Geraet.
"""
import json

import pytest

# Ein Ort mit eigenen Woertern und Saetzen: Kennung, Wort, Bedeutung.
# Die ersten zwei Level sind bestanden, das dritte ist offen.
WELT = r"""(mehr) => {
  const wort = (id, bs, de) => ({id, bs, de});
  const fuell = (k, von, n) => Array.from({length: n}, (_, i) => wort(k + i, k + 'rijec' + String.fromCharCode(97 + i), 'Wort ' + k + i));
  CATEGORIES.length = 0; SENTENCES.length = 0; SATZBAU.length = 0;
  CATEGORIES.push(
    {id: 'l1', label: 'Eins', words: [wort('piti', 'piti', 'trinken'), wort('voda', 'voda', 'Wasser'), wort('mlijeko', 'mlijeko', 'Milch'),
      wort('brat', 'brat', 'Bruder'), wort('sestra', 'sestra', 'Schwester'), wort('raditi', 'raditi', 'arbeiten'), ...fuell('a', 0, 10)]},
    {id: 'l2', label: 'Zwei', words: [wort('lokalni', 'lokalni', 'lokal'),
      Object.assign(wort('satz', 'Brat čita lokalne novine.', 'Der Bruder liest lokale Zeitungen.'), {luecke: [1, 10, 7]}), ...fuell('b', 0, 10)]},
    {id: 'l3', label: 'Drei', words: [wort('tajna', 'tajna', 'Geheimnis'), ...fuell('c', 0, 24)]});
  SENTENCES.push(...(mehr.luecken || [])); SATZBAU.push(...(mehr.kacheln || []));
  known = new Set([...CATEGORIES[0].words, ...CATEGORIES[1].words].map(w => w.id)); passed = new Set(['l1', 'l2']);
  const h = karteiTag(); kartei = {tag: 0, n: 0, w: {}}; satzMerkLeeren(); topf = {}; stern = {};
  (mehr.faellig || []).forEach(id => { kartei.w[id] = [2, h, h - 7]; });
}"""

# Die naechste Aufgabe zu einem Wort bauen und als beantwortet merken
NAECHSTE = r"""([id, res]) => { const a = faelligAufgaben([wortNachId(id)], 1, known, new Set(), () => 'mc')[0];
  satzMerken(a, res); return [a.typ, a.s ? (a.s.bs || a.s.text) : null]; }"""

VODA = [{"kat": "l1", "text": "Brat i ___.", "answer": "voda", "de": "Der Bruder und Wasser."},
        {"kat": "l1", "text": "Sestra i ___.", "answer": "voda", "de": "Die Schwester und Wasser."}]


@pytest.fixture
def welt(seite, heute_stand):
    seite.starten(stand=heute_stand())

    def bauen(**mehr):
        seite.js(WELT, mehr)
        return seite
    yield bauen
    assert seite.fehler == []


def test_jedes_mal_ein_anderer_satz(welt):
    seite = welt(luecken=VODA, kacheln=[{"kat": "l1", "bs": "Brat voda sestra.", "de": "x"}])
    folge = [seite.js(NAECHSTE, ["voda", {"ok": True}]) for _ in range(20)]
    assert all(s for _, s in folge), folge
    assert all(a != b for a, b in zip(folge, folge[1:], strict=False)), folge
    assert len({s for _, s in folge}) == 3


def test_ein_satz_wechselt_mit_dem_wort_ohne_satz_einzeln(welt):
    seite = welt(luecken=VODA[:1])
    folge = [seite.js(NAECHSTE, ["voda", {"ok": True}])[0] for _ in range(5)]
    assert folge == ["gap", "mc", "gap", "mc", "gap"]
    assert [seite.js(NAECHSTE, ["mlijeko", {"ok": True}])[0] for _ in range(2)] == ["mc", "mc"]
    # uebersprungen: beim naechsten Mal einzeln
    seite.js("() => satzMerkLeeren()")
    assert seite.js(NAECHSTE, ["voda", {"skipped": True}])[0] == "gap"
    assert seite.js(NAECHSTE, ["voda", {"ok": True}])[0] == "mc"


def test_kein_unbekanntes_wort_im_satz(welt):
    fremd = {"kat": "l1", "text": "Tajna i ___.", "answer": "voda", "de": "x"}
    weit = {"kat": "l3", "text": "Crijeca i ___.", "answer": "voda", "de": "x"}
    grund = {"kat": "l1", "text": "Krije tajnu i ___.", "answer": "voda", "de": "x", "grund": ["kriti", "tajna", "voda"]}
    seite = welt(luecken=[fremd, weit, grund])
    assert seite.js(NAECHSTE, ["voda", {"ok": True}]) == ["mc", None]
    seite.js("() => known.add('tajna')")
    assert seite.js(NAECHSTE, ["voda", {"ok": True}])[1] in (fremd["text"], grund["text"])


def test_beispielsatz_erst_wenn_er_dran_war_und_nie_mit_seiner_karte(welt):
    seite = welt(faellig=["lokalni", "satz"])
    q = seite.js("""() => faelligAufgaben(karteiHeute().map(wortNachId), 5, known, new Set(), () => 'mc')
        .map(a => ({id: a.w.id, typ: a.typ, text: a.s && a.s.text, antwort: a.s && a.s.answer, wort: a.s && a.s.wort}))""")
    assert q == [{"id": "lokalni", "typ": "gap", "text": "Brat čita ___ novine.", "antwort": "lokalne", "wort": "lokalni"}]
    seite.js("() => { satzMerkLeeren(); known.delete('satz'); }")
    assert seite.js(NAECHSTE, ["lokalni", {"ok": True}]) == ["mc", None]


def test_gebeugte_luecke_zaehlt_fuers_grundwort(welt):
    """Im echten Ablauf: vier Antworten, richtig hebt raditi, sonst nichts;
    falsch senkt es, und der Fehler-Topf merkt sich die Aufgabe."""
    s = {"kat": "l1", "text": "Brat i sestra ___.", "answer": "rade", "de": "Bruder und Schwester arbeiten.",
         "wort": "raditi", "grund": ["raditi"]}
    for richtig, soll in ((True, 3), (False, 0)):
        seite = welt(luecken=[s], faellig=["raditi", "brat"])
        z = seite.js("""async (richtig) => {
          openLevel(2); startLesson();
          const i = Lx.queue.findIndex(a => a.w && a.w.id === 'raditi' && a.typ === 'gap');
          if(i < 0) return null;
          Lx.queue = [Lx.queue[i]]; Lx.i = 0; showLessonTask();
          const opts = [...document.querySelectorAll('#lBody .opt')], feld = !!document.querySelector('#lBody #xIn');
          const worte = opts.map(o => o.textContent);
          opts.find(o => (o.textContent === 'rade') === richtig).click();
          for(let t = 0; t < 200 && Lx.i === 0; t++) await new Promise(r => setTimeout(r, 20));
          return {worte, feld, raditi: kartei.w.raditi[0], brat: kartei.w.brat, n: kartei.n, topf: Object.keys(topf).length}; }""", richtig)
        assert z, "kein Satz mit raditi in der Lektion"
        h = seite.js("() => karteiTag()")
        assert len(z["worte"]) == 4 == len(set(z["worte"])) and "rade" in z["worte"] and "raditi" not in z["worte"] and not z["feld"]
        assert z["raditi"] == soll and z["brat"] == [2, h, h - 7] and z["n"] == 1
        assert z["topf"] == (0 if richtig else 1)


@pytest.mark.parametrize("gelegt, stufe", [
    ("brat pije voda", 3),            # richtig: das Wort steigt
    ("voda pije brat", 2),            # falsche Reihenfolge, die Kachel lag da: bleibt faellig
    ("brat pije", 0),                 # die eigene Kachel fehlte: zwei zurueck
])
def test_kacheln_strafen_nur_das_eigene_wort(welt, gelegt, stufe):
    seite = welt(kacheln=[{"kat": "l1", "bs": "Brat pije voda.", "de": "x", "grund": ["brat", "piti", "voda"]}],
                 faellig=["voda", "brat", "piti"])
    z = seite.js("""async (gelegt) => {
      openLevel(2); startLesson();
      const [a] = faelligAufgaben([wortNachId('voda')], 1, known, new Set(), () => 'mc');
      Lx.queue = [Object.assign(a, {faellig: true})]; Lx.i = 0; showLessonTask();
      gelegt.split(' ').forEach(x => [...document.querySelectorAll('#xBank .kachel:not(.platz)')]
        .find(b => b.textContent.toLowerCase() === x).click());
      document.getElementById('xCheck').click();
      for(let t = 0; t < 200 && Lx.i === 0; t++) await new Promise(r => setTimeout(r, 20));
      return {typ: a.typ, w: kartei.w, n: kartei.n, naechste: faelligAufgaben([wortNachId('voda')], 1, known, new Set(), () => 'mc')[0].typ}; }""",
                 gelegt)
    h = seite.js("() => karteiTag()")
    assert z["typ"] == "kacheln" and z["w"]["voda"][0] == stufe
    assert z["w"]["brat"] == z["w"]["piti"] == [2, h, h - 7], "die anderen Woerter bleiben, wie sie sind"
    if stufe == 2:
        assert z["w"]["voda"] == [2, h, h - 7] and z["n"] == 0, "noch faellig"
        assert z["naechste"] == "mc", "naechstes Mal einzeln"


def test_gleiches_wort_mit_zwei_bedeutungen(welt):
    """ "sto" ist hundert und Tisch: der Satz zaehlt nur fuer den Eintrag aus
    seinem Level, und nie fuer einen, wenn das offen ist."""
    seite = welt()
    seite.js("""() => { CATEGORIES[0].words.push({id: 'hundert', bs: 'sto', de: 'hundert'}); CATEGORIES[1].words.push({id: 'tisch', bs: 'sto', de: 'Tisch'});
      known.add('hundert'); known.add('tisch');
      SENTENCES.push({kat: 'l2', text: 'Brat i ___.', answer: 'sto', de: 'Der Bruder und der Tisch.'}, {kat: 'l3', text: 'Sestra i ___.', answer: 'sto', de: 'x'}); }""")
    assert seite.js("() => ['hundert', 'tisch'].map(id => (faelligSaetze().je.get(id) || []).map(k => k.s.text))") == [[], ["Brat i ___."]]


def test_weniger_neue_woerter_bei_rueckstand(welt):
    seite = welt()
    z = seite.js("""() => { const alle = [...CATEGORIES[0].words, ...CATEGORIES[1].words].map(w => w.id), h = karteiTag(), r = {};
      for(const n of [0, 5, 20, 21, 26]){
        kartei = {tag: 0, n: 0, w: {}}; alle.slice(0, n).forEach(id => { kartei.w[id] = [0, h, h - 1]; });
        openLevel(2); startLesson(); const q = Lx.queue.filter(a => a.w && a.typ !== 'intro');
        r[n] = [q.filter(a => a.neu).length, q.filter(a => a.faellig).length]; }
      // schon elf Woerter dieses Levels gewusst: genau zehn Plaetze
      CATEGORIES[2].words.slice(0, 11).forEach(w => known.add(w.id)); openLevel(2); startLesson();
      const q = Lx.queue.filter(a => a.w && a.typ !== 'intro');
      r.voll = [q.filter(a => a.neu).length, q.filter(a => a.faellig).length, q.length];
      return r; }""")
    assert z["voll"] == [2, 5, 10]
    assert z["20"][1] == z["21"][1] == z["26"][1] == 5
    assert all(z[n][0] >= 2 for n in ("0", "5", "20", "21", "26"))
    assert seite.js("() => [neuHoechstens(20), neuHoechstens(21), KARTEI_IN_LEKTION, LEKTION_NEU_MIN]") == [5, 2, 5, 2]


def test_runde_heute_faellig_mit_saetzen(welt):
    seite = welt(luecken=VODA, faellig=["voda", "mlijeko", "lokalni"])
    q = seite.js("""() => { startKartei(); return Lx.queue.map(a => [a.w.id, !!a.s, a.rep]); }""")
    assert sorted(q) == [["lokalni", True, "Zwei"], ["mlijeko", False, "Eins"], ["voda", True, "Eins"]]


def test_fehler_im_beispielsatz_merkt_das_wort(welt):
    seite = welt()
    z = seite.js("""() => { const [a] = faelligAufgaben([wortNachId('lokalni')], 1, known, new Set(), () => 'mc');
      topfMerken(a, false); return topf; }""")
    assert list(z) == ["w:lokalni"]


def test_nur_auf_dem_geraet_und_mit_dem_konto_geleert(welt):
    seite = welt(luecken=VODA)
    seite.js(NAECHSTE, ["voda", {"ok": True}])
    assert len(json.loads(seite.js("() => localStorage.getItem('zmaj_satz_zuletzt')"))) == 1
    assert "satz_zuletzt" not in seite.js("() => JSON.stringify(standAlsObjekt())")
    # klein bleibt er auch nach vielen Woertern
    seite.js("""() => { for(let i = 0; i < 1700; i++) satzMerken({typ: 'gap', w: {id: 'x' + i}, s: SENTENCES[0]}, {ok: true}); }""")
    roh = seite.js("() => localStorage.getItem('zmaj_satz_zuletzt')")
    assert len(json.loads(roh)) == 1500 and len(roh) < 40000
    # kaputt: zaehlt als leer
    seite.js("() => { localStorage.setItem('zmaj_satz_zuletzt', '{kaputt'); _satzMerk = null; }")
    assert seite.js(NAECHSTE, ["voda", {"ok": True}])[0] == "gap"
    seite.js("() => standLeeren()")
    assert seite.js("() => localStorage.getItem('zmaj_satz_zuletzt')") is None


# ---------------------------------------------------------------------------
# Der echte Inhalt
# ---------------------------------------------------------------------------

def test_auswahl_ohne_zweite_richtige_antwort(seite, heute_stand):
    """Jede achte gebeugte Luecke: vier verschiedene Antworten; keine falsche
    ist eine Form desselben Worts, ein Aspektpartner oder heisst dasselbe."""
    seite.starten(stand=heute_stand())
    z = seite.js("""() => { const f = faelligSaetze(), schlecht = []; let n = 0, i = 0;
      const von = new Map(); f.loesungen.forEach(l => { const k = l.form.toLowerCase(); if(!von.has(k)) von.set(k, []); von.get(k).push(wortNachId(l.id).w); });
      for(const [s, id] of f.zuSatz){
        if(!lueckeMitWahl(s) || i++ % 8) continue;
        n++;
        const w = wortNachId(id).w, a = lueckeAblenker(s), g = new Set(geschwister(w).map(x => x.id));
        if(a.length !== 3 || new Set([...a, s.answer].map(x => x.toLowerCase())).size !== 4) schlecht.push([s.text, a]);
        a.forEach(x => (von.get(x.toLowerCase()) || []).forEach(v => { if(v.id === id || g.has(v.id) || v.de === w.de) schlecht.push([s.text, s.answer, x]); }));
      }
      return {n, schlecht}; }""")
    assert z["n"] > 250 and z["schlecht"] == []
    assert seite.fehler == []


def test_alle_level_zehn_plaetze_nichts_doppelt_nichts_unbekannt(seite, heute_stand):
    seite.starten(stand=heute_stand())
    z = seite.js("""() => { const erg = {n: 0, imSatz: 0, kurz: [], doppelt: [], unbekannt: []}, h = karteiTag();
      for(let lv = 0; lv < CATEGORIES.length; lv += lv < 70 ? 1 : 5) for(const modus of [0, 1, 2]){
        const c = CATEGORIES[lv], ws = c.words, wo = [c.id, modus];
        known = new Set(); passed = new Set(); kartei = {tag: 0, n: 0, w: {}}; satzMerkLeeren();
        CATEGORIES.slice(Math.max(0, lv - 8), lv).forEach(x => x.words.forEach(w => known.add(w.id)));
        CATEGORIES.slice(0, lv).forEach(x => passed.add(x.id));
        if(modus) ws.slice(0, modus === 1 ? Math.floor(ws.length / 2) : ws.length).forEach(w => known.add(w.id));
        (modus === 2 ? ws.map(w => w.id) : [...known]).forEach(id => { kartei.w[id] = [0, h, h - 1]; });
        catIdx = lv; buildLesson(); erg.n++;
        const q = Lx.queue.filter(t => t.typ !== 'intro'), mit = q.filter(t => t.w), ids = mit.map(t => t.w.id);
        // Ganz am Anfang acht, wie bisher; nie mehr als zehn
        if(ids.length > 10 || ids.length < (lv ? Math.min(10, ws.length) : 8)) erg.kurz.push([...wo, ids.length]);
        if(modus === 1 && mit.filter(t => t.neu).length < 2) erg.kurz.push([...wo, 'neu']);
        if(new Set(ids).size !== ids.length) erg.doppelt.push(wo);
        const saetze = t => t.s ? satzFassungen(t) : t.w && t.w.bs.includes(' ') ? [kachelNorm(t.w.bs)] : [];
        const alle = q.map(saetze);
        q.forEach((t, i) => { if(t.faellig && alle.some((l, j) => j !== i && l.some(x => alle[i].includes(x)))) erg.doppelt.push([...wo, alle[i][0]]); });
        const gez = new Set(gesehenFormen(new Set([...known, ...ids])).formen.flatMap(f => f.trim().split(' ')));
        const erstes = kachelErsterLevel(), grenze = freiBis();
        q.filter(t => t.faellig && t.s).forEach(t => { erg.imSatz++;
          if(t.s.eintrag){ if(!known.has(t.s.eintrag)) erg.unbekannt.push([...wo, t.s.text]); return; }
          lueckeTeile(t.typ === 'gap' ? t.s.text.replace('___', t.s.answer) : t.s.bs).trim().split(' ').forEach(x => {
            if(!gez.has(x) && erstes.has(x) && erstes.get(x) >= grenze) erg.unbekannt.push([...wo, t.s.bs || t.s.text, x]); }); });
      }
      return erg; }""")
    assert z["n"] > 400 and z["imSatz"] > 500
    assert (z["kurz"], z["doppelt"], z["unbekannt"]) == ([], [], [])
    assert seite.fehler == []
