# -*- coding: utf-8 -*-
r"""
app_bauen.py  –  bringt den Inhalt in die Android-Hülle

Die Android-App liegt in einem eigenen Ordner neben diesem Projekt,
`zmaj-android` oder `zmaj-huelle` (frischer Klon von zmaj-lernapp/zmaj-huelle),
siehe huelle.py. Ein anderer Ort geht über die Umgebungsvariable ZMAJ_HUELLE.

Warum getrennt? Ursprünglich, weil dieser Ordner „Bosnisch Lernapp" heißt –
mit Leerzeichen, und Android-Builds stolpern darüber. Das Ausweichen
hat sich erledigt: beide liegen inzwischen unter „App Zeugs", und das
hat ebenfalls eins. Der Pfad zu gradlew.bat gehört deshalb in
Anführungszeichen, siehe gradle().

Dieses Skript kopiert web/ dorthin nach www/, ruft Capacitor auf und baut
das Paket zu Ende. Android Studio brauchst du dafür nicht mehr.

    app_bauen.py                 Abgleich + Debug-Paket zum Aufspielen aufs Handy,
                                 immer mit Googles Testanzeigen (seit 1.5, K11)
    app_bauen.py --aab           Abgleich + signiertes Paket für Google Play
    app_bauen.py --aab --testwerbung
                                 dasselbe mit Googles Testanzeigen – nur für
                                 den geschlossenen Test, nie für die Produktion
    app_bauen.py --aab --pflicht signiertes Paket als PFLICHT-Update:
                                 versionCode wird das nächste Vielfache von
                                 100, und wer es aus Google Play bekommt,
                                 kann die App erst nach dem Update weiter
                                 benutzen. Nur bei schweren Sicherheitslücken
                                 oder schweren Fehlern (Ajdin, 10.10.2026).
                                 Ein normaler Bau überspringt Vielfache von
                                 100, siehe naechste_versionsnummer()
    app_bauen.py --nur-abgleich  nur abgleichen, nichts bauen - ebenfalls mit
                                 Testanzeigen, denn daraus baut gradlew
                                 assembleDebug die Test-App
    app_bauen.py --aab --ohne-anmeldung
                                 Paket für Google Play OHNE die Anmeldung.
                                 Seit v109 (28.10.2026) ist sie Pflicht, und
                                 --aab bricht ohne zmaj-android/
                                 cloud_zugang.json ab - sonst ginge still
                                 eine App ohne Anmeldung in den Store.
    app_bauen.py --ios           Inhalt für die iOS-Hülle (30.10.2026, siehe
                                 ios_bauen()): www/ in ../zmaj-huelle-ios,
                                 Ton als AAC, die Werte aus ios_zugang.xcconfig,
                                 dann npx cap sync ios. Gebaut wird in der
                                 Cloud (kein Mac hier). Andere Hülle:
                                 --huelle=PFAD. Für den Cloud-Bau --ios --ci:
                                 ohne Emir, ohne Firebase, ohne AdMob-IDs.
    app_bauen.py --ios --ci --vorfuehrung
                                 dazu die Vorführung für die Bildschirmfotos
                                 in der Cloud (30.10.2026, siehe
                                 vorfuehrung_einsetzen()). Nur mit --ci.
    app_bauen.py --immer-packen  Test-App, die die Cloud-Sicherung IMMER
                                 gepackt schreibt (CLOUD_IMMER_PACKEN, seit
                                 13.11.2026) - für den Handytest mit einem
                                 Gerät mit 1.3, siehe Release\Entscheidungen_
                                 2026-11-13\cloud_handytest.md. Nie mit --aab:
                                 Schritt 2 kommt über die Quelle. Nicht mit
                                 --ios: der iOS-Bau würde ihn übergehen.

Ein unbekannter oder vertippter Schalter bricht ab, bevor etwas passiert
(seit 10.10.2026, siehe schalter_lesen()).

    "C:\Users\Ajdin\AppData\Local\Programs\Thonny\python.exe" app_bauen.py

Nicht mitkopiert werden: die Probeaufnahmen, die Sicherungen von index.html
und die LIESMICH-Dateien. Die gehören nicht in die App.

Liegt in der Hülle ein Ordner audio_emir/, kommen dessen Aufnahmen danach
über die Kopie in www/audio – die Stimme Emir für die Store-App. Sie liegen
nur dort und nie hier, siehe emir_drueber(). Seit 06.10.2026.

Die Kommentare der Quelle gehen nicht mit ins Paket, siehe
ohne_kommentare.py. Seit 24.12.2026.

Die Versionsnummer, die man in der App und im Play Store sieht, steht nur
in versionName in app/build.gradle der Hülle und ist immer die NÄCHSTE
Store-Version. Jeder Bau setzt sie in die Kopie www/index.html ein (Debug
und --nur-abgleich mit "-test"); erst nach einem fertigen --aab steigt sie
um eins (1.1 -> 1.2). Seit 30.10.2026, siehe versionsname_anheben().
"""
import glob
import io
import json
import re
import os
import shutil
import subprocess
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
WEB = os.path.join(HIER, "web")
sys.path.insert(0, HIER)
import huelle  # noqa: E402
import ohne_kommentare  # noqa: E402

HUELLE = huelle.ordner()   # ../zmaj-android oder ../zmaj-huelle, siehe huelle.py
WWW = os.path.join(HUELLE, "www")
ANDROID = os.path.join(HUELLE, "android")
# Hier stehen Pfad und Passwoerter des Freigabeschluessels. Die Datei gehoert
# NICHT in eine Sicherung, die den Rechner verlaesst.
SIGNATUR = os.path.join(ANDROID, "keystore.properties")
# versionCode und versionName (30.10.2026 als eigene Konstante, damit die
# Tests sie auf eine Probedatei umlenken koennen).
BUILD_GRADLE = os.path.join(ANDROID, "app", "build.gradle")

# Was in der App nichts verloren hat
RAUS_ORDNER = {"_probe"}
# icon.ico (seit 1.5, Optimierung Punkt 5): das Symbol der Windows-
# Verknuepfung und das Tab-Symbol von start.py und seite_bauen.py. Die App
# laedt es nie, im Paket waren das 0,1 MB umsonst.
RAUS_DATEIEN = {"liesmich.txt", "icon.ico"}
RAUS_ENDUNGEN = (".sicherung", ".bak", ".orig", ".alt")
# Sicherungen heissen index.html.vor_audio, .vor_lokal, .vor_sicherung und so
# weiter - eine feste Liste vergisst man beim naechsten Umbau. Deshalb ein
# Muster statt Aufzaehlung.
RAUS_ENTHAELT = (".vor_",)
# Werkstattmaterial faengt mit einem Unterstrich an: web/_feature.html
# zeichnet die Bannergrafik fuer den Play-Eintrag, web/_probe und
# audio/_probe sind Probeseiten. Nichts davon gehoert in die App. Ein
# Praefix statt einer Liste - sonst wandert die naechste solche Datei
# wieder mit, so wie _feature.html es bis zum 20.09.2026 getan hat.
RAUS_PRAEFIX = "_"


def kopieren(www=None):
    """Kopiert web/ nach www/ der Hülle. www: das Ziel, Standard die
    Android-Hülle; die iOS-Hülle gibt ihr eigenes www/ an (30.10.2026)."""
    www = www or WWW
    if not os.path.isdir(os.path.dirname(www)):
        raise SystemExit("Die Hülle fehlt: %s" % os.path.dirname(www))
    ziel_www = www
    shutil.rmtree(ziel_www, ignore_errors=True)
    dateien = 0
    for wurzel, ordner, namen in os.walk(WEB):
        ordner[:] = [o for o in ordner
                     if o not in RAUS_ORDNER and not o.startswith(RAUS_PRAEFIX)]
        ziel = os.path.join(ziel_www, os.path.relpath(wurzel, WEB))
        os.makedirs(ziel, exist_ok=True)
        for n in namen:
            klein = n.lower()
            if (klein in RAUS_DATEIEN or klein.endswith(RAUS_ENDUNGEN)
                    or klein.startswith(RAUS_PRAEFIX)
                    or any(s in klein for s in RAUS_ENTHAELT)):
                continue
            shutil.copy2(os.path.join(wurzel, n), os.path.join(ziel, n))
            dateien += 1
    groesse = sum(os.path.getsize(os.path.join(w, n))
                  for w, _, ns in os.walk(ziel_www) for n in ns)
    print("%d Dateien kopiert, %.1f MB" % (dateien, groesse / 1048576.0))
    for zeile in maskottchen_groessen(os.path.join(ziel_www, "maskottchen")):
        print("   " + zeile)
    return dateien


def _ordner_groesse(ordner):
    return sum(os.path.getsize(os.path.join(w, n)) for w, _, ns in os.walk(ordner) for n in ns)


def maskottchen_groessen(ordner):
    """Wie viel der Drache im Paket wiegt. Seit dem 15.10.2026 ist er aus
    Bildern (teile/ und je Hautfarbe haut/<farbe>/, siehe zmaj_lottie.py und
    haut_einbauen.py); das ist der groesste Brocken nach der Tonspur, darum
    steht es beim Bauen da. Beide Ordner kommen ueber kopieren() mit - sie
    fangen nicht mit "_" an und stehen in keiner Ausschlussliste."""
    if not os.path.isdir(ordner):
        return ["maskottchen/ fehlt"]
    zeilen = ["maskottchen/ %.2f MB, davon teile/ %d KB" % (_ordner_groesse(ordner) / 1048576.0,
                                                          _ordner_groesse(os.path.join(ordner, "teile")) // 1024)]
    haut = os.path.join(ordner, "haut")
    if os.path.isdir(haut):
        farben = sorted(f for f in os.listdir(haut) if os.path.isdir(os.path.join(haut, f)))
        zeilen.append("haut/ %d KB: %s" % (_ordner_groesse(haut) // 1024, ", ".join(
            "%s %d KB" % (f, _ordner_groesse(os.path.join(haut, f)) // 1024) for f in farben)))
    # Seit 16.10.2026 die gemalten Kostueme (zierrat/<stueck>/, siehe GEMALT
    # in zmaj_lottie.py). Auch sie kommen ueber kopieren() mit; die App
    # laedt sie nur, wenn das Stueck getragen wird.
    zierrat = os.path.join(ordner, "zierrat")
    if os.path.isdir(zierrat):
        stuecke = sorted(f for f in os.listdir(zierrat) if os.path.isdir(os.path.join(zierrat, f)))
        zeilen.append("zierrat/ %d KB: %d Stuecke, das groesste %s" % (
            _ordner_groesse(zierrat) // 1024, len(stuecke),
            max(("%s %d KB" % (f, _ordner_groesse(os.path.join(zierrat, f)) // 1024) for f in stuecke),
                key=lambda z: int(z.split()[-2])) if stuecke else "-"))
    return zeilen


# ------------------------------------------------------------ Stimme Emir ---
# Seit dem 06.10.2026 sprechen in der App aus dem Play Store alle Woerter und
# Saetze mit der Stimme Emir (ElevenLabs Voice Library, Modell eleven_v4).
# Die Geschichten g01-g12 behalten die Frauenstimme von Azure.
#
# Diese Aufnahmen duerfen NIE in dieses Repo. web/audio steht ueber
# REUSE.toml unter CC BY-SA und geht von hier in die Releases, die
# Anki-Pakete, die Demo auf GitHub Pages, nach Hugging Face und nach Zenodo.
# ElevenLabs verbietet, seine Ausgabe in einen Datensatz zu geben, mit dem
# sich KI trainieren laesst, und sie unter freieren Bedingungen
# weiterzugeben, als man sie selbst bekommen hat (Prohibited Use Policy,
# Punkt 9 (k), (l), (n)).
#
# Deshalb liegen sie nur in der privaten Huelle unter audio_emir/, und erst
# hier kommen sie ueber die KOPIE in www/audio. web/audio bleibt Azure.
# Fehlt der Ordner - frischer Klon dieses Repos, die Demo, jemand anderes
# baut -, aendert sich nichts.
EMIR = os.path.join(HUELLE, "audio_emir")
# Vier oder fuenf Ziffern (21.11.2026): die K2-Liste und der Ton je
# Bedeutung (ton_bedeutung.py) vergeben w10000 und hoeher. Mit \d{4} galt
# w10059.mp3 als Geschichte: ton_filter() kuerzte die Stille nicht, und
# emir_drueber() trug bei ihr kein "stimme": "emir" ein. ton_pruefen.py hielt
# den Namen sogar fuer falsch und liess kein Paket zu.
EMIR_DATEI = re.compile(r"w\d{4,5}\.mp3")


def _liegt_in(pfad, ordner):
    """Liegt `pfad` in `ordner` (oder ist es selbst)?"""
    pfad, ordner = (os.path.normcase(os.path.realpath(p)) for p in (pfad, ordner))
    try:
        return os.path.commonpath([pfad, ordner]) == ordner
    except ValueError:                      # verschiedene Laufwerke
        return False


TESTWERBUNG_AUS = "const ADMOB_TEST = false;"
TESTWERBUNG_AN = "const ADMOB_TEST = true;"


def testwerbung_einschalten(pfad=None, test_app=False):
    """Schaltet in der KOPIE www/index.html auf Googles Testanzeigen um.

    test_app: fuer die Test-App (Debug-Paket, --nur-abgleich), dort immer,
    auch ohne --testwerbung (1.5, K11) - es aendert nur die Meldung.

    Fuer Pakete, die in den geschlossenen Test gehen. Seit admob_scharf.py
    stehen in web/index.html die echten Kennungen, und ein Tester, der aus
    Hilfsbereitschaft eine echte Anzeige antippt, erzeugt ungueltigen
    Traffic auf dem AdMob-Konto. Mit ADMOB_TEST = true nimmt das Plugin
    Googles Test-Anzeigenbloecke. Die Quelle bleibt unberuehrt; ein Paket
    fuer die Produktion entsteht ohne --testwerbung. Google hat den ersten
    Antrag auf Produktionszugriff am 09.10.2026 abgelehnt, auch weil
    waehrend des Tests kein Update kam - fuer diese Updates ist der
    Schalter da.
    """
    pfad = pfad or os.path.join(WWW, "index.html")
    with io.open(pfad, encoding="utf-8", newline="") as f:
        text = f.read()
    if text.count(TESTWERBUNG_AUS) != 1:
        raise SystemExit("ABBRUCH: '%s' steht nicht genau einmal in %s - "
                         "Testwerbung laesst sich nicht sicher einschalten."
                         % (TESTWERBUNG_AUS, pfad))
    with io.open(pfad, "w", encoding="utf-8", newline="") as f:
        f.write(text.replace(TESTWERBUNG_AUS, TESTWERBUNG_AN))
    if test_app:
        print("\nTESTWERBUNG: ADMOB_TEST = true - die Test-App zeigt nur Googles Testanzeigen.")
        return
    print("\nTESTWERBUNG: ADMOB_TEST = true im Paket. Nur fuer den "
          "geschlossenen Test hochladen, NICHT in die Produktion.")


PACKEN_AUS = "const CLOUD_IMMER_PACKEN = false;"
PACKEN_AN = "const CLOUD_IMMER_PACKEN = true;"


def immer_packen_einschalten(pfad=None):
    """Schaltet in der KOPIE www/index.html CLOUD_IMMER_PACKEN ein.

    Seit 13.11.2026 (Cloud-Sicherung, Weg A) schreibt 1.4 die Sicherung
    erst gepackt, wenn die alte Form nicht mehr unter die Grenze passt - das
    trifft auch mit B2 nur, wer fast alles gelernt hat. Damit der Handytest
    den gepackten Weg trotzdem sieht, gibt es diese Test-App. Die Quelle
    bleibt unberuehrt; Schritt 2 ("immer packen" fuer alle) kommt spaeter
    ueber die Konstante in web/index.html, nicht ueber diesen Schalter.
    """
    pfad = pfad or os.path.join(WWW, "index.html")
    with io.open(pfad, encoding="utf-8", newline="") as f:
        text = f.read()
    if text.count(PACKEN_AUS) != 1:
        raise SystemExit("ABBRUCH: '%s' steht nicht genau einmal in %s." % (PACKEN_AUS, pfad))
    with io.open(pfad, "w", encoding="utf-8", newline="") as f:
        f.write(text.replace(PACKEN_AUS, PACKEN_AN))
    print("\nIMMER PACKEN: Die Cloud-Sicherung wird immer gepackt geschrieben. "
          "Nur fuer den Handytest.")


DAUER_PLATZHALTER = "const DAUER_PRUEFWERT = '__DAUER_PRUEFWERT__';"
DAUER_DATEI = os.path.join(HUELLE, "dauer_pruefwert.txt")


def dauer_einsetzen(pfad=None, datei=None):
    """Setzt in der KOPIE www/index.html den Pruefwert des Dauer-Worts ein.

    Das Wort fuer die versteckte Dauer-Vollversion (fuer das Team) stand
    bis 11.10.2026 im Klartext in web/index.html und damit im oeffentlichen
    Repository. Jetzt steht dort nur ein Platzhalter; der Pruefwert liegt in
    der privaten Huelle (dauer_wort_setzen.py legt ihn an). Fehlt er, bricht
    der Bau ab - sonst kaeme eine App heraus, in der der Schalter still
    nicht mehr geht.
    """
    pfad = pfad or os.path.join(WWW, "index.html")
    datei = datei or DAUER_DATEI
    if not os.path.exists(datei):
        raise SystemExit("ABBRUCH: %s fehlt. Erst dauer_wort_setzen.py in Thonny "
                         "laufen lassen und das Wort festlegen." % datei)
    with io.open(datei, encoding="utf-8") as f:
        wert = f.read().strip()
    if not re.fullmatch(r"[0-9a-f]{64}", wert):
        raise SystemExit("ABBRUCH: %s enthaelt keinen Pruefwert (64 Hex-Zeichen)." % datei)
    with io.open(pfad, encoding="utf-8", newline="") as f:
        text = f.read()
    if text.count(DAUER_PLATZHALTER) != 1:
        raise SystemExit("ABBRUCH: '%s' steht nicht genau einmal in %s."
                         % (DAUER_PLATZHALTER, pfad))
    with io.open(pfad, "w", encoding="utf-8", newline="") as f:
        f.write(text.replace(DAUER_PLATZHALTER,
                             DAUER_PLATZHALTER.replace("__DAUER_PRUEFWERT__", wert)))


# Cloud-Sicherung (19.10.2026), seit v109 Pflicht-Anmeldung (28.10.2026,
# Ajdin am 27.10.: "in v109 soll auch schon server rein kommen").
# Projekt-ID, Web-API-Schluessel und Web-Client-ID von Firebase stehen nie
# im oeffentlichen Repository, sondern in der privaten Huelle
# (cloud_zugang.json, Aufbau in FIREBASE_EINRICHTEN.md), und kommen wie der
# Dauer-Pruefwert nur in die KOPIE www/index.html. Dort schaltet
# cloud_einsetzen() auch CLOUD_AN ein - in der Quelle bleibt es aus, und
# ohne die Datei verhaelt sich die App genau wie vor v109.
CLOUD_PLATZHALTER = {
    "projekt": "const CLOUD_PROJEKT = '__CLOUD_PROJEKT__';",
    "schluessel": "const CLOUD_SCHLUESSEL = '__CLOUD_SCHLUESSEL__';",
    "client": "const CLOUD_CLIENT = '__CLOUD_CLIENT__';",
}
# Dieselben Muster prueft cloudEingerichtet() in der App. client ist die
# Web-Client-ID fuer die Anmeldung mit Google (Authentication -> Google ->
# Web SDK configuration), die ZmajAnmeldung als serverClientId braucht.
CLOUD_MUSTER = {
    "projekt": r"[a-z][a-z0-9-]{4,28}[a-z0-9]",
    "schluessel": r"AIza[0-9A-Za-z_-]{35}",
    "client": r"[0-9]{6,20}-[0-9a-z]{16,40}\.apps\.googleusercontent\.com",
}
# Der Pruefdienst fuers Abo auf beiden Geraeten (2.2, Ordner zmaj-abo-dienst).
# Freiwillig: ohne "abo_dienst" in cloud_zugang.json bleibt der Platzhalter
# stehen, und die App fragt niemanden. Das Muster gilt auch in abo_konto.js.
ABO_DIENST_PLATZHALTER = "const ABO_DIENST = '__ABO_DIENST__';"
ABO_DIENST_MUSTER = r"https://[a-z0-9-]+(?:\.[a-z0-9-]+)+"
CLOUD_SCHALTER_AN = "const CLOUD_AN = true;"
CLOUD_SCHALTER_AUS = "const CLOUD_AN = false;"
CLOUD_DATEI = os.path.join(HUELLE, "cloud_zugang.json")


def cloud_einsetzen(pfad=None, datei=None, pflicht=False):
    """Setzt in der KOPIE www/index.html Projekt-ID, Schluessel und
    Client-ID ein und schaltet dort CLOUD_AN ein.

    Fehlt cloud_zugang.json, bleiben die Platzhalter stehen und CLOUD_AN aus;
    die App findet dann keinen Adapter und verhaelt sich wie vor v109 - kein
    Netz, keine Anmeldung. Das ist der Fall, solange es kein
    Firebase-Projekt gibt. Steht CLOUD_AN aber schon auf true, oder ist
    pflicht gesetzt (Freigabe-Bau, siehe anmeldung_pruefen), bricht der Bau
    ohne Datei ab - sonst kaeme eine App heraus, die still keine Anmeldung
    hat. Die Werte selbst erscheinen in keiner Meldung.
    Gibt zurueck, ob eingesetzt wurde.
    """
    pfad = pfad or os.path.join(WWW, "index.html")
    datei = datei or CLOUD_DATEI
    with io.open(pfad, encoding="utf-8", newline="") as f:
        text = f.read()
    for platzhalter in CLOUD_PLATZHALTER.values():
        if text.count(platzhalter) != 1:
            raise SystemExit("ABBRUCH: '%s' steht nicht genau einmal in %s."
                             % (platzhalter, pfad))
    if not os.path.exists(datei):
        if CLOUD_SCHALTER_AN in text:
            raise SystemExit("ABBRUCH: CLOUD_AN steht auf true, aber %s fehlt "
                             "(siehe FIREBASE_EINRICHTEN.md)." % datei)
        if pflicht:
            raise SystemExit("ABBRUCH: %s fehlt - ohne sie hat die App keine "
                             "Anmeldung (siehe FIREBASE_EINRICHTEN.md). Absichtlich "
                             "ohne: --ohne-anmeldung." % datei)
        print("  Anmeldung: keine cloud_zugang.json - sie bleibt aus.")
        return False
    with io.open(datei, encoding="utf-8") as f:
        try:
            werte = json.load(f)
        except ValueError:
            raise SystemExit("ABBRUCH: %s ist kein gueltiges JSON." % datei)
    for name, muster in CLOUD_MUSTER.items():
        wert = werte.get(name) if isinstance(werte, dict) else None
        if not isinstance(wert, str) or not re.fullmatch(muster, wert):
            raise SystemExit("ABBRUCH: In %s fehlt '%s' oder hat nicht die "
                             "erwartete Form." % (datei, name))
        platzhalter = CLOUD_PLATZHALTER[name]
        text = text.replace(platzhalter, platzhalter.replace("__CLOUD_%s__" % name.upper(), wert))
    abo = werte.get("abo_dienst")
    if abo is not None:
        if not isinstance(abo, str) or not re.fullmatch(ABO_DIENST_MUSTER, abo):
            raise SystemExit("ABBRUCH: 'abo_dienst' in %s ist keine Adresse der Form "
                             "https://name.beispiel.dev (ohne Pfad, ohne / am Ende)." % datei)
        if text.count(ABO_DIENST_PLATZHALTER) != 1:
            raise SystemExit("ABBRUCH: '%s' steht nicht genau einmal in %s."
                             % (ABO_DIENST_PLATZHALTER, pfad))
        text = text.replace(ABO_DIENST_PLATZHALTER, ABO_DIENST_PLATZHALTER.replace("__ABO_DIENST__", abo))
    # Der Schalter. Genau einmal aus (die Quelle) oder schon an (eine Kopie,
    # die jemand von Hand eingeschaltet hat) - alles andere ist kaputt.
    if text.count(CLOUD_SCHALTER_AUS) == 1:
        text = text.replace(CLOUD_SCHALTER_AUS, CLOUD_SCHALTER_AN)
    elif text.count(CLOUD_SCHALTER_AN) != 1:
        raise SystemExit("ABBRUCH: '%s' steht nicht genau einmal in %s."
                         % (CLOUD_SCHALTER_AUS, pfad))
    with io.open(pfad, "w", encoding="utf-8", newline="") as f:
        f.write(text)
    print("  Anmeldung: Projekt, Schluessel und Client-ID eingesetzt, CLOUD_AN an.")
    print("  Abo-Pruefdienst: %s." % ("eingesetzt" if abo else "keine Adresse, bleibt aus"))
    return True


def anmeldung_pruefen(schalter, datei=None):
    """Ein Freigabe-Bau (--aab) braucht seit v109 die Anmeldung.

    Ganz am Anfang von main(), damit ohne cloud_zugang.json nichts kopiert
    oder hochgezaehlt wird. --ohne-anmeldung laesst es absichtlich zu.
    28.10.2026.
    """
    if "--aab" not in schalter or "--ohne-anmeldung" in schalter:
        return
    datei = datei or CLOUD_DATEI
    if not os.path.exists(datei):
        raise SystemExit("ABBRUCH: --aab ohne %s - die App haette keine Anmeldung. "
                         "Erst das Firebase-Projekt einrichten (FIREBASE_EINRICHTEN.md) "
                         "oder absichtlich ohne: --ohne-anmeldung. Nichts gebaut." % datei)


# Tonspur im Paket als Opus statt MP3 (12.10.2026). Die 2.332 MP3s mit
# 48 kbit/s machten 17,5 von 25,3 MB des AAB aus; Opus mit 24 kbit/s klingt
# bei Sprache mindestens gleich gut und ist halb so gross (seit 1.5 20 kbit/s,
# siehe TON_BITRATE). Nur die Kopie in
# www/audio wird umgewandelt - web/audio bleibt MP3 fuer Web-Demo,
# Datensatz und Anki. Der Zwischenspeicher in der Huelle haelt jede
# umgewandelte Datei unter dem Hash ihrer MP3, damit nicht jeder Bau alle
# Dateien neu durch ffmpeg schickt.
FFMPEG = os.path.join(os.path.dirname(HUELLE), "werkzeuge", "ffmpeg", "bin", "ffmpeg.exe")
TON_ZWISCHENSPEICHER = os.path.join(HUELLE, ".ton_opus")
# 20 statt 24 kbit/s seit 1.5 (Optimierung Punkt 8, zusammen mit TON_ENDE).
# Blinde Hoerprobe am 20.11.2026, 14 Woerter und Saetze (Enden auf ć, č, š,
# j, l, lj, eine Frage, lange Saetze): Ajdin "beide hoeren sich auf dem
# laptop gleich an", dann mit Bluetooth-Kopfhoerern "hab es mit bluthoth
# getestet passt". Die Bitrate allein spart 15,9 % (50 Emir-Aufnahmen).
# Sie gilt fuer alles, was nach Opus geht, auch fuer die Geschichten. Deren
# Wortzeiten "w" verschiebt das nicht: Pre-Skip 312 Samples wie bei 24k,
# Laenge und Versatz auf das Sample gleich, nachgemessen an allen 32 am
# 21.11.2026. iOS (AAC) hat seine eigene Bitrate in TON_CODECS.
# Die Bitrate steckt im Schluessel des Zwischenspeichers (ton_schluessel()),
# der naechste Bau wandelt also einmal alles neu um.
TON_BITRATE = "20k"
# iPhone und iPad (30.10.2026, iOS_Plan.md Entscheidung 5): AAC-LC als .m4a,
# mono, 32 kbit/s. Ogg/Opus spielt WebKit erst ab iOS 18.4, und zu
# decodeAudioData mit Opus ist dort ein Fehler offen - genau darueber laufen
# die Woerter. AAC spielt jedes iPhone. Android bleibt bei Opus.
# Je Codec: Endung, Bitrate und die ffmpeg-Schalter. Der Zwischenspeicher
# fuer AAC liegt in der iOS-Huelle (.ton_aac), siehe ios_bauen().
TON_CODECS = {
    "opus": {"endung": ".ogg", "bitrate": TON_BITRATE,
             "ffmpeg": ["-c:a", "libopus", "-vbr", "on", "-application", "audio"]},
    "aac": {"endung": ".m4a", "bitrate": "32k",
            "ffmpeg": ["-c:a", "aac", "-movflags", "+faststart"]},
}


def ffmpeg_finden():
    """ffmpeg je nach Rechner (30.10.2026): ZMAJ_FFMPEG, dann der Ordner
    werkzeuge neben den Projekten (ffmpeg.exe unter Windows, ffmpeg
    sonst), dann der Suchpfad. None, wenn es keins gibt - dann bleibt die
    Tonspur MP3 (ton_verkleinern)."""
    if os.environ.get("ZMAJ_FFMPEG"):
        return os.environ["ZMAJ_FFMPEG"]
    if os.path.isfile(FFMPEG):
        return FFMPEG
    neben = os.path.join(os.path.dirname(FFMPEG), "ffmpeg")
    if os.path.isfile(neben):
        return neben
    return shutil.which("ffmpeg")

# Stille am Anfang kuerzen (22.10.2026). Ajdin: "der sprecher sagt viel zu
# spaet die woerter oder saetze die muessen frueher kommen man wartet zu
# lange bis er anfaengt". Gemessen lagen vor dem ersten Laut einer
# Emir-Aufnahme im Median 188 ms Stille (bis 270 ms): 36 ms bringt
# ElevenLabs mit, 150 ms setzt emir_lauf.py mit adelay davor. Die
# Azure-Aufnahmen haben rund 240 ms. Das wartet man bei jedem Wort ab,
# auch beim Antippen.
# silenceremove nimmt nur die Stille VOR dem ersten Laut (start_periods=1)
# und laesst davon 30 ms stehen (start_silence): Vorlauf fuer Handys und
# Bluetooth-Kopfhoerer, die den Anfang der Ausgabe verschlucken. Als Laut
# zaehlt schon, was in einem 1-ms-Fenster ueber -65 dB ausschlaegt (Spitze,
# nicht Mittel) - also auch der leise Hauch, mit dem ein h oder f beginnt.
# Erst stand hier -55 dB; das nahm bei 13 der 2.399 Emir-Aufnahmen etwas
# zwischen -65 und -55 dB mit, bei "hoću" 32 ms vom Anhauchen. Mit -65 dB
# geht in keiner Aufnahme etwas ueber -65 dB verloren, und gespart werden
# trotzdem im Median 151 ms (mit -55 dB: 155 ms). Nachgemessen am
# 22.10.2026 an allen Aufnahmen, Quelle gegen Ergebnis.
# Die Azure-Aufnahmen rauschen vor dem Wort bei -60 bis -66 dB. Dort greift
# die Kante also oft schon am Rauschen, und es wird weniger gekuerzt (im
# Median 112 ms) - lieber das als ein Stueck vom Laut. Das betrifft im
# Paket nur die zwei Goran-Woerter ohne Emir und wer ohne audio_emir baut.
# Das Ende kuerzt seit 1.5 TON_ENDE, aber nur auf Android (siehe dort).
# Nur Woerter und Saetze (w####.mp3, wie EMIR_DATEI). Die Geschichten
# nicht: ihre Wortzeiten "w" in index.json zaehlen ab Dateianfang, das
# Mitlesen liefe sonst um den geschnittenen Betrag hinterher.
# web/audio bleibt, wie es ist (Web-Demo, Datensatz, Anki) - gekuerzt wird
# nur beim Umwandeln der Kopie. Der Filter steckt im Schluessel des
# Zwischenspeichers (ton_schluessel()): sonst kaemen aus .ton_opus die
# alten, ungekuerzten Dateien, und eine Aenderung am Filter wandelt neu um.
TON_ANFANG = ("silenceremove=start_periods=1:start_threshold=-65dB:start_silence=0.03"
              ":detection=peak:window=0.001")

# Stille am Ende kuerzen (1.5, Optimierung Punkt 8, zusammen mit TON_BITRATE
# 20k). Nach dem letzten Laut lagen bei Emir im Median 0,59 s Stille: der
# Nachlauf vom 06.10.2026 (emir_lauf.py, apad=pad_dur=0.5). Er kam damals
# gegen abgeschnittene Wortenden hinein, die eigentliche Ursache war aber
# der Punkt hinter dem Wort. In der App haengt am Ende des Tons nichts
# (onended in ton.js und ton_abspielen.js), und der Hoeren-Knopf ist bei
# Woertern nie gesperrt (aufgaben.js: stilleBitte(); speak(w.bs)) - der
# Gewinn ist allein die Groesse (Pruefung 21.11.2026; bis dahin stand hier
# "0,4 s frueher wieder frei"). Darum dieselbe vorsichtige Regel wie vorn,
# nur rueckwaerts: was in 1 ms ueber -65 dB ausschlaegt (Spitze), zaehlt
# als Laut, und danach bleiben 150 ms Stille stehen.
# Freigabe nach der blinden Hoerprobe vom 20.11.2026, auch mit Bluetooth
# (Ajdin: "hab es mit bluthoth getestet passt"), siehe TON_BITRATE.
# Nachgemessen am 21.11.2026 an 50 Emir-Aufnahmen, Quelle gegen Ergebnis:
# gekuerzt im Median 0,44 s (0,35 bis 0,51), der lauteste weggeschnittene
# Wert hat -90 dBFS, und das Wortende ist auch nach Opus auf die
# Millisekunde dasselbe (silencedetect -50 dB, 20k mit und ohne TON_ENDE).
# silenceremove setzt rueckwaerts an der Kante zur stehengelassenen Stille
# 1 bis 2 Samples direkt hinter dem letzten Laut um (eine 0 und den
# letzten Wert doppelt), gemessen bis -49,9 dBFS (w2928, Pruefung
# 21.11.2026; vorher stand hier "alle leiser als -57 dBFS"). TON_ANFANG
# macht an seiner Kante dasselbe, seit dem 22.10.2026 in der App; hoerbar
# ist das nicht. Die Stimme davor bleibt samplegleich. Die Dateien werden
# mit Bitrate zusammen 24 % kleiner.
# iOS nicht: AAC wird damit nur 1,2 % kleiner (Pruefung 20.11.2026), und
# ton_filter() laesst dort alles wie vor 1.5, auch den Schluessel in .ton_aac.
TON_ENDE = ("areverse,silenceremove=start_periods=1:start_threshold=-65dB:start_silence=0.15"
            ":detection=peak:window=0.001,areverse")


def ton_filter(name, codec="opus"):
    """Der ffmpeg-Filter fuer diese Datei: fuer Woerter und Saetze auf
    Android (Opus) TON_ANFANG und TON_ENDE, auf iOS (AAC) nur TON_ANFANG,
    None fuer die Geschichten."""
    if not EMIR_DATEI.fullmatch(name):
        return None
    return TON_ANFANG + "," + TON_ENDE if codec == "opus" else TON_ANFANG


def ton_schluessel(inhalt_hash, name, codec="opus"):
    """Name im Zwischenspeicher: Inhalt und Bitrate, bei gekuerzten Dateien
    dazu ein Kennzeichen des Filters ("-a" und 8 Zeichen seines Hashes).
    Seit 30.10.2026 auch der Codec - aber nur, wenn es nicht Opus ist: so
    behalten die Opus-Dateien in .ton_opus ihre Namen, und kein Android-Bau
    wandelt deshalb alles neu um."""
    import hashlib
    s = inhalt_hash[:32] + "-" + (TON_BITRATE if codec == "opus" else
                                  TON_CODECS[codec]["bitrate"] + "-" + codec)
    f = ton_filter(name, codec)
    if f:
        s += "-a" + hashlib.sha256(f.encode("ascii")).hexdigest()[:8]
    return s


def ton_index_umschreiben(index, endung=".ogg"):
    """Ersetzt in index.json jede Endung .mp3 durch endung (.ogg fuer
    Android, .m4a fuer iOS). Gibt die Zahl zurueck."""
    n = 0
    for e in index.get("toene", []):
        d = e.get("datei", "")
        if d.lower().endswith(".mp3"):
            e["datei"] = d[:-4] + endung
            n += 1
    return n


def ton_verkleinern(audio=None, ffmpeg=None, zwischen=None, codec="opus"):
    """Wandelt www/audio/*.mp3 in Ogg/Opus um und passt index.json an.

    codec="aac" (30.10.2026, iOS): AAC-LC als .m4a, siehe TON_CODECS. Neu
    umgewandelt wird nur, was im Zwischenspeicher fehlt - der Schluessel ist
    der Inhalt der MP3 (sha256), nicht ihr Datum: eine neue Aufnahme unter
    altem Namen wird neu umgewandelt, ein blosses Kopieren nicht.

    Ohne ffmpeg bleibt die Tonspur MP3 (mit Hinweis) - die App spielt beides.
    Gibt (vorher, nachher) in Bytes zurueck.
    """
    import hashlib
    from concurrent.futures import ThreadPoolExecutor
    art = TON_CODECS[codec]
    endung = art["endung"]
    audio = audio or os.path.join(WWW, "audio")
    ffmpeg = ffmpeg or ffmpeg_finden() or FFMPEG
    zwischen = zwischen or TON_ZWISCHENSPEICHER
    if _liegt_in(audio, WEB):
        raise SystemExit("\nABBRUCH: %s liegt in web/. Umgewandelt wird nur die Kopie." % audio)
    if not ffmpeg or not os.path.isfile(ffmpeg):
        print("\nHINWEIS: ffmpeg fehlt (%s) - die Tonspur bleibt MP3." % ffmpeg)
        return (0, 0)
    os.makedirs(zwischen, exist_ok=True)
    mp3s = sorted(n for n in os.listdir(audio) if n.lower().endswith(".mp3"))

    # Erst alle Schluessel, dann jeden Inhalt genau einmal umwandeln: zwei
    # byte-gleiche MP3s schrieben sonst gleichzeitig in dieselbe Datei
    # (Review 12.10.2026; heute gibt es keine, aber eine doppelt
    # vergebene Aufnahme reicht).
    schluessel = {}
    for name in mp3s:
        with open(os.path.join(audio, name), "rb") as f:
            schluessel[name] = ton_schluessel(hashlib.sha256(f.read()).hexdigest(), name, codec)
    quelle_je_schluessel = {}
    for name in mp3s:
        quelle_je_schluessel.setdefault(schluessel[name], name)

    def umwandeln(paar):
        s, name = paar
        fertig = os.path.join(zwischen, s + endung)
        if os.path.isfile(fertig) and os.path.getsize(fertig) > 0:
            return
        tmp = fertig + ".tmp" + endung
        # Gleicher Schluessel heisst gleicher Filter (er steckt im
        # Schluessel), also genuegt der Name der ersten Quelle.
        f = ton_filter(name, codec)
        r = subprocess.run([ffmpeg, "-hide_banner", "-loglevel", "error", "-y",
                            "-i", os.path.join(audio, name)]
                           + (["-af", f] if f else [])
                           + ["-ac", "1"] + art["ffmpeg"] + ["-b:a", art["bitrate"], tmp],
                           capture_output=True)
        if r.returncode != 0 or not os.path.isfile(tmp) or os.path.getsize(tmp) == 0:
            raise RuntimeError("%s: %s" % (name, r.stderr.decode("utf-8", "replace")[-300:]))
        os.replace(tmp, fertig)

    print("\nTonspur nach %s (%d Dateien, %s, %d davon mit gekuerzter Stille am %s) ..."
          % ("Opus" if codec == "opus" else codec.upper(), len(mp3s), art["bitrate"],
             sum(1 for n in mp3s if ton_filter(n, codec)),
             "Anfang und Ende" if codec == "opus" else "Anfang"))
    try:
        with ThreadPoolExecutor(max_workers=max(2, (os.cpu_count() or 4))) as pool:
            list(pool.map(umwandeln, sorted(quelle_je_schluessel.items())))
        groessen = []
        for name in mp3s:
            quelle = os.path.join(audio, name)
            ziel = os.path.join(audio, name[:-4] + endung)
            shutil.copyfile(os.path.join(zwischen, schluessel[name] + endung), ziel)
            groessen.append((os.path.getsize(quelle), os.path.getsize(ziel)))
            os.remove(quelle)
    except (RuntimeError, OSError) as e:
        raise SystemExit("ABBRUCH: Umwandlung der Tonspur gescheitert: %s" % e)
    index_pfad = os.path.join(audio, "index.json")
    index = json.load(io.open(index_pfad, encoding="utf-8"))
    umgeschrieben = ton_index_umschreiben(index, endung)
    fehlen = [e["datei"] for e in index.get("toene", [])
              if not os.path.isfile(os.path.join(audio, e["datei"]))]
    if fehlen:
        raise SystemExit("ABBRUCH: %d Toene fehlen nach der Umwandlung, z. B. %s"
                         % (len(fehlen), ", ".join(fehlen[:5])))
    io.open(index_pfad, "w", encoding="utf-8").write(
        json.dumps(index, ensure_ascii=False, indent=1))
    vorher = sum(g[0] for g in groessen)
    nachher = sum(g[1] for g in groessen)
    print("   %d Eintraege umgeschrieben, %.1f MB -> %.1f MB"
          % (umgeschrieben, vorher / 1e6, nachher / 1e6))
    return (vorher, nachher)


def emir_drueber(www=None, emir=None):
    """Legt die Emir-Aufnahmen ueber die kopierte Tonspur in www/audio.

    www und emir: Standard die Android-Huelle; die iOS-Huelle gibt ihre
    eigenen an (30.10.2026), audio_emir/ liegt dort genauso im Repo.

    Getauscht wird nur, was gleich heisst und in index.json steht - eine
    Datei ohne Eintrag spielte die App nie ab. In der KOPIE von index.json
    steht danach bei diesen Eintraegen "stimme": "emir". Die App selbst
    liest das Feld nicht (sie nimmt nur key und datei); es steht dort fuer
    den, der das Paket aufmacht und wissen will, welche Stimme drin ist.

    Dazu kommen seit dem 23.10.2026 die Woerter aus ton_nur_emir.json,
    die es NUR von Emir gibt: Eintrag und Datei, siehe unten.

    Gibt die Zahl der getauschten Dateien zurueck.
    """
    import ton_bauen
    emir_ort = emir or EMIR
    if not os.path.isdir(emir_ort):
        print("\nKein audio_emir/ in der Huelle - die Tonspur bleibt Azure.")
        if ton_bauen.nur_emir():
            print("   Ohne Ton bleiben %d Texte aus ton_nur_emir.json - die gibt es nur von Emir."
                  % len(ton_bauen.nur_emir()))
        return 0
    audio = os.path.join(www or WWW, "audio")
    # Nie ins oeffentliche web/ schreiben - auch dann nicht, wenn ZMAJ_HUELLE
    # aus Versehen auf dieses Projekt zeigt. Dann lieber gar kein Paket.
    if _liegt_in(audio, WEB):
        raise SystemExit("\nABBRUCH: %s liegt in web/. Emir darf nie dorthin." % audio)
    from ton_pruefen import MINDEST         # dieselbe Grenze fuer "stumm"
    index_pfad = os.path.join(audio, "index.json")
    index = json.load(io.open(index_pfad, encoding="utf-8"))
    eintraege = {e["datei"]: e for e in index.get("toene", [])}

    # Woerter, die es NUR von Emir gibt (ton_nur_emir.json, 23.10.2026): in
    # web/audio stehen weder ihr Eintrag noch ihre Datei - die Web-Demo bleibt
    # fuer sie stumm, statt eine fehlende Datei zu laden. Hier kommen beide
    # dazu, der Eintrag in die KOPIE von index.json, die Datei aus audio_emir/.
    # Die Schleife darunter zaehlt sie dann mit und setzt "stimme": "emir".
    # Fehlt eine Datei oder ist ihre Nummer schon vergeben, lieber kein Paket
    # als ein stummes Wort oder eines mit fremdem Ton. ton_pruefen.py (in
    # pruefen()) hat beides schon geprueft; das hier ist die zweite Wache.
    nur_von_emir = 0
    for e in sorted(ton_bauen.nur_emir().values(), key=lambda e: e["datei"]):
        quelle = os.path.join(emir_ort, e["datei"])
        if e["datei"] in eintraege:
            raise SystemExit("\nABBRUCH: %s steht in index.json (%s) und in ton_nur_emir.json (%s)."
                             % (e["datei"], eintraege[e["datei"]].get("text"), e["text"]))
        if not os.path.isfile(quelle) or os.path.getsize(quelle) < MINDEST:
            raise SystemExit("\nABBRUCH: Emir-Aufnahme fehlt oder ist stumm: %s (%s)"
                             % (quelle, e["text"]))
        shutil.copyfile(quelle, os.path.join(audio, e["datei"]))
        eintrag = {"key": e["key"], "datei": e["datei"], "text": e["text"]}
        index["toene"].append(eintrag)
        eintraege[e["datei"]] = eintrag
        nur_von_emir += 1

    getauscht, fremd, stumm = 0, [], []
    for name in sorted(os.listdir(emir_ort)):
        if not EMIR_DATEI.fullmatch(name):
            continue                        # LIESMICH.txt und was sonst dort liegt
        quelle = os.path.join(emir_ort, name)
        if name not in eintraege or not os.path.isfile(os.path.join(audio, name)):
            fremd.append(name)
            continue
        if os.path.getsize(quelle) < MINDEST:
            stumm.append(name)
            continue
        shutil.copyfile(quelle, os.path.join(audio, name))
        eintraege[name]["stimme"] = "emir"
        getauscht += 1
    io.open(index_pfad, "w", encoding="utf-8").write(
        json.dumps(index, ensure_ascii=False, indent=1))

    def liste(namen):
        return ", ".join(namen[:10]) + (" ..." if len(namen) > 10 else "")

    azure = sorted(d for d, e in eintraege.items()
                   if EMIR_DATEI.fullmatch(d) and e.get("stimme") != "emir")
    geschichten = sum(1 for d in eintraege if not EMIR_DATEI.fullmatch(d))
    print("\nStimme Emir: %d Aufnahmen aus audio_emir/ ueber www/audio gelegt."
          % getauscht)
    if nur_von_emir:
        print("   davon nur von Emir, neu im Index (ton_nur_emir.json): %d" % nur_von_emir)
    print("   Geschichten bleiben bei Azure: %d" % geschichten)
    if azure:
        print("   Woerter ohne Emir, bleiben Azure: %d  (%s)" % (len(azure), liste(azure)))
    if fremd:
        print("   WARNUNG: steht in keinem Index, nicht kopiert: %s" % liste(fremd))
    if stumm:
        print("   WARNUNG: kleiner als %d Byte, nicht kopiert: %s" % (MINDEST, liste(stumm)))
    if not getauscht:
        print("   WARNUNG: audio_emir/ ist da, aber nichts passte - das Paket spricht Azure.")
    return getauscht


# ------------------------------------------------- Aufraeumen im Bau (1.5) ---
# Optimierung Punkt 5 (Ajdin am 20.11.2026: "und räum auf"). Beides nur in der
# KOPIE www/, web/ bleibt, wie es ist (Web-Demo, Datensatz, Tests).
#
# Die drei Standbilder des Drachen zeigt die App nur, wenn lottie fehlt
# (zmaj() in drache.js). Als PNG wogen sie 0,5 MB, und PNG liegt im APK
# ungepackt. Als WebP mit denselben Schaltern wie alle anderen Drachenbilder
# (WEBP in haut_einbauen.py) sind es 0,14 MB. zmaj() nimmt je Bild erst
# .webp, dann .png - welche Datei es gibt, sagt die Liste "maskottchen" in
# inhalt/<sprache>.json, darum wird sie hier mit umgeschrieben.
STANDBILDER = ("zmaj-frei", "zmaj-jubel", "zmaj-traurig")
STANDBILD_WEBP = ["-pix_fmt", "bgra", "-c:v", "libwebp", "-lossless", "0", "-quality", "90",
                  "-compression_level", "6", "-preset", "drawing"]


def standbilder_als_webp(www=None, ffmpeg=None):
    """Macht in www/maskottchen aus zmaj-frei/-jubel/-traurig.png je eine
    .webp, nimmt die PNG heraus und traegt die neuen Namen in die Liste
    "maskottchen" jeder www/inhalt/*.json ein. Ohne ffmpeg (oder ohne libwebp
    darin) bleiben alle drei PNG, mit Hinweis - die App zeigt beides, und ein
    halb umgestellter Satz kommt so nie heraus. Gibt die Zahl der Bilder
    zurueck."""
    www = www or WWW
    if _liegt_in(www, WEB):
        raise SystemExit("\nABBRUCH: %s liegt in web/. Umgewandelt wird nur die Kopie." % www)
    ordner = os.path.join(www, "maskottchen")
    pngs = [n for n in STANDBILDER if os.path.isfile(os.path.join(ordner, n + ".png"))]
    if not pngs:
        return 0
    ffmpeg = ffmpeg or ffmpeg_finden()
    if not ffmpeg or not os.path.isfile(ffmpeg):
        print("\nHINWEIS: ffmpeg fehlt (%s) - die Standbilder bleiben PNG." % ffmpeg)
        return 0
    # Erst alle in .tmp.webp; getauscht wird erst, wenn alle gut sind.
    fertig = []
    for n in pngs:
        quelle, tmp = os.path.join(ordner, n + ".png"), os.path.join(ordner, n + ".tmp.webp")
        fertig.append(tmp)
        r = subprocess.run([ffmpeg, "-hide_banner", "-loglevel", "error", "-y", "-i", quelle]
                           + STANDBILD_WEBP + [tmp], capture_output=True)
        kopf = b""
        if os.path.isfile(tmp):
            with open(tmp, "rb") as f:
                kopf = f.read(12)
        if r.returncode != 0 or kopf[:4] != b"RIFF" or kopf[8:12] != b"WEBP":
            for d in fertig:
                if os.path.isfile(d):
                    os.remove(d)
            print("\nWARNUNG: %s.png liess sich nicht nach WebP umwandeln - die Standbilder "
                  "bleiben PNG. %s" % (n, r.stderr.decode("utf-8", "replace")[-300:].strip()))
            return 0
    vorher = nachher = 0
    for n, tmp in zip(pngs, fertig):
        quelle, ziel = os.path.join(ordner, n + ".png"), os.path.join(ordner, n + ".webp")
        os.replace(tmp, ziel)
        vorher += os.path.getsize(quelle)
        nachher += os.path.getsize(ziel)
        os.remove(quelle)
    namen = {n + ".png": n + ".webp" for n in pngs}
    for pfad in sorted(glob.glob(os.path.join(www, "inhalt", "*.json"))):
        with io.open(pfad, encoding="utf-8") as f:
            daten = json.load(f)
        if not (isinstance(daten, dict) and isinstance(daten.get("maskottchen"), list)):
            continue                        # liste.json
        daten["maskottchen"] = [namen.get(d, d) for d in daten["maskottchen"]]
        with io.open(pfad, "w", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(daten, ensure_ascii=False, separators=(",", ":")))
    print("\nStandbilder des Drachen als WebP: %d, %d KB -> %d KB"
          % (len(pngs), vorher // 1024, nachher // 1024))
    return len(pngs)


# audio/index.json: Die App liest je Eintrag nur key, datei und w (ladeAudio()
# in inhalt.js). "text" und "stimme" sind fuer Menschen und fuer den Bau -
# emir_drueber() setzt "stimme" und zaehlt danach damit, ios_zahnarzt_entfernen()
# und ton_verkleinern() lesen key und datei. Darum ist das Verschlanken der
# LETZTE Schritt an www/, kurz vor capacitor(). Auf iOS bleibt "stimme": das
# Pruefskript der iOS-Huelle (ios/store_helfer.py) zaehlt damit die
# Emir-Aufnahmen im fertigen Paket.
TON_FELDER = ("key", "datei", "w")
TON_FELDER_IOS = TON_FELDER + ("stimme",)


def ton_index_verschlanken(audio=None, felder=TON_FELDER):
    """Laesst in www/audio/index.json je Eintrag nur `felder` stehen und
    schreibt die Datei ohne Einrueckung. Alles ausserhalb von "toene"
    (version) bleibt. Gibt (vorher, nachher) in Bytes zurueck."""
    audio = audio or os.path.join(WWW, "audio")
    if _liegt_in(audio, WEB):
        raise SystemExit("\nABBRUCH: %s liegt in web/. Verschlankt wird nur die Kopie." % audio)
    pfad = os.path.join(audio, "index.json")
    if not os.path.isfile(pfad):
        return (0, 0)
    vorher = os.path.getsize(pfad)
    with io.open(pfad, encoding="utf-8") as f:
        index = json.load(f)
    toene = index.get("toene", [])
    kaputt = [e for e in toene if not (isinstance(e, dict) and e.get("key") and e.get("datei"))]
    if kaputt:
        raise SystemExit("ABBRUCH: %d Eintraege in %s ohne key oder datei, z. B. %r"
                         % (len(kaputt), pfad, kaputt[0]))
    index["toene"] = [{k: e[k] for k in felder if k in e} for e in toene]
    with io.open(pfad, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(index, ensure_ascii=False, separators=(",", ":")))
    nachher = os.path.getsize(pfad)
    print("\naudio/index.json verschlankt (%s): %d KB -> %d KB"
          % (", ".join(felder), vorher // 1024, nachher // 1024))
    return (vorher, nachher)


# Aus diesen Dateien baut inhalt_bauen.py die JSON-Dateien für das Handy.
# Ändert sich eine davon, sind die JSON-Dateien veraltet.
# inhalt.py, varianten.py und ton_bedeutung.* seit dem 21.11.2026: die
# Prüfung von Ton je Bedeutung fand, dass eine geänderte ton_bedeutung.json
# hier nicht auffiel. Das Handy hätte die alten Töne gespielt, am PC (frisch
# gelesen) wäre alles richtig gewesen - derselbe Fall wie am 26.09.2026.
def kommentare_entfernen(www=None):
    """Nimmt die Kommentare aus der Kopie, siehe ohne_kommentare.py. Der
    letzte Schritt an www/: alles davor sucht seine Stellen im vollen Text.
    24.12.2026"""
    www = www or WWW
    if _liegt_in(www, WEB) or _liegt_in(WEB, www):
        raise SystemExit("ABBRUCH: %s ist web/ - dort bleiben die Kommentare." % www)
    return ohne_kommentare.ordner_ohne(www)


INHALT_QUELLEN = ["sprachen.py", "vokabeln.py", "geschichten.py",
                  "grammatik.py", "uebersetzungen.py", "zahnarzt.py",
                  "inhalt.py", "varianten.py", "beispielsaetze.py", "ton_bedeutung.py", "ton_bedeutung.json"]
TON_VERALTET = "Ton je Bedeutung (ton_bedeutung.json)"


def inhalt_aktuell():
    """Sind web/inhalt/*.json neuer als die Python-Dateien, aus denen sie kommen?

    Am 26.09.2026 stand in den Einstellungen wörtlich „set.sicherung_suchen"
    statt des Satzes. Ursache: sicherung_richten.py hatte sprachen.py geändert,
    aber niemand hatte inhalt_bauen.py laufen lassen. Das Handy liest die
    Texte ausschließlich aus web/inhalt/<sprache>.json, nie aus sprachen.py.
    Am PC fällt das nie auf, weil der Server die Python-Dateien frisch liest.
    """
    ordner = os.path.join(HIER, "web", "inhalt")
    if not os.path.isdir(ordner):
        return ["web/inhalt fehlt ganz"]
    gebaut = [os.path.join(ordner, d) for d in os.listdir(ordner)
              if d.endswith(".json")]
    if not gebaut:
        return ["in web/inhalt liegt keine JSON-Datei"]
    juengste = min(os.path.getmtime(d) for d in gebaut)
    veraltet = []
    for quelle in INHALT_QUELLEN:
        pfad = os.path.join(HIER, quelle)
        if os.path.exists(pfad) and os.path.getmtime(pfad) > juengste:
            veraltet.append(quelle)
    # Die Liste der Drachen-Dateien steht ebenfalls in web/inhalt
    # ("maskottchen"). Die App laedt einen Hautsatz haut/<farbe>/ nur, wenn
    # er dort steht - kommt einer per haut_einbauen.py dazu und niemand baut
    # den Inhalt neu, bliebe die Farbe am Handy stillschweigend die alte
    # (Bild-Drache, 15.10.2026).
    # Ton je Bedeutung (21.11.2026): nicht nur nach der Uhrzeit, auch nach
    # dem Inhalt. Fehlen "ton" und "satzwort_ton" (gebaut vor dem 21.11.)
    # oder passen sie nicht zur Tabelle, ist der Inhalt veraltet, auch wenn
    # die Datei neuer ist - etwa nach einem Wechsel des Zweigs. Eine Datei
    # reicht: der Ton ist in jeder Sprache gleich.
    import inhalt
    import ton_bedeutung
    tabelle = ton_bedeutung.lade(os.path.join(HIER, "ton_bedeutung.json"))
    maske = ton = False
    for d in sorted(gebaut):
        with io.open(d, encoding="utf-8") as f:
            stand = json.load(f)
        if not isinstance(stand, dict):
            continue
        if not maske and "maskottchen" in stand:
            maske = True
            if stand["maskottchen"] != inhalt.maskottchen_bilder():
                veraltet.append("web/maskottchen")
        if not ton and "kategorien" in stand:
            ton = True
            if not ton_bedeutung.stimmt(stand, tabelle) and "ton_bedeutung.json" not in veraltet:
                veraltet.append(TON_VERALTET)
        if maske and ton:
            break
    return veraltet


def pruefen():
    """Kein halbes Paket ausliefern: Tonspur vollständig, Texte aktuell."""
    sys.path.insert(0, HIER)
    import ton_pruefen
    if ton_pruefen.main() != 0:
        raise SystemExit("\nABBRUCH: Die Tonspur ist unvollständig. Nichts kopiert.")

    veraltet = inhalt_aktuell()
    if veraltet:
        print("\nABBRUCH: web/inhalt ist älter als %s." % ", ".join(veraltet))
        print("Das Handy würde die alten Texte anzeigen, am PC sähe alles richtig aus.")
        print("\nErst das hier laufen lassen, dann noch einmal bauen:")
        print('    "%s" inhalt_bauen.py' % sys.executable)
        raise SystemExit(1)

    import texte_pruefen
    if texte_pruefen.main() != 0:
        raise SystemExit("\nABBRUCH: Es fehlen Texte. Nichts kopiert.")


# Die von AGP 9 abgelehnte Zeile. Sie steckt noch in zwei Plugins, die aus
# der Gemeinschaft kommen; die offiziellen @capacitor/... haben sie laengst
# umgestellt. Stand 18.09.2026 gibt es dort keine neuere Fassung - admob ist
# bei 8.1.0, speech-recognition bei 7.0.1, beide die jeweils neuesten.
PROGUARD_ALT = "getDefaultProguardFile('proguard-android.txt')"
PROGUARD_NEU = "getDefaultProguardFile('proguard-android-optimize.txt')"


def plugins_flicken():
    """Macht die Capacitor-Plugins vertraeglich mit dem Gradle-Plugin 9.

    AGP 9 nimmt `proguard-android.txt` nicht mehr an, weil darin
    `-dontoptimize` steht. Wer die Zeile noch benutzt, laesst den ganzen Bau
    scheitern - und zwar beim Auswerten des Plugins, also bevor irgendetwas
    anderes passiert. Das eigene app/build.gradle ist umgestellt, aber zwei
    Plugins liegen in node_modules und werden von jedem `npm install`
    ueberschrieben. Deshalb wird hier bei jedem Bau nachgesehen.

    Sobald die beiden Projekte nachgezogen haben, findet diese Funktion
    nichts mehr und kann weg.
    """
    import glob
    muster = [os.path.join(HUELLE, "node_modules", "*", "android", "build.gradle"),
              os.path.join(HUELLE, "node_modules", "*", "*", "android", "build.gradle")]
    geflickt = []
    for m in muster:
        for pfad in glob.glob(m):
            t = io.open(pfad, encoding="utf-8", newline="").read()
            if PROGUARD_ALT not in t:
                continue
            io.open(pfad, "w", encoding="utf-8", newline="").write(
                t.replace(PROGUARD_ALT, PROGUARD_NEU))
            geflickt.append(os.path.relpath(pfad, HUELLE))
    if geflickt:
        print("\nFuer das Gradle-Plugin 9 geflickt:")
        for g in geflickt:
            print("   " + g)
    return geflickt


def capacitor(plattform="android", huelle=None):
    print("\nCapacitor abgleichen (%s) ..." % plattform)
    e = subprocess.run("npx cap sync %s" % plattform, cwd=huelle or HUELLE, shell=True)
    if e.returncode != 0:
        raise SystemExit("Capacitor meldet einen Fehler – siehe oben.")


JAVA_ORTE = [
    r"C:\Program Files\Android\Android Studio\jbr",
    r"C:\Program Files\Android\Android Studio\jre",
    r"C:\Program Files\Java",
]


def java_finden():
    """Sucht ein Java für Gradle.

    Gradle bringt keins mit und findet von sich aus keins: JAVA_HOME ist auf
    diesem Rechner nicht gesetzt, und `java` steht nicht im Pfad. Android
    Studio bringt aber eins mit, und genau das ist auch das richtige – es
    passt zur Android-Werkzeugkette.
    """
    if os.environ.get("JAVA_HOME") and os.path.isfile(
            os.path.join(os.environ["JAVA_HOME"], "bin", "java.exe")):
        return os.environ["JAVA_HOME"]
    for ort in JAVA_ORTE:
        if os.path.isfile(os.path.join(ort, "bin", "java.exe")):
            return ort
        if os.path.isdir(ort):                      # Program Files\Java: Unterordner
            for name in sorted(os.listdir(ort), reverse=True):
                tief = os.path.join(ort, name)
                if os.path.isfile(os.path.join(tief, "bin", "java.exe")):
                    return tief
    return None


def gradle(ziel, was):
    """Ruft Gradle auf und gibt zurück, ob es geklappt hat."""
    heim = java_finden()
    if not heim:
        print("\nKein Java gefunden. Gradle braucht eins – normalerweise das")
        print("von Android Studio unter:")
        print("   " + JAVA_ORTE[0])
        print("Ohne das geht der Bau nur in Android Studio selbst.")
        return None
    umgebung = dict(os.environ, JAVA_HOME=heim)
    print("\n%s ...   (Java: %s)" % (was, heim))
    # Der Pfad MUSS in Anfuehrungszeichen stehen. Er enthaelt ein
    # Leerzeichen ("App Zeugs"), und ohne sie bricht cmd.exe ihn dort
    # auseinander und sucht ein Programm namens ...\Desktop\App.
    # Am 26.09.2026 genau daran gescheitert: Gradle meldete einen Fehler,
    # ohne eine einzige Zeile auszugeben.
    e = subprocess.run('"%s" %s' % (os.path.join(ANDROID, "gradlew.bat"), ziel),
                       cwd=ANDROID, shell=True, env=umgebung)
    if e.returncode != 0:
        raise SystemExit("Gradle meldet einen Fehler – siehe oben.")
    return True


def zeigen(pfad, was):
    if os.path.isfile(pfad):
        print("\n%s: %s" % (was, pfad))
        print("   %.1f MB" % (os.path.getsize(pfad) / 1048576.0))
    else:
        print("\n%s wurde nicht gefunden: %s" % (was, pfad))


def debug_apk():
    if gradle("assembleDebug", "Debug-Paket bauen"):
        zeigen(os.path.join(ANDROID, "app", "build", "outputs", "apk",
                            "debug", "app-debug.apk"), "APK fürs Handy")


def freigabe_aab():
    """Baut das signierte Paket für Google Play.

    Gibt zurück, ob das Paket entstanden ist. Seit 30.10.2026 hängt daran,
    ob main() danach versionName anhebt: ohne Java (gradle() gibt None) oder
    ohne AAB am Ende bleibt die Nummer stehen."""
    if not os.path.isfile(SIGNATUR):
        print("\nEs fehlt die Datei mit den Zugangsdaten zum Schlüssel:")
        print("   " + SIGNATUR)
        print("Ohne sie wäre das Paket unsigniert, und Play nimmt es nicht an.")
        print("Vorlage: keystore.properties.beispiel im selben Ordner.")
        raise SystemExit(1)
    if gradle("bundleRelease", "Signiertes Paket für Play bauen"):
        aab = os.path.join(ANDROID, "app", "build", "outputs", "bundle",
                           "release", "app-release.aab")
        zeigen(aab, "AAB für Play")
        print("\nHochladen in der Play Console unter Release > Testen oder Produktion.")
        print("Google signiert beim Hochladen noch einmal selbst (Play App Signing);")
        print("dein Schlüssel ist der Upload-Schlüssel.")
        return os.path.isfile(aab)
    return False


# ------------------------------------------------------- Pflicht-Updates ---
# Seit dem 10.10.2026 holt die App Updates selbst ueber Google Play (Plugin
# ZmajUpdate in der Huelle). Normal kommen sie SANFT: Google fragt, laedt im
# Hintergrund, man lernt weiter. PFLICHT - die App geht erst nach dem Update
# weiter - ist ein Update, wenn Google die Prioritaet 4 oder 5 meldet ODER
# sein versionCode ein Vielfaches von 100 ist. Die Prioritaet laesst sich nur
# ueber die Play Developer API setzen, nicht in der Play Console; die Nummer
# setzt dieses Skript mit --pflicht. Pflicht nur bei schweren
# Sicherheitsluecken oder schweren Fehlern (Ajdin, 10.10.2026).
#
# Daraus folgt die andere Haelfte der Regel: Ein NORMALER Bau darf nie auf
# einem Vielfachen von 100 landen. Weil jeder Bau hochzaehlt, kaeme der
# Zaehler sonst alle hundert Bauten von allein dort an, und ein ganz
# gewoehnliches Update waere fuer alle Pflicht.
PFLICHT_SCHRITT = 100
# Der hoechste versionCode, den Google Play annimmt.
HOECHSTE_VERSIONSNUMMER = 2100000000
SCHALTER = ("--aab", "--testwerbung", "--pflicht", "--nur-abgleich", "--ohne-anmeldung",
            "--immer-packen", "--ios", "--ci", "--vorfuehrung")
# Nur mit --ios: die iOS-Huelle an einem anderen Ort, --huelle=PFAD. 30.10.2026
HUELLE_SCHALTER = "--huelle="
# Was mit --ios nicht zusammengeht: das sind Schalter fuer Google Play.
# --immer-packen (13.11.2026) gehoert zur Android-Test-App: ios_bauen()
# schaltet CLOUD_IMMER_PACKEN nicht ein, mit --ios ginge er still unter.
NUR_ANDROID = ("--aab", "--pflicht", "--nur-abgleich", "--ohne-anmeldung", "--immer-packen")


def schalter_lesen(argv):
    """Gibt die Schalter als Menge zurück und bricht bei einem unbekannten ab.

    Bis zum 10.10.2026 ging ein vertippter Schalter stillschweigend unter.
    Bei --pflicht wäre das gefährlich: Aus "--plicht" würde ein sanftes
    Update, obwohl eine schwere Lücke sofort geschlossen werden soll. Dann
    lieber gar kein Paket.
    """
    unbekannt = [a for a in argv if a not in SCHALTER
                 and not (a.startswith(HUELLE_SCHALTER) and len(a) > len(HUELLE_SCHALTER))]
    if unbekannt:
        raise SystemExit("ABBRUCH: unbekannter Schalter %s - erlaubt sind %s %sPFAD. "
                         "Nichts gebaut." % (", ".join(unbekannt), " ".join(SCHALTER), HUELLE_SCHALTER))
    schalter = set(argv)
    if "--ios" in schalter:
        falsch = sorted(schalter & set(NUR_ANDROID))
        if falsch:
            raise SystemExit("ABBRUCH: %s gilt nur fuer Google Play, nicht mit --ios. "
                             "Nichts gebaut." % ", ".join(falsch))
    elif "--ci" in schalter or any(a.startswith(HUELLE_SCHALTER) for a in schalter):
        raise SystemExit("ABBRUCH: --ci und %sPFAD gibt es nur mit --ios. Nichts gebaut."
                         % HUELLE_SCHALTER)
    # Die Vorfuehrung oeffnet Schirme von selbst und setzt Platzhalter fuer
    # Firebase ein - nur im Pruefbau der Cloud, nie in einem Bau fuer den
    # Store (30.10.2026, siehe vorfuehrung_einsetzen()).
    if "--vorfuehrung" in schalter and not {"--ios", "--ci"} <= schalter:
        raise SystemExit("ABBRUCH: --vorfuehrung gibt es nur mit --ios --ci (Cloud-Pruefbau). "
                         "Nichts gebaut.")
    if "--pflicht" in schalter and "--nur-abgleich" in schalter:
        raise SystemExit("ABBRUCH: --pflicht setzt den versionCode, --nur-abgleich "
                         "zählt ihn nicht hoch. Zusammen gäbe das kein Pflicht-Update.")
    if "--immer-packen" in schalter and "--aab" in schalter:
        raise SystemExit("ABBRUCH: --immer-packen ist nur fuer die Test-App. Fuer den "
                         "Store kommt \"immer packen\" ueber CLOUD_IMMER_PACKEN in web/index.html.")
    return schalter


def naechste_versionsnummer(aktuell, pflicht=False):
    """Der versionCode nach `aktuell`, nach der Regel oben.

    Normal: eins weiter, aber nie ein Vielfaches von 100 - dann noch eins
    (99 -> 101). Pflicht: das nächste Vielfache von 100, das größer ist als
    `aktuell`, auch wenn `aktuell` selbst schon eins ist (100 -> 200), denn
    Play nimmt jede Nummer nur einmal.

    Ohne Datei, damit die Regel für sich getestet ist (tests/test_huelle.py).
    """
    if isinstance(aktuell, bool) or not isinstance(aktuell, int) or aktuell < 0:
        raise ValueError("versionCode muss eine ganze Zahl ab 0 sein, nicht %r" % (aktuell,))
    if pflicht:
        neu = (aktuell // PFLICHT_SCHRITT + 1) * PFLICHT_SCHRITT
    else:
        neu = aktuell + 1
        if neu % PFLICHT_SCHRITT == 0:
            neu += 1
    if neu > HOECHSTE_VERSIONSNUMMER:
        raise ValueError("versionCode %d liegt über Googles Grenze %d"
                         % (neu, HOECHSTE_VERSIONSNUMMER))
    return neu


def pflicht_melden(nummer):
    """Unübersehbar - beim Hochzählen und noch einmal ganz am Ende."""
    print("\n" + "!" * 64)
    print("  PFLICHT-UPDATE: versionCode %d" % nummer)
    print("  Wer es aus Google Play bekommt, kann die App erst nach dem")
    print("  Update weiter benutzen. Nur bei schweren Sicherheitslücken")
    print("  oder schweren Fehlern hochladen.")
    print("!" * 64)


def versionsnummer_hochzaehlen(pflicht=False, pfad=None):
    """Zählt versionCode in app/build.gradle hoch, nach naechste_versionsnummer().

    Google Play nimmt jede Nummer nur EINMAL an – auch eine, die zu einem
    zurückgezogenen Paket gehörte. Wer das vergisst, merkt es erst beim
    Hochladen, und dann ist die Fassung schon gebaut.

    Hochgezählt wird bei jedem Bau, nicht nur vor dem Hochladen. Das lässt
    die Zahl schnell wachsen, aber das ist egal: Play verlangt nur, dass sie
    steigt, und bis 2.100.000.000 ist Platz. versionName bleibt von Hand –
    das ist die Nummer, die der Nutzer sieht. (So bis 30.10.2026; seitdem
    hebt versionsname_anheben() sie nach jedem fertigen Store-Bau an.)

    Mit pflicht=True (--pflicht) springt die Nummer auf das nächste
    Vielfache von 100 – daran erkennt die App das Pflicht-Update. Fehlt dann
    build.gradle oder der versionCode darin, bricht der Bau ab: Ein Paket,
    das man für Pflicht hält und das keins ist, wäre schlimmer als gar
    keins. 10.10.2026.

    Gibt die neue Nummer zurück, None wenn nichts geändert wurde. `pfad` ist
    für die Tests, sonst die build.gradle der Hülle.
    """
    pfad = pfad or BUILD_GRADLE
    if not os.path.isfile(pfad):
        if pflicht:
            raise SystemExit("ABBRUCH: build.gradle nicht gefunden (%s) - ohne "
                             "versionCode gibt es kein Pflicht-Update." % pfad)
        print("  build.gradle nicht gefunden – versionCode bleibt, wie er ist.")
        return None
    text = io.open(pfad, encoding="utf-8", newline="").read()
    treffer = re.search(r"(versionCode\s+)(\d+)", text)
    if not treffer:
        if pflicht:
            raise SystemExit("ABBRUCH: Kein versionCode in %s - ohne ihn gibt es "
                             "kein Pflicht-Update." % pfad)
        print("  Kein versionCode in build.gradle gefunden.")
        return None
    alt = int(treffer.group(2))
    try:
        neu = naechste_versionsnummer(alt, pflicht)
    except ValueError as fehler:
        raise SystemExit("ABBRUCH: %s" % fehler)
    text = text[:treffer.start()] + treffer.group(1) + str(neu) + text[treffer.end():]
    io.open(pfad, "w", encoding="utf-8", newline="").write(text)
    name = re.search(r'versionName\s+"([^"]+)"', text)
    # Bis 30.10.2026 stand hinter versionName "die bleibt von Hand". Jetzt
    # steigt sie nach dem Store-Bau, das meldet versionsname_anheben().
    print("  versionCode %d -> %d   (versionName %s)"
          % (alt, neu, name.group(1) if name else "?"))
    if pflicht:
        pflicht_melden(neu)
    elif neu != alt + 1:
        print("  %d übersprungen: Vielfache von %d sind Pflicht-Updates."
              % (alt + 1, PFLICHT_SCHRITT))
    return neu


# ---------------------------------------------------------- Versionsname ---
# Ajdin am 30.10.2026: "ja mach so". Bis v108 stand "1.0" fest in sprachen.py
# (app.fuss und app.ueber_kurz, alle acht Sprachen), und im Play Store stand
# ebenfalls 1.0 - hochgezaehlt wurde nur der versionCode, den niemand sieht.
# Seitdem gilt:
#   - Jede Store-Version zaehlt die Nebenzahl hoch: v109 = 1.1, dann 1.2,
#     1.3 ... Nach 1.9 kommt 1.10, gerechnet wird mit ganzen Zahlen, nicht
#     mit Dezimalen. Grosse neue Teile (etwa Kyrillisch) springen von Hand
#     auf 2.0.
#   - Die Nummer steht nur an EINER Stelle: versionName in app/build.gradle
#     der Huelle. Sie ist immer die NAECHSTE Store-Version.
#   - version_einsetzen() schreibt sie bei jedem Bau in die KOPIE
#     www/index.html (APP_VERSION). Debug-Paket und --nur-abgleich (daraus
#     baut gradlew assembleDebug die Test-App) bekommen "-test" dazu, wie
#     versionNameSuffix im debug-Block von build.gradle. Die App zeigt den
#     Wert ueber {version} in app.fuss und app.ueber_kurz, siehe t().
#   - Erst NACH einem fertigen --aab hebt versionsname_anheben() die
#     Nebenzahl fuer den naechsten Zyklus an. Debug-Bau, --nur-abgleich und
#     ein abgebrochener Bau lassen sie stehen. Wird fuer denselben Upload
#     zweimal gebaut, ist danach eine Nummer uebersprungen - das ist erlaubt.
#   - Hat versionName eine andere Form, bricht main() ab, bevor irgendetwas
#     geschrieben ist: versionsname_lesen() steht dort ganz vorn.
VERSIONSNAME_FORM = re.compile(r"([1-9][0-9]*)\.(0|[1-9][0-9]*)")
VERSIONSNAME_ZEILE = re.compile(r'(\bversionName\s+")([^"\r\n]*)(")')
TEST_ENDUNG = "-test"
# Die Zeile in web/index.html, die version_einsetzen() in der Kopie
# ueberschreibt. Ganz am Zeilenanfang, damit ein Kommentar sie nicht trifft.
APP_VERSION_ZEILE = re.compile(r"^const APP_VERSION = '[^'\r\n]*';", re.M)


def naechster_versionsname(name):
    """Der versionName nach `name`: die Nebenzahl eins weiter, als ganze
    Zahl (1.1 -> 1.2, 1.9 -> 1.10, 2.0 -> 2.1).

    Ohne Datei, damit die Regel für sich getestet ist (tests/test_version.py).
    """
    treffer = VERSIONSNAME_FORM.fullmatch(name) if isinstance(name, str) else None
    if not treffer:
        raise ValueError("versionName %r hat nicht die Form Hauptzahl.Nebenzahl (z. B. 1.1)"
                         % (name,))
    return "%s.%d" % (treffer.group(1), int(treffer.group(2)) + 1)


def _versionsname_finden(text, pfad):
    """Die eine versionName-Zeile in build.gradle. Bricht ab, ohne etwas zu
    schreiben, wenn sie fehlt, doppelt dasteht oder eine andere Form hat
    ("1.1.0", "v1.1", "1.1-test", "1.01" ...)."""
    treffer = list(VERSIONSNAME_ZEILE.finditer(text))
    if len(treffer) != 1:
        raise SystemExit('ABBRUCH: versionName "..." steht %d-mal in %s statt einmal. '
                         "Nichts geschrieben." % (len(treffer), pfad))
    if not VERSIONSNAME_FORM.fullmatch(treffer[0].group(2)):
        raise SystemExit('ABBRUCH: versionName "%s" in %s hat nicht die Form '
                         "Hauptzahl.Nebenzahl (z. B. 1.1). Nichts geschrieben."
                         % (treffer[0].group(2), pfad))
    return treffer[0]


def versionsname_lesen(pfad=None):
    """Liest versionName aus build.gradle der Hülle, z. B. "1.1".

    Ganz vorn in main(), gleich nach den Schaltern: Fehlt die Datei oder hat
    die Nummer eine andere Form, bricht der Bau ab, bevor www/ kopiert oder
    der versionCode hochgezählt ist. 30.10.2026.
    """
    pfad = pfad or BUILD_GRADLE
    if not os.path.isfile(pfad):
        raise SystemExit("ABBRUCH: build.gradle nicht gefunden (%s) - ohne versionName "
                         "weiss die App nicht, welche Version sie ist. Nichts geschrieben."
                         % pfad)
    with io.open(pfad, encoding="utf-8", newline="") as f:
        return _versionsname_finden(f.read(), pfad).group(2)


def version_einsetzen(name, test=False, pfad=None):
    """Setzt in der KOPIE www/index.html APP_VERSION auf `name`, mit
    test=True (Debug-Paket, --nur-abgleich) auf `name` + "-test".

    Gleiches Muster wie cloud_einsetzen(): die Zeile muss genau einmal
    dastehen, sonst bricht der Bau ab - eine App, die still den
    Rückfallwert aus der Quelle zeigt, fiele niemandem auf. Nach web/
    schreibt sie nie. Gibt den eingesetzten Wert zurück. 30.10.2026.
    """
    pfad = pfad or os.path.join(WWW, "index.html")
    if not isinstance(name, str) or not VERSIONSNAME_FORM.fullmatch(name):
        raise SystemExit("ABBRUCH: versionName %r hat nicht die Form Hauptzahl.Nebenzahl."
                         % (name,))
    if _liegt_in(pfad, WEB):
        raise SystemExit("ABBRUCH: %s liegt in web/. Die Version kommt nur in die Kopie." % pfad)
    with io.open(pfad, encoding="utf-8", newline="") as f:
        text = f.read()
    anzahl = len(APP_VERSION_ZEILE.findall(text))
    if anzahl != 1:
        raise SystemExit("ABBRUCH: \"const APP_VERSION = '...';\" steht %d-mal in %s "
                         "statt einmal." % (anzahl, pfad))
    wert = name + (TEST_ENDUNG if test else "")
    text = APP_VERSION_ZEILE.sub(lambda _: "const APP_VERSION = '%s';" % wert, text, count=1)
    with io.open(pfad, "w", encoding="utf-8", newline="") as f:
        f.write(text)
    print("  Version in der App: %s" % wert)
    return wert


def versionsname_anheben(pfad=None):
    """Hebt versionName in build.gradle um eine Nebenzahl an (1.1 -> 1.2).

    Nur nach einem fertigen Store-Bau (--aab), siehe main(): Das Paket trägt
    die alte Nummer, build.gradle danach schon die nächste. Nur die Nummer
    ändert sich, Zeilenenden (CRLF) und alles andere bleiben. Gibt
    (alt, neu) zurück. 30.10.2026.
    """
    pfad = pfad or BUILD_GRADLE
    if not os.path.isfile(pfad):
        raise SystemExit("ABBRUCH: build.gradle nicht gefunden (%s) - versionName "
                         "nicht angehoben." % pfad)
    with io.open(pfad, encoding="utf-8", newline="") as f:
        text = f.read()
    treffer = _versionsname_finden(text, pfad)
    alt = treffer.group(2)
    neu = naechster_versionsname(alt)
    text = text[:treffer.start(2)] + neu + text[treffer.end(2):]
    with io.open(pfad, "w", encoding="utf-8", newline="") as f:
        f.write(text)
    print("\nversionName %s -> %s   (dieses Paket ist %s, %s ist die nächste Store-Version)"
          % (alt, neu, alt, neu))
    return alt, neu


# ------------------------------------------------------------------- iOS ---
# iPhone und iPad (30.10.2026, iOS_Plan.md 3.7, Entscheidungen von Ajdin vom
# 30.10.2026). Dieselbe Seite in einer zweiten Huelle: Zweig "ios" des
# privaten Repos zmaj-huelle, hier als eigener Arbeitsordner neben diesem
# Projekt. Kompiliert wird in der Cloud (GitHub Actions, macOS) - auf diesem
# Rechner gibt es kein Xcode. Was ios_bauen() anders macht als der
# Android-Bau:
#   - www/ und der AAC-Zwischenspeicher (.ton_aac) liegen in der iOS-Huelle.
#   - KEIN Dauer-Pruefwert: den versteckten Schalter gibt es auf iOS nicht
#     (Richtlinie 2.5.19 und 3.1.1). Steht in der Kopie schon ein Wert statt
#     des Platzhalters, bricht der Bau ab (dauer_platzhalter_pruefen).
#   - Die AdMob-Bloecke und die Apple-ID der App kommen aus
#     ios/App/ios_zugang.xcconfig der Huelle (nicht im Repo, Vorlage
#     ios_zugang.BEISPIEL.xcconfig) - wie cloud_zugang.json nur in die Kopie.
#     Fehlt die Datei, bleiben Googles Test-Bloecke und kein App-Store-Link.
#   - Firebase (cloud_zugang.json) wie bei Android; die Datei darf in der
#     iOS-Huelle liegen oder in der Android-Huelle.
#   - Kein Gradle, kein versionCode, keine Plugins zu flicken; am Ende
#     npx cap sync ios.
#   - Der versteckte Teil Beim Zahnarzt kommt nicht mit (Richtlinie 2.5.19),
#     siehe ios_zahnarzt_entfernen(), 06.11.2026.
#   - --ci (Cloud-Bau): nichts Geheimes und nichts Privates - kein Emir, kein
#     Firebase (CLOUD_AN bleibt aus), keine AdMob-IDs; ohne ffmpeg bleibt der
#     Ton MP3. cap sync macht dort der Ablauf selbst, nach npm ci.
# www/ teilt sich die iOS-Huelle mit niemandem; die Android-Huelle hat ihre
# eigene Kopie. Nacheinander bauen ist trotzdem besser: beide lesen web/.
IOS_HUELLE_NAME = "zmaj-huelle-ios"
IOS_ZUGANG = os.path.join("ios", "App", "ios_zugang.xcconfig")
IOS_PBXPROJ = os.path.join("ios", "App", "App.xcodeproj", "project.pbxproj")
# Die Zeilen in web/index.html, die ios_zugang_einsetzen() in der Kopie
# tauscht. Genau so, mit Googles iOS-Test-Bloecken.
IOS_ADMOB_ZEILEN = {
    "ZMAJ_ADMOB_INTERSTITIAL": "  interstitial: 'ca-app-pub-3940256099942544/4411468910',",
    "ZMAJ_ADMOB_BELOHNT": "  belohnt:      'ca-app-pub-3940256099942544/1712485313',",
}
IOS_APPLE_ID_ZEILE = "const APPLE_APP_ID = '__APPLE_ID__';"
IOS_MUSTER = {
    "ZMAJ_ADMOB_INTERSTITIAL": r"ca-app-pub-[0-9]{16}/[0-9]{10}",
    "ZMAJ_ADMOB_BELOHNT": r"ca-app-pub-[0-9]{16}/[0-9]{10}",
    "ZMAJ_APPLE_APP_ID": r"[0-9]{6,12}",
}


def ios_huelle(schalter):
    """Der Ordner der iOS-Huelle: --huelle=PFAD, sonst ZMAJ_HUELLE_IOS, sonst
    ../zmaj-huelle-ios neben diesem Projekt."""
    for a in schalter:
        if a.startswith(HUELLE_SCHALTER):
            return os.path.abspath(a[len(HUELLE_SCHALTER):])
    if os.environ.get("ZMAJ_HUELLE_IOS"):
        return os.path.abspath(os.environ["ZMAJ_HUELLE_IOS"])
    return os.path.join(os.path.dirname(HIER), IOS_HUELLE_NAME)


def xcconfig_lesen(pfad):
    """Die Werte aus einer xcconfig-Datei als dict. "//" beginnt einen
    Kommentar, #include-Zeilen zaehlen nicht. Fehlt die Datei: {}."""
    werte = {}
    if not os.path.isfile(pfad):
        return werte
    with io.open(pfad, encoding="utf-8") as f:
        for zeile in f:
            zeile = zeile.split("//", 1)[0].strip()
            if not zeile or zeile.startswith("#") or "=" not in zeile:
                continue
            name, wert = (x.strip() for x in zeile.split("=", 1))
            if re.fullmatch(r"[A-Z_][A-Z0-9_]*", name):
                werte[name] = wert
    return werte


def dauer_platzhalter_pruefen(pfad):
    """Der iOS-Bau setzt keinen Dauer-Pruefwert ein. Steht in der Kopie
    nicht genau einmal der Platzhalter, bricht er ab - dann haette jemand
    einen echten Wert in web/ geschrieben, und der versteckte Schalter waere
    auf dem iPhone scharf."""
    with io.open(pfad, encoding="utf-8", newline="") as f:
        text = f.read()
    if text.count(DAUER_PLATZHALTER) != 1:
        raise SystemExit("ABBRUCH: In %s steht nicht genau einmal '%s' - der iOS-Bau "
                         "nimmt keinen Dauer-Pruefwert mit." % (pfad, DAUER_PLATZHALTER))


def ios_zugang_einsetzen(pfad, zugang):
    """Setzt in der KOPIE www/index.html die AdMob-Bloecke fuer iOS und die
    Apple-ID der App ein, soweit ios_zugang.xcconfig sie hat. Was fehlt,
    bleibt, wie es ist (Googles Test-Bloecke, kein App-Store-Link). Ein Wert
    in falscher Form bricht ab, ohne etwas zu schreiben. Die Werte selbst
    erscheinen in keiner Meldung. Gibt die Namen der eingesetzten Werte
    zurueck."""
    if _liegt_in(pfad, WEB):
        raise SystemExit("ABBRUCH: %s liegt in web/. Eingesetzt wird nur in die Kopie." % pfad)
    werte = xcconfig_lesen(zugang)
    with io.open(pfad, encoding="utf-8", newline="") as f:
        text = f.read()
    zeilen = dict(IOS_ADMOB_ZEILEN, ZMAJ_APPLE_APP_ID=IOS_APPLE_ID_ZEILE)
    for name, zeile in zeilen.items():
        if text.count(zeile) != 1:
            raise SystemExit("ABBRUCH: '%s' steht nicht genau einmal in %s." % (zeile.strip(), pfad))
    gesetzt = []
    for name, zeile in zeilen.items():
        wert = werte.get(name, "")
        if not wert:
            continue
        if not re.fullmatch(IOS_MUSTER[name], wert):
            raise SystemExit("ABBRUCH: %s in %s hat nicht die erwartete Form." % (name, zugang))
        if name == "ZMAJ_APPLE_APP_ID":
            neu = zeile.replace("__APPLE_ID__", wert)
        else:
            neu = re.sub(r"'ca-app-pub-[^']*'", "'%s'" % wert, zeile)
        text = text.replace(zeile, neu)
        gesetzt.append(name)
    if ("ZMAJ_ADMOB_INTERSTITIAL" in gesetzt) != ("ZMAJ_ADMOB_BELOHNT" in gesetzt):
        raise SystemExit("ABBRUCH: In %s steht nur einer der beiden Anzeigenbloecke." % zugang)
    if werte.get("ZMAJ_ADMOB_INTERSTITIAL") and \
            werte.get("ZMAJ_ADMOB_INTERSTITIAL") == werte.get("ZMAJ_ADMOB_BELOHNT"):
        raise SystemExit("ABBRUCH: Beide Anzeigenbloecke in %s sind gleich." % zugang)
    with io.open(pfad, "w", encoding="utf-8", newline="") as f:
        f.write(text)
    print("  iOS-Werte: %s" % (", ".join(gesetzt) if gesetzt else
                               "keine ios_zugang.xcconfig-Werte - Test-Anzeigen, kein App-Store-Link"))
    return gesetzt


def ios_version_lesen(huelle):
    """MARKETING_VERSION aus project.pbxproj der iOS-Huelle (die Nummer, die
    man im App Store sieht), oder None. Steht sie verschieden in Debug und
    Release, bricht der Bau ab."""
    pfad = os.path.join(huelle, IOS_PBXPROJ)
    if not os.path.isfile(pfad):
        return None
    with io.open(pfad, encoding="utf-8") as f:
        werte = set(re.findall(r"MARKETING_VERSION = ([^;\s]+);", f.read()))
    if len(werte) > 1:
        raise SystemExit("ABBRUCH: MARKETING_VERSION steht verschieden in %s: %s"
                         % (pfad, ", ".join(sorted(werte))))
    wert = werte.pop() if werte else None
    return wert if wert and VERSIONSNAME_FORM.fullmatch(wert) else None


def zwischen_ausblenden(ordner):
    """Legt in den AAC-Zwischenspeicher eine .gitignore mit "*": Git sieht
    den Ordner dann gar nicht, auch nicht mit "git add -A". Die .gitignore
    der Huelle kennt bisher nur .ton_opus, und dort aendert dieser Bau
    nichts. Soll der Zwischenspeicher spaeter ins private Repo (iOS_Plan.md
    3.7, damit der Cloud-Bau ohne ffmpeg AAC hat), wird diese Datei
    geloescht. 30.10.2026"""
    os.makedirs(ordner, exist_ok=True)
    pfad = os.path.join(ordner, ".gitignore")
    if not os.path.exists(pfad):
        with io.open(pfad, "w", encoding="utf-8", newline="\n") as f:
            f.write("# Zwischenspeicher von app_bauen.py --ios, wird neu erzeugt\n*\n")


# Die Vorfuehrung (30.10.2026, Stufe A8): Im Cloud-Bau kann niemand tippen,
# also oeffnet die Seite Startseite, Lektion, Einstellungen, Kaufkasten und
# Anmeldung selbst nacheinander, und ios-pruefung.yml der Huelle macht die
# Bildschirmfotos. Was sie tut und was daran nicht echt ist, steht oben in
# vorfuehrung_ios.js. Hier nur: die Datei neben die KOPIE legen, sie als
# erstes Skript einhaengen und fuer Firebase Platzhalter einsetzen - in der
# Form der echten Werte, damit die Anmeldeseite (CLOUD_AN) aussieht wie im
# Store-Bau, aber erfunden. Der Schluessel wird zusammengesetzt, damit kein
# Text im Repository aussieht wie ein Google-Schluessel (wie in den Tests).
VORFUEHRUNG_QUELLE = os.path.join(HIER, "vorfuehrung_ios.js")
VORFUEHRUNG_DATEI = "vorfuehrung.js"
VORFUEHRUNG_ANKER = '<script src="lottie.min.js"></script>'
VORFUEHRUNG_CLOUD = {
    "projekt": "zmaj-vorfuehrung",
    "schluessel": "AIza" + "Probe" * 7,
    # Auch die Client-ID in Stuecken (tests/test_cloud.py sucht nach der Form).
    "client": "000000000000" + "-vorfuehrungnurimcilauf" + ".apps." + "googleusercontent.com",
}


def vorfuehrung_einsetzen(www):
    """Nur fuer --ios --ci --vorfuehrung: vorfuehrung_ios.js als
    www/vorfuehrung.js, davor eingehaengt in www/index.html, und die
    Firebase-Platzhalter mit CLOUD_AN an. Bricht ab, ohne zu schreiben, wenn
    ein Anker nicht genau einmal da ist."""
    index = os.path.join(www, "index.html")
    if _liegt_in(index, WEB):
        raise SystemExit("ABBRUCH: %s liegt in web/. Die Vorfuehrung kommt nur in die Kopie." % index)
    with io.open(index, encoding="utf-8", newline="") as f:
        text = f.read()
    if text.count(VORFUEHRUNG_ANKER) != 1:
        raise SystemExit("ABBRUCH: '%s' steht nicht genau einmal in %s." % (VORFUEHRUNG_ANKER, index))
    for name, platzhalter in CLOUD_PLATZHALTER.items():
        if text.count(platzhalter) != 1:
            raise SystemExit("ABBRUCH: '%s' steht nicht genau einmal in %s." % (platzhalter, index))
        wert = VORFUEHRUNG_CLOUD[name]
        assert re.fullmatch(CLOUD_MUSTER[name], wert), name
        text = text.replace(platzhalter, platzhalter.replace("__CLOUD_%s__" % name.upper(), wert))
    if text.count(CLOUD_SCHALTER_AUS) != 1:
        raise SystemExit("ABBRUCH: '%s' steht nicht genau einmal in %s." % (CLOUD_SCHALTER_AUS, index))
    text = text.replace(CLOUD_SCHALTER_AUS, CLOUD_SCHALTER_AN)
    text = text.replace(VORFUEHRUNG_ANKER,
                        '<script src="%s"></script>\n%s' % (VORFUEHRUNG_DATEI, VORFUEHRUNG_ANKER))
    shutil.copyfile(VORFUEHRUNG_QUELLE, os.path.join(www, VORFUEHRUNG_DATEI))
    with io.open(index, "w", encoding="utf-8", newline="") as f:
        f.write(text)
    print("  Vorfuehrung: %s eingehaengt, Firebase-Platzhalter (erfunden), CLOUD_AN an."
          % VORFUEHRUNG_DATEI)


def keine_vorfuehrung(www):
    """Der Gegencheck fuer jeden Bau ausser --vorfuehrung: weder die Datei
    noch ein Verweis darauf. Sonst oeffnete die App im Store Schirme von
    selbst und haette erfundene Firebase-Werte."""
    with io.open(os.path.join(www, "index.html"), encoding="utf-8", newline="") as f:
        text = f.read()
    if VORFUEHRUNG_DATEI in text or os.path.exists(os.path.join(www, VORFUEHRUNG_DATEI)) \
            or VORFUEHRUNG_CLOUD["projekt"] in text:
        raise SystemExit("ABBRUCH: Die Vorfuehrung (%s) steckt in %s - die gehoert nur in den "
                         "Cloud-Pruefbau." % (VORFUEHRUNG_DATEI, www))


def ios_zahnarzt_entfernen(www):
    """Nimmt den versteckten Teil Beim Zahnarzt aus der KOPIE www/ (06.11.2026).

    Auf iPhone und iPad ist er aus (ladeDaten() in web/index.html). Apple
    verbietet auch schlafende Funktionen im Paket ("hidden, dormant, or
    undocumented", Richtlinie 2.5.19), also kommt sein Inhalt gar nicht erst
    mit: kein Feld "zahnarzt" in www/inhalt/*.json und keine Aufnahme, die nur
    er braucht. Spricht der Lernpfad denselben Text, bleibt die Aufnahme
    (ton_bauen.sammle ohne den Teil). Vor ton_verkleinern(), sonst wuerde
    umsonst umgewandelt. Gibt (Inhaltsdateien, Aufnahmen) zurueck."""
    import glob
    import ton_bauen
    if _liegt_in(www, WEB):
        raise SystemExit("ABBRUCH: %s liegt in web/. Entfernt wird nur in der Kopie." % www)
    inhalte = 0
    for pfad in sorted(glob.glob(os.path.join(www, "inhalt", "*.json"))):
        with io.open(pfad, encoding="utf-8") as f:
            daten = json.load(f)
        if isinstance(daten, dict) and daten.pop("zahnarzt", None) is not None:
            with io.open(pfad, "w", encoding="utf-8", newline="\n") as f:
                json.dump(daten, f, ensure_ascii=False, separators=(",", ":"))
            inhalte += 1
    aufnahmen = 0
    index_pfad = os.path.join(www, "audio", "index.json")
    if os.path.isfile(index_pfad):
        with io.open(index_pfad, encoding="utf-8") as f:
            index = json.load(f)
        nur_er = ({p["key"] for p in ton_bauen.sammle()}
                  - {p["key"] for p in ton_bauen.sammle(mit_zahnarzt=False)})
        bleiben = []
        for e in index.get("toene", []):
            if e.get("key") not in nur_er:
                bleiben.append(e)
                continue
            datei = os.path.join(www, "audio", e["datei"])
            if os.path.isfile(datei):
                os.remove(datei)
            aufnahmen += 1
        if aufnahmen:
            index["toene"] = bleiben
            with io.open(index_pfad, "w", encoding="utf-8", newline="\n") as f:
                f.write(json.dumps(index, ensure_ascii=False, indent=1))
    print("  Beim Zahnarzt nicht im iOS-Bau: %d Inhaltsdateien, %d Aufnahmen." % (inhalte, aufnahmen))
    return inhalte, aufnahmen


def ios_bauen(schalter):
    """Der ganze iOS-Bau, siehe oben. Gibt den Pfad zu www/ zurueck."""
    ci = "--ci" in schalter
    huelle = ios_huelle(schalter)
    if not os.path.isdir(os.path.join(huelle, "ios", "App")):
        raise SystemExit("ABBRUCH: Keine iOS-Huelle in %s (ios/App fehlt). Andere: --huelle=PFAD."
                         % huelle)
    www = os.path.join(huelle, "www")
    if _liegt_in(www, WEB):
        raise SystemExit("ABBRUCH: %s liegt in web/." % www)
    print("iOS-Bau%s nach %s\n" % (" (Cloud, ohne Geheimnisse)" if ci else "", huelle))
    print("Tonspur prüfen ...")
    pruefen()
    print("\nInhalt kopieren ...")
    kopieren(www)
    index = os.path.join(www, "index.html")
    dauer_platzhalter_pruefen(index)
    if ci:
        print("  Cloud-Bau: ohne Emir, ohne Firebase, ohne AdMob-IDs.")
        if "--vorfuehrung" in schalter:
            vorfuehrung_einsetzen(www)
        else:
            keine_vorfuehrung(www)
    else:
        keine_vorfuehrung(www)
        emir_drueber(www, os.path.join(huelle, "audio_emir"))
        # cloud_zugang.json liegt meist nur in der Android-Huelle (ungetrackt).
        datei = os.path.join(huelle, "cloud_zugang.json")
        if not os.path.isfile(datei) and os.path.isfile(CLOUD_DATEI):
            datei = CLOUD_DATEI
        cloud_einsetzen(index, datei)
        ios_zugang_einsetzen(index, os.path.join(huelle, IOS_ZUGANG))
    ios_zahnarzt_entfernen(www)
    version = ios_version_lesen(huelle)
    if version:
        version_einsetzen(version, test=ci, pfad=index)
    else:
        print("  MARKETING_VERSION nicht lesbar - die App zeigt die Nummer aus der Quelle.")
    if "--testwerbung" in schalter:
        testwerbung_einschalten(index)
    zwischen = os.path.join(huelle, ".ton_aac")
    zwischen_ausblenden(zwischen)
    ton_verkleinern(os.path.join(www, "audio"), zwischen=zwischen, codec="aac")
    # Aufraeumen wie auf Android, als Letztes an www/ (nach dem Zahnarzt und
    # der Umwandlung, die beide noch key und datei lesen). "stimme" bleibt,
    # siehe TON_FELDER_IOS.
    standbilder_als_webp(www)
    ton_index_verschlanken(os.path.join(www, "audio"), TON_FELDER_IOS)
    kommentare_entfernen(www)
    if ci:
        print("\nFertig. cap sync macht der Cloud-Bau nach npm ci.")
    else:
        capacitor("ios", huelle)
        print("\nFertig: %s" % www)
        print("Gebaut wird in der Cloud: Push auf den Zweig ios (Laufbuch ios/ci_laufbuch.md).")
    return www


def main(argv=None):
    # Erst die Schalter, dann alles andere: Ein vertippter Schalter oder
    # --pflicht mit --nur-abgleich bricht ab, bevor irgendetwas kopiert oder
    # hochgezaehlt ist. 10.10.2026.
    schalter = schalter_lesen(sys.argv[1:] if argv is None else argv)
    # iPhone und iPad: ein eigener Ablauf, ohne Gradle, versionCode und
    # Dauer-Pruefwert (30.10.2026, siehe ios_bauen()).
    if "--ios" in schalter:
        return ios_bauen(schalter)
    anmeldung_pruefen(schalter)
    aab = "--aab" in schalter
    nur = "--nur-abgleich" in schalter
    pflicht = "--pflicht" in schalter
    # versionName lesen und pruefen, bevor irgendetwas kopiert oder
    # hochgezaehlt ist: eine kaputte Zeile in build.gradle soll keinen
    # halben Bau hinterlassen. 30.10.2026.
    version = versionsname_lesen()
    if pflicht:
        print("PFLICHT-UPDATE (--pflicht): versionCode wird das nächste "
              "Vielfache von %d.\n" % PFLICHT_SCHRITT)
    print("Tonspur prüfen ...")
    pruefen()
    print("\nInhalt kopieren ...")
    kopieren()
    # Gleich nach dem Kopieren und VOR capacitor(): `cap sync` traegt www/
    # nach android/app/src/main/assets/public, und nur was dann in www/
    # liegt, kommt ins Paket. Hier, vor der Weiche, gilt es fuer das
    # Debug-Paket, fuer --aab und fuer --nur-abgleich gleich. 06.10.2026.
    emir_drueber()
    dauer_einsetzen()
    cloud_einsetzen(pflicht=aab and "--ohne-anmeldung" not in schalter)
    # Der Store-Bau zeigt die Nummer, wie sie in build.gradle steht. Das
    # Debug-Paket und --nur-abgleich (daraus wird die Test-App) zeigen sie
    # mit "-test", wie versionNameSuffix. 30.10.2026.
    version_einsetzen(version, test=not aab)
    # Nach Emir: dessen Aufnahmen sind MP3 und werden mit umgewandelt.
    ton_verkleinern()
    # Testanzeigen (1.5, K11; Pruefbericht 1.3, S29): Jedes Paket, das nicht
    # fuer Google Play ist, nimmt Googles Testanzeigen, auch ohne den
    # Schalter - das Debug-Paket, --nur-abgleich (daraus baut gradlew
    # assembleDebug die Test-App), --immer-packen und --pflicht ohne --aab.
    # Bis dahin tat das nur --testwerbung. Ohne ihn hatte die Test-App die
    # echten Anzeigenbloecke, obwohl der Kopf dieses Skripts den Aufruf
    # "Debug-Paket zum Aufspielen aufs Handy" nennt, und ein Tipp darauf ist
    # ungueltiger Traffic fuer das AdMob-Konto. Echte Anzeigen gibt es nur
    # noch mit --aab ohne --testwerbung.
    if "--testwerbung" in schalter or not aab:
        testwerbung_einschalten(test_app=not aab)
    if "--immer-packen" in schalter:
        immer_packen_einschalten()
    # Aufraeumen (1.5, Optimierung Punkt 5), als Letztes an www/: Bis hier
    # lesen emir_drueber() und ton_verkleinern() noch die vollen Eintraege.
    standbilder_als_webp()
    ton_index_verschlanken()
    kommentare_entfernen()
    # Nur hochzaehlen, wenn auch gebaut wird. --nur-abgleich hat sonst
    # Nummern verbrannt, ohne dass ein Paket entstand.
    nummer = None
    if not nur:
        print("\nVersionsnummer ...")
        nummer = versionsnummer_hochzaehlen(pflicht)
    capacitor()
    # Nach dem Abgleich, nicht davor: `cap sync` kann node_modules anfassen.
    plugins_flicken()
    if nur:
        print("\nAbgeglichen. Gebaut wird nichts (--nur-abgleich).")
        print("   " + ANDROID)
        return
    if aab:
        # versionName steigt erst, wenn das Paket da ist. Bricht Gradle ab
        # (SystemExit) oder fehlt Java, bleibt sie stehen, und der naechste
        # Versuch baut dieselbe Nummer. Debug-Paket und --nur-abgleich
        # kommen hier nie an. 30.10.2026.
        if freigabe_aab():
            versionsname_anheben()
        else:
            print("\nversionName %s bleibt - es ist kein Paket entstanden." % version)
    else:
        debug_apk()
    if pflicht:
        # Noch einmal ganz unten: Gradle schreibt Hunderte Zeilen, und die
        # Meldung vom Hochzaehlen steht dann weit oben. 10.10.2026.
        pflicht_melden(nummer)
        if not aab:
            print("  Das ist das Debug-Paket. In-App-Updates gibt es nur, wenn die")
            print("  App aus Google Play kommt; für den Store: --aab --pflicht.")


if __name__ == "__main__":
    main()
