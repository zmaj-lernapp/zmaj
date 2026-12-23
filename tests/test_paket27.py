# -*- coding: utf-8 -*-
"""Wortschatz-Paket 27 (B2 Teil 3, 23.12.2026): Berufe, Haltung, Haus und Alltag.

141 Woerter je mit Beispielsatz in 13 Leveln
(Release\\Wortschatz\\b2_teil3_2026-12-12\\paket_27.json, von Ajdin durchgesehen).
Die Pruefungen selbst stehen in tests/paket1020_pruefung.py.
"""
from paket1020_pruefung import *  # noqa: F401,F403

LEVEL = ['genuss_scham', 'chaos_geruecht', 'chance_irrtum', 'gewissen_tugend', 'haendler_waechter', 'jurist_imker', 'filiale_abrechnung', 'routine_quartal', 'parkett_pumpe', 'flamme_asche', 'korn_gewebe', 'wende_hoehepunkt', 'alltag_flucht']
SEKTION = {'haendler_waechter': 'arbeitwirtschaft',
 'jurist_imker': 'arbeitwirtschaft',
 'filiale_abrechnung': 'arbeitwirtschaft',
 'routine_quartal': 'arbeitwirtschaft',
 'chance_irrtum': 'denkenmeinen',
 'gewissen_tugend': 'denkenmeinen',
 'genuss_scham': 'denkenmeinen',
 'chaos_geruecht': 'denkenmeinen',
 'parkett_pumpe': 'hauswohnung',
 'flamme_asche': 'hauswohnung',
 'korn_gewebe': 'gesundheitsport',
 'wende_hoehepunkt': 'handelnveraendern',
 'alltag_flucht': 'handelnveraendern'}

# Bosnisch genau so, wie Ajdin es freigegeben hat - aendert sich hier etwas, aendert
# sich eine Kennung und damit Lernstand (AGENTS.md, Regel 1).
WOERTER = {'genuss_scham': ['iskušenje', 'osveta', 'ludilo', 'užitak', 'ćejf', 'sram', 'jad', 'šutnja', 'zaborav', 'budala', 'simpatija', 'osjetljivost'],
           'chaos_geruecht': ['nemogućnost', 'lakoća', 'jednostavnost', 'udobnost', 'privatnost', 'popularnost', 'glasina', 'misterija', 'kaos', 'pouka'],
           'chance_irrtum': ['šansa', 'fokus', 'suština', 'inteligencija', 'spremnost', 'težnja', 'zabluda', 'neuspjeh', 'predrasuda', 'zasluga', 'iluzija'],
           'gewissen_tugend': ['moral', 'vrlina', 'savjest', 'gledište', 'narav', 'upornost', 'stručnost', 'samostalnost', 'ozbiljnost', 'nesigurnost', 'nužnost', 'horizont'],
           'haendler_waechter': ['pojedinac', 'mladić', 'pomoćnik', 'trgovac', 'čuvar', 'početnik', 'profesionalac', 'dobitnik', 'ljubitelj', 'pratilac'],
           'jurist_imker': ['pravnik', 'dizajner', 'tehničar', 'posrednik', 'izdavač', 'mentor', 'pčelar', 'kapetan', 'reporter', 'sugovornik'],
           'filiale_abrechnung': ['biznis', 'bonus', 'obračun', 'rezerva', 'otkup', 'pogodnost', 'stavka', 'poslovnica', 'aukcija', 'štand'],
           'routine_quartal': ['zaposlenje', 'kapacitet', 'izrada', 'rutina', 'dopis', 'imetak', 'dostignuće', 'kvartal', 'zvanje'],
           'parkett_pumpe': ['sloj', 'pumpa', 'podloga', 'platno', 'parket', 'šipka', 'lim', 'gel', 'felga', 'senzor', 'napon'],
           'flamme_asche': ['kugla', 'ognjište', 'plamen', 'pepeo', 'kutak', 'ćošak', 'jama', 'korito', 'kristal', 'hektar'],
           'korn_gewebe': ['sjemenka', 'zrno', 'žitarica', 'mak', 'dlaka', 'vena', 'tkivo', 'slatkiš', 'oporavak', 'godište', 'stvorenje', 'unos', 'metabolizam', 'urin', 'kiseonik'],
           'wende_hoehepunkt': ['ulazak', 'izlazak', 'prekid', 'nastanak', 'opstanak', 'vrhunac', 'preokret', 'pomak', 'produžetak', 'prelazak', 'odraz'],
           'alltag_flucht': ['povrat', 'slom', 'propust', 'zamka', 'svakodnevnica', 'današnjica', 'tempo', 'etapa', 'spas', 'bijeg']}

# Das Wort steckt im Bestand, nur sein Satz kommt dazu.
NUR_SATZ = set()

# "auch" nach dem Paket, dazu bei Adjektiven die weiteren Formen aus "formen".
AUCH = {'poslovnica': ['filijala'],
 'sram': ['stid'],
 'ćošak': ['ugao'],
 'kiseonik': ['kisik'],
 'svakodnevnica': ['svakodnevica']}

# Ajdin: diese Formen zaehlen beim Tippen NICHT (zaehlt_nicht im Paket).
ZAEHLT_NICHT = {}

# Partner je Wort, wie im Paket.
PARTNER = {}
