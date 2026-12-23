# -*- coding: utf-8 -*-
"""Wortschatz-Paket 25 (B2 Teil 3, 23.12.2026): Handy, Pakete, Heimweh und Abschied.

126 Woerter je mit Beispielsatz in 12 Leveln
(Release\\Wortschatz\\b2_teil3_2026-12-12\\paket_25.json, von Ajdin durchgesehen).
Die Pruefungen selbst stehen in tests/paket1020_pruefung.py.
"""
from paket1020_pruefung import *  # noqa: F401,F403

LEVEL = ['anruf_vorwahl', 'ferngespraech', 'sprachnachricht_profilbild', 'screenshot_live', 'datenpaket_wlan',
 'ladekabel_powerbank', 'paket_kurier', 'grenze_besuch', 'heimweh', 'zwei_sprachen', 'abschied_winken',
 'wiedersehen_freudentraenen']
SEKTION = {'anruf_vorwahl': 'medienkultur',
 'ferngespraech': 'medienkultur',
 'sprachnachricht_profilbild': 'medienkultur',
 'screenshot_live': 'medienkultur',
 'datenpaket_wlan': 'medienkultur',
 'ladekabel_powerbank': 'medienkultur',
 'paket_kurier': 'medienkultur',
 'grenze_besuch': 'medienkultur',
 'heimweh': 'medienkultur',
 'zwei_sprachen': 'medienkultur',
 'abschied_winken': 'medienkultur',
 'wiedersehen_freudentraenen': 'medienkultur'}

# Bosnisch genau so, wie Ajdin es freigegeben hat - aendert sich hier etwas, aendert
# sich eine Kennung und damit Lernstand (AGENTS.md, Regel 1).
WOERTER = {'anruf_vorwahl': ['propušteni poziv', 'uzvratiti poziv', 'pozivni broj', 'broj telefona', 'pogrešan broj',
                   'halo', 'zazvoniti', 'spustiti slušalicu', 'nedostupan', 'ostaviti poruku'],
 'ferngespraech': ['čujemo se', 'telefonirati', 'telefonski razgovor', 'fiksni telefon', 'međunarodni poziv',
                   'vremenska razlika', 'telefonska govornica', 'bon', 'račun za telefon', 'imenik'],
 'sprachnachricht_profilbild': ['video poziv', 'glasovna poruka', 'grupni poziv', 'porodična grupa',
                                'dopisivati se', 'proslijediti', 'selfi', 'profilna slika', 'status',
                                'lajkati'],
 'screenshot_live': ['komentarisati', 'mikrofon', 'utišati', 'obavještenje', 'nepročitan', 'album',
                     'snimak ekrana', 'uslikati', 'online', 'uživo', 'isprekidan'],
 'datenpaket_wlan': ['internet paket', 'mobilni internet', 'roming', 'signal', 'wifi', 'sim kartica',
                     'operater', 'tarifa', 'pretplata', 'avionski režim', 'navigacija', 'poslati lokaciju'],
 'ladekabel_powerbank': ['prijenosni punjač', 'kabel za punjenje', 'adapter', 'punjenje', 'priključiti',
                         'priključivati', 'zaštitno staklo', 'maska za mobitel', 'vibracija', 'crknuti'],
 'paket_kurier': ['podići paket', 'kurir', 'brza pošta', 'poštanski broj', 'broj pošiljke', 'selotejp',
                  'lomljiv', 'karton', 'oštetiti', 'raspakovati'],
 'grenze_besuch': ['putna torba', 'višak prtljaga', 'noćni autobus', 'carinik', 'gužva na granici',
                   'doći u posjetu', 'gostinska soba', 'musafir', 'svratiti', 'svraćati', 'počastiti'],
 'heimweh': ['nostalgija', 'nostalgičan', 'čežnja', 'čeznuti', 'sjeta', 'rastužiti se', 'zavičaj',
             'rodno mjesto', 'rodna kuća', 'rodom', 'zemljak', 'tuđina / gurbet'],
 'zwei_sprachen': ['osjećati se kao kod kuće', 'dvojezičan', 'tečan', 'strani jezik', 'miješati jezike',
                   'natucati', 'zaboraviti jezik', 'dopunska nastava'],
 'abschied_winken': ['rastanak', 'oproštaj', 'oprostiti se', 'ispratiti', 'ispraćati', 'ispraćaj', 'mahati',
                     'mahnuti', 'rastati se', 'rastajati se', 'zbogom', 'čuvaj se'],
 'wiedersehen_freudentraenen': ['doček', 'dobrodošlica', 'ponovni susret', 'nestrpljiv', 'iščekivati',
                                'brojati dane', 'knedla u grlu', 'suze radosnice', 'zaplakati', 'izljubiti']}

# Das Wort steckt im Bestand, nur sein Satz kommt dazu.
NUR_SATZ = set()

# "auch" nach dem Paket, dazu bei Adjektiven die weiteren Formen aus "formen".
AUCH = {'uzvratiti poziv': ['vratiti poziv'],
 'nedostupan': ['nedostupna', 'nedostupno'],
 'video poziv': ['videopoziv'],
 'glasovna poruka': ['govorna poruka'],
 'nepročitan': ['nepročitana', 'nepročitano'],
 'online': ['onlajn'],
 'isprekidan': ['isprekidana', 'isprekidano'],
 'wifi': ['wi-fi', 'vajfaj'],
 'prijenosni punjač': ['power bank'],
 'selotejp': ['ljepljiva traka'],
 'lomljiv': ['lomljiva', 'lomljivo'],
 'svratiti': ['navratiti'],
 'svraćati': ['navraćati'],
 'nostalgičan': ['nostalgična', 'nostalgično'],
 'dvojezičan': ['dvojezična', 'dvojezično'],
 'tečan': ['tečna', 'tečno'],
 'nestrpljiv': ['nestrpljiva', 'nestrpljivo']}

# Ajdin: diese Formen zaehlen beim Tippen NICHT (zaehlt_nicht im Paket).
ZAEHLT_NICHT = {}

# Partner je Wort, wie im Paket.
PARTNER = {'zazvoniti': 'zvoniti',
 'komentarisati': 'prokomentarisati',
 'uslikati': 'slikati',
 'priključiti': 'priključivati',
 'priključivati': 'priključiti',
 'oštetiti': 'oštećivati',
 'svratiti': 'svraćati',
 'svraćati': 'svratiti',
 'ispratiti': 'ispraćati',
 'ispraćati': 'ispratiti',
 'mahati': 'mahnuti',
 'mahnuti': 'mahati',
 'rastati se': 'rastajati se',
 'rastajati se': 'rastati se'}
