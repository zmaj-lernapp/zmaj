# -*- coding: utf-8 -*-
"""Das Geruest richten.py, und was die Patch-Skripte vom 05.10.2026 in die
App gebracht haben (Build 91).

Bis 2.2 lagen die fuenf Skripte noch hier und wurden selbst geprueft. Sie sind
angewendet und stehen in der Git-Historie; geblieben ist, worauf es ankommt:
Ihre Aenderungen stehen noch genau einmal in der App. Der dritte Name in den
Tabellen sagt nur, aus welchem Skript die Spur stammt. Ein neues Skript baut
auf richten.py auf und bekommt hier einen eigenen Test."""
import pytest

# Skript, aus dem es stammt -> Spuren in der App, je genau einmal
SPUREN = {
    "import_richten": ["const nurTexte = x =>",
                       "nurTexte(d.gewusst)", "anzahlBis(d.leben.anzahl, LEBEN_MAX)",
                       "Object.prototype.hasOwnProperty.call(FARBEN, id)",
                       "const vorher = standAlsObjekt();"],
    "sicherheit2_richten": ["hasOwnProperty.call(FESTE, p)",
                            "if(neuesPw && KONTEN_AN)", "if(bestaetigen && KONTEN_AN)"],
    "barrierefreiheit_richten": ["<main>", "</main>", "--good-text:#188049"],
    "werbung_richten": ["}, ()=> !document.hidden);",
                        "Punkt 1, nachgezogen fuers belohnte Video."],
}

# Dasselbe in sprachen.py (werbung_texte.py): je genau einmal, in jeder der
# acht Sprachen.
SPUREN_SPRACHEN = ["Google verwendet all das, um Anzeigen auszuspielen",
                   "Google uses all of this to serve ads",
                   "Google bunların tamamını reklam göstermek",
                   "Google använder allt detta för att visa annonser",
                   "Google gebruikt dit alles om advertenties te tonen",
                   "Google bruker alt dette til å vise annonser",
                   "Google bruger alt dette til at vise annoncer",
                   "Google utilise tout cela pour diffuser les annonces",
                   "Außer Googles Werbebaustein bindet die App keine Analyse-Dienste",
                   "analyse en dehors du module publicitaire de Google"]


@pytest.mark.parametrize("name", SPUREN)
def test_aenderung_steht_noch_in_der_app(name, index_html):
    text = index_html.replace("\r\n", "\n")
    for spur in SPUREN[name]:
        assert text.count(spur) == 1, spur


@pytest.mark.parametrize("schreiben", [False, True])
def test_probelauf_schreibt_nichts_und_crlf_bleibt(schreiben, tmp_path):
    """Git für Windows checkt mit CRLF aus; die Anker enthalten \\n. Ohne
    Normalisieren brachen die Skripte dort mit "0-mal gefunden" ab."""
    import richten
    aenderungen = [("eins", "a\nb", "A\nB\nC")]
    kopie = tmp_path / "x.html"
    kopie.write_bytes(b"x\r\na\r\nb\r\n")

    def anwenden(html):
        return richten.ersetze_einmal(html, aenderungen)

    argv = ["--datei", str(kopie)] + (["--schreiben"] if schreiben else [])
    assert richten.main(argv, aenderungen, anwenden, "x.py") == 0
    assert kopie.read_bytes() == (b"x\r\nA\r\nB\r\nC\r\n" if schreiben else b"x\r\na\r\nb\r\n")


def test_fehlender_anker_bricht_ab_ohne_zu_schreiben(tmp_path):
    import richten
    aenderungen = [("eins", "a", "A"), ("zwei", "fehlt", "x")]
    kopie = tmp_path / "x.html"
    kopie.write_text("a b", encoding="utf-8")

    def anwenden(html):
        neu, fehler = richten.ersetze_einmal(html, aenderungen)
        return neu, fehler + richten.gleichgewicht(html, neu)

    assert richten.main(["--datei", str(kopie), "--schreiben"], aenderungen, anwenden, "x.py") == 1
    assert kopie.read_text(encoding="utf-8") == "a b"


def test_gleichgewicht_findet_aufgerissene_klammer():
    import richten
    assert richten.gleichgewicht("f(){}", "f(){") == ["geschweifte Klammern aus dem Gleichgewicht"]
    assert richten.gleichgewicht("<!-- x -->", "<!-- x") == ["HTML-Kommentare aus dem Gleichgewicht"]
    assert richten.gleichgewicht("a", "a") == []


@pytest.fixture(scope="module")
def sprachen_py(wurzel):
    """sprachen.py, wie es im Repository liegt, Zeilenenden auf \\n."""
    import io
    import os
    roh = io.open(os.path.join(wurzel, "sprachen.py"), encoding="utf-8", newline="").read()
    return roh.replace("\r\n", "\n")


def test_aenderung_steht_noch_in_sprachen(sprachen_py):
    # Die Fassung von v108 ohne Konto (KONTO_PFLICHT, 28.10.2026) wiederholt
    # den Werbe-Abschnitt wortgleich. Gezählt wird nur die geltende Fassung.
    geltend = "\n".join(z for z in sprachen_py.split("\n") if '_ohne_konto": ' not in z)
    for spur in SPUREN_SPRACHEN:
        assert geltend.count(spur) == 1, spur
