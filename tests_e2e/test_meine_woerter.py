# -*- coding: utf-8 -*-
"""Meine Woerter (2.0, 18.12.2026): alle gelernten Woerter im Reiter
Wiederholen, mit Suche.

Wunsch einer Nutzerin aus dem Formular vom 15.12.2026. Ajdin: "wir machen
das in den update 2.0 weil es zum app design dazugehört", "die 3 jetzigen
etwas kleiner machen", "die such funktion ist eine perfekte idee"; am
18.12.2026 Fassung B gewaehlt (Release/Design_1.6/meine_woerter).

Was hier im echten Browser nachgeprueft wird:
  - die Reihenfolge im Reiter: drei Kacheln, der Hinweis ohne Leben, dann
    "Meine Woerter" mit Bild, Titel, Zahl und Suchfeld;
  - die Zahl "n gelernt" wie im Profil (ohneZa(known)), die Stufen-Reiter
    nur fuer Stufen mit Leveln, ihre Summe gleich der Zahl, eine Stufe
    ohne Gelerntes gestrichelt und nicht waehlbar, die Themen der Stufe mit
    Nummer, Name und Zahl ("k von m" bei halb gelernten Leveln);
  - gezeichnet wird nur, was aufgeklappt ist (ueber 8.000 Woerter);
  - die Suche: Bosnisch und Uebersetzung, c findet ć, d findet đ und dj,
    gross und klein egal, nur Gelerntes, Treffer aus allen Stufen mit
    Stufe und Thema, die Fundstelle markiert, "kafa" vor "kafana", leer
    wieder die Themen, ohne Treffer ein kurzer Satz, Enter sucht sofort,
    das Kreuz leert, beim Tippen nur eine Suche;
  - Aufklappen: aria-expanded, aria-controls, genau die gelernten Zeilen
    des Levels, zu wieder leer;
  - der Lautsprecher spielt dieselbe Aufnahme wie die Wortliste im Level;
  - der Stern ist der Stern der Aufgaben ('w:' + id): Kachel "Markiert",
    Filter "Markiert", gespeichert, und wieder weg;
  - leer: nur Titel und ein Satz, bis das erste Wort gelernt ist;
  - alle acht Sprachen: jeder Text da, nichts Rohes ("mw.", "{n}"), die
    Suche findet die Uebersetzung;
  - nichts laeuft ueber, jeder Knopf mindestens 44 x 44 (320 bis 768 px,
    hell und dunkel), dazu WebKit wie auf dem iPhone.

Die Kacheln selbst (Heute faellig, Fehler, Markiert) pruefen
test_kartei.py, test_stern.py und test_heute_faellig_zaehler.py.
"""
import re

import pytest
from conftest import Seite

SPRACHEN = ("de", "en", "tr", "sv", "nl", "nb", "da", "fr")
MW_TEXTE = ["topf.kachel", "mw.titel", "mw.gelernt", "mw.suche", "mw.suche_name", "mw.suche_weg",
            "mw.filter", "mw.alle", "mw.woerter", "mw.von", "mw.treffer", "mw.nichts", "mw.leer",
            "mw.markiert_leer", "mw.mehr"]

# Ein Stand mit gelernten Woertern in drei Stufen: die ersten drei Level von
# A1, zwei von A2, eins von B1 und die Level mit "ćevapi" und "kafa". Dazu
# ein Level von A1 nur zur Haelfte, dort steht "k von m".
STAND = r"""() => {
  const lv = st => reiterLevel(st);
  const such = re => CATEGORIES.findIndex(c => c.words.some(w => re.test(String(w.bs))));
  const wahl = new Set([...lv('A1').slice(0, 3), ...lv('A2').slice(0, 2), ...lv('B1').slice(0, 1)]);
  [/ćevap/i, /^kafa/i].forEach(re => { const i = such(re); if(i >= 0) wahl.add(i); });
  const gewusst = [], bestanden = [];
  [...wahl].sort((a, b) => a - b).forEach(i => {
    bestanden.push(CATEGORIES[i].id);
    CATEGORIES[i].words.forEach(w => gewusst.push(w.id));
  });
  const halb = lv('A1').find(i => !wahl.has(i) && CATEGORIES[i].words.length >= 6);
  CATEGORIES[halb].words.forEach((w, j) => { if(j % 2 === 0) gewusst.push(w.id); });
  return {gewusst, bestanden, halb, voll: [...wahl]};
}"""

# Was die Liste gerade zeigt
LISTE = r"""() => {
  const b = document.getElementById('mwBlatt');
  const txt = s => { const e = b.querySelector(s); return e ? e.textContent : null; };
  return {treffer: txt('.mwtreffer'), hinweis: txt('.mwhinweis'), reiter: !document.getElementById('mwStufen').hidden,
          themen: b.querySelectorAll('.mwthema').length,
          zeilen: [...b.querySelectorAll('.mwwort')].map(r => ({
            bs: r.querySelector('.bs').textContent, de: r.querySelector('.de').textContent,
            wo: r.querySelector('.wo') && r.querySelector('.wo').textContent,
            mark: [...r.querySelectorAll('mark')].map(m => m.textContent)}))};
}"""

# Die Treffer, unabhaengig von wiederholen.js gerechnet: jede gelernte Zeile
# der Wortlisten (wortzeilen), jede nur einmal, klein und ohne Akzente.
# Nur fuer Suchen ohne d, ß und Leerzeichen - dort gelten noch eigene Regeln.
ORAKEL = r"""(q) => {
  const g = s => String(s).toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '');
  const such = g(q), gesehen = new Set(), raus = [];
  CATEGORIES.forEach(c => wortzeilen(c).forEach(z => {
    const k = z.bs + '|' + z.de;
    if(!z.kann || gesehen.has(k)) return;
    gesehen.add(k);
    if(g(z.bs).includes(such) || g(z.de).includes(such)) raus.push(k);
  }));
  return raus;
}"""

# Die Lage oben: Reihenfolge, Titel, Zahl, Reiter und Themen, dazu was die
# Rohdaten erwarten lassen
OBEN = r"""() => {
  const $$ = s => [...document.querySelectorAll(s)];
  const bild = document.querySelector('#woerterBox .mwbild');
  const stufe = mw.stufe;
  const erwartet = CATEGORIES.map((c, i) => ({c, i})).filter(x => stufeVon(x.i) === stufe).map(x => {
    const alle = wortzeilen(x.c), k = alle.filter(z => z.kann).length;
    return k ? [String(x.i), String(levelNummer(x.i)), x.c.label,
                k < alle.length ? t('mw.von', {n: zahlText(k), m: zahlText(alle.length)}) : tp('mw.woerter', k, {n: zahlText(k)})] : null;
  }).filter(Boolean);
  return {
    reihe: [...document.getElementById('topfHome').children].map(e => e.id),
    titel: document.getElementById('mwTitel').textContent, gelernt: document.getElementById('mwGelernt').textContent,
    n: ohneZa(known), bild: bild && [bild.getAttribute('alt'), bild.getAttribute('src')],
    stufen: STUFEN.filter(st => reiterLevel(st).length), jetzt: stufeVon(firstOpen()), stufe,
    // eine Stufe ist waehlbar, sobald eines ihrer Level eine gelernte Zeile hat
    da: Object.fromEntries(STUFEN.map(st => [st, CATEGORIES.some((c, i) => stufeVon(i) === st && wortzeilen(c).some(z => z.kann))])),
    reiter: $$('#mwStufen [role=tab]').map(b => [b.id, b.className, b.disabled, b.getAttribute('aria-selected'),
                                                  b.querySelector('.szi').textContent]),
    themen: $$('#mwBlatt .mwthema').map(li => [li.dataset.i, li.querySelector('.mwnr').textContent,
                                               li.querySelector('.mwname').textContent, li.querySelector('.mwzahl').textContent]),
    erwartet,
    blatt: [document.getElementById('mwBlatt').getAttribute('role'), document.getElementById('mwBlatt').getAttribute('aria-labelledby')],
    gezeichnet: $$('#mwBlatt .mwwort').length,
    zu: $$('#mwBlatt .mwliste').every(l => l.hidden && !l.children.length),
  };
}"""

# Lage und Groesse: was ueber den Rand geht, und Knoepfe unter 44 x 44
MASSE = r"""() => {
  const w = document.documentElement.clientWidth, raus = [], klein = [];
  document.querySelectorAll('#topfHome *').forEach(e => {
    if(!e.offsetParent || e.classList.contains('nurleser')) return;
    const r = e.getBoundingClientRect();
    if(r.right > w + 0.5 || r.left < -0.5) raus.push(e.className + ' ' + Math.round(r.left) + '-' + Math.round(r.right));
  });
  document.querySelectorAll('#topfHome button').forEach(b => {
    if(!b.offsetParent) return;
    const r = b.getBoundingClientRect();
    if(r.width < 43.5 || r.height < 43.5) klein.push((b.id || b.className) + ' ' + r.width.toFixed(1) + 'x' + r.height.toFixed(1));
  });
  return {fenster: w, breit: document.documentElement.scrollWidth, raus, klein};
}"""


def _oeffnen(seite, heute_stand, sprache="de", **mehr):
    """Den Stand bauen (dafuer muss die App einmal geladen sein), dann mit
    ihm neu starten und den Reiter Wiederholen zeigen."""
    seite.starten(stand=heute_stand())
    d = seite.js(STAND)
    seite.starten(stand=heute_stand(gewusst=d["gewusst"], bestanden=d["bestanden"], **mehr), sprache=sprache)
    seite.js("() => { homeMode = 'topf'; showHome(); }")
    return d


def _suchen(seite, q):
    """Wie getippt, dann warten, bis die Suche gelaufen ist (sie wartet
    MW_WARTE ms auf das naechste Zeichen)."""
    seite.page.fill("#mwSuche", q)
    seite.page.wait_for_function("(q) => mw.such === q", arg=q)
    return seite.js(LISTE)


def _paare(liste):
    return sorted(z["bs"] + "|" + z["de"] for z in liste["zeilen"])


def _formen(text):
    """Die Formen eines Eintrags ohne Klammer: "kahva / kafa" -> kahva, kafa"""
    return [x.strip(" .!?") for x in re.sub(r"\([^)]*\)", " ", text.lower()).split("/") if x.strip()]


def test_zahl_reiter_und_themen(seite, heute_stand):
    d = _oeffnen(seite, heute_stand)
    o = seite.js(OBEN)
    # unter den drei Kacheln und dem (versteckten) Hinweis ohne Leben
    assert o["reihe"] == ["karteiBox", "topfBox", "sternBox", "lebenBox", "woerterBox"]
    assert o["titel"] == "Meine Wörter"
    assert o["bild"] == ["", "symbole/geschichten.webp"]
    # die Zahl wie im Profil: jedes gelernte Wort einmal
    n = len(set(d["gewusst"]))
    assert o["n"] == n and o["gelernt"] == "%d gelernt" % n
    # Reiter nur fuer Stufen mit Leveln, zusammen genau die Zahl oben
    assert [r[0] for r in o["reiter"]] == ["mwSt" + st for st in o["stufen"]]
    assert sum(int(r[4]) for r in o["reiter"]) == n
    for rid, klasse, aus, gewaehlt, zahl in o["reiter"]:
        assert (klasse, aus) == (("offen", False) if o["da"][rid[4:]] else ("bald", True)), rid
        assert gewaehlt == ("true" if rid == "mwSt" + o["stufe"] else "false"), rid
    assert [r[1] for r in o["reiter"]].count("bald") >= 1, "eine Stufe ohne Gelerntes steht gestrichelt da"
    # gewaehlt ist die Stufe, in der gerade gelernt wird
    assert o["stufe"] == o["jetzt"] == "A1"
    assert o["blatt"] == ["tabpanel", "mwStA1"]
    # die Themen der Stufe, mit Nummer, Name und Zahl; halb gelernt "k von m"
    assert o["themen"] == o["erwartet"] and len(o["themen"]) >= 3
    halb = [x for x in o["themen"] if x[0] == str(d["halb"])]
    assert halb and re.fullmatch(r"\d+ von \d+", halb[0][3]), halb
    voll = [x for x in o["themen"] if int(x[0]) in d["voll"]]
    assert voll and all(re.fullmatch(r"\d+ Wörter", x[3]) for x in voll), voll
    # gezeichnet wird nur, was aufgeklappt ist
    assert o["gezeichnet"] == 0 and o["zu"]
    # andere Stufe
    seite.page.click("#mwStA2")
    o = seite.js(OBEN)
    assert o["stufe"] == "A2" and o["blatt"] == ["tabpanel", "mwStA2"]
    assert [r[3] for r in o["reiter"] if r[0] == "mwStA2"] == ["true"]
    assert o["themen"] == o["erwartet"] and o["themen"]
    # eine gestrichelte Stufe laesst sich nicht waehlen
    bald = [r[0] for r in o["reiter"] if r[1] == "bald"][0]
    seite.js("(id) => document.getElementById(id).click()", bald)
    assert seite.js("() => mw.stufe") == "A2"
    assert seite.fehler == []


def test_suche_in_beiden_sprachen_und_ohne_haekchen(seite, heute_stand):
    _oeffnen(seite, heute_stand)
    # c statt ć, gross oder klein: dieselben Treffer, aus allen Stufen, ohne Reiter
    erg = [_suchen(seite, q) for q in ("cevap", "ćevap", "ĆEVAP")]
    assert erg[0] == erg[1] == erg[2]
    liste = erg[0]
    assert not liste["reiter"] and liste["themen"] == 0
    assert _paare(liste) == sorted(seite.js(ORAKEL, "cevap")) and liste["zeilen"]
    assert liste["treffer"] == "%d Treffer" % len(liste["zeilen"])
    cevapi = [z for z in liste["zeilen"] if z["bs"].lower().startswith("ćevap")]
    assert cevapi and cevapi[0]["mark"][0] == "ćevap", "markiert wird der echte Text, mit ć"
    assert all(re.fullmatch(r"[ABC][12] · .+", z["wo"]) for z in liste["zeilen"])
    # Bosnisch: das Wort selbst vor allem, was nur damit beginnt
    liste = _suchen(seite, "kafa")
    assert _paare(liste) == sorted(seite.js(ORAKEL, "kafa")) and len(liste["zeilen"]) >= 2
    assert "kafa" in _formen(liste["zeilen"][0]["bs"]), liste["zeilen"][0]
    # die Uebersetzung
    liste = _suchen(seite, "Kaffee")
    assert _paare(liste) == sorted(seite.js(ORAKEL, "Kaffee")) and liste["zeilen"]
    assert all([m.lower() for m in z["mark"]] == ["kaffee"] for z in liste["zeilen"]), liste["zeilen"]
    assert "kaffee" in _formen(liste["zeilen"][0]["de"]), liste["zeilen"][0]
    # đ: als d, als dj und wie geschrieben
    wort = seite.js(r"""() => { for(const z of mwDaten().flach){
        const m = String(z.bs).match(/[\p{L}]*đ[\p{L}]*/iu); if(m && m[0].length > 3) return m[0]; } return null; }""")
    assert wort, "kein gelerntes Wort mit đ im Stand"
    for q in (wort.replace("đ", "d").replace("Đ", "D"), wort.replace("đ", "dj").replace("Đ", "Dj"), wort, wort.upper()):
        liste = _suchen(seite, q)
        assert any("".join(z["mark"]).lower() == wort.lower() for z in liste["zeilen"]), (q, liste)
    # nur Gelerntes: ein Wort aus einem anderen Level findet nichts
    fremd = seite.js(r"""() => { const g = s => String(s).toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '');
        const gelernt = mwDaten().flach.map(z => g(z.bs) + ' ' + g(z.de)).join(' | ');
        for(const c of CATEGORIES) for(const w of c.words){
          if(known.has(w.id)) continue;
          const b = g(String(w.bs).split(' / ')[0]);
          // ohne d und ss: die finden auch đ, dj und ß (mwMuster)
          if(b.length > 5 && /^[a-ce-z]+$/.test(b) && !/ss/.test(b) && !gelernt.includes(b)) return b; }
        return null; }""")
    assert fremd
    liste = _suchen(seite, fremd)
    assert liste["zeilen"] == [] and liste["hinweis"] == "Kein gelerntes Wort passt dazu."
    # das Kreuz leert und laesst den Fokus im Feld; die Themen sind wieder da
    seite.page.click("#mwWeg")
    z = seite.js("""() => [document.getElementById('mwSuche').value, mw.such, document.activeElement.id,
        document.getElementById('mwWeg').hidden]""")
    assert z == ["", "", "mwSuche", True]
    liste = seite.js(LISTE)
    assert liste["reiter"] and liste["themen"] > 0 and liste["zeilen"] == []
    # Enter sucht sofort und schliesst die Tastatur
    seite.page.fill("#mwSuche", "kafa")
    seite.page.press("#mwSuche", "Enter")
    assert seite.js("() => mw.such === 'kafa' && document.activeElement !== document.getElementById('mwSuche')")
    # Beim Tippen rechnet die Suche einmal, nicht bei jedem Zeichen
    seite.page.fill("#mwSuche", "")
    seite.page.wait_for_function("() => mw.such === ''")
    seite.js("() => { window.__suchen = []; const alt = mwSuchen; window.mwSuchen = q => { window.__suchen.push(q); alt(q); }; }")
    seite.page.locator("#mwSuche").press_sequentially("kafa", delay=10)
    seite.page.wait_for_function("() => mw.such === 'kafa'")
    assert seite.js("() => window.__suchen") == ["kafa"]
    assert seite.fehler == []


def test_thema_aufklappen(seite, heute_stand):
    _oeffnen(seite, heute_stand)
    i, j = seite.js("() => [...document.querySelectorAll('#mwBlatt .mwthema')].slice(0, 2).map(li => +li.dataset.i)")
    lage = """(i) => { const li = document.querySelector('#mwBlatt .mwthema[data-i="' + i + '"]'), b = li.querySelector('.mwkopf'),
        l = document.getElementById('mwt' + i), soll = wortzeilen(CATEGORIES[i]).filter(z => z.kann);
      return {auf: b.getAttribute('aria-expanded'), steuert: b.getAttribute('aria-controls'), knopf: b.tagName + ':' + b.type,
              klasse: li.className, versteckt: l.hidden, n: l.querySelectorAll('.mwwort').length, soll: soll.length,
              erste: l.querySelector('.mwwort') && [l.querySelector('.bs').textContent, l.querySelector('.de').textContent,
                                                    l.querySelector('.bs').getAttribute('lang')],
              sollErste: soll.length ? [soll[0].bs, soll[0].de, 'bs'] : null}; }"""
    z = seite.js(lage, i)
    assert z["auf"] == "false" and z["steuert"] == "mwt%d" % i and z["knopf"] == "BUTTON:button"
    assert z["versteckt"] and z["n"] == 0
    seite.page.click("#mwBlatt .mwthema[data-i='%d'] .mwkopf" % i)
    z = seite.js(lage, i)
    assert z["auf"] == "true" and "auf" in z["klasse"].split() and not z["versteckt"]
    assert z["n"] == z["soll"] > 0 and z["erste"] == z["sollErste"]
    # ein zweites dazu: beide offen
    seite.page.click("#mwBlatt .mwthema[data-i='%d'] .mwkopf" % j)
    assert seite.js(lage, i)["auf"] == seite.js(lage, j)["auf"] == "true"
    # wieder zu: die Zeilen sind weg, nicht nur versteckt
    seite.page.click("#mwBlatt .mwthema[data-i='%d'] .mwkopf" % i)
    z = seite.js(lage, i)
    assert z["auf"] == "false" and z["versteckt"] and z["n"] == 0
    assert seite.js(lage, j)["n"] == seite.js(lage, j)["soll"]
    assert seite.fehler == []


def test_lautsprecher_wie_die_wortliste_im_level(seite, heute_stand):
    _oeffnen(seite, heute_stand)
    i = seite.js("() => +document.querySelector('#mwBlatt .mwthema').dataset.i")
    seite.page.click("#mwBlatt .mwthema[data-i='%d'] .mwkopf" % i)
    toene = seite.js("(i) => [...document.querySelectorAll('#mwt' + i + ' .mwton')].map(b => b.dataset.ton)", i)
    assert len(toene) >= 2
    # dieselben Toene wie die Wortliste des Levels, in derselben Reihenfolge
    seite.js("(i) => openLevel(i)", i)
    assert seite.js("() => [...document.querySelectorAll('#wordList .wortton')].map(b => b.dataset.ton)") == toene
    # zurueck: das Thema ist noch offen
    seite.js("() => { homeMode = 'topf'; showHome(); }")
    assert seite.js("(i) => !document.getElementById('mwt' + i).hidden", i)
    seite.js("() => { window.__gesprochen = []; window.speak = x => { window.__gesprochen.push(x); }; }")
    seite.page.click("#mwt%d .mwton >> nth=1" % i)
    assert seite.js("() => window.__gesprochen") == [toene[1]]
    knopf = seite.js("""(i) => { const b = document.querySelectorAll('#mwt' + i + ' .mwton')[1], r = b.getBoundingClientRect(),
        bs = document.getElementById(b.getAttribute('aria-describedby'));
      return [b.tagName, b.getAttribute('aria-label'), bs && bs.classList.contains('bs'), r.width >= 44 && r.height >= 44]; }""", i)
    assert knopf == ["BUTTON", "Hören", True, True]
    assert seite.fehler == []


def test_stern_wie_in_der_aufgabe(seite, heute_stand):
    _oeffnen(seite, heute_stand)
    i = seite.js("() => +document.querySelector('#mwBlatt .mwthema').dataset.i")
    seite.page.click("#mwBlatt .mwthema[data-i='%d'] .mwkopf" % i)
    k = seite.js("(i) => document.querySelector('#mwt' + i + ' .mwstern[data-k]').dataset.k", i)
    assert k.startswith("w:")
    lage = """(k) => { const b = document.querySelector('#mwBlatt .mwstern[data-k="' + k + '"]'),
        s = JSON.parse(localStorage.getItem('zmaj_stand') || '{}').stern || {};
      return {an: !!stern[k], gedrueckt: b && b.getAttribute('aria-pressed'), gold: !!(b && b.querySelector('svg.an')),
              name: b && b.getAttribute('aria-label'), kachel: document.querySelector('#sternBox .topfzahl').textContent,
              los: !!document.getElementById('sternLos'), filter: document.getElementById('mwSternZahl').textContent,
              gespeichert: k in s}; }"""
    assert seite.js(lage, k) == {"an": False, "gedrueckt": "false", "gold": False, "name": "Markieren",
                                 "kachel": "0", "los": False, "filter": "0", "gespeichert": False}
    seite.page.click("#mwBlatt .mwstern[data-k='%s']" % k)
    assert seite.js(lage, k) == {"an": True, "gedrueckt": "true", "gold": True, "name": "Markieren",
                                 "kachel": "1", "los": True, "filter": "1", "gespeichert": True}
    # Filter "Markiert": nur dieses Wort, ueber alle Stufen, ohne Reiter
    seite.page.click("#mwFilter [data-filter=stern]")
    assert seite.js("() => [...document.querySelectorAll('#mwFilter button')].map(b => b.getAttribute('aria-pressed'))") == ["false", "true"]
    liste = seite.js(LISTE)
    assert not liste["reiter"] and len(liste["zeilen"]) == 1
    # wieder weg, gleich dort
    seite.page.click("#mwBlatt .mwstern[data-k='%s']" % k)
    z = seite.js(lage, k)
    assert (z["an"], z["gedrueckt"], z["kachel"], z["los"], z["filter"], z["gespeichert"]) == (False, "false", "0", False, "0", False)
    # ein Stern aus einer Aufgabe steht auch hier
    k2 = seite.js("""() => { const z = mwDaten().flach.find(z => z.id); stern['w:' + z.id] = {z: Date.now(), r: 0};
        saveProgress(); showTopf(); return 'w:' + z.id; }""")
    liste = seite.js(LISTE)
    assert len(liste["zeilen"]) >= 1
    assert seite.js(lage, k2)["gedrueckt"] == "true"
    # ohne Sterne ein kurzer Satz
    seite.js("() => { stern = {}; saveProgress(); showTopf(); }")
    assert seite.js(LISTE)["hinweis"] == "Noch kein Wort markiert. Tippe auf den Stern neben einem Wort."
    seite.page.click("#mwFilter [data-filter=alle]")
    liste = seite.js(LISTE)
    assert liste["reiter"] and liste["themen"] > 0
    # Zeilen aus einem Satz haben keine eigene Kennung und darum keinen Stern
    assert seite.js("() => [...document.querySelectorAll('#mwBlatt .mwstern.leer')].every(e => e.tagName === 'SPAN' && !e.dataset.k)")
    assert seite.fehler == []


def test_leer_bis_zum_ersten_wort(seite, heute_stand):
    seite.starten(stand=heute_stand())
    seite.js("() => { homeMode = 'topf'; showHome(); }")
    lage = """() => { const da = id => document.getElementById(id).offsetParent !== null;
      return {titel: da('mwTitel') && document.getElementById('mwTitel').textContent,
              leer: da('mwLeer') && document.getElementById('mwLeer').textContent,
              rest: ['mwGelernt', 'mwSucheFeld', 'mwFilter', 'mwStufen', 'mwBlatt'].filter(da)}; }"""
    assert seite.js(lage) == {"titel": "Meine Wörter",
                              "leer": "Noch keine Wörter gelernt. Nach deiner ersten Lektion stehen sie hier.",
                              "rest": []}
    # das erste Level gelernt: alles da, ohne Neuladen
    seite.js("() => { CATEGORIES[0].words.forEach(w => known.add(w.id)); showTopf(); }")
    z = seite.js(lage)
    assert z["leer"] is False and z["rest"] == ["mwGelernt", "mwSucheFeld", "mwFilter", "mwStufen", "mwBlatt"]
    assert seite.js("() => document.getElementById('mwGelernt').textContent") == "%d gelernt" % seite.js("() => ohneZa(known)")
    assert seite.fehler == []


def test_alle_sprachen(seite, heute_stand):
    """Jeder Text in jeder Sprache da, nichts Rohes, Zahl und Suche gehen."""
    import sprachen
    d = _oeffnen(seite, heute_stand)
    n = len(set(d["gewusst"]))
    assert n < 1000, "ohne Tausendertrenner"
    for code in SPRACHEN:
        texte = sprachen.TEXTE[code]
        for k in MW_TEXTE:
            assert isinstance(texte.get(k), str) and texte[k].strip(), (code, k)
        for k in ("mw.woerter", "mw.treffer"):
            assert texte[k].count("|") == 1 and all("{n}" in x for x in texte[k].split("|")), (code, k)
        assert "{n}" in texte["mw.von"] and "{m}" in texte["mw.von"], code
        seite.js("async (c) => { await setzeSprache(c); homeMode = 'topf'; showHome(); }", code)
        z = seite.js("""(keys) => { const box = document.getElementById('woerterBox'), feld = document.getElementById('mwSuche');
            const attr = [...box.querySelectorAll('*')].flatMap(e => ['aria-label', 'placeholder', 'title'].map(a => e.getAttribute(a)).filter(Boolean));
            return {fehlt: keys.filter(k => T[k] === undefined), text: box.textContent + ' ' + attr.join(' '),
                    titel: document.getElementById('mwTitel').textContent, gelernt: document.getElementById('mwGelernt').textContent,
                    platzhalter: feld.placeholder, name: document.querySelector('label[for=mwSuche]').textContent,
                    weg: document.getElementById('mwWeg').getAttribute('aria-label'),
                    filter: document.getElementById('mwFilter').getAttribute('aria-label'),
                    alle: document.querySelector('#mwFilter [data-filter=alle]').textContent,
                    kachel: document.querySelector('#topfBox .topfwort').textContent,
                    sprache: document.documentElement.lang}; }""", MW_TEXTE)
        assert z["sprache"] == code and z["fehlt"] == [], (code, z["fehlt"])
        assert "mw." not in z["text"] and "{" not in z["text"] and "}" not in z["text"], (code, z["text"][:300])
        assert z["titel"] == texte["mw.titel"] and z["gelernt"] == texte["mw.gelernt"].replace("{n}", str(n)), code
        assert z["platzhalter"] == texte["mw.suche"] and z["name"] == texte["mw.suche_name"], code
        assert z["weg"] == texte["mw.suche_weg"] and z["filter"] == texte["mw.filter"], code
        assert z["alle"] == texte["mw.alle"] and z["kachel"] == texte["topf.kachel"], code
        # die Suche findet die Uebersetzung dieser Sprache
        de = seite.js("() => mwDaten().flach.find(z => /^[\\p{L} ]{4,}$/u.test(z.de)).de")
        liste = _suchen(seite, de)
        assert any(x["de"] == de for x in liste["zeilen"]), (code, de)
        assert liste["treffer"] == seite.js("(n) => tp('mw.treffer', n, {n})", len(liste["zeilen"])), code
        seite.page.fill("#mwSuche", "")
        seite.page.wait_for_function("() => mw.such === ''")
    assert seite.fehler == []


@pytest.mark.parametrize("breite,sprache,schema", [(320, "fr", "dark"), (360, "de", "light"), (768, "nl", "light")])
def test_nichts_laeuft_ueber_und_gross_genug(browser, basis, heute_stand, breite, sprache, schema):
    ctx = browser.new_context(viewport={"width": breite, "height": 800}, locale="de-DE",
                              service_workers="block", color_scheme=schema)
    seite = Seite(ctx.new_page(), basis)
    try:
        _oeffnen(seite, heute_stand, sprache)
        seite.page.click("#mwBlatt .mwkopf")
        for schritt in ("oben", "suche", "markiert"):
            if schritt == "suche":
                _suchen(seite, "kafa")
            if schritt == "markiert":
                seite.page.fill("#mwSuche", "")
                seite.page.wait_for_function("() => mw.such === ''")
                seite.page.click("#mwFilter [data-filter=stern]")
            m = seite.js(MASSE)
            assert m["breit"] == m["fenster"], (schritt, m)
            assert m["raus"] == [], (schritt, m["raus"])
            assert m["klein"] == [], (schritt, m["klein"])
        assert seite.fehler == []
    finally:
        ctx.close()


def test_iphone_webkit(webkit, basis, heute_stand):
    """WebKit, die Engine des iPhones: Suche ohne Haekchen, Markierung,
    nichts laeuft ueber."""
    ctx = webkit.new_context(viewport={"width": 390, "height": 844}, locale="de-DE", service_workers="block")
    seite = Seite(ctx.new_page(), basis)
    try:
        _oeffnen(seite, heute_stand)
        liste = _suchen(seite, "cevap")
        assert any(z["mark"][:1] == ["ćevap"] for z in liste["zeilen"]), liste
        seite.page.fill("#mwSuche", "")
        seite.page.wait_for_function("() => mw.such === ''")
        seite.page.click("#mwBlatt .mwkopf")
        m = seite.js(MASSE)
        assert m["breit"] == m["fenster"] and m["raus"] == [] and m["klein"] == [], m
        assert seite.fehler == []
    finally:
        ctx.close()
