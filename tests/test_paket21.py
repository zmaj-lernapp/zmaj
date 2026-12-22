# -*- coding: utf-8 -*-
"""Wortschatz-Paket 21 (B2 Teil 2, 22.12.2026): Kleidung und Aussehen.

154 Woerter je mit Beispielsatz in 11 Leveln, in der Sektion Haus, Wohnung und Kleidung
(Release\\Wortschatz\\b2_teil2_2026-11-27\\paket_21.json, von Ajdin durchgesehen).
Die Pruefungen selbst stehen in tests/paket1020_pruefung.py.
"""
from paket1020_pruefung import *  # noqa: F401,F403

LEVEL = ['bluse_anzug', 'unterhemd_badehose', 'absatz_guertel', 'aermel_kragen', 'wolle_seide', 'anziehen_umziehen',
 'kuerzen_flicken', 'ketten_ohrringe', 'locken_glatze', 'beim_friseur', 'rasieren_schminken']
SEKTION = {i: "hauswohnung" for i in LEVEL}

# Bosnisch genau so, wie Ajdin es freigegeben hat - aendert sich hier etwas, aendert
# sich eine Kennung und damit Lernstand (AGENTS.md, Regel 1).
WOERTER = {'bluse_anzug': ['bluza', 'odijelo', 'sako', 'kravata', 'prsluk', 'uniforma', 'svečan', 'moda', 'polovan',
                 'vješalica', 'radna odjeća'],
 'unterhemd_badehose': ['donji veš', 'gaće', 'potkošulja', 'spavaćica', 'bademantil / ogrtač za kupanje',
                        'hulahopke', 'helanke', 'šorc', 'dukserica', 'kabanica', 'kupaće gaće'],
 'absatz_guertel': ['gumene čizme', 'sandale', 'štikle', 'japanke', 'obuća', 'broj cipela', 'pertla', 'đon',
                    'potpetica', 'obućar', 'kaiš / remen', 'naramenice / tregeri', 'kopča', 'tašna', 'torbica',
                    'marama', 'kačket', 'ručni sat', 'mašna', 'leptir-mašna'],
 'aermel_kragen': ['rukav', 'kratkih rukava', 'kragna', 'džep', 'rajsferšlus / patent zatvarač', 'kapuljača',
                   'nogavica', 'postava', 'šav', 'zakrpa', 'kroj', 'etiketa', 'udoban'],
 'wolle_seide': ['pamuk', 'vuna', 'svila', 'lan', 'koža', 'kožni', 'tkanina', 'prugast', 'na pruge', 'kariran',
                 'na kocke', 'šaren', 'jednobojan', 'dezen', 'proziran'],
 'anziehen_umziehen': ['obuti', 'obuvati', 'izuti se', 'izuvati se', 'obući se', 'oblačiti', 'presvući se',
                       'presvlačiti se', 'kabina za presvlačenje', 'Lijepo ti stoji.', 'pristajati', 'naopako',
                       'zakopčati', 'zakopčavati', 'otkopčati', 'otkopčavati'],
 'kuerzen_flicken': ['skratiti', 'skraćivati', 'krojač', 'zakrpiti', 'krpiti', 'prišiti', 'prišivati',
                     'pocijepati / poderati', 'skupiti se', 'skupljati se', 'izblijedjeti', 'blijedjeti',
                     'ispeglati', 'hemijsko čišćenje'],
 'ketten_ohrringe': ['naušnica / minđuša', 'ogrlica', 'lančić', 'narukvica', 'privjesak', 'biser', 'zlatar',
                     'tetovaža', 'srediti se', 'sređivati se', 'elegantan', 'vitak'],
 'locken_glatze': ['kovrdža', 'kovrdžav', 'ravna kosa', 'pramen', 'šiške', 'kika', 'pletenica', 'konjski rep',
                   'ćelav', 'ćela', 'sijed', 'brkovi', 'pjega'],
 'beim_friseur': ['frizura', 'frizerski salon', 'frizerka', 'berber', 'ošišati se', 'šišati se', 'podšišati',
                  'počešljati se', 'perut', 'farba za kosu', 'lak za kosu', 'šnala', 'gumica za kosu'],
 'rasieren_schminken': ['obrijati se', 'brijač', 'žilet', 'pjena za brijanje', 'umiti se', 'gel za tuširanje',
                        'dezodorans', 'krema za sunčanje', 'kozmetika', 'ruž', 'maskara', 'šminkati se',
                        'našminkati se', 'lak za nokte', 'turpija', 'pinceta']}

# Das Wort steckt im Bestand, nur sein Satz kommt dazu.
NUR_SATZ = set()

# "auch" nach dem Paket, dazu bei Adjektiven die weiteren Formen aus "formen".
AUCH = {'svečan': ['svečana', 'svečano'],
 'polovan': ['polovna', 'polovno'],
 'bademantil / ogrtač za kupanje': ['bade mantil'],
 'dukserica': ['duks'],
 'pertla': ['pertle'],
 'nogavica': ['nogavice'],
 'udoban': ['udobna', 'udobno'],
 'kožni': ['kožna', 'kožno'],
 'prugast': ['prugasta', 'prugasto'],
 'kariran': ['karirana', 'karirano'],
 'šaren': ['šarena', 'šareno'],
 'jednobojan': ['jednobojna', 'jednobojno'],
 'dezen': ['šara'],
 'proziran': ['prozirna', 'prozirno'],
 'kabina za presvlačenje': ['kabina'],
 'srediti se': ['dotjerati se'],
 'sređivati se': ['dotjerivati se'],
 'elegantan': ['elegantna', 'elegantno'],
 'vitak': ['vitka', 'vitko'],
 'kovrdža': ['kovrdže', 'kovrča', 'lokna'],
 'kovrdžav': ['kovrčav', 'kovrčava', 'kovrčavo', 'kovrdžava', 'kovrdžavo'],
 'kika': ['kike'],
 'ćelav': ['ćelava', 'ćelavo'],
 'sijed': ['sijeda', 'sijedo'],
 'pjega': ['pjege'],
 'šnala': ['ukosnica'],
 'žilet': ['žileti']}

# Ajdin: diese Formen zaehlen beim Tippen NICHT (zaehlt_nicht im Paket).
ZAEHLT_NICHT = {'bademantil / ogrtač za kupanje': ['kućni ogrtač'],
 'prugast': ['na pruge'],
 'kariran': ['na kocke', 'na kockice'],
 'na kocke': ['na kockice'],
 'farba za kosu': ['boja za kosu']}

# Partner je Wort, wie im Paket.
PARTNER = {'obuti': 'obuvati',
 'obuvati': 'obuti',
 'izuti se': 'izuvati se',
 'izuvati se': 'izuti se',
 'obući se': 'oblačiti se',
 'oblačiti': 'obući',
 'presvući se': 'presvlačiti se',
 'presvlačiti se': 'presvući se',
 'zakopčati': 'zakopčavati',
 'zakopčavati': 'zakopčati',
 'otkopčati': 'otkopčavati',
 'otkopčavati': 'otkopčati',
 'skratiti': 'skraćivati',
 'skraćivati': 'skratiti',
 'zakrpiti': 'krpiti',
 'krpiti': 'zakrpiti',
 'prišiti': 'prišivati',
 'prišivati': 'prišiti',
 'skupiti se': 'skupljati se',
 'skupljati se': 'skupiti se',
 'izblijedjeti': 'blijedjeti',
 'blijedjeti': 'izblijedjeti',
 'ispeglati': 'peglati',
 'srediti se': 'sređivati se',
 'sređivati se': 'srediti se',
 'ošišati se': 'šišati se',
 'šišati se': 'ošišati se',
 'počešljati se': 'češljati se',
 'obrijati se': 'brijati se',
 'umiti se': 'umivati se',
 'šminkati se': 'našminkati se',
 'našminkati se': 'šminkati se'}


def test_auch_ist_nie_ein_einzelner_buchstabe(grunddaten):
    """Beim Einbau zerfiel "formen" (ein Text) in Buchstaben; dann haette ein einzelnes
    m als richtige Antwort gezaehlt (22.12.2026)."""
    for k in grunddaten["kategorien"]:
        for w in k["words"]:
            assert isinstance(w.get("auch", []), list), w
            assert all(len(a) > 1 for a in w.get("auch", [])), w
