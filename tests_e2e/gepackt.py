"""Liest einen Cloud-Stand so, wie er im Dokument liegt: alte Form oder
gepackt (gepackt1, ueber der Grenze). Bewusst in Python nachgebaut und nicht
ueber cloudAuspacken() der App: Packt und entpackt die App auf dieselbe Art
falsch, faellt es hier auf."""
import base64
import gzip
import json


def kartei_aus_spalten(gewusst, k):
    """k.i Abstaende in gewusst, k.s Stufe, k.a Abstand bis faellig, k.l
    zuletzt; k.x die Ausnahmen mit ihrem Platz."""
    ausnahmen = {platz: (wort, eintrag) for platz, wort, eintrag in k["x"]}
    assert len(ausnahmen) == len(k["x"])
    assert len(k["i"]) == len(k["s"]) == len(k["a"]) == len(k["l"])
    spalten = zip(k["i"], k["s"], k["a"], k["l"])
    w, p = {}, -1
    for platz in range(len(k["i"]) + len(ausnahmen)):
        if platz in ausnahmen:
            wort, eintrag = ausnahmen[platz]
        else:
            schritt, stufe, abstand, zuletzt = next(spalten)
            p += schritt
            wort, eintrag = gewusst[p], [stufe, abstand + zuletzt, zuletzt]
        assert wort not in w
        w[wort] = eintrag
    return w


def datei_aus(text):
    """Die Sicherung im Dokument, ausgepackt."""
    datei = json.loads(text)
    assert datei["app"] == "zmaj" and datei["version"] == 1
    if "gepackt1" not in datei["stand"]:
        return datei
    assert list(datei["stand"]) == ["gepackt1"], "neben gepackt1 steht noch etwas"
    form = json.loads(gzip.decompress(base64.b64decode(datei["stand"]["gepackt1"], validate=True)).decode("utf-8"))
    assert form["f"] == 1
    innen = form["s"]
    if "k" in form:
        assert innen["stand"]["kartei"]["w"] is None
        innen["stand"]["kartei"]["w"] = kartei_aus_spalten(innen["stand"]["gewusst"], form["k"])
    return innen


def stand_aus(text):
    return datei_aus(text)["stand"]
