# -*- coding: utf-8 -*-
"""Die ganzen Grammatik-Lueckensaetze haben Ton (28.11.2026).

Nach einer Luecke spricht die App den ganzen Satz (gramSatz in web/js/aufgaben.js), wenn
audioDatei() ihn findet, sonst nur g.richtig. 45 Saetze hatten schon eine Aufnahme, 74
nicht; Ajdin: „das ist voll komisch manche lueckentexte werden komplett ausgesporchen und
manche nicht das muss dringend behoben werden“ und „ja emir soll alles sprechen“.
Emir spricht die 74 (Stimme_Emir_neu\\gram_saetze_2026-11-28), die Nummern w10095 bis
w10168 stehen in ton_nur_emir.json, in der Reihenfolge von ../nummern.json dort.
ton_bauen.sammle() kennt sie (letzter Block, art "satz").
"""
import hashlib
import io
import json
import os
import re

import pytest

ERSTE, LETZTE = 10095, 10168
WURZEL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EINBAU = os.path.join(WURZEL, os.pardir, "Stimme_Emir_neu", "gram_saetze_2026-11-28")
HUELLE = os.path.join(WURZEL, os.pardir, "zmaj-android", "audio_emir")


def _neu():
    import ton_bauen
    return sorted((e for e in ton_bauen.nur_emir().values()
                   if ERSTE <= ton_bauen.dateinummer(e["datei"]) <= LETZTE),
                  key=lambda e: ton_bauen.dateinummer(e["datei"]))


def test_nummern_und_schluessel():
    import ton_bauen
    neu = _neu()
    assert [e["datei"] for e in neu] == ["w%d.mp3" % n for n in range(ERSTE, LETZTE + 1)]
    for e in neu:
        assert set(e) == {"key", "datei", "text"} and e["key"] == ton_bauen.schluessel(e["text"]), e
    with io.open(os.path.join(WURZEL, "web", "audio", "index.json"), encoding="utf-8") as f:
        web = {x["key"] for x in json.load(f)["toene"]}
    assert not {e["key"] for e in neu} & web


def test_jeder_lueckensatz_hat_ton():
    """Jeder Satz aus dem Block in sammle() findet eine Aufnahme wie audioDatei()."""
    import ton_bauen
    with io.open(os.path.join(WURZEL, "web", "audio", "index.json"), encoding="utf-8") as f:
        haben = {x["key"] for x in json.load(f)["toene"]} | set(ton_bauen.nur_emir())
    saetze = [p for p in ton_bauen.sammle() if p.get("art") == "satz" and "___" not in p["text"]]
    neu = {e["key"] for e in _neu()}
    assert neu <= {p["key"] for p in saetze}
    for p in saetze:
        assert p["key"] in haben or re.sub(r"[.!?…]+$", "", p["key"]).strip() in haben, p


@pytest.mark.skipif(not os.path.isdir(EINBAU) or not os.path.isdir(HUELLE),
                    reason="Aufnahmen oder Huelle nicht daneben")
def test_dateien_wie_aufgenommen():
    with io.open(os.path.join(EINBAU, "nummern.json"), encoding="utf-8") as f:
        nummern = json.load(f)["nummern"]
    assert len(nummern) == LETZTE - ERSTE + 1
    md5 = lambda p: hashlib.md5(open(p, "rb").read()).hexdigest()  # noqa: E731
    for take, n in nummern.items():
        assert md5(os.path.join(HUELLE, n["datei"])) == md5(os.path.join(EINBAU, "alle", take + ".mp3")), take
