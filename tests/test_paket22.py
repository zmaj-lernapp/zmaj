# -*- coding: utf-8 -*-
"""Wortschatz-Paket 22 (B2 Teil 2, 22.12.2026): Kochen und Küche.

149 Woerter je mit Beispielsatz in 12 Leveln, in der Sektion Gesundheit, Sport und Essen
(Release\\Wortschatz\\b2_teil2_2026-11-27\\paket_22.json, von Ajdin durchgesehen).
Die Pruefungen selbst stehen in tests/paket1020_pruefung.py.
"""
from paket1020_pruefung import *  # noqa: F401,F403

LEVEL = ['schuessel_reibe', 'trichter_backform', 'schaelen_hacken', 'schmelzen_abwiegen', 'teig_kneten',
 'krapfen_pfannkuchen', 'duensten_braten', 'sosse_ruehrei', 'einfrieren_aufwaermen', 'reste_vorrat',
 'knusprig_versalzen', 'salat_pudding']
SEKTION = {i: "gesundheitsport" for i in LEVEL}

# Bosnisch genau so, wie Ajdin es freigegeben hat - aendert sich hier etwas, aendert
# sich eine Kennung und damit Lernstand (AGENTS.md, Regel 1).
WOERTER = {'schuessel_reibe': ['zdjela / činija', 'cjediljka', 'sito', 'rende', 'kutlača', 'kuhača', 'kecelja',
                     'daska za rezanje', 'mikser', 'blender', 'vaga', 'otvarač'],
 'trichter_backform': ['lijevak', 'folija', 'ekspres lonac', 'napa', 'mlin za kahvu', 'tacna', 'ladica',
                       'deterdžent za suđe', 'kalup', 'papir za pečenje', 'satara', 'šporet na drva'],
 'schaelen_hacken': ['oguliti', 'guliti', 'isjeckati', 'sjeckati', 'narezati', 'izrendati / naribati',
                     'rendati / ribati', 'umutiti', 'mutiti', 'ocijediti', 'iscijediti', 'cijediti', 'namočiti',
                     'samljeti', 'mljeti'],
 'schmelzen_abwiegen': ['usitniti', 'otopiti', 'topiti', 'prosijati', 'izvagati', 'vagati', 'oljuštiti',
                        'ljuštiti', 'pasirati', 'naoštriti', 'oštriti', 'koštica', 'ljuska', 'kocka'],
 'teig_kneten': ['tijesto', 'nadjev', 'zamijesiti', 'mijesiti', 'oklagija', 'razvijati', 'razviti', 'tepsija',
                 'nadoći', 'premazati', 'premazivati', 'posuti', 'posipati'],
 'krapfen_pfannkuchen': ['šećer u prahu', 'vanilin šećer', 'kesica', 'kakao', 'grožđica', 'bjelance', 'žumance',
                         'krofna', 'palačinka', 'agda', 'preliti', 'prelijevati', 'cimet'],
 'duensten_braten': ['dinstati', 'izdinstati', 'proključati', 'ključati', 'prokuhati', 'iskipjeti / iskipiti',
                     'zagorjeti / zagoriti', 'izgorjeti / izgoriti', 'posoliti', 'soliti', 'pobiberiti',
                     'kuhati na pari', 'ispržiti', 'popržiti'],
 'sosse_ruehrei': ['pohovati', 'prezle', 'zaprška', 'aleva paprika', 'lovorov list', 'zgusnuti', 'razrijediti',
                   'na laganoj vatri', 'poklopiti', 'sos', 'jaja na oko', 'kajgana', 'omlet'],
 'einfrieren_aufwaermen': ['zamrznuti', 'zamrzavati', 'odmrznuti', 'odmrzavati', 'podgrijati', 'podgrijavati',
                           'prstohvat', 'supena kašika', 'kockica leda', 'ukiseliti', 'kiseliti', 'umotati'],
 'reste_vorrat': ['mlak', 'bacanje hrane', 'ostaci hrane', 'bajat', 'buđav / plijesniv', 'užegao', 'isteći',
                  'kompot', 'špajz'],
 'knusprig_versalzen': ['hrskav', 'sočan', 'sirov', 'žilav', 'presoljen', 'nedopečen', 'začinjen', 'neukusan',
                        'zasitan', 'kuhan', 'pečen'],
 'salat_pudding': ['pržen', 'mrvica', 'kuhanje', 'pečenje', 'pire', 'salata', 'gotovo jelo', 'brza hrana',
                   'prejesti se', 'prejedati se', 'puding']}

# Das Wort steckt im Bestand, nur sein Satz kommt dazu.
NUR_SATZ = set()

# "auch" nach dem Paket, dazu bei Adjektiven die weiteren Formen aus "formen".
AUCH = {'cjediljka': ['cjedilo'],
 'napa': ['aspirator'],
 'oljuštiti': ['oguliti'],
 'ljuštiti': ['guliti'],
 'koštica': ['koštice'],
 'kocka': ['kocke'],
 'nadoći': ['narasti'],
 'grožđica': ['grožđice'],
 'krofna': ['krofne'],
 'palačinka': ['palačinke'],
 'kockica leda': ['kockice leda', 'kocka leda'],
 'mlak': ['mlaka', 'mlako'],
 'bajat': ['bajata', 'bajato'],
 'buđav / plijesniv': ['buđava', 'buđavo', 'plijesniva', 'plijesnivo'],
 'užegao': ['užegla', 'užeglo'],
 'hrskav': ['hrskava', 'hrskavo'],
 'sočan': ['sočna', 'sočno'],
 'sirov': ['sirova', 'sirovo'],
 'žilav': ['žilava', 'žilavo'],
 'presoljen': ['presoljena', 'presoljeno'],
 'nedopečen': ['nedopečena', 'nedopečeno'],
 'začinjen': ['začinjena', 'začinjeno'],
 'neukusan': ['neukusna', 'neukusno'],
 'zasitan': ['zasitna', 'zasitno'],
 'kuhan': ['kuhana', 'kuhano'],
 'pečen': ['pečena', 'pečeno'],
 'pržen': ['pržena', 'prženo'],
 'mrvica': ['mrvice']}

# Ajdin: diese Formen zaehlen beim Tippen NICHT (zaehlt_nicht im Paket).
ZAEHLT_NICHT = {'kuhača': ['varjača'], 'pohovati': ['pohati']}

# Partner je Wort, wie im Paket.
PARTNER = {'oguliti': 'guliti',
 'guliti': 'oguliti',
 'isjeckati': 'sjeckati',
 'sjeckati': 'isjeckati',
 'narezati': 'rezati',
 'izrendati / naribati': 'rendati / ribati',
 'rendati / ribati': 'izrendati / naribati',
 'umutiti': 'mutiti',
 'mutiti': 'umutiti',
 'iscijediti': 'cijediti',
 'cijediti': 'iscijediti',
 'samljeti': 'mljeti',
 'mljeti': 'samljeti',
 'otopiti': 'topiti',
 'topiti': 'otopiti',
 'izvagati': 'vagati',
 'vagati': 'izvagati',
 'oljuštiti': 'ljuštiti',
 'ljuštiti': 'oljuštiti',
 'naoštriti': 'oštriti',
 'oštriti': 'naoštriti',
 'zamijesiti': 'mijesiti',
 'mijesiti': 'zamijesiti',
 'razvijati': 'razviti',
 'razviti': 'razvijati',
 'premazati': 'premazivati',
 'premazivati': 'premazati',
 'posuti': 'posipati',
 'posipati': 'posuti',
 'preliti': 'prelijevati',
 'prelijevati': 'preliti',
 'dinstati': 'izdinstati',
 'izdinstati': 'dinstati',
 'proključati': 'ključati',
 'ključati': 'proključati',
 'posoliti': 'soliti',
 'soliti': 'posoliti',
 'ispržiti': 'pržiti',
 'zamrznuti': 'zamrzavati',
 'zamrzavati': 'zamrznuti',
 'odmrznuti': 'odmrzavati',
 'odmrzavati': 'odmrznuti',
 'podgrijati': 'podgrijavati',
 'podgrijavati': 'podgrijati',
 'ukiseliti': 'kiseliti',
 'kiseliti': 'ukiseliti',
 'prejesti se': 'prejedati se',
 'prejedati se': 'prejesti se'}
