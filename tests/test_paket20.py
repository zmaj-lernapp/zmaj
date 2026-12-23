# -*- coding: utf-8 -*-
"""Wortschatz-Paket 20 (07.11.2026): Sektion 31 · Genauer sagen.

163 Woerter je mit Beispielsatz, von Ajdin am 07.11.2026 durchgesehen
(Release\\Wortschatz\\paket_20.json, b2_2_entscheidungen.md). Hier steht, was beim
Einbau festgelegt wurde:

- Gruppen ueber 20 Woerter sind wie bei Paket 3 bis 9 auf zwei Level verteilt, Stufe B2
  steht in eigenen Sektionen hinter B1;
- posve ist gestrichen (sasvim und potpuno reichen), U pravu si. zeigt die App, Imaš pravo.
  zaehlt mit; Neka, hvala. mit Ne, hvala.;
- dosad / dosada und zasad / zasada: nur diese Formen zaehlen (Nachfrage 2 B); dosada
  (Langeweile) bleibt ein eigenes Wort, nie mit dosad / dosada in einer Auswahl.

Die Pruefungen selbst stehen in tests/paket1020_pruefung.py.
"""
from paket1020_pruefung import *  # noqa: F401,F403

LEVEL = ["wie_sicher", "ganz_teilweise", "wie_man_tut", "wann_wie_lange", "immer_zukunft", "wo_wohin",
         "gut_schlecht", "fest_sichtbar", "streng_zuverlaessig", "feste_wendungen", "keine_ahnung",
         "mengen_masse"]
# Seit 13.11.2026 (Frage 6a) Genauer sagen in Handeln und genauer sagen
SEKTION = {
    "wie_sicher": "handelnveraendern", "ganz_teilweise": "handelnveraendern", "wie_man_tut": "handelnveraendern",
    "wann_wie_lange": "handelnveraendern", "immer_zukunft": "handelnveraendern", "wo_wohin": "handelnveraendern",
    "gut_schlecht": "handelnveraendern", "fest_sichtbar": "handelnveraendern", "streng_zuverlaessig": "handelnveraendern",
    "feste_wendungen": "handelnveraendern", "keine_ahnung": "handelnveraendern", "mengen_masse": "handelnveraendern",
}

# Die Woerter je Level ohne die Beispielsaetze. Bosnisch genau so, wie Ajdin es
# freigegeben hat - aendert sich hier etwas, aendert sich eine Kennung und damit
# Lernstand (AGENTS.md, Regel 1).
WOERTER = {
    "wie_sicher": ["očito", "makar", "definitivno", "apsolutno", "relativno", "itekako", "krajnje", "većinom",
                   "generalno", "ukratko", "izrazito", "doslovno"],
    "ganz_teilweise": ["skroz", "usput", "donekle", "približno", "totalno", "nedovoljno", "suviše", "uzalud",
                       "djelimično", "nesumnjivo", "naizgled", "pretjerano"],
    "wie_man_tut": ["direktno", "automatski", "međusobno", "pravilno", "postepeno", "namjerno", "samostalno",
                    "uporno", "naprosto", "uredno", "ručno", "dobrovoljno", "napamet", "tajno", "pismeno",
                    "usmeno"],
    "wann_wie_lange": ["početkom", "krajem", "svakodnevno", "ubrzo", "odavno", "najprije", "dosad / dosada",
                       "unaprijed", "sredinom", "povremeno", "privremeno"],
    "immer_zukunft": ["neprestano", "oduvijek", "zasad / zasada", "iznenada", "naknadno", "ubuduće", "najzad",
                      "sutradan", "nakratko", "zamalo", "danju"],
    "wo_wohin": ["van", "usred", "svugdje", "nasuprot", "duž", "ovamo", "iznutra", "nedaleko", "odatle",
                 "odavde", "drugdje", "izvana", "odozgo"],
    "gut_schlecht": ["kvalitetan", "savršen", "idealan", "strašan", "divan", "omiljen", "neobičan",
                     "adekvatan", "štetan", "izuzetan", "nevjerovatan", "čuven", "pogodan", "zabavan", "nužan",
                     "prihvatljiv", "ružan", "užasan", "nepotreban"],
    "fest_sichtbar": ["prisutan", "stalan", "miran", "jednak", "klasičan", "kompletan", "vidljiv",
                      "specifičan", "čvrst", "rijedak", "blag", "moćan"],
    "streng_zuverlaessig": ["trajan", "lud", "ravan", "sitan", "ispravan", "oštar", "pouzdan", "strog",
                            "uobičajen", "okrugao", "mračan", "gust", "inteligentan"],
    "feste_wendungen": ["bez obzira", "prije svega", "između ostalog", "u međuvremenu", "što prije",
                        "u svakom slučaju", "Nema veze.", "kako god", "sve u svemu", "iz dana u dan",
                        "na kraju krajeva", "s vremena na vrijeme"],
    "keine_ahnung": ["Svaka čast!", "Nemam pojma.", "korak po korak", "Nema šanse.", "prije ili kasnije",
                     "što se mene tiče", "malo po malo", "za svaki slučaj", "Drži se!", "U pravu si.",
                     "Poslužite se!", "Neka, hvala."],
    "mengen_masse": ["posto", "dvojica", "desetak", "prosječan", "tona", "mnoštvo", "trojica", "troje",
                     "obojica", "minimum", "centimetar", "manjak", "dvadesetak", "maksimum", "nekolicina",
                     "komadić", "kašičica", "zalogaj", "gutljaj", "dunum"],
}

# Das Wort steckt im Bestand, nur sein Satz kommt dazu.
NUR_SATZ = set()

# "auch" genau nach dem Paket, dazu bei Adjektiven die weiteren Formen aus "formen".
AUCH = {
    "kvalitetan": ["kvalitetna", "kvalitetno"], "savršen": ["savršena", "savršeno"],
    "idealan": ["idealna", "idealno"], "strašan": ["strašna", "strašno"], "divan": ["divna", "divno"],
    "omiljen": ["omiljena", "omiljeno"], "neobičan": ["neobična", "neobično"],
    "adekvatan": ["adekvatna", "adekvatno"], "štetan": ["štetna", "štetno"],
    "izuzetan": ["izuzetna", "izuzetno"], "nevjerovatan": ["nevjerovatna", "nevjerovatno"],
    "čuven": ["čuvena", "čuveno"], "pogodan": ["pogodna", "pogodno"], "zabavan": ["zabavna", "zabavno"],
    "nužan": ["nužna", "nužno"], "prihvatljiv": ["prihvatljiva", "prihvatljivo"], "ružan": ["ružna", "ružno"],
    "užasan": ["užasna", "užasno"], "nepotreban": ["nepotrebna", "nepotrebno"],
    "prisutan": ["prisutna", "prisutno"], "stalan": ["stalna", "stalno"], "miran": ["mirna", "mirno"],
    "jednak": ["jednaka", "jednako"], "klasičan": ["klasična", "klasično"],
    "kompletan": ["kompletna", "kompletno"], "vidljiv": ["vidljiva", "vidljivo"],
    "specifičan": ["specifična", "specifično"], "čvrst": ["čvrsta", "čvrsto"],
    "rijedak": ["rijetka", "rijetko"], "blag": ["blaga", "blago"], "moćan": ["moćna", "moćno"],
    "trajan": ["trajna", "trajno"], "lud": ["luda", "ludo"], "ravan": ["ravna", "ravno"],
    "sitan": ["sitna", "sitno"], "ispravan": ["ispravna", "ispravno"], "oštar": ["oštra", "oštro"],
    "pouzdan": ["pouzdana", "pouzdano"], "strog": ["stroga", "strogo"],
    "uobičajen": ["uobičajena", "uobičajeno"], "okrugao": ["okrugla", "okruglo"],
    "mračan": ["mračna", "mračno"], "gust": ["gusta", "gusto"],
    "inteligentan": ["inteligentna", "inteligentno"], "U pravu si.": ["Imaš pravo."],
    "Neka, hvala.": ["Ne, hvala."], "prosječan": ["prosječna", "prosječno"],
}

# Ajdin: diese Formen zaehlen beim Tippen NICHT (zaehlt_nicht im Paket).
ZAEHLT_NICHT = {
    "doslovno": ["doslovce"], "djelimično": ["djelomično"], "postepeno": ["postupno"],
    "dosad / dosada": ["do sada", "do sad"], "zasad / zasada": ["za sada", "za sad"],
    "nakratko": ["na kratko"], "zamalo": ["umalo"], "svugdje": ["svuda"], "izvana": ["spolja"],
    "s vremena na vrijeme": ["sa vremena na vrijeme"], "kašičica": ["žličica"], "dunum": ["dulum"],
}

# Partner je Wort, wie im Paket.
PARTNER = {}


def test_posve_gestrichen_und_dosada_daneben(grunddaten, index_html):
    w = {x["bs"]: x["de"] for k in grunddaten["kategorien"] for x in k["words"]}
    assert "posve" not in w
    assert w["dosada"] == "Langeweile" and w["dosad / dosada"] == "bisher"
    assert "['dosad / dosada', 'dosada']" in index_html


def test_alle_sektionen(grunddaten):
    """27 Sektionen und 297 Level seit den Stufen-Reitern (13.11.2026; vorher 31 und 295
    seit den Paketen 10 bis 20); Stufe B2 hinter B1, 9 Sektionen (Frage 6a). 298 Level seit
    dem 27.11.2026 (K7: Ordnungszahlen in B1), 333 seit dem 22.12.2026 (B2 Teil 2),
    409 seit dem 23.12.2026 (B2 Teil 3)."""
    assert len(grunddaten["sektionen"]) == 27
    assert len(grunddaten["kategorien"]) == 409
    s = [x["id"] for x in grunddaten["sektionen"]]
    assert s[17] == "wiewowann" and s[18] == "denkenmeinen" and s[-1] == "handelnveraendern"
    assert [x["stufe"] for x in grunddaten["sektionen"]].count("B2") == 9
    assert grunddaten["kategorien"][-1]["id"] == "probe_mahnung"      # bis 23.12.2026 mengen_masse
