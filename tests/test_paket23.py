# -*- coding: utf-8 -*-
"""Wortschatz-Paket 23 (B2 Teil 2, 22.12.2026): Kinder und Alter.

152 Woerter je mit Beispielsatz in 12 Leveln, in der Sektion Denken, Fühlen und Beziehungen
(Release\\Wortschatz\\b2_teil2_2026-11-27\\paket_23.json, von Ajdin durchgesehen).
Die Pruefungen selbst stehen in tests/paket1020_pruefung.py.
"""
from paket1020_pruefung import *  # noqa: F401,F403

LEVEL = ['kinderwagen_wiege', 'babybesuch_windel', 'fuettern_schlafen', 'krabbeln_laufen', 'schaukel_rutsche',
 'verstecken_schlitten', 'klassenlehrer_ranzen', 'pause_nachhilfe', 'verwoehnen_schimpfen',
 'nachgeben_ueberreden', 'altenheim_pflege', 'urenkel_grosseltern']
SEKTION = {i: "denkenmeinen" for i in LEVEL}

# Bosnisch genau so, wie Ajdin es freigegeben hat - aendert sich hier etwas, aendert
# sich eine Kennung und damit Lernstand (AGENTS.md, Regel 1).
WOERTER = {'kinderwagen_wiege': ['dječija kolica', 'cucla', 'flašica', 'kašica', 'kolijevka', 'autosjedalica', 'dojenče',
                       'krevetac', 'zvečka', 'nosiljka', 'porodiljsko odsustvo', 'majčino mlijeko',
                       'adaptirano mlijeko'],
 'babybesuch_windel': ['babine', 'carski rez', 'mališan', 'vlažne maramice', 'ostati trudna', 'uspavati',
                       'uspavljivati', 'maziti', 'u naručju', 'promijeniti pelenu', 'podrignuti',
                       'dobiti ime po'],
 'fuettern_schlafen': ['portikla', 'hranilica', 'nahraniti', 'žvakati', 'izbirljiv', 'kupati', 'okupati',
                       'uspavanka', 'priča za laku noć', 'ušuškati', 'zijevati', 'prespavati', 'noćna mora'],
 'krabbeln_laufen': ['nemiran', 'osmijeh', 'škakljati', 'puzati', 'propuzati', 'prohodati', 'progovoriti',
                     'nicati', 'niknuti', 'tuta', 'odviknuti se', 'odvikavati se'],
 'schaukel_rutsche': ['ljuljačka', 'ljuljati se', 'tobogan', 'pješčanik', 'klackalica', 'lutka', 'kockica',
                      'slikovnica', 'slagalica', 'bojanka', 'bojica', 'plišana igračka'],
 'verstecken_schlitten': ['igrati se žmire', 'romobil', 'autić', 'društvena igra', 'ogrebotina', 'čvoruga',
                          'puštati zmaja', 'kliker', 'sanke', 'sanjkati se', 'grudati se', 'ringišpil',
                          'posvađati se', 'otimati se'],
 'klassenlehrer_ranzen': ['roditeljski sastanak', 'razrednik', 'razrednica', 'školska torba',
                          'dadilja / bebisiterka', 'džeparac', 'jaslice', 'odgajateljica', 'produženi boravak',
                          'đak prvak', 'pernica'],
 'pause_nachhilfe': ['veliki odmor', 'školski pribor', 'pismeni rad', 'ponoviti razred', 'instrukcije',
                     'pokupiti', 'upisati', 'upisivati', 'vršnjačko nasilje', 'školsko dvorište',
                     'samohrana majka', 'maćeha', 'očuh', 'polubrat', 'usvojiti'],
 'verwoehnen_schimpfen': ['razmaziti', 'razmazivati', 'razmažen', 'napad bijesa', 'poslušan', 'neposlušan',
                          'nestašan', 'nestašluk', 'vrijeme pred ekranom', 'postaviti granice', 'grditi',
                          'izgrditi'],
 'nachgeben_ueberreden': ['popustiti', 'popuštati', 'nagovoriti', 'nagovarati', 'buniti se', 'osamostaliti se',
                          'osamostaljivati se', 'jedinac', 'mezimac', 'radoznao', 'bubuljica'],
 'altenheim_pflege': ['starački dom', 'njegovati', 'kućna njega', 'hodalica', 'štap', 'štaka', 'slušni aparat',
                      'zaboravan', 'demencija', 'nagluh', 'nemoćan', 'nepokretan', 'ostarjeti', 'starjeti'],
 'urenkel_grosseltern': ['praunuk', 'praunuka', 'unučad', 'otpratiti', 'hrkati', 'spotaknuti se',
                         'spoticati se', 'pridržati', 'drhtati', 'čitati naglas', 'banja', 'drijemati',
                         'zadrijemati']}

# Das Wort steckt im Bestand, nur sein Satz kommt dazu.
NUR_SATZ = set()

# "auch" nach dem Paket, dazu bei Adjektiven die weiteren Formen aus "formen".
AUCH = {'cucla': ['duda'],
 'kolijevka': ['bešika'],
 'izbirljiv': ['izbirljiva', 'izbirljivo'],
 'nemiran': ['nemirna', 'nemirno'],
 'škakljati': ['golicati'],
 'tuta': ['tutica'],
 'ljuljačka': ['ljuljaška'],
 'lutka': ['lutke'],
 'kockica': ['kockice'],
 'plišana igračka': ['plišane igračke'],
 'društvena igra': ['društvene igre'],
 'kliker': ['klikeri'],
 'ringišpil': ['vrtuljak'],
 'pismeni rad': ['test'],
 'razmažen': ['razmažena', 'razmaženo'],
 'poslušan': ['poslušna', 'poslušno'],
 'neposlušan': ['neposlušna', 'neposlušno'],
 'nestašan': ['nestašna', 'nestašno'],
 'nestašluk': ['nestašluci'],
 'vrijeme pred ekranom': ['vrijeme ispred ekrana'],
 'radoznao': ['radoznala', 'radoznalo'],
 'starački dom': ['dom za stare'],
 'štaka': ['štake'],
 'zaboravan': ['zaboravna', 'zaboravno'],
 'nagluh': ['nagluha', 'nagluho'],
 'nemoćan': ['nemoćna', 'nemoćno'],
 'nepokretan': ['nepokretna', 'nepokretno'],
 'ostarjeti': ['ostariti'],
 'starjeti': ['stariti'],
 'spotaknuti se': ['spotaći se']}

# Ajdin: diese Formen zaehlen beim Tippen NICHT (zaehlt_nicht im Paket).
ZAEHLT_NICHT = {'dječija kolica': ['kolica', 'dječja kolica', 'kolica za bebe'],
 'cucla': ['varalica'],
 'portikla': ['podbradnjak'],
 'tuta': ['noša'],
 'igrati se žmire': ['igrati se skrivača', 'igrati se žmurke'],
 'školska torba': ['školski ranac'],
 'odgajateljica': ['vaspitačica'],
 'pismeni rad': ['kontrolni', 'pismena zadaća'],
 'drijemati': ['dremati']}

# Partner je Wort, wie im Paket.
PARTNER = {'uspavati': 'uspavljivati',
 'uspavljivati': 'uspavati',
 'nahraniti': 'hraniti',
 'kupati': 'okupati',
 'okupati': 'kupati',
 'nicati': 'niknuti',
 'niknuti': 'nicati',
 'odviknuti se': 'odvikavati se',
 'odvikavati se': 'odviknuti se',
 'posvađati se': 'svađati se',
 'upisati': 'upisivati',
 'upisivati': 'upisati',
 'razmaziti': 'razmazivati',
 'razmazivati': 'razmaziti',
 'grditi': 'izgrditi',
 'izgrditi': 'grditi',
 'popustiti': 'popuštati',
 'popuštati': 'popustiti',
 'nagovoriti': 'nagovarati',
 'nagovarati': 'nagovoriti',
 'osamostaliti se': 'osamostaljivati se',
 'osamostaljivati se': 'osamostaliti se',
 'ostarjeti': 'starjeti',
 'starjeti': 'ostarjeti',
 'spotaknuti se': 'spoticati se',
 'spoticati se': 'spotaknuti se',
 'drijemati': 'zadrijemati',
 'zadrijemati': 'drijemati'}
