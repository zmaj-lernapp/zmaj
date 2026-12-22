# -*- coding: utf-8 -*-
"""Die B2-Level aus Version 2.1 (Wortschatz-Pakete 21 bis 29, 22.12.2026).

Aeltere Tests zaehlen Level und Eintraege oder pruefen eine Reihenfolge von damals.
Sie nehmen von hier, was seitdem dazukam. Was die Pakete selbst versprechen, pruefen
tests/test_paket21.py bis test_paket29.py.
"""
import glob
import importlib
import os

_HIER = os.path.dirname(os.path.abspath(__file__))
PAKETE = [n for n in range(21, 30) if glob.glob(os.path.join(_HIER, "test_paket%d.py" % n))]
_MODULE = [importlib.import_module("test_paket%d" % n) for n in PAKETE]

LEVEL = [i for m in _MODULE for i in m.LEVEL]
# Beim Tippen und in der Tonliste zaehlt klein
WOERTER = frozenset(b.lower() for m in _MODULE for liste in m.WOERTER.values() for b in liste)


def eintraege(daten):
    return [w for k in daten["kategorien"] if k["id"] in set(LEVEL) for w in k["words"]]


def ohne_b2(daten):
    """Alle Eintraege, wie sie vor 2.1 waren."""
    return [w for k in daten["kategorien"] if k["id"] not in set(LEVEL) for w in k["words"]]


def offen_nur_b2(offen, daten):
    """True, wenn nur Eintraege aus diesen Leveln noch auf Emirs Ton warten."""
    import ton_bauen
    erlaubt = set()
    for w in eintraege(daten):
        erlaubt |= {ton_bauen.schluessel(w["bs"]), ton_bauen.schluessel_alle(w["bs"])}
    return set(offen) <= erlaubt
