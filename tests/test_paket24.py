# -*- coding: utf-8 -*-
"""Wortschatz-Paket 24 (B2 Teil 3, 23.12.2026): Wetter, Garten und Dorf.

154 Woerter je mit Beispielsatz in 12 Leveln
(Release\\Wortschatz\\b2_teil3_2026-12-12\\paket_24.json, von Ajdin durchgesehen).
Die Pruefungen selbst stehen in tests/paket1020_pruefung.py.
"""
from paket1020_pruefung import *  # noqa: F401,F403

LEVEL = ['regen_sturm', 'pfuetze_schneematsch', 'hitze_schatten', 'kaelte_eiszapfen', 'sommer_schneemann',
 'daemmerung_sonnenaufgang', 'rasen_hummel', 'hacke_unkraut', 'huehnerstall_hirte', 'heu_traktor',
 'dorf_jahrmarkt', 'gluehwuermchen_grille']
SEKTION = {'regen_sturm': 'stadtreisen',
 'pfuetze_schneematsch': 'stadtreisen',
 'hitze_schatten': 'stadtreisen',
 'kaelte_eiszapfen': 'stadtreisen',
 'sommer_schneemann': 'stadtreisen',
 'daemmerung_sonnenaufgang': 'stadtreisen',
 'rasen_hummel': 'stadtreisen',
 'hacke_unkraut': 'stadtreisen',
 'huehnerstall_hirte': 'stadtreisen',
 'heu_traktor': 'stadtreisen',
 'dorf_jahrmarkt': 'stadtreisen',
 'gluehwuermchen_grille': 'stadtreisen'}

# Bosnisch genau so, wie Ajdin es freigegeben hat - aendert sich hier etwas, aendert
# sich eine Kennung und damit Lernstand (AGENTS.md, Regel 1).
WOERTER = {'regen_sturm': ['vremenska prognoza', 'stepen', 'vedar', 'naoblačiti se', 'razvedriti se', 'maglovit', 'kišni',
                 'snježni', 'olujni', 'puhati', 'grmiti', 'sijevati'],
 'pfuetze_schneematsch': ['padavine', 'pljusak', 'kapljica', 'pljuštati', 'rominjati', 'lije kao iz kabla',
                          'pokisnuti', 'lokva', 'inje', 'susnježica', 'mećava', 'bljuzgavica', 'udar vjetra'],
 'hitze_schatten': ['vrućina', 'toplota', 'sparno', 'žega', 'hladovina', 'suncobran', 'sunčati se',
                    'oznojiti se', 'rashladiti se', 'osvježiti se', 'osvježavati se', 'toplotni udar',
                    'sunčanica', 'toplotni talas'],
 'kaelte_eiszapfen': ['hladnoća', 'leden', 'ledenica', 'smrznuti se', 'smrzavati se', 'cvokotati',
                      'ugrijati se', 'ispod nule', 'iznad nule', 'zahlađenje', 'zatopljenje', 'vjetrovka'],
 'sommer_schneemann': ['godišnje doba', 'zimski', 'ljetni', 'proljetni', 'jesenji', 'ljetovati', 'zimovanje',
                       'zimske gume', 'lanac za snijeg', 'ralica', 'grudva', 'snjegović'],
 'daemmerung_sonnenaufgang': ['jutarnji', 'večernji', 'noćni', 'popodnevni', 'svitati', 'svanuti',
                              'izlazak sunca', 'zalazak sunca', 'sumrak', 'predvečerje', 'smrknuti se',
                              'smrkavati se'],
 'rasen_hummel': ['travnjak', 'kositi', 'pokositi', 'kosilica', 'grablje', 'kanta za zalijevanje', 'prskalica',
                  'živica', 'kompost', 'krtica', 'glista', 'bumbar', 'stršljen', 'behar', 'cvjetati',
                  'procvjetati'],
 'hacke_unkraut': ['motika', 'korov', 'plijeviti', 'rasad', 'kopati', 'iskopati', 'prekopati', 'okopavati',
                   'okopati', 'presaditi', 'čupati', 'iščupati', 'orezati', 'orezivati', 'prskati'],
 'huehnerstall_hirte': ['voćnjak', 'šljivik', 'dud', 'kalemiti', 'crvljiv', 'kokošinjac', 'tor', 'pašnjak',
                        'pastir', 'jare', 'musti', 'pomusti', 'seljak'],
 'heu_traktor': ['sijeno', 'plast', 'kosidba', 'vile', 'slama', 'bala', 'traktor', 'prikolica', 'ječam', 'zob',
                 'tresti', 'cijepati'],
 'dorf_jahrmarkt': ['seoski', 'sokak', 'vašar', 'moba', 'ražanj', 'ljetna kuhinja', 'ljetna bašta', 'kupalište',
                    'štap za pecanje', 'mamac', 'blatnjav', 'prašnjav'],
 'gluehwuermchen_grille': ['svitac', 'cvrčak', 'skakavac', 'mušica', 'zujati', 'ubod', 'ujesti', 'ujedati',
                           'kopriva', 'trn', 'žulj']}

# Das Wort steckt im Bestand, nur sein Satz kommt dazu.
NUR_SATZ = set()

# "auch" nach dem Paket, dazu bei Adjektiven die weiteren Formen aus "formen".
AUCH = {'vedar': ['vedra', 'vedro'],
 'maglovit': ['maglovita', 'maglovito'],
 'kišni': ['kišna', 'kišno'],
 'snježni': ['snježna', 'snježno'],
 'olujni': ['olujna', 'olujno'],
 'toplotni talas': ['toplotni val'],
 'leden': ['ledena', 'ledeno'],
 'zimski': ['zimska', 'zimsko'],
 'ljetni': ['ljetna', 'ljetno'],
 'proljetni': ['proljetna', 'proljetno'],
 'jesenji': ['jesenja', 'jesenje'],
 'jutarnji': ['jutarnja', 'jutarnje'],
 'večernji': ['večernja', 'večernje'],
 'noćni': ['noćna', 'noćno'],
 'popodnevni': ['popodnevna', 'popodnevno'],
 'grablje': ['grabulje'],
 'crvljiv': ['crvljiva', 'crvljivo'],
 'pastir': ['čoban'],
 'seoski': ['seoska', 'seosko'],
 'blatnjav': ['blatnjava', 'blatnjavo'],
 'prašnjav': ['prašnjava', 'prašnjavo']}

# Ajdin: diese Formen zaehlen beim Tippen NICHT (zaehlt_nicht im Paket).
ZAEHLT_NICHT = {}

# Partner je Wort, wie im Paket.
PARTNER = {'oznojiti se': 'znojiti se',
 'osvježiti se': 'osvježavati se',
 'osvježavati se': 'osvježiti se',
 'smrznuti se': 'smrzavati se',
 'smrzavati se': 'smrznuti se',
 'svitati': 'svanuti',
 'svanuti': 'svitati',
 'smrknuti se': 'smrkavati se',
 'smrkavati se': 'smrknuti se',
 'kositi': 'pokositi',
 'pokositi': 'kositi',
 'cvjetati': 'procvjetati',
 'procvjetati': 'cvjetati',
 'kopati': 'iskopati',
 'iskopati': 'kopati',
 'okopavati': 'okopati',
 'okopati': 'okopavati',
 'čupati': 'iščupati',
 'iščupati': 'čupati',
 'orezati': 'orezivati',
 'orezivati': 'orezati',
 'musti': 'pomusti',
 'pomusti': 'musti',
 'tresti': 'protresti',
 'ujesti': 'ujedati',
 'ujedati': 'ujesti'}
