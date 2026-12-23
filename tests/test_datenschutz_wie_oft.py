# -*- coding: utf-8 -*-
"""Datenschutzerklärung, Abschnitt 3, „Wie oft“ (Offen-Liste 8, Ajdin am
17.11.2026: „ok passt“ auf den deutschen Wortlaut).

Seit 277f140/d65d320 sieht die App bei jedem Öffnen nach (gedrosselt, nur die
Revisionskennung), lädt den Stand nur nach einer Änderung von einem anderen
Gerät und schreibt höchstens zweimal am Tag (nach dem Lernen und beim
Verlassen), dazu beim An- und Abmelden. Der alte Satz („liest … höchstens
einmal am Tag beim Start und schreibt … höchstens einmal am Tag“) stimmte damit
nicht mehr. Den Satz gibt es nur in der Fassung mit Konto; die Web-Demo
(set.datenschutz_text_ohne_konto) hat keine Cloud und keinen Abschnitt dazu.
Der Stand der Erklärung bleibt, er wird vor dem Upload auf den
Veröffentlichungstag gesetzt.

Seit 2.1 (23.12.2026) schreibt die App bei jedem Verlassen, höchstens alle zehn
Minuten und nur nach einer Änderung, dazu einmal am Tag gleich nach dem Lernen.
Aus „höchstens zweimal am Tag“ wurde deshalb der jetzige Satz.
"""
import os

import pytest

UEBERSCHRIFT = {
    "de": "<b>Wie oft:</b> ", "en": "<b>How often:</b> ", "tr": "<b>Ne sıklıkla:</b> ",
    "sv": "<b>Hur ofta:</b> ", "nl": "<b>Hoe vaak:</b> ", "nb": "<b>Hvor ofte:</b> ",
    "da": "<b>Hvor tit:</b> ", "fr": "<b>À quelle fréquence :</b> ",
}

NEU = {
    "de": "Die App sieht beim Öffnen kurz nach, ob in deinem Konto ein neuerer Stand liegt, etwa von einem "
          "anderen Gerät, und lädt ihn nur dann. Sie schreibt deinen Stand nur, wenn sich etwas geändert hat: "
          "einmal am Tag gleich nach dem Lernen und jedes Mal, wenn du sie verlässt, dann höchstens alle zehn "
          "Minuten; dazu einmal beim Anmelden und einmal beim Abmelden. Was dabei noch nicht gesichert wurde, "
          "holt sie beim nächsten Öffnen nach.",
    "en": "When you open the app, it briefly checks whether there is more recent progress in your account, for "
          "example from another device, and loads it only then. It writes your progress only if something has "
          "changed: once a day right after learning and every time you leave the app, at most every ten "
          "minutes, plus once when you sign in and once when you sign out. Anything not backed up by then "
          "follows the next time you open the app.",
    "tr": "Uygulama açılışta, hesabında, örneğin başka bir cihazdan gelmiş, daha yeni bir durum olup "
          "olmadığına kısaca bakar ve yalnızca varsa indirir. Durumu hesabına yalnızca bir şey değiştiyse "
          "yazar: sen çalıştıktan hemen sonra günde bir kez ve uygulamadan her çıktığında, en fazla on "
          "dakikada bir; buna girişte ve çıkışta birer kez eklenir. O sırada kaydedilemeyen değişiklikler, "
          "uygulamayı bir sonraki açışında hesabına yazılır.",
    "sv": "När du öppnar appen kontrollerar den snabbt om det finns ett nyare läge i ditt konto, till exempel "
          "från en annan enhet, och hämtar det bara i så fall. Den skriver läget bara om något har ändrats: en "
          "gång om dagen direkt efter att du har övat och varje gång du lämnar appen, högst var tionde minut, "
          "plus en gång när du loggar in och en gång när du loggar ut. Det som inte hann sparas då följer med "
          "nästa gång du öppnar appen.",
    "nl": "Bij het openen kijkt de app even of er in je account een nieuwere stand staat, bijvoorbeeld van een "
          "ander apparaat, en haalt die alleen dan op. Je stand wordt alleen geschreven als er iets is "
          "veranderd: één keer per dag direct na het leren en elke keer dat je de app verlaat, hoogstens om de "
          "tien minuten, plus één keer bij het inloggen en één keer bij het uitloggen. Wat dan nog niet is "
          "opgeslagen, volgt de volgende keer dat je de app opent.",
    "nb": "Når du åpner appen, sjekker den raskt om det ligger nyere framgang i kontoen din, for eksempel fra "
          "en annen enhet, og henter den bare i så fall. Den skriver framgangen din bare hvis noe er endret: "
          "én gang om dagen rett etter at du har øvd og hver gang du forlater appen, høyst hvert tiende "
          "minutt, i tillegg én gang når du logger inn og én gang når du logger ut. Det som ikke ble lagret "
          "da, følger med neste gang du åpner appen.",
    "da": "Når du åbner appen, tjekker den kort, om der ligger nyere fremgang på din konto, for eksempel fra "
          "en anden enhed, og henter den kun i så fald. Den skriver kun din fremgang, hvis noget er ændret: én "
          "gang om dagen lige efter at du har øvet dig og hver gang du forlader appen, højst hvert tiende "
          "minut, plus én gang når du logger ind og én gang når du logger ud. Det, der ikke nåede at blive "
          "gemt, følger med næste gang du åbner appen.",
    "fr": "À l'ouverture, l'application vérifie brièvement si ton compte contient une progression plus "
          "récente, par exemple provenant d'un autre appareil, et ne la récupère que dans ce cas. Elle n'écrit "
          "ta progression que si quelque chose a changé : une fois par jour juste après une séance "
          "d'apprentissage et chaque fois que tu quittes l'application, au plus toutes les dix minutes, plus "
          "une fois à la connexion et une fois à la déconnexion. Ce qui n'a pas encore été sauvegardé l'est à "
          "la prochaine ouverture de l'application.",
}

# Je Sprache Stücke der beiden alten Sätze (bis 1.3, bis 2.0), die im neuen
# nicht vorkommen.
ALT = {
    "de": ("höchstens einmal am Tag beim Start", "liest den Stand in deinem Konto",
           "höchstens zweimal am Tag"),
    "en": ("at most once a day when it starts", "reads the progress in your account",
           "at most twice a day"),
    "tr": ("günde en fazla bir kez okur", "günde en fazla bir kez yazar",
           "günde en fazla iki kez yazar"),
    "sv": ("högst en gång om dagen vid start", "läser läget i ditt konto",
           "högst två gånger om dagen"),
    "nl": ("hoogstens één keer per dag bij het starten", "leest de stand in je account",
           "hoogstens twee keer per dag"),
    "nb": ("høyst én gang om dagen ved oppstart", "leser framgangen i kontoen din",
           "høyst to ganger om dagen"),
    "da": ("højst én gang om dagen ved start", "læser din fremgang på kontoen",
           "højst to gange om dagen"),
    "fr": ("au plus une fois par jour au démarrage", "lit l'état de ton compte",
           "au plus deux fois par jour"),
}


def test_alle_sprachen_abgedeckt(sprachcodes):
    assert set(sprachcodes) == set(NEU) == set(ALT) == set(UEBERSCHRIFT)


@pytest.mark.parametrize("code", sorted(NEU))
def test_neuer_satz_unter_wie_oft(code):
    """Der neue Satz steht genau einmal da, gleich hinter der Überschrift und
    vor dem nächsten Absatz, im Text, wie App und Webseite ihn bekommen."""
    import sprachen
    for text in (sprachen.TEXTE[code]["set.datenschutz_text"], sprachen.texte(code)["set.datenschutz_text"]):
        assert text.count(NEU[code]) == 1, code
        assert text.count(UEBERSCHRIFT[code] + NEU[code] + "<br><b>") == 1, code


@pytest.mark.parametrize("code", sorted(NEU))
def test_alter_satz_nirgends_mehr(code):
    """Weder in einem Text der Sprache noch in der Fassung ohne Konto."""
    import sprachen
    for schluessel, text in sprachen.TEXTE[code].items():
        if not isinstance(text, str):
            continue
        for alt in ALT[code]:
            assert alt not in text, (code, schluessel, alt)
        if schluessel != "set.datenschutz_text":
            assert NEU[code] not in text, (code, schluessel)


def test_alter_satz_auch_nicht_in_der_quelle_und_den_hinweisen(wurzel):
    """Auch nicht in einem Kommentar von sprachen.py, im README (englisch) und in
    FIREBASE_EINRICHTEN.md."""
    import io
    quelle = io.open(os.path.join(wurzel, "sprachen.py"), encoding="utf-8").read()
    for code, teile in ALT.items():
        for alt in teile:
            assert alt not in quelle, (code, alt)
    readme = io.open(os.path.join(wurzel, "README.md"), encoding="utf-8").read()
    assert "at most once a day" not in readme
    anleitung = io.open(os.path.join(wurzel, "FIREBASE_EINRICHTEN.md"), encoding="utf-8").read()
    assert "höchstens einmal am Tag je Nutzer" not in anleitung
    assert "höchstens 1× schreiben am Tag" not in anleitung
    # §9 Testen, Schritt 4 (Prüferbefund 17.11.2026): sonst hält, wer danach
    # testet, mehrere Schreibvorgänge am Tag für einen Fehler.
    assert "höchstens einen Schreibvorgang je Nutzer und Tag" not in anleitung
    assert "höchstens zwei Schreibvorgänge je Gerät und Tag gibt" not in anleitung
    assert "höchstens alle zehn Minuten einen Schreibvorgang je Gerät gibt" in anleitung
    assert "at most every ten minutes" in readme


def test_bezuege_eindeutig():
    """Prüferbefunde vom 17.11.2026: Im Türkischen bezog man „çalıştıktan
    sonra“ ohne Subjekt auf die App („nachdem sie gelaufen ist“), im
    Französischen konnte „la quittes“ auch „ta progression“ meinen, im
    Englischen, Norwegischen und Dänischen „it“/„den“ ebenso den Stand."""
    assert "yazar: sen çalıştıktan hemen sonra" in NEU["tr"]
    assert "chaque fois que tu quittes l'application" in NEU["fr"]
    assert "every time you leave the app" in NEU["en"]
    assert "hver gang du forlater appen" in NEU["nb"]
    assert "hver gang du forlader appen" in NEU["da"]
    for code, stueck in (("fr", "tu la quittes"), ("en", "leave it,"), ("nb", "forlater den,"),
                         ("da", "forlader den,")):
        assert stueck not in NEU[code], code
