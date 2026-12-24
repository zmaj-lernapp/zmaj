# -*- coding: utf-8 -*-
"""Beispielsätze als Lücke für ihr Wort (beispielsaetze.py, 24.12.2026) und
Lücken mit gebeugter Lösung (inhalt.saetze_fuer_app)."""
import pytest

import beispielsaetze
import inhalt


def _alle(daten):
    for k in daten["kategorien"]:
        for i, s in enumerate(k["words"]):
            if "luecke" in s:
                d, ab, lang = s["luecke"]
                yield k["words"][i - d], s, s["bs"][ab:ab + lang]


def test_paare_im_echten_inhalt():
    daten = inhalt.lade_daten()
    paare = list(_alle(daten))
    saetze = sum(beispielsaetze.ist_satz(w["bs"]) for k in daten["kategorien"] for w in k["words"])
    assert len(paare) >= 4200 and len(paare) >= 0.9 * saetze
    for w, s, form in paare:
        assert beispielsaetze.ist_satz(s["bs"]) and not beispielsaetze.ist_satz(w["bs"]), s["bs"]
        assert form and form == form.strip(beispielsaetze.SATZZEICHEN + " "), (s["bs"], form)
        assert beispielsaetze.anfang_im(s["bs"], form) is not None, (s["bs"], form)
    je = {s["bs"]: (w["bs"], form) for w, s, form in paare}
    assert je["Babo svako jutro čita lokalne novine."] == ("lokalni", "lokalne")


@pytest.mark.parametrize("wort, satz, form", [
    ("lokalni", "Babo čita lokalne novine.", "lokalne"),
    ("raditi", "Moji roditelji rade ovdje.", "rade"),
    ("plašiti se", "Ona se plaši mraka.", "plaši"),
    ("kahva", "Pijem kahvu.", "kahvu"),
    ("ići", "Idem kući sada.", None),                      # unregelmäßig: lieber keins
    ("kuća", "Kuća do kuće stoji.", None),                 # zwei Stellen
    ("rad", "Radnik je umoran danas.", None),              # nur ganze Wörter
])
def test_finde(wort, satz, form):
    assert beispielsaetze.finde(wort, satz) == form


def test_form_die_ein_anderes_wort_ist_zaehlt_nicht():
    kat = {"id": "a", "words": [{"id": "1", "bs": "para"}, {"id": "2", "bs": "Ovo su dobre pare."}, {"id": "3", "bs": "pare"}]}
    assert beispielsaetze.paare([kat]) == []
    assert [p[3] for p in beispielsaetze.paare([dict(kat, words=kat["words"][:2])])] == ["pare"]


def test_gebeugte_luecke_fuer_die_app():
    alt = {"kat": "a", "text": "Pijem ___.", "answer": "vodu", "de": "x"}
    neu = {"kat": "a", "text": "Oni ___ u fabrici.", "answer": "rade", "de": "x",
           "formen": {"rade": "raditi", "fabrici": "fabrika"}, "quelle": "b2c"}
    a, n = inhalt.saetze_fuer_app([alt, neu])
    assert a == alt
    assert n == {"kat": "a", "text": "Oni ___ u fabrici.", "answer": "rade", "de": "x",
                 "wort": "raditi", "grund": ["fabrika", "raditi"]}
    # Die Lücke selbst in der Grundform: nur grund, kein wort
    g = inhalt.saetze_fuer_app([dict(neu, text="Oni rade u ___.", answer="gradu", formen={"rade": "raditi"})])[0]
    assert "wort" not in g and g["grund"] == ["raditi"]


def test_unbekanntes_grundwort_ist_ein_problem():
    daten = inhalt.lade_daten()
    kat = daten["kategorien"][-1]["id"]
    satz = {"kat": kat, "text": "Oni ___.", "answer": "xyzaju", "de": "x", "wort": "xyzati"}
    assert not [p for p in inhalt.pruefe_vokabeln(daten) if "Grundwort" in p]
    assert [p for p in inhalt.pruefe_vokabeln(dict(daten, saetze=daten["saetze"] + [satz])) if "Grundwort 'xyzati'" in p]
