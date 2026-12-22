# -*- coding: utf-8 -*-
"""Wortschatz-Paket 2 (31.10.2026): vier Level in Tun und Lassen und
Sektion 11 · Wie etwas ist.

150 Eintraege, von Ajdin am 31.10.2026 durchgesehen
(Release\\Wortschatz\\paket_02.json, paket_02_entscheidungen.md). Aus Nr. 139
sind zwei Woerter geworden (okus, ukus), also 151 Woerter mit Beispielsatz.
Hier steht, was beim Einbau festgelegt wurde:

- wie in Paket 1 steht jedes Wort direkt vor seinem Beispielsatz, die Level
  tragen "reihenfolge": True (tests/test_paket1.py);
- die vier neuen Level von Tun und Lassen stehen vor passieren und notfall,
  die sieben von Sektion 11 dahinter (seit 01.11.2026 folgen die
  Sektionen 12 bis 14, tests/test_paket3.py und test_paket4.py);
- Adjektive zeigen die maennliche Form, weibliche und saechliche stehen in
  "auch" und zaehlen beim Tippen. "(m/w)" haette die deutsche Bedeutung und
  damit die Kennung veraendert;
- "partner" steht bei allen neuen Paaren an beiden Woertern, auch am Verb
  aus Paket 1 oder der App;
- gleich geschriebene Woerter (dug lang / dug Schulden, jako sehr / jak
  stark) kommen nie zusammen in eine Auswahl: dasselbe bs schliesst
  distractors() aus, eine Form in "auch" geschwister() in web/index.html.
"""
import re

import pytest
from k2_einbau import ohne_k2  # Level wie geliefert, ohne K2 und K7 (27.11.2026)

TUN = ["paare_geben", "paare_denken", "paare_alltag", "im_haushalt"]
WIE = ["lang_kurz", "voll_leer", "moeglich", "wie_jemand_ist", "benehmen", "glueck_sorgen", "sinne"]

# Die Woerter je Level ohne die Beispielsaetze. Bosnisch genau so, wie Ajdin
# es freigegeben hat - aendert sich hier etwas, aendert sich eine Kennung und
# damit Lernstand (AGENTS.md, Regel 1).
WOERTER = {
    "paare_geben": ["nalaziti", "primiti", "nuditi", "iskoristiti", "sačuvati", "gubiti", "ostavljati", "bacati",
                    "skidati", "krasti", "pokazivati", "pozivati", "potražiti", "naručivati"],
    "paare_denken": ["javljati se", "objašnjavati", "odlučivati", "rješavati", "razmisliti", "shvatati",
                     "zaboravljati", "poslušati", "dogovarati se", "sačekati"],
    "paare_alltag": ["postajati", "nastavljati", "dešavati se / događati se", "padati", "pripremati",
                     "buditi se", "buditi", "probuditi", "prestajati", "uspijevati", "ženiti se", "udavati se",
                     "paliti", "posjećivati", "gasiti", "popravljati"],
    "im_haushalt": ["iznijeti", "složiti", "oprati", "miješati", "pokvariti se", "obrisati", "brisati", "sušiti",
                    "rezati", "skuhati", "pržiti", "zaliti", "objesiti", "počistiti", "usisavati", "usisati"],
    "lang_kurz": ["daleko", "visok", "težak", "širok", "dug", "nizak", "kratak", "uzak", "lagan", "tanak",
                  "debeo", "mršav"],
    "voll_leer": ["isti", "jak", "pun", "bogat", "drugačiji", "slab", "prazan", "tačan", "suh", "pogrešan",
                  "siromašan", "tvrd", "mokar", "mekan"],
    "moeglich": ["potreban", "moguć", "poseban", "siguran", "sličan", "spreman", "slobodan", "jednostavan",
                 "običan", "čudan", "nemoguć", "gotov", "komplikovan", "zauzet", "pravi"],
    "wie_jemand_ist": ["drag", "ozbiljan", "vrijedan", "pametan", "iskren", "zao", "hrabar", "glup", "pošten",
                       "veseo", "oprezan"],
    "benehmen": ["ljubazan", "pristojan", "pažljiv", "lijen", "strpljiv", "sebičan", "smiren", "bezobrazan",
                 "tvrdoglav", "stidljiv", "škrt"],
    "glueck_sorgen": ["sreća", "osjećaj", "briga", "zahvalan", "Sretno!", "zabrinut", "zbunjen", "razočaran",
                      "ljubomoran", "zaljubljen", "opušten", "uzbuđen", "uplašen", "pospan"],
    "sinne": ["osjetiti", "primijetiti", "probati", "miris", "taman", "okus", "ukus", "svijetao", "mrak", "buka",
              "tišina", "tih", "dirati", "glasan", "gorak", "mirisati", "smrdjeti / smrditi", "bljutav"],}

# Adjektive: weibliche und saechliche Form aus dem Paket ("formen"), sie
# zaehlen beim Tippen (auch). Angezeigt wird die maennliche.
FORMEN = {
    "visok": ("visoka", "visoko"), "težak": ("teška", "teško"), "širok": ("široka", "široko"),
    "dug": ("duga", "dugo"), "nizak": ("niska", "nisko"), "kratak": ("kratka", "kratko"),
    "uzak": ("uska", "usko"), "lagan": ("lagana", "lagano"), "tanak": ("tanka", "tanko"),
    "debeo": ("debela", "debelo"), "mršav": ("mršava", "mršavo"), "isti": ("ista", "isto"),
    "jak": ("jaka", "jako"), "pun": ("puna", "puno"), "bogat": ("bogata", "bogato"),
    "drugačiji": ("drugačija", "drugačije"), "slab": ("slaba", "slabo"), "prazan": ("prazna", "prazno"),
    "tačan": ("tačna", "tačno"), "suh": ("suha", "suho"), "pogrešan": ("pogrešna", "pogrešno"),
    "siromašan": ("siromašna", "siromašno"), "tvrd": ("tvrda", "tvrdo"), "mokar": ("mokra", "mokro"),
    "mekan": ("mekana", "mekano"), "potreban": ("potrebna", "potrebno"), "moguć": ("moguća", "moguće"),
    "poseban": ("posebna", "posebno"), "siguran": ("sigurna", "sigurno"), "sličan": ("slična", "slično"),
    "spreman": ("spremna", "spremno"), "slobodan": ("slobodna", "slobodno"),
    "jednostavan": ("jednostavna", "jednostavno"), "običan": ("obična", "obično"), "čudan": ("čudna", "čudno"),
    "nemoguć": ("nemoguća", "nemoguće"), "gotov": ("gotova", "gotovo"),
    "komplikovan": ("komplikovana", "komplikovano"), "zauzet": ("zauzeta", "zauzeto"),
    "pravi": ("prava", "pravo"), "drag": ("draga", "drago"), "ozbiljan": ("ozbiljna", "ozbiljno"),
    "vrijedan": ("vrijedna", "vrijedno"), "pametan": ("pametna", "pametno"), "iskren": ("iskrena", "iskreno"),
    "zao": ("zla", "zlo"), "hrabar": ("hrabra", "hrabro"), "glup": ("glupa", "glupo"),
    "pošten": ("poštena", "pošteno"), "veseo": ("vesela", "veselo"), "oprezan": ("oprezna", "oprezno"),
    "ljubazan": ("ljubazna", "ljubazno"), "pristojan": ("pristojna", "pristojno"),
    "pažljiv": ("pažljiva", "pažljivo"), "lijen": ("lijena", "lijeno"), "strpljiv": ("strpljiva", "strpljivo"),
    "sebičan": ("sebična", "sebično"), "smiren": ("smirena", "smireno"),
    "bezobrazan": ("bezobrazna", "bezobrazno"), "tvrdoglav": ("tvrdoglava", "tvrdoglavo"),
    "stidljiv": ("stidljiva", "stidljivo"), "škrt": ("škrta", "škrto"), "zahvalan": ("zahvalna", "zahvalno"),
    "zabrinut": ("zabrinuta", "zabrinuto"), "zbunjen": ("zbunjena", "zbunjeno"),
    "razočaran": ("razočarana", "razočarano"), "ljubomoran": ("ljubomorna", "ljubomorno"),
    "zaljubljen": ("zaljubljena", "zaljubljeno"), "opušten": ("opuštena", "opušteno"),
    "uzbuđen": ("uzbuđena", "uzbuđeno"), "uplašen": ("uplašena", "uplašeno"), "pospan": ("pospana", "pospano"),
    "taman": ("tamna", "tamno"), "svijetao": ("svijetla", "svijetlo"), "tih": ("tiha", "tiho"),
    "glasan": ("glasna", "glasno"), "gorak": ("gorka", "gorko"), "bljutav": ("bljutava", "bljutavo"),}

# Ajdins Entscheidungen vom 31.10.2026 und der Pruefbericht: weitere Formen,
# die beim Tippen zaehlen. Sie stehen in "auch" hinter den Formen.
AUCH_EXTRA = {"shvatati": ["shvaćati"], "sačekati": ["pričekati"], "objesiti": ["okačiti"],
              "počistiti": ["očistiti"], "mekan": ["mek", "meko"], "komplikovan": ["kompliciran"],
              "stidljiv": ["sramežljiv"]}
# Pruefbericht 1.4, V3 (14.11.2026): ein Beispielsatz nimmt beim Tippen auch kada.
# Die Kennung bleibt (tests/test_pruefbericht14_antworten.py).
SATZ_AUCH = {"Kad se ženiš?": ["Kada se ženiš?"]}
# K2 Wort-Alternativen (Ajdin K2, 20.11.2026, Karten V3-86 und V4-33 „nein“): diese Formen
# zaehlen beim Tippen NICHT. uključivati ist ein eigenes Wort mit eigener Bedeutung.
ZAEHLT_NICHT = {"Sretno!": ["Srećno!"], "paliti": ["uključivati"]}
EIGENES_WORT = {"uključivati": "einschalten / einbeziehen"}

# Das Gegenstueck jedes neuen Verbs. Steht es in Paket 1 oder der App, hat
# es seit Paket 2 umgekehrt auch "partner".
PARTNER = {
    "nalaziti": "naći", "primiti": "primati", "nuditi": "ponuditi", "iskoristiti": "koristiti",
    "sačuvati": "čuvati", "gubiti": "izgubiti", "ostavljati": "ostaviti", "bacati": "baciti",
    "skidati": "skinuti", "krasti": "ukrasti", "pokazivati": "pokazati", "pozivati": "pozvati",
    "potražiti": "tražiti", "naručivati": "naručiti", "javljati se": "javiti se", "objašnjavati": "objasniti",
    "odlučivati": "odlučiti", "rješavati": "riješiti", "razmisliti": "razmišljati", "shvatati": "shvatiti",
    "zaboravljati": "zaboraviti", "poslušati": "slušati", "dogovarati se": "dogovoriti se", "sačekati": "čekati",
    "postajati": "postati", "nastavljati": "nastaviti", "dešavati se / događati se": "desiti se / dogoditi se",
    "padati": "pasti", "pripremati": "pripremiti", "buditi se": "probuditi se", "buditi": "probuditi",
    "probuditi": "buditi", "prestajati": "prestati", "uspijevati": "uspjeti", "ženiti se": "oženiti se",
    "udavati se": "udati se", "paliti": "upaliti", "posjećivati": "posjetiti", "gasiti": "ugasiti",
    "popravljati": "popraviti", "obrisati": "brisati", "brisati": "obrisati", "skuhati": "kuhati",
    "počistiti": "čistiti", "usisavati": "usisati", "usisati": "usisavati",
}

# Seit Wortschatz-Paket 3 (01.11.2026) haben diese Woerter aus Paket 2 ihr
# Gegenstueck aus Paket 3 (Level paare_mehr), "partner" steht an beiden.
PARTNER_PAKET3 = {"iznijeti": "iznositi", "miješati": "promiješati", "pokvariti se": "kvariti se",
                  "sušiti": "osušiti", "zaliti": "zalijevati", "primijetiti": "primjećivati"}


def _level(daten, ids):
    k = {x["id"]: x for x in ohne_k2(daten)["kategorien"]}
    return [k[i] for i in ids]


def _neu(daten):
    return [w for k in _level(daten, TUN + WIE) for w in k["words"]]


def _alle(daten):
    return [w for k in daten["kategorien"] for w in k["words"]]


def test_sektion_elf_und_vier_level_in_tun_und_lassen(grunddaten_vor_umzug):
    grunddaten = grunddaten_vor_umzug   # Level wie geliefert (grundwoerter_umzug.py, 13.11.2026)
    sektion = grunddaten["sektionen"][11]  # seit 13.11.2026 Nummer je Reiter, Saetze bauen geteilt (Stufen-Reiter)
    assert len(grunddaten["sektionen"]) == 27       # seit 13.11.2026 (Sätze bauen 2, B2 in neun)
    assert sektion["id"] == "wieetwasist"
    assert sektion["label"] == "Sektion 3 · Wie etwas ist"
    ids = [k["id"] for k in grunddaten["kategorien"]]
    tun = [k["id"] for k in grunddaten["kategorien"] if k["sektion"] == "tunlassen"]
    assert tun[8:12] == TUN, "nach den acht Leveln aus Paket 1"
    # Dazwischen seit 01.11.2026 die drei Level aus Paket 3
    assert tun[-2:] == ["passieren", "notfall"], "vor passieren und notfall"
    i = ids.index("lang_kurz")
    assert ids[i - 1] == "notfall" and ids[i:i + 7] == WIE, "Sektion 11 direkt hinter Sektion 10"
    assert all(k["sektion"] == "wieetwasist" for k in _level(grunddaten, WIE))
    assert list(WOERTER) == TUN + WIE
    assert sum(len(k["words"]) for k in _level(grunddaten, TUN + WIE)) == 302
    assert sum(len(k["words"]) for k in _level(grunddaten, TUN)) == 112
    # Die Level davor sind unberuehrt: 65 alte und 10 aus Paket 1. Seit dem
    # 06.11.2026 kommen die Level aus den Paketen 7 und 8 dazu, und im Level
    # tiere steht mačak mit Satz (Paket 5, zwei Eintraege mehr).
    spaeter = set(tun[tun.index("kaufen_zurueckgeben"):tun.index("passieren")])
    alt = [k for k in grunddaten["kategorien"][:i] if k["id"] not in WOERTER and k["id"] not in spaeter]
    assert len(alt) == 75 and sum(len(k["words"]) for k in alt) == 2042


def test_jedes_wort_steht_vor_seinem_beispielsatz(grunddaten):
    for k in _level(grunddaten, TUN + WIE):
        assert k["reihenfolge"] is True, k["id"]
        woerter = k["words"]
        assert [w["bs"] for w in woerter[0::2]] == WOERTER[k["id"]], k["id"]
        for wort, satz in zip(woerter[0::2], woerter[1::2]):
            assert re.search(r"[.!?]$", satz["bs"]) and re.search(r"[.!?]$", satz["de"]), satz
            assert satz["bs"][:1].isupper() and satz["de"][:1].isupper(), satz
            assert "partner" not in satz and satz.get("auch") == SATZ_AUCH.get(satz["bs"]), satz
            assert satz["bs"] != wort["bs"], satz


def test_okus_und_ukus_sind_zwei_woerter(grunddaten):
    """Ajdin: okus ist der Geschmack von Essen, ukus z. B. der Modegeschmack."""
    sinne = _level(grunddaten, ["sinne"])[0]["words"]
    i = [w["bs"] for w in sinne].index("okus")
    assert [(w["de"], w["bs"]) for w in sinne[i:i + 4]] == [
        ("Geschmack (Essen)", "okus"),
        ("Das schmeckt komisch.", "Ovo ima čudan okus."),
        ("Geschmack (Stil)", "ukus"),
        ("Du hast einen guten Geschmack.", "Imaš dobar ukus."),
    ]
    ids = [w["id"] for w in _alle(grunddaten)]
    assert ids.count("geschmack (essen):okus") == ids.count("geschmack (stil):ukus") == 1


def test_adjektive_maennlich_die_anderen_formen_zaehlen(grunddaten):
    neu = {w["bs"]: w for w in _neu(grunddaten)}
    for bs, (weiblich, saechlich) in FORMEN.items():
        w = neu[bs]
        assert " / " not in w["bs"] and "(m/w" not in w["de"], bs
        assert w["auch"] == [weiblich, saechlich] + AUCH_EXTRA.get(bs, []), bs
    for bs, extra in AUCH_EXTRA.items():
        assert neu[bs]["auch"][-len(extra):] == extra, bs
    for bs, auch in SATZ_AUCH.items():
        assert neu[bs]["auch"] == auch, bs
    mit_auch = {bs for bs, w in neu.items() if w.get("auch")}
    assert mit_auch == set(FORMEN) | set(AUCH_EXTRA) | set(SATZ_AUCH)
    for w in neu.values():
        formen = [f.strip() for f in w["bs"].split(" / ")]
        for a in w.get("auch", []):
            assert a not in formen, (w["bs"], a)


@pytest.mark.parametrize("wort, form, anderes", [
    ("jak", "jako", "sehr:jako"),
    ("pravi", "pravo", "geradeaus:pravo"),
    ("težak", "teško", "schwierig:teško"),
    ("dug", "duga", "regenbogen:duga"),
])
def test_gleiche_schreibung_nie_zusammen_in_der_auswahl(grunddaten, wort, form, anderes):
    """Die Form steht in "auch" des neuen Wortes - geschwister() in
    web/index.html laesst die beiden dann nie zusammen in eine Auswahl."""
    neu = {w["bs"]: w for w in _neu(grunddaten)}
    assert form in neu[wort]["auch"]
    andere = [w for w in _alle(grunddaten) if w["id"] == anderes]
    assert len(andere) == 1 and andere[0]["bs"] == form


def test_dug_hat_zwei_bedeutungen(grunddaten):
    """Gleiches bs, verschiedene Kennung: distractors() schliesst dasselbe bs aus."""
    dug = sorted(w["id"] for w in _alle(grunddaten) if w["bs"] == "dug")
    assert dug == ["lang:dug", "schulden:dug"]


@pytest.mark.parametrize("ohne, mit", [("nalaziti", "nalaziti se"), ("buditi", "buditi se")])
def test_mit_und_ohne_se_sind_nicht_gleich(alle_daten, ohne, mit):
    """Pruefbericht: in der Auswahl duerfen finden / sich befinden und
    wecken / aufwachen nicht als gleich gelten - also kein Paar, kein
    gemeinsames "auch" und in keiner Sprache dieselbe Bedeutung."""
    for code, daten in alle_daten.items():
        w = {x["bs"]: x for x in _alle(daten)}
        a, b = w[ohne], w[mit]
        assert a.get("partner") != mit and b.get("partner") != ohne
        assert mit not in a.get("auch", []) and ohne not in b.get("auch", [])
        assert a["de"].strip().lower() != b["de"].strip().lower(), (code, a["de"])


def test_partner_in_beide_richtungen(grunddaten):
    alle = _alle(grunddaten)
    bs = [w["bs"] for w in alle]
    nach_bs = {w["bs"]: w for w in reversed(alle)}      # pristajati gibt es seit 2.1 zweimal
    neu = {w["bs"]: w for w in _neu(grunddaten)}
    assert {b: w["partner"] for b, w in neu.items() if w.get("partner")} == {
        **PARTNER, **PARTNER_PAKET3, "pržiti": "ispržiti", "rezati": "narezati"}      # die zwei seit 2.1
    paare = set()
    for wort, gegen in PARTNER.items():
        assert bs.count(gegen) == 1, gegen
        assert nach_bs[gegen].get("partner") == wort, (gegen, wort)
        paare.add(frozenset((wort, gegen)))
    assert len(paare) == 43
    # Jedes Wort hat hoechstens ein Gegenstueck, und jedes steht in der App
    zaehler = {}
    for w in alle:
        if w.get("partner"):
            assert bs.count(w["partner"]) == 1 or [      # razviti gibt es seit 2.1 zweimal
                x["de"] for x in alle if x["bs"] == w["partner"]].count(w["de"]) == 1, (w["bs"], w["partner"])
            for x in (w["bs"], w["partner"]):
                zaehler.setdefault(x, set()).add(frozenset((w["bs"], w["partner"])))
    # Ausnahme seit Paket 7: povući hat zwei Gegenstuecke (povlačiti, vući), seit
    # Paket 19 auch izvršiti (vršiti, izvršavati)
    assert len(zaehler.pop("povući")) == 2
    assert len(zaehler.pop("izvršiti")) == 2
    assert max(len(v) for v in zaehler.values()) == 1


def test_gleiche_bedeutung_im_neuen_teil_nur_bei_paaren(alle_daten):
    """Wie in Paket 1: zwei Woerter mit derselben Bedeutung sind in der
    Auswahl nicht zu unterscheiden. Im neuen Teil darf das nur ein
    Aspektpaar sein - in jeder Sprache."""
    for code, daten in alle_daten.items():
        alle = _alle(daten)
        paare = {frozenset((w["bs"], w["partner"])) for w in alle if w.get("partner")}
        neu = {w["bs"] for w in _neu(daten)}
        nach = {}
        for w in alle:
            nach.setdefault(w["de"].strip().lower().rstrip(".!?…  "), []).append(w["bs"])
        for bedeutung, liste in nach.items():
            if len(liste) < 2 or not neu & set(liste):
                continue
            assert len(liste) == 2 and frozenset(liste) in paare, (code, bedeutung, liste)


def _teile_gleich(a, b):
    """Teilbedeutungen, die zwei Bedeutungen gemeinsam haben. Ein Teil steht
    zwischen " / ". Gleich ist ein gleicher Teil - und ein Teil ohne Klammer,
    der ohne die Klammer am Ende so heisst wie ein Teil des anderen Wortes:
    "short" passt auch auf "low / short (person)"."""
    def norm(s):
        return s.strip().lower().rstrip(".!?…  ")

    def kern(teil):
        return norm(re.sub(r"\s*\([^()]*\)$", "", teil.strip()))

    ta = [norm(x) for x in a.split(" / ")]
    tb = [norm(x) for x in b.split(" / ")]
    gleich = set(ta) & set(tb)
    gleich |= {x for x in ta if not x.endswith(")")} & {kern(x) for x in tb}
    gleich |= {x for x in tb if not x.endswith(")")} & {kern(x) for x in ta}
    return gleich


def test_teilbedeutungen_im_level_nur_wie_im_deutschen(alle_daten, grunddaten):
    """Pruefbericht 31.10.2026: im Level lang_kurz stand en kratak "short"
    neben nizak "low / short (person)" - in der Auswahl richtig fuer beide,
    obwohl das Deutsche kurz und niedrig / klein (Koerpergroesse) trennt.
    Der Test oben vergleicht nur ganze Bedeutungen. Hier: in Sektion 10 und
    11 darf eine Sprache zwei Woerter eines Levels nur dann teilweise gleich
    nennen, wenn das Deutsche es auch tut (machen / zubereiten, machen /
    erledigen). Aspektpaare zaehlen nicht."""
    de = {(k["id"], w["bs"]): w["de"] for k in grunddaten["kategorien"] for w in k["words"]}
    sektionen = {"tunlassen", "wieetwasist"}
    gefunden = []
    for code, daten in alle_daten.items():
        alle = _alle(daten)
        paare = {frozenset((w["bs"], w["partner"])) for w in alle if w.get("partner")}
        for k in daten["kategorien"]:
            if k["sektion"] not in sektionen:
                continue
            for i, a in enumerate(k["words"]):
                for b in k["words"][i + 1:]:
                    if frozenset((a["bs"], b["bs"])) in paare:
                        continue
                    gleich = _teile_gleich(a["de"], b["de"])
                    if gleich and not _teile_gleich(de[(k["id"], a["bs"])], de[(k["id"], b["bs"])]):
                        gefunden.append((code, k["id"], a["bs"], b["bs"], sorted(gleich)))
    assert not gefunden, gefunden


def test_lang_kurz_und_passieren_getrennt(alle_daten):
    """Die Faelle aus dem Pruefbericht, ausdruecklich."""
    def bed(code, bs):
        return {w["bs"]: w["de"] for w in _alle(alle_daten[code])}[bs]
    assert bed("en", "kratak") == "short (not long)"
    assert bed("sv", "dug") == "lång (om sak)" and bed("sv", "kratak") == "kort (om sak)"
    assert bed("nl", "visok") == "hoog / groot (van postuur)"
    assert bed("tr", "dug") == "uzun (süre, mesafe)" and bed("tr", "kratak") == "kısa (süre, mesafe)"
    assert bed("tr", "dešavati se / događati se") == "meydana gelmek / olmak (olay)"
    assert bed("tr", "desiti se / dogoditi se") == bed("tr", "dešavati se / događati se")


def test_gotov_und_spreman_in_jeder_sprache_verschieden(alle_daten):
    """"fertig" steht schon im Woerterbuch der Geschichten (gotova: ready,
    fr prête). Fuer gotov steht deshalb eine Ausnahme unter "woerter" in
    uebersetzungen.py - sonst hiesse es wie spreman (bereit)."""
    for code, daten in alle_daten.items():
        w = {x["bs"]: x["de"] for x in _alle(daten)}
        assert w["gotov"] != w["spreman"], code
    assert {x["bs"]: x["de"] for x in _alle(alle_daten["fr"])}["gotov"] == "fini"


def test_norwegisch_putzen_und_waschen(alle_daten):
    """nb putzen hiess "vaske" - so heisst jetzt oprati (waschen) im selben Level."""
    w = {x["bs"]: x["de"] for x in _alle(alle_daten["nb"])}
    assert w["oprati"] == "vaske"
    assert w["počistiti"] == w["čistiti"] == "gjøre rent"


@pytest.mark.parametrize("wort, form", sorted((w, f) for w, l in ZAEHLT_NICHT.items() for f in l))
def test_was_ajdin_ausgeschlossen_hat_zaehlt_nicht(grunddaten, wort, form):
    """Beim Tippen zaehlt das Wort, sein "auch", "auch_var" (varianten.py) und jedes
    andere Wort mit derselben Bedeutung (annehmbar() in web/index.html). Die Form darf
    in keinem davon stehen; als eigenes Wort mit anderer Bedeutung darf es sie geben."""
    w = {x["bs"]: x for x in _neu(grunddaten)}[wort]
    assert form not in w.get("auch", []) + w.get("auch_var", []) and form not in w["bs"].split(" / ")
    assert w.get("partner") != form
    treffer = [x for x in _alle(grunddaten) if form in x["bs"].split(" / ") or form in x.get("auch", [])]
    assert [x["de"] for x in treffer] == ([EIGENES_WORT[form]] if form in EIGENES_WORT else []), form
    assert w["de"] != EIGENES_WORT.get(form)
