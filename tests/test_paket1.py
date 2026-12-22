# -*- coding: utf-8 -*-
"""Wortschatz-Paket 1 (31.10.2026): Sektion 10 · Tun und Lassen.

140 Verben und 10 Notfall-Woerter, von Ajdin am 31.10.2026 durchgesehen
(Release\\Wortschatz\\paket_01.json, paket_01_entscheidungen.md). Hier steht,
was beim Einbau festgelegt wurde:

- jedes Wort steht direkt vor seinem Beispielsatz, die Level tragen
  "reihenfolge": True (wie routine: das Verb vor dem Ich-Satz);
- Aspektpaare (ostati / ostajati, doći / dolaziti) haben dieselbe deutsche
  Bedeutung und verschiedene Kennungen - getrennter Lernstand. Ajdin:
  „beide wörter rein die sollen separat sein wenn einer gelernt wurde dann
  ist der andere noch nicht gelernt“. "partner" nennt das Gegenstueck;
- in der Auswahl stehen die beiden nie zusammen, beim Tippen ist das
  Gegenstueck "Fast richtig!" mit dem Hinweis task.partner (das prueft
  tests_e2e/test_aspektpaare.py im Browser);
- " / "-Doppelformen zaehlen einzeln (matches() in web/index.html), "auch"
  nur dort, wo eine Form nicht schon im Wort steht.
"""
import re

import pytest
from k2_einbau import ohne_k2  # Level wie geliefert, ohne K2 und K7 (27.11.2026)

# Die Woerter je Level in der Reihenfolge des Pakets, ohne die Beispielsaetze.
# Bosnisch genau so, wie Ajdin es freigegeben hat - aendert sich hier etwas,
# aendert sich eine Kennung und damit Lernstand (AGENTS.md, Regel 1).
WOERTER = {
    "kommen_gehen": ["ostati", "ostajati", "dolaziti", "vratiti se", "vraćati se", "otići", "odlaziti",
                     "donijeti", "donositi", "proći", "prolaziti", "krenuti", "kretati", "stići", "stizati",
                     "ući", "ulaziti", "izaći", "izlaziti", "voziti", "putovati"],
    "geben_nehmen": ["dobiti", "dobivati", "nalaziti se", "izgubiti", "naći", "davati", "nositi", "uzeti",
                     "uzimati", "poslati", "slati", "pomagati", "čuvati", "ponuditi", "prodati", "prodavati",
                     "plaćati", "kupovati", "primati", "ukrasti"],
    "sagen_denken": ["željeti", "misliti", "smatrati", "značiti", "očekivati", "gledati", "pogledati",
                     "vjerovati", "čuti", "odlučiti", "nadati se", "odgovoriti", "odgovarati", "pričati",
                     "ispričati"],
    "verstehen": ["razgovarati", "shvatiti", "zaboraviti", "objasniti", "naučiti", "javiti se", "razmišljati",
                  "saznati", "slušati", "dogovoriti se", "bojati se", "sjetiti se", "sviđati se", "svidjeti se"],
    "anfangen": ["početi", "počinjati", "završiti", "završavati", "otvoriti", "otvarati", "nastaviti", "uspjeti",
                 "trajati", "promijeniti", "mijenjati", "prestati", "zatvoriti", "zatvarati",
                 "desiti se / dogoditi se"],
    "tun_machen": ["postojati", "koristiti", "postati", "živjeti", "igrati", "napraviti", "praviti", "uraditi",
                   "pročitati", "napisati", "baviti se", "pokušavati", "riješiti", "pripremiti", "popiti",
                   "pojesti"],
    "stellen_legen": ["stajati", "staviti", "stavljati", "držati", "ostaviti", "pasti", "sjediti", "baciti",
                      "ležati", "skinuti", "ustati", "obući", "leći"],
    "alltag_leben": ["izgledati", "roditi se", "potpisati", "uživati", "prijaviti se", "umrijeti", "dozvoliti / dopustiti",
                     "zanimati", "zavisiti", "nedostajati", "probuditi se", "smetati", "udati se", "oženiti se",
                     "zakasniti"],
    "passieren": ["izgubiti se", "spasiti", "povrijediti se", "paziti", "krvariti", "prehladiti se",
                  "onesvijestiti se", "boljeti / boliti", "disati / dihati", "razboljeti se / razboliti se",
                  "gorjeti / goriti"],
    "notfall": ["Upomoć!", "hitan slučaj", "hitna", "vatrogasci", "požar", "nesreća", "povreda", "rana", "krv",
                "lopov"],
}

# Ajdins Entscheidungen vom 31.10.2026: weitere Formen, die beim Tippen zaehlen
AUCH = {
    "izaći": ["izići"],
    "dobivati": ["dobijati"],
    "hitna": ["vozilo hitne pomoći", "sanitet", "kola hitne pomoći"],
}
# Pruefbericht 1.4, V3 (14.11.2026): zwei Beispielsaetze nehmen beim Tippen auch
# die andere richtige Fassung. Die Kennung bleibt (tests/test_pruefbericht14_antworten.py).
SATZ_AUCH = {"Uspjela sam!": ["Uspio sam!"], "Šta se desilo?": ["Šta se dogodilo?"]}
# Pruefbericht 1.4 (14.11.2026), Ajdins Antworten (B3/F14): das andere App-Wort gilt
# beim Tippen mit, nur in dieser Richtung (tests/test_pruefbericht14_tippen.py).
PRUEFBERICHT_AUCH = {"pripremiti": ["spremiti"], "nedostajati": ["faliti"]}
# K2 Wort-Alternativen (Ajdin K2, 20.11.2026, Karte V4-3 „nein“): diese Formen zaehlen
# beim Tippen NICHT. prisjetiti se ist ein eigenes Wort mit eigener Bedeutung.
ZAEHLT_NICHT = {"sjetiti se": ["prisjetiti se"]}
EIGENES_WORT = {"prisjetiti se": "sich zurückerinnern"}

# Gegenstuecke, die schon vor dem Paket in der App standen
ALTE_PARTNER = {"dolaziti": "doći", "davati": "dati", "pomagati": "pomoći", "plaćati": "platiti",
                "kupovati": "kupiti", "naučiti": "učiti", "pročitati": "čitati", "napisati": "pisati",
                "pokušavati": "pokušati", "ustati": "ustajati", "sjetiti se": "sjećati se",
                "uraditi": "raditi", "popiti": "piti", "pojesti": "jesti", "zakasniti": "kasniti"}


def _level(daten):
    """Die zehn Level aus Paket 1. Seit Paket 2 (31.10.2026) hat die Sektion
    vier Level mehr, die prueft tests/test_paket2.py."""
    return [k for k in ohne_k2(daten)["kategorien"] if k["id"] in WOERTER]


def _alle(daten):
    return [w for k in daten["kategorien"] for w in k["words"]]


def test_sektion_zehn_mit_zehn_leveln(grunddaten_vor_umzug):
    grunddaten = grunddaten_vor_umzug   # Level wie geliefert (grundwoerter_umzug.py, 13.11.2026)
    sektion = grunddaten["sektionen"][10]  # seit 13.11.2026 Nummer je Reiter, Saetze bauen geteilt (Stufen-Reiter)
    assert sektion["id"] == "tunlassen"
    assert sektion["label"] == "Sektion 2 · Tun und Lassen" and sektion["stufe"] == "B1"
    level = _level(grunddaten)
    assert [k["id"] for k in level] == list(WOERTER)
    assert all(k["sektion"] == "tunlassen" for k in level)
    # Die Level beginnen direkt hinter den 65 alten. Seit Paket 2 (31.10.2026)
    # stehen vor passieren vier Level mehr, siehe tests/test_paket2.py.
    ids = [k["id"] for k in grunddaten["kategorien"]]
    assert ids[65:73] == list(WOERTER)[:8]
    assert sum(len(k["words"]) for k in level) == 300
    # Die 65 Level davor sind unberuehrt, bis auf mačak und seinen Satz im
    # Level tiere (Paket 5, 06.11.2026, Ajdins Bestellung)
    assert sum(len(k["words"]) for k in grunddaten["kategorien"][:65]) == 1742


def test_jedes_wort_steht_vor_seinem_beispielsatz(grunddaten):
    for k in _level(grunddaten):
        assert k["reihenfolge"] is True, k["id"]
        woerter = k["words"]
        assert [w["bs"] for w in woerter[0::2]] == WOERTER[k["id"]], k["id"]
        for wort, satz in zip(woerter[0::2], woerter[1::2]):
            assert re.search(r"[.!?]$", satz["bs"]) and re.search(r"[.!?]$", satz["de"]), satz
            assert satz["bs"][:1].isupper() and satz["de"][:1].isupper(), satz
            assert "partner" not in satz and satz.get("auch") == SATZ_AUCH.get(satz["bs"]), satz
            assert satz["bs"] != wort["bs"], satz


def test_auch_formen_und_doppelformen(grunddaten):
    for w in _alle(grunddaten):
        formen = [f.strip() for f in w["bs"].split(" / ")]
        for a in w.get("auch", []):
            assert a not in formen, (w["bs"], a)     # steht schon im Wort, matches() trennt selbst
    neu = {w["bs"]: w for k in _level(grunddaten) for w in k["words"]}
    for bs, auch in {**AUCH, **SATZ_AUCH, **PRUEFBERICHT_AUCH}.items():
        assert neu[bs].get("auch") == auch, bs
    mit_auch = {bs for bs, w in neu.items() if w.get("auch")}
    assert mit_auch == set(AUCH) | set(SATZ_AUCH) | set(PRUEFBERICHT_AUCH)


@pytest.mark.parametrize("wort, form", sorted((w, f) for w, l in ZAEHLT_NICHT.items() for f in l))
def test_was_ajdin_ausgeschlossen_hat_zaehlt_nicht(grunddaten, wort, form):
    """Beim Tippen zaehlt das Wort, sein "auch", "auch_var" (varianten.py) und jedes
    andere Wort mit derselben Bedeutung (annehmbar() in web/index.html). Die Form darf
    in keinem davon stehen; als eigenes Wort mit anderer Bedeutung darf es sie geben."""
    w = {x["bs"]: x for k in _level(grunddaten) for x in k["words"]}[wort]
    assert form not in w.get("auch", []) + w.get("auch_var", []) and form not in w["bs"].split(" / ")
    assert w.get("partner") != form
    treffer = [x for x in _alle(grunddaten) if form in x["bs"].split(" / ") or form in x.get("auch", [])]
    assert [x["de"] for x in treffer] == ([EIGENES_WORT[form]] if form in EIGENES_WORT else []), form
    assert w["de"] != EIGENES_WORT.get(form)


def test_partner_stehen_in_der_app(grunddaten):
    alle = _alle(grunddaten)
    bs = [w["bs"] for w in alle]
    paare = set()
    for w in alle:
        if "partner" not in w:
            continue
        p = w["partner"]
        # razviti / razvijati gibt es zweimal: entwickeln und ausrollen (Teig), 22.12.2026.
        # Dann traegt genau eines der gleich geschriebenen Woerter dieselbe Bedeutung.
        assert bs.count(p) == 1 or [x["de"] for x in alle if x["bs"] == p].count(w["de"]) == 1, (w["bs"], p)
        assert p != w["bs"]
        paare.add(frozenset((w["bs"], p)))
    neu = {w["bs"]: w for k in _level(grunddaten) for w in k["words"]}
    for wort, alt in ALTE_PARTNER.items():
        assert neu[wort].get("partner") == alt, wort
    # Jedes Wort hat hoechstens ein Gegenstueck
    zaehler = {}
    for p in paare:
        for x in p:
            zaehler[x] = zaehler.get(x, 0) + 1
    # Ausnahme seit Paket 7 (06.11.2026): povući hat zwei Gegenstuecke,
    # povlačiti und vući. Die App liest partner in beide Richtungen. Seit Paket 19
    # (07.11.2026) ebenso izvršiti: vršiti und izvršavati.
    assert zaehler.pop("povući") == 2
    assert zaehler.pop("izvršiti") == 2
    assert max(zaehler.values()) == 1, [x for x, n in zaehler.items() if n > 1]
    # 39 aus Paket 1 (24 im Paket, 15 mit einem Wort, das schon da war), seit
    # Paket 2 (31.10.2026) 43 dazu - siehe tests/test_paket2.py -, seit den
    # Paketen 3 und 4 (01.11.2026) 27 (tests/test_paket3.py, test_paket4.py),
    # seit den Paketen 7 und 8 (06.11.2026) 136 (tests/test_paket7.py, test_paket8.py),
    # seit dem 07.11.2026 dići - dizati (Warteliste) und 201 aus den Paketen 10 bis 20
    # (tests/test_paket10.py bis test_paket20.py)
    # Was seit 2.1 dazukam (22.12.2026), zaehlen test_paket21.py bis test_paket29.py
    import b2_neu
    b2 = {w["bs"] for w in b2_neu.eintraege(grunddaten)}
    alte = {w["bs"] for w in b2_neu.ohne_b2(grunddaten)}
    vorher = [x for x in paare if x <= alte and not (x & b2 and x not in {
        frozenset((w["bs"], w["partner"])) for w in b2_neu.ohne_b2(grunddaten) if w.get("partner")})]
    assert len(vorher) == 39 + 43 + 27 + 136 + 1 + 201


def test_gleiche_bedeutung_im_neuen_teil_nur_bei_paaren(alle_daten):
    """Zwei Woerter mit derselben Bedeutung sind in der Auswahl nicht zu
    unterscheiden. Im neuen Teil darf das nur ein Aspektpaar sein - in
    jeder Sprache, und dort mit derselben Uebersetzung wie im Deutschen."""
    for code, daten in alle_daten.items():
        alle = _alle(daten)
        paare = {frozenset((w["bs"], w["partner"])) for w in alle if w.get("partner")}
        neu = {w["bs"] for k in _level(daten) for w in k["words"]}
        nach = {}
        for w in alle:
            nach.setdefault(w["de"].strip().lower().rstrip(".!?…  "), []).append(w["bs"])
        for bedeutung, liste in nach.items():
            if len(liste) < 2 or not neu & set(liste):
                continue
            if code == "tr" and bedeutung == "oturmak":
                continue     # sich setzen und sitzen, bedeutung_ausnahmen.json
            if set(liste) == {"Upomoć!", "pomoć"}:
                continue     # „Hilfe!“ im Notfall und „Hilfe“ (Paket 5): beides richtig, Ajdins Bedeutungen
            assert len(liste) == 2 and frozenset(liste) in paare, (code, bedeutung, liste)


def test_paare_heissen_in_jeder_sprache_gleich(alle_daten, grunddaten):
    # nach Kennung, weil es gleich geschriebene Verben gibt (pristajati, razvijati)
    ids = {w["id"] for w in _alle(grunddaten)}
    kennung = lambda w, bs: "%s:%s" % (w["de"].strip().lower(), bs)
    for code, daten in alle_daten.items():
        uebersetzt = {w["id"]: w["de"] for w in _alle(daten)}
        for w in _alle(grunddaten):
            p = w.get("partner")
            if p and kennung(w, p) in ids:
                assert uebersetzt[kennung(w, p)] == uebersetzt[w["id"]], (code, w["bs"], p)


@pytest.mark.parametrize("kennung", ["bleiben:ostati", "bleiben:ostajati", "kommen:doći", "kommen:dolaziti"])
def test_paare_haben_eigene_kennungen(grunddaten, kennung):
    ids = [w["id"] for w in _alle(grunddaten)]
    assert ids.count(kennung) == 1


def test_hinweis_auf_das_andere_verb_in_jeder_sprache(sprachcodes, index_html):
    import sprachen
    for code in sprachcodes:
        text = sprachen.TEXTE[code]["task.partner"]
        assert text.startswith(sprachen.TEXTE[code]["task.fast_richtig"]), code
        assert len(text) > len(sprachen.TEXTE[code]["task.fast_richtig"]) + 10, code
    assert "t('task.partner')" in index_html
    assert "t('task.fast_richtig')" in index_html
