# -*- coding: utf-8 -*-
"""
beispielsaetze.py  –  Beispielsätze als Lücke für ihr Wort (24.12.2026, 2.2)

In B1 und B2 steht nach fast jedem Wort ein Eintrag mit einem Beispielsatz:
„lokalni“, dann „Babo svako jutro čita lokalne novine.“ Ist „lokalni“ fällig,
fragt die App das Wort seit 2.2 in diesem Satz ab: „Babo svako jutro čita ___
novine.“ (faelligSaetze() in web/js/wiederholen.js). Dafür muss sie wissen,
welcher Satz zu welchem Wort gehört und welche Stelle darin das Wort ist.
Das rechnet diese Datei einmal beim Lesen der Inhalte aus
(inhalt.lade_daten()) und hängt es an den Satz:

  "luecke": [1, 22, 7]    das Wort steht 1 Platz weiter oben im selben
                          Level, im Satz ist es Zeichen 22 bis 28 („lokalne“)

Lieber kein Paar als ein falsches: Ein Satz bekommt das Feld nur, wenn
genau eine Stelle passt. Gebeugt gilt nur, was nach den Regeln unten aus dem
Wort entsteht. Bleibt etwas offen („ići“ zu „idem“), fehlt das Feld, und das
Wort kommt einzeln dran wie bisher. Steht an der Stelle eine Form, die auch
ein anderes Wort ist, gilt sie auch nicht. Falsche Paare, die trotzdem
durchkommen, gehören nach NICHT.

Bosnisch, Wort-IDs und Übersetzungen ändern sich nicht. Nur Bausteine, die
Python schon mitbringt.
"""
import re

SATZZEICHEN = ".,!?¿¡:;\"„“”«»…()"
VOKALE = "aeiou"
# So weit darf der Satz unter seinem Wort stehen (Wort, Satz, Satz).
ABSTAND = 2
# Kennung des Satzes -> hier passt das Paar nicht, obwohl die Regeln es finden.
NICHT = set()

# Endungen von Nomen und Adjektiven, an den Stamm gehängt
ENDUNGEN = ("", "a", "e", "i", "o", "u", "om", "em", "ama", "ima", "oj", "og", "oga", "eg", "ega",
            "ome", "emu", "im", "ih", "ovi", "evi", "ova", "eva", "ove", "eve", "ovima", "evima")
PRAESENS_E = ("em", "eš", "e", "emo", "ete", "u", "i", "ite", "imo")
VERGANGEN = ("o", "la", "lo", "li", "le")
WEICH = {"s": "š", "z": "ž", "k": "č", "c": "č", "t": "ć", "h": "š", "g": "ž", "d": "đ"}
WEICH_I = {"k": "c", "g": "z", "h": "s"}


def ist_satz(bs):
    """Ein Eintrag, der ein ganzer Satz ist: Satzzeichen am Ende, mindestens
    drei Wörter, keine Auslassung und keine zweite Schreibweise."""
    s = str(bs or "").strip()
    return s[-1:] in (".", "!", "?") and "..." not in s and "…" not in s and " / " not in s and len(s.split()) >= 3


def _verb(w):
    """Alle Formen, die sicher zu einer Grundform auf -ti gehören."""
    b, raus = w[:-2], {w, w[:-1]}          # w[:-1]: prehladit ćeš se
    raus |= {b + x for x in VERGANGEN}
    if w.endswith("nuti"):
        raus |= {b[:-1] + x for x in PRAESENS_E}
    elif w.endswith(("ovati", "ivati", "evati")):
        raus |= {b[:-3] + "uj" + x for x in PRAESENS_E}
    if b.endswith("a"):
        raus |= {b + x for x in ("m", "š", "", "mo", "te", "ju", "j", "jte", "jmo")}
        if b[-2:-1] in WEICH:
            raus |= {b[:-2] + WEICH[b[-2]] + x for x in PRAESENS_E}
        if b.endswith(("ava", "aja")):
            raus |= {b[:-2] + "j" + x for x in PRAESENS_E}
    if b.endswith("i"):
        raus |= {b + x for x in ("m", "š", "", "mo", "te")} | {b[:-1] + "e"}
    if b.endswith("je"):
        s = b[:-2]
        raus |= {s + x for x in ("im", "iš", "i", "imo", "ite", "e", "io")} | {b + x for x in VERGANGEN[1:]}
        raus.discard(b + "o")
    return raus


def _nomen(w):
    """Alle Formen, die sicher zu einem Nomen, Adjektiv oder anderen Wort gehören."""
    staemme = set()
    if w[-1] in VOKALE:
        staemme.add(w[:-1])
    if w[-1] not in VOKALE:
        staemme.add(w)
        if w[-2:-1] == "a" and len(w) > 3 and w[-3] not in VOKALE:      # pristojan -> pristojn-
            staemme.add(w[:-2] + w[-1])
        if w.endswith("in") and len(w) > 5:                              # građanin -> građan-
            staemme.add(w[:-2])
    if w.endswith(("ao", "eo", "io")):                                    # topao -> topl-, debeo -> debel-
        staemme = {w[:-1] + "l"} | ({w[:-2] + "l"} if w.endswith("ao") else set())
    raus = {w}
    for s in staemme:
        if len(s) < 2:
            continue
        raus |= {s + e for e in ENDUNGEN if e or s == w or w[-1] == "a" or w[-1] in "oe"}
        if s[-1] in WEICH_I:
            raus |= {s[:-1] + WEICH_I[s[-1]] + e for e in ("i", "ima")}
        if s.endswith("st"):
            raus.add(s[:-2] + "šću")
        if w[-1] in "aeo" and len(s) > 3 and s[-1] not in VOKALE and s[-2] not in VOKALE:   # zemlja -> zemalja
            raus.add(s[:-1] + "a" + s[-1] + "a")
    return raus


def formen(wort):
    """Die Formen eines einzelnen Wortes (klein geschrieben)."""
    return _verb(wort) if len(wort) > 4 and wort.endswith("ti") else _nomen(wort)


def _teile(bs):
    """„bojati se / plašiti se“ -> [["bojati"], ["plašiti"]]. Klammern zählen nicht mit."""
    raus = []
    for teil in re.split(r" / | → ", re.sub(r"\([^)]*\)", " ", str(bs))):
        if "..." in teil or "…" in teil:
            continue
        woerter = [x.strip(SATZZEICHEN).lower() for x in teil.split()]
        woerter = [x for x in woerter if x]
        if len(woerter) > 1:
            woerter = [x for x in woerter if x != "se"]
        if woerter:
            raus.append(woerter)
    return raus


def finde(bs, satz):
    """Die eine Stelle in satz, an der das Wort bs steht, genau wie sie dort
    geschrieben ist, sonst None (keine oder mehr als eine)."""
    roh = [x.strip(SATZZEICHEN) for x in satz.split()]
    klein = [x.lower() for x in roh]
    stellen = set()
    for woerter in _teile(bs):
        n = len(woerter)
        moeglich = [formen(w) for w in woerter]
        for i in range(len(klein) - n + 1):
            if all(klein[i + j] in moeglich[j] for j in range(n)):
                stellen.add((i, i + n))
    stellen = {a for a in stellen if not any(b != a and b[0] <= a[0] and a[1] <= b[1] for b in stellen)}
    if len(stellen) != 1:
        return None
    i, j = stellen.pop()
    form = " ".join(satz.split()[i:j]).strip(SATZZEICHEN)
    return form if form == " ".join(roh[i:j]) else None


def anfang_im(satz, form):
    """Wo form als ganzes Wort in satz anfängt. None, wenn sie nicht genau einmal darin steht."""
    treffer = [m.start() for m in re.finditer(r"(?<!\w)%s(?!\w)" % re.escape(form), satz)]
    return treffer[0] if len(treffer) == 1 else None


def paare(kategorien):
    """[(Level, Platz des Satzes, Abstand zum Wort, Form im Satz)]"""
    schreibweisen = {}
    for k in kategorien:
        for w in k["words"]:
            for t in _teile(w["bs"]):
                schreibweisen.setdefault(" ".join(t), set()).add(w["bs"])
    raus = []
    for k in kategorien:
        woerter = k["words"]
        for i, s in enumerate(woerter):
            if not ist_satz(s["bs"]) or s.get("id") in NICHT:
                continue
            d = next((d for d in range(1, ABSTAND + 1) if i >= d and not ist_satz(woerter[i - d]["bs"])), None)
            if d is None:
                continue
            w = woerter[i - d]
            form = finde(w["bs"], s["bs"])
            if not form or anfang_im(s["bs"], form) is None:
                continue
            eigene = {" ".join(t) for t in _teile(w["bs"])}
            if form.lower() not in eigene and schreibweisen.get(form.lower(), set()) - {w["bs"]}:
                continue
            raus.append((k, i, d, form))
    return raus


def anwenden(daten):
    """Hängt "luecke" an die Sätze, siehe oben."""
    felder = {}
    for k, i, d, form in paare(daten["kategorien"]):
        felder.setdefault(k["id"], {})[i] = [d, anfang_im(k["words"][i]["bs"], form), len(form)]
    daten["kategorien"] = [
        dict(k, words=[dict(w, luecke=felder[k["id"]][i]) if i in felder[k["id"]] else w
                       for i, w in enumerate(k["words"])]) if k["id"] in felder else k
        for k in daten["kategorien"]]
    return daten
