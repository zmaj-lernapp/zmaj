# -*- coding: utf-8 -*-
"""Wortschatz-Paket 26 (B2 Teil 3, 23.12.2026): Leute, Dinge, Gefühle und Mengen.

144 Woerter je mit Beispielsatz in 14 Leveln
(Release\\Wortschatz\\b2_teil3_2026-12-12\\paket_26.json, von Ajdin durchgesehen).
Die Pruefungen selbst stehen in tests/paket1020_pruefung.py.
"""
from paket1020_pruefung import *  # noqa: F401,F403

LEVEL = ['schock_begeisterung', 'zweifel_leere', 'ehrlichkeit_humor', 'talent_trick', 'teilnehmer_fotograf', 'held_spitzname', 'filter_kupfer', 'maske_knoten', 'huegel_turm', 'durchgang_abstand', 'zahl_ziffer', 'einkommen_ausgabe', 'augenblick_aera', 'probe_mahnung']
SEKTION = {'teilnehmer_fotograf': 'denkenmeinen',
 'held_spitzname': 'denkenmeinen',
 'filter_kupfer': 'hauswohnung',
 'maske_knoten': 'hauswohnung',
 'huegel_turm': 'stadtreisen',
 'durchgang_abstand': 'stadtreisen',
 'zahl_ziffer': 'handelnveraendern',
 'einkommen_ausgabe': 'handelnveraendern',
 'augenblick_aera': 'handelnveraendern',
 'probe_mahnung': 'handelnveraendern',
 'schock_begeisterung': 'denkenmeinen',
 'zweifel_leere': 'denkenmeinen',
 'ehrlichkeit_humor': 'denkenmeinen',
 'talent_trick': 'denkenmeinen'}

# Bosnisch genau so, wie Ajdin es freigegeben hat - aendert sich hier etwas, aendert
# sich eine Kennung und damit Lernstand (AGENTS.md, Regel 1).
WOERTER = {'schock_begeisterung': ['šok', 'užas', 'nemir', 'oprez', 'stid', 'oduševljenje', 'veselje', 'slavlje', 'optimizam', 'dah', 'aplauz'],
           'zweifel_leere': ['nedoumica', 'dilema', 'pomisao', 'zamisao', 'nagon', 'praznina', 'neizvjesnost', 'nevolja', 'zahvala', 'smetnja'],
           'ehrlichkeit_humor': ['dobrota', 'iskrenost', 'neistina', 'sklonost', 'empatija', 'humor', 'vic', 'obećanje', 'neznanje', 'glupost', 'mentalitet', 'otvorenost', 'ego'],
           'talent_trick': ['motivacija', 'inspiracija', 'talent', 'pismenost', 'izdržljivost', 'trik', 'magija', 'lekcija', 'uvid', 'tehnika', 'certifikat', 'pogodak'],
           'teilnehmer_fotograf': ['učesnik', 'gospodar', 'gazda', 'upravnik', 'osoblje', 'volonter', 'instruktor', 'fotograf', 'čitalac', 'trkač', 'biciklist'],
           'held_spitzname': ['heroj', 'junak', 'dama', 'starica', 'ribolovac', 'krivac', 'potomak', 'familija', 'nadimak', 'pratnja'],
           'filter_kupfer': ['filter', 'prah', 'alarm', 'bakar', 'čelik', 'greda', 'palica', 'rezervoar', 'smjesa', 'izolacija', 'iskra'],
           'maske_knoten': ['maska', 'paketić', 'garderoba', 'kip', 'nota', 'portret', 'upitnik', 'nered', 'sitnica', 'bilje', 'čvor'],
           'huegel_turm': ['brijeg', 'okruženje', 'vidik', 'kula', 'stub', 'brana', 'asfalt', 'kontinent', 'farma', 'oaza'],
           'durchgang_abstand': ['unutrašnjost', 'pozadina', 'prolaz', 'otvor', 'razmak', 'utočište', 'sajam', 'nepogoda', 'kompleks'],
           'zahl_ziffer': ['desetina', 'brojka', 'cifra', 'procenat', 'minus', 'obim', 'zapremina', 'kvadrat', 'milja'],
           'einkommen_ausgabe': ['jačina', 'masa', 'vlažnost', 'izdatak', 'dohodak', 'norma', 'ograničenje', 'obilje', 'luksuz'],
           'augenblick_aera': ['tren', 'era', 'sadašnjost', 'ciklus', 'prestanak', 'nestanak', 'ishod', 'jubilej', 'ritam'],
           'probe_mahnung': ['prolazak', 'ostanak', 'pogoršanje', 'najava', 'proba', 'skok', 'opomena', 'obnova', 'nacrt']}

# Das Wort steckt im Bestand, nur sein Satz kommt dazu.
NUR_SATZ = set()

# "auch" nach dem Paket, dazu bei Adjektiven die weiteren Formen aus "formen".
AUCH = {'procenat': ['postotak']}

# Ajdin: diese Formen zaehlen beim Tippen NICHT (zaehlt_nicht im Paket).
ZAEHLT_NICHT = {}

# Partner je Wort, wie im Paket.
PARTNER = {}
