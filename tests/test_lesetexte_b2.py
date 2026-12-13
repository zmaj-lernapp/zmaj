# -*- coding: utf-8 -*-
"""Die 20 B2-Lesetexte (13.12.2026, Release\\B2_Lesetexte_2026-12-13).

Je 300 bis 500 Wörter, sechs Fragen mit je drei Antworten, Textsorten der
B2-Prüfung. Vorgelesen von Vesna, auch die Wörter, die nur in diesen Texten
stehen: Ajdin am 13.12.2026 "für die geschichten nur vesna emir macht nur die
lektionen". Wörterbuch und Übersetzung prüfen test_inhalt.py und
test_inhalt_tiefe.py für alle Geschichten.
"""
import io
import json
import os

import ton_bauen
from test_lesetexte_b1_teil2 import NUR_EKAVISCH

IDS = ["b2_zmaj_reklamacija", "b2_pcelarka", "b2_ajvar", "b2_videopoziv", "b2_pekara",
       "b2_trotoar", "b2_mobiteli", "b2_dijaspora", "b2_san", "b2_lift", "b2_reklamacija",
       "b2_medvjed", "b2_predstava", "b2_rjesenje", "b2_zalba", "b2_ekskurzija", "b2_lijek",
       "b2_poplava", "b2_osiguranje", "b2_biblioteka"]
VESNA = "bs-BA-VesnaNeural"


def _geschichten(daten):
    return {g["id"]: g for g in daten["geschichten"]}


def test_zwanzig_am_ende_in_stufe_b2(grunddaten):
    ids = [g["id"] for g in grunddaten["geschichten"]]
    assert ids[-20:] == IDS
    assert all(g["stufe"] == "B2" for g in grunddaten["geschichten"][-20:])


def test_300_bis_500_woerter_und_ijekavisch(grunddaten):
    g = _geschichten(grunddaten)
    for i in IDS:
        woerter = ton_bauen.textwoerter(g[i]["text"])
        assert 300 <= len(woerter) <= 500, (i, len(woerter))
        assert not {w.lower() for w in woerter} & NUR_EKAVISCH, i


def test_sechs_fragen_mit_drei_antworten_in_jeder_sprache(alle_daten):
    for code, daten in alle_daten.items():
        g = _geschichten(daten)
        for i in IDS:
            assert len(g[i]["fragen"]) == 6, (code, i)
            for f in g[i]["fragen"]:
                assert len(set(f["optionen"])) == 3 and f["richtig"] in f["optionen"], (code, i, f["frage"])


def test_absaetze_in_jeder_sprache_gleich(alle_daten):
    for code, daten in alle_daten.items():
        g = _geschichten(daten)
        for i in IDS:
            text, ueb = g[i]["text"], g[i]["uebersetzung"]
            assert len(ueb.split("\n\n")) == len(text.split("\n\n")), (code, i)


def test_alles_von_vesna(wurzel):
    """Geschichte und jedes ihrer Wörter haben Ton; was dafür neu entstand, spricht Vesna."""
    import geschichten
    with io.open(os.path.join(wurzel, "web", "audio", "index.json"), encoding="utf-8") as f:
        toene = {e["key"]: e for e in json.load(f)["toene"]}
    emir = set(ton_bauen.nur_emir())
    g = {x["id"]: x for x in geschichten.GESCHICHTEN}
    for i in IDS:
        e = toene[ton_bauen.schluessel(g[i]["text"])]
        assert e["stimme"] == VESNA and ton_bauen.wortzeiten_passen(e, g[i]["text"]), i
        for w in ton_bauen.textwoerter(g[i]["text"]):
            k = ton_bauen.schluessel(w)
            assert k in toene or k in emir, (i, w)
