# -*- coding: utf-8 -*-
r"""Tests für release.py (28.11.2026).

Geprüft wird, was ohne Git, Gradle und Handy geht: Schalter, Laufbuch-Nummern,
private Muster (die nie ausgegeben werden dürfen), Bericht, der kleine
Protobuf-Leser für das AAB-Manifest, Versionen, die Regel für geheime
Dateien und das Pakete-Protokoll.
"""
import io
import re
import subprocess
import zipfile

import pytest


# ------------------------------------------------------------ Schalter ---
def test_standard_ist_nur_pruefen():
    import release
    a = release.argumente_lesen([])
    assert not any(a[s] for s in release.SCHALTER)
    assert a["ios_starten"] is None and a["ok"] is None


def test_aab_bringt_tests_mit_ausser_ohne_tests():
    import release
    assert release.argumente_lesen(["--aab"])["--tests"]
    assert not release.argumente_lesen(["--aab", "--ohne-tests"])["--tests"]


def test_cloud_lauf_mit_freigabe():
    import release
    a = release.argumente_lesen(["--ios-starten=store", "--ok=ja, starte"])
    assert a["ios_starten"] == "store" and a["ok"] == "ja, starte"


@pytest.mark.parametrize("argv", [
    ["--unbekannt"],
    ["--installieren"],
    ["--immer-packen"],
    ["--testapp", "--aab"],
    ["--ios-starten=store"],
    ["--ios-starten=store", "--ok="],
    ["--ios-starten=mond", "--ok=ja"],
    ["--ok=ja"],
    # Ein Lauf, ein Bau: kein bezahlter Cloud-Lauf hinter einem Android-Bau.
    ["--aab", "--ios-starten=store", "--ok=ja"],
    ["--testapp", "--ios-starten=pruefung", "--ok=ja"],
])
def test_falsche_schalter_brechen_ab(argv):
    import release
    with pytest.raises(SystemExit):
        release.argumente_lesen(argv)


# ------------------------------------------------------------ Laufbuch ---
LAUFBUCH = (
    "# Laufbuch\n\n"
    "| Nr. | Datum | Agent | Zweck | Commit | Dauer (min) | Ergebnis |\n"
    "|---|---|---|---|---|---|---|\n"
    "| 18 | 25.11.2026 | a | Probe | abc1234 | 12 | grün |\n"
    "| 19 | 26.11.2026 | a | Probe | abc1235 | 11 | grün |\n"
    "\nStand nach Lauf 19: alles grün.\n\n"
    "## Store-Lauf (.github/workflows/ios-store.yml, seit 12.11.2026)\n\n"
    "| Nr. | Datum | Zweck | Commit | Build | Dauer (min) | Ergebnis |\n"
    "|---|---|---|---|---|---|---|\n"
    "| S4 | 20.11.2026 | Store | abc1 | 6 | 20 | hochgeladen |\n"
    "| S5 | 27.11.2026 | Store | abc2 | 7 (1.5) | 21 | hochgeladen |\n"
    "\nNach dem Lauf: Ergebnis lesen.\n"
)


def test_naechste_nummern_aus_dem_laufbuch():
    import release
    assert release.naechster_pruef_lauf(LAUFBUCH) == 20
    assert release.naechster_store(LAUFBUCH, 7) == (6, 8)


def test_build_liegt_ueber_dem_projekt():
    import release
    assert release.naechster_store(LAUFBUCH, 12) == (6, 13)


def test_store_zeilen_zaehlen_nicht_als_pruefung():
    import release
    nur_store = LAUFBUCH.replace("| 18 |", "| x |").replace("| 19 |", "| y |")
    assert release.naechster_pruef_lauf(nur_store) == 1


def test_zeile_kommt_hinter_die_letzte_der_richtigen_tabelle():
    import release
    neu = release.zeile_einfuegen(LAUFBUCH, "| 20 | neu |", store=False)
    assert "| 19 | 26.11.2026 | a | Probe | abc1235 | 11 | grün |\n| 20 | neu |\n" in neu
    neu = release.zeile_einfuegen(LAUFBUCH, "| S6 | neu |", store=True)
    assert "| 7 (1.5) | 21 | hochgeladen |\n| S6 | neu |\n\nNach dem Lauf" in neu
    assert release.naechster_store(neu, 7)[0] == 7


def test_zeilenende_bleibt_erhalten():
    import release
    crlf = LAUFBUCH.replace("\n", "\r\n")
    neu = release.zeile_einfuegen(crlf, "| S6 | neu |", store=True)
    assert "| S6 | neu |\r\n" in neu
    assert "\n" not in neu.replace("\r\n", "")


def test_zeile_am_dateiende_ohne_zeilenende():
    import release
    ohne = LAUFBUCH.split("\nNach dem Lauf")[0].rstrip("\n")
    neu = release.zeile_einfuegen(ohne, "| S6 | neu |", store=True)
    assert neu.endswith("| 7 (1.5) | 21 | hochgeladen |\n| S6 | neu |\n")
    with pytest.raises(ValueError):
        release.zeile_einfuegen("# leer\n", "| 1 | x |", store=False)


def test_laufbuch_zeile_nimmt_freigabe_ohne_tabellenstrich():
    import release
    z = release.laufbuch_zeile("store", 6, "abc", "ja | los", build=8, datum="28.11.2026")
    assert z.startswith("| S6 | 28.11.2026 | ")
    assert "„ja / los“" in z and z.count("|") == 8
    z = release.laufbuch_zeile("pruefung", 20, "abc", "ok", datum="28.11.2026")
    assert z.startswith("| 20 | 28.11.2026 | release.py |") and z.count("|") == 8


# ------------------------------------------------------ private Muster ---
def test_muster_werden_gelesen_aber_nie_gezeigt(tmp_path, capsys):
    import release
    p = tmp_path / "muster.txt"
    p.write_text("# Kommentar\ngeheimwort\n\nzweit(es)?wort\n", encoding="utf-8")
    m = release.muster_lesen(str(p))
    assert release.muster_treffer("ein GEHEIMWORT steht hier", m) == [1]
    assert release.muster_treffer("zweitwort", m) == [2]
    assert release.muster_treffer("nichts", m) == []
    assert release.pfad_zeigen("ordner/geheimwort.txt", m) == "(Pfad verdeckt)"
    assert release.pfad_zeigen("ordner/frei.txt", m) == "ordner/frei.txt"
    assert "geheimwort" not in capsys.readouterr().out.lower()


def test_musterdatei_mit_bom(tmp_path):
    import release
    p = tmp_path / "muster.txt"
    p.write_text("geheimwort\n", encoding="utf-8-sig")
    assert release.muster_treffer("GEHEIMWORT", release.muster_lesen(str(p))) == [1]


def test_letzte_zeile_verdeckt_muster():
    import release
    m = [re.compile("geheimwort", re.I)]
    assert release.letzte_zeile("eins\nzwei\n\n") == "zwei"
    assert release.letzte_zeile("a\nfatal: Geheimwort-Zweig\n", m) == "(Meldung verdeckt)"
    assert release.letzte_zeile("", m, leer="?") == "?"
    assert release.letzte_zeile(None) == "ohne Meldung"


def test_utf16_datei_wird_gelesen(tmp_path):
    import release
    p = tmp_path / "ausgabe.txt"
    p.write_text("hallo geheimwort", encoding="utf-16")
    assert "geheimwort" in release.text_lesen(str(p))
    (tmp_path / "bild.bin").write_bytes(b"\x89PNG\0\0\0")
    assert release.text_lesen(str(tmp_path / "bild.bin")) is None


def test_kaputtes_muster_nennt_nur_die_nummer(tmp_path):
    import release
    p = tmp_path / "muster.txt"
    p.write_text("gut\n(kaputt\n", encoding="utf-8")
    with pytest.raises(ValueError) as f:
        release.muster_lesen(str(p))
    assert "Nr. 2" in str(f.value) and "kaputt" not in str(f.value)


def test_leere_musterdatei_ist_ein_fehler(tmp_path):
    import release
    p = tmp_path / "muster.txt"
    p.write_text("# nur Kommentar\n\n", encoding="utf-8")
    with pytest.raises(ValueError):
        release.muster_lesen(str(p))


# -------------------------------------------------------------- Bericht ---
def test_bericht_code_und_zusammenfassung():
    import release
    b = release.Bericht(leise=True)
    b.ok("eins")
    b.hinweis("zwei")
    assert b.code() == 0
    b.fehler("drei")
    assert b.code() == 1
    text = b.zusammenfassung()
    assert "1 FEHLER, 1 HINWEIS, 1 OK" in text
    assert text.index("drei") < text.index("zwei")


# ------------------------------------------------------- Repo-Regeln ---
def test_huelle_an_der_adresse_erkennen():
    import release
    assert release.ist_huelle("https://github.com/zmaj-lernapp/zmaj-huelle.git\n")
    assert release.ist_huelle("https://github.com/zmaj-lernapp/zmaj-huelle")
    assert not release.ist_huelle("https://github.com/zmaj-lernapp/zmaj.git")
    assert not release.ist_huelle("https://github.com/fremd/zmaj-huelle-kopie.git")
    assert not release.ist_huelle("")


@pytest.mark.parametrize("pfad, huelle, verboten", [
    ("dauer_pruefwert.txt", True, False),
    ("dauer_pruefwert.txt", False, True),
    ("tts_zugang.json", True, True),
    ("android/keystore.properties", True, True),
    ("ios/ios_zugang.xcconfig", True, True),
    ("ios/ios_zugang.BEISPIEL.xcconfig", True, False),
    ("cloud_zugang.beispiel.json", False, False),
    ("app/zmaj.jks", True, True),
    ("app/upload.KEYSTORE", False, True),
    ("web/index.html", False, False),
])
def test_geheime_dateien_je_repo(pfad, huelle, verboten):
    import release
    assert release.geheim_verboten(pfad, huelle) is verboten


def test_alt_ordner():
    import release
    assert release.ist_alt_ordner("audio_emir/_alt_2026-11-27/w0001.mp3")
    assert release.ist_alt_ordner("audio_emir/_alt/w0001.mp3")
    assert not release.ist_alt_ordner("audio_emir/w0001.mp3")
    assert not release.ist_alt_ordner("_alt_notiz.txt")
    # Unterordner zählen zum obersten Sicherungsordner (Probelauf 28.11.: „50 Ordner“ statt 3).
    assert release.alt_ordner("_alt_www/js/teil/a.js") == "_alt_www"
    assert release.alt_ordner("audio_emir/_alt_1/x/w1.mp3") == "audio_emir/_alt_1"


def test_status_pfade_mit_umbenennen_und_umlaut():
    import release
    roh = "R  neu.txt\0alt.txt\0 M ä.txt\0?? x y.txt\0"
    assert release.status_pfade(roh) == ["neu.txt", "ä.txt", "x y.txt"]
    assert release.status_pfade("") == []


# Ein Wegwerf-Repo mit allem, was die Prüfung finden muss. Das Muster
# „geheimwort“ steht für die privaten Muster; es darf in keiner Ausgabe
# auftauchen (28.11.2026).
def _git(ordner, *args):
    subprocess.run(["git", "-C", str(ordner)] + list(args), check=True, capture_output=True)


@pytest.fixture
def probe_repo(tmp_path, monkeypatch):
    import release
    monkeypatch.setattr(release, "ZEUGS", str(tmp_path))
    # Nie in ein Repo oberhalb von tmp_path laufen.
    monkeypatch.setenv("GIT_CEILING_DIRECTORIES", str(tmp_path))
    r = tmp_path / "probe"
    r.mkdir()
    _git(r, "init", "-q")
    _git(r, "remote", "add", "origin", "https://github.com/zmaj-lernapp/zmaj.git")
    (r / "a.txt").write_text("hallo Geheimwort\n", encoding="utf-8")
    (r / "geheimwort_datei.txt").write_text("nichts\n", encoding="utf-8")
    (r / "frei.txt").write_text("frei\n", encoding="utf-8")
    _git(r, "add", "-A")
    _git(r, "-c", "user.email=" + release.ZMAJ_ADRESSE, "-c", "user.name=Zmaj",
         "commit", "-q", "-m", "Text mit GEHEIMWORT")
    (r / "keystore.properties").write_text("x\n", encoding="utf-8")
    (r / "ä_notiz.txt").write_text("noch ein geheimwort\n", encoding="utf-8")
    (r / "_alt_sicherung").mkdir()
    (r / "_alt_sicherung" / "w1.txt").write_text("alt\n", encoding="utf-8")
    return tmp_path


def test_repo_pruefen_findet_alles_und_zeigt_kein_muster(probe_repo, capsys):
    import release
    b = release.Bericht()
    r = release.repo_pruefen(b, "probe", [re.compile("geheimwort", re.I)], netz=False)
    fehler = [t for a, t in b.zeilen if a == "FEHLER"]
    hinweise = " ".join(t for a, t in b.zeilen if a == "HINWEIS")
    assert "probe: Geheimes nicht ignoriert: keystore.properties" in fehler
    assert "probe: Muster im Dateinamen einer Datei (Pfad verdeckt)." in fehler
    assert "probe: Muster Nr. 1: Treffer in Datei a.txt" in fehler
    assert "probe: Muster Nr. 1: Treffer in Datei ä_notiz.txt" in fehler
    assert any("in der Nachricht von Commit" in t for t in fehler)
    assert "ä_notiz.txt" in hinweise and "_alt_sicherung" in hinweise
    assert "keinen Upstream" in hinweise
    assert r["frisch"] is False and r["upstream"] is False
    alles = capsys.readouterr().out + " ".join(t for _, t in b.zeilen)
    assert "geheimwort" not in alles.lower()


def test_fehlender_ordner_und_kein_repo_sind_fehler(probe_repo):
    import release
    (probe_repo / "leer").mkdir()
    b = release.Bericht(leise=True)
    assert release.repo_pruefen(b, "fehlt", [], netz=False) is None
    assert release.repo_pruefen(b, "leer", [], netz=False) is None
    assert [a for a, _ in b.zeilen] == ["FEHLER", "FEHLER"]
    assert release.commits_lesen(str(probe_repo / "leer")) is None


# ----------------------------------------------------- Cloud-Lauf ---
@pytest.fixture
def cloud(tmp_path, monkeypatch):
    """Laufbuch und Hülle im tmp-Ordner; ausfuehren wird mitgeschrieben."""
    import release
    huelle = tmp_path / "huelle"
    (huelle / ".github" / "workflows").mkdir(parents=True)
    for datei in release.WORKFLOWS.values():
        (huelle / ".github" / "workflows" / datei).write_text("name: x\n", encoding="utf-8")
    buch = tmp_path / "ci_laufbuch.md"
    with io.open(str(buch), "w", encoding="utf-8", newline="") as f:
        f.write(LAUFBUCH)
    monkeypatch.setattr(release, "IOS_HUELLE", str(huelle))
    monkeypatch.setattr(release, "LAUFBUCH", str(buch))
    aufrufe = []
    antwort = {"code": 0, "fehler": ""}

    def ausfuehren(befehl, ordner=None, zeit=120, shell=False):
        aufrufe.append((befehl, io.open(str(buch), encoding="utf-8", newline="").read()))
        return antwort["code"], "", antwort["fehler"]

    monkeypatch.setattr(release, "ausfuehren", ausfuehren)
    repos = {"zmaj-huelle-ios": {"zweig": "ios", "vor": 0, "hinter": 0, "frisch": True, "upstream": True},
             "zmaj-ios-web": {"zweig": "ios-web", "vor": 0, "hinter": 0, "frisch": True, "upstream": True}}
    plan = {"text": LAUFBUCH, "pruef": 20, "store": 6, "build": 8, "commit": "abc1236"}
    return {"buch": buch, "aufrufe": aufrufe, "antwort": antwort, "repos": repos, "plan": plan}


def _buch(c):
    return io.open(str(c["buch"]), encoding="utf-8", newline="").read()


def test_cloud_lauf_schreibt_laufbuch_und_startet(cloud):
    import release
    b = release.Bericht(leise=True)
    release.ios_starten(b, "store", "ja, los", cloud["plan"], cloud["repos"], [], "gh")
    assert [a for a, _ in b.zeilen] == ["OK"], b.zeilen
    befehl, buch_beim_start = cloud["aufrufe"][0]
    assert "build_nummer=8" in befehl and "ios-store.yml" in befehl
    assert "| S6 |" in buch_beim_start and "„ja, los“" in _buch(cloud)


def test_cloud_lauf_gescheitert_laufbuch_wie_vorher(cloud):
    import release
    cloud["antwort"].update(code=1, fehler="HTTP 422\nfatal: geheimwort im Zweig\n")
    b = release.Bericht(leise=True)
    m = [re.compile("geheimwort", re.I)]
    release.ios_starten(b, "pruefung", "ja", cloud["plan"], cloud["repos"], m, "gh")
    assert "| 20 |" in cloud["aufrufe"][0][1]
    assert _buch(cloud) == LAUFBUCH
    texte = " ".join(t for _, t in b.zeilen)
    assert "Laufbuch wieder wie vorher" in texte and "(Meldung verdeckt)" in texte
    assert "geheimwort" not in texte.lower()


@pytest.mark.parametrize("aendern", [
    {"frisch": False},
    {"upstream": False},
    {"vor": 1},
    {"zweig": "sammeln"},
])
def test_cloud_lauf_startet_nicht_ohne_sicheren_stand(cloud, aendern):
    import release
    cloud["repos"]["zmaj-ios-web"].update(aendern)
    b = release.Bericht(leise=True)
    release.ios_starten(b, "store", "ja", cloud["plan"], cloud["repos"], [], "gh")
    assert [a for a, _ in b.zeilen] == ["FEHLER"]
    assert cloud["aufrufe"] == [] and _buch(cloud) == LAUFBUCH


def test_cloud_lauf_freigabe_mit_muster_wird_abgelehnt(cloud):
    import release
    b = release.Bericht(leise=True)
    release.ios_starten(b, "store", "ja Geheimwort", cloud["plan"], cloud["repos"],
                        [re.compile("geheimwort", re.I)], "gh")
    assert [a for a, _ in b.zeilen] == ["FEHLER"]
    assert cloud["aufrufe"] == [] and _buch(cloud) == LAUFBUCH


# ------------------------------------------------------------ Versionen ---
def test_gradle_version():
    import release
    text = 'defaultConfig {\n    versionCode 120\n    versionName "1.6"\n}\n'
    assert release.gradle_version(text) == (120, "1.6")
    with pytest.raises(ValueError):
        release.gradle_version("versionCode 120\n")


def test_ios_versionen():
    import release
    gut = "MARKETING_VERSION = 1.5;\nCURRENT_PROJECT_VERSION = 7;\n" * 2
    assert release.ios_versionen(gut) == ("1.5", 7)
    with pytest.raises(ValueError):
        release.ios_versionen(gut + "MARKETING_VERSION = 1.6;\n")
    with pytest.raises(ValueError):
        release.ios_versionen("MARKETING_VERSION = 1.5;\n")


def test_dateinamen(tmp_path):
    import release
    assert release.test_apk_name("1.6") == "Zmaj_Test_v16.apk"
    assert release.test_apk_name("1.6", "_immer_packen") == "Zmaj_Test_v16_immer_packen.apk"
    assert release.freier_name(str(tmp_path), "a.apk") == "a.apk"
    (tmp_path / "a.apk").write_bytes(b"x")
    assert release.freier_name(str(tmp_path), "a.apk") == "ab.apk"
    (tmp_path / "ab.apk").write_bytes(b"x")
    assert release.freier_name(str(tmp_path), "a.apk") == "ac.apk"


# ------------------------------------------------ Protobuf und AAB ---
def _varint(n):
    aus = bytearray()
    while True:
        b = n & 0x7F
        n >>= 7
        if n:
            aus.append(b | 0x80)
        else:
            aus.append(b)
            return bytes(aus)


def _feld(nr, daten):
    if isinstance(daten, str):
        daten = daten.encode("utf-8")
    return _varint(nr << 3 | 2) + _varint(len(daten)) + daten


def _element(name, attrs=None, kinder=()):
    b = _feld(3, name)
    for k, v in (attrs or {}).items():
        b += _feld(4, _feld(2, k) + _feld(3, v))
    for kind in kinder:
        b += _feld(5, _feld(1, kind))
    return b


def _manifest(code="121", name="1.6", paket="de.smartdragon.zmaj", debug=None, anzeigen="ca-app-pub-1~2"):
    app_attr = {"label": "Zmaj"}
    if debug:
        app_attr["debuggable"] = "true"
    meta = _element("meta-data", {"name": "com.google.android.gms.ads.APPLICATION_ID", "value": anzeigen})
    app = _element("application", app_attr, [meta])
    return _feld(1, _element("manifest", {"package": paket, "versionCode": code, "versionName": name}, [app]))


def test_varint():
    import release
    assert release.varint(b"\xac\x02", 0) == (300, 2)
    assert release.varint(_varint(121), 0) == (121, 1)


def test_manifest_lesen():
    import release
    wurzel = release.knoten(_manifest())
    assert wurzel[0] == "manifest" and wurzel[1]["versionCode"] == "121"
    assert [el[0] for el in release.alle(wurzel, "meta-data")] == ["meta-data"]


def _aab(pfad, manifest, seite, index='{"version": 1, "toene": [{"n": 1}]}'):
    with zipfile.ZipFile(pfad, "w") as z:
        z.writestr("base/manifest/AndroidManifest.xml", manifest)
        z.writestr("base/assets/public/index.html", seite)
        if index is not None:
            z.writestr("base/assets/public/audio/index.json", index)
        z.writestr("base/assets/public/audio/w0001.mp3", b"\xff\xfb")


# Wie im echten Paket v119: iOS-Block mit Googles Testblöcken und die
# App-Store-ID als Platzhalter, beides gilt auf Android nicht.
GUTE_SEITE = ("<script>const ADMOB_TEST = false;\n"
              "const ADMOB_ID_ANDROID = {\n  belohnt: 'ca-app-pub-1111111111111111/2222222222',\n};\n"
              "const ADMOB_ID_IOS = {\n  belohnt: 'ca-app-pub-3940256099942544/1712485313',\n};\n"
              "const CLOUD_AN = true;\nconst APP_VERSION = '1.6';\nconst APPLE_APP_ID = '__APPLE_ID__';</script>")


def test_gutes_aab_hat_keinen_fehler(tmp_path):
    import release
    p = str(tmp_path / "gut.aab")
    _aab(p, _manifest(), GUTE_SEITE)
    ergebnis = release.aab_pruefen(p, 121, "1.6")
    assert [a for a, _ in ergebnis] == ["OK"], ergebnis
    assert "Index: 1" in ergebnis[0][1]


def test_schlechtes_aab_wird_erkannt(tmp_path):
    import release
    p = str(tmp_path / "schlecht.aab")
    seite = GUTE_SEITE.replace("ADMOB_TEST = false", "ADMOB_TEST = true").replace("'1.6'", "'1.6-test'")
    seite = seite.replace("1111111111111111", "3940256099942544") + " __PLATZ_HALTER__"
    _aab(p, _manifest(code="120", paket="de.smartdragon.zmaj.test", debug=True,
                      anzeigen="ca-app-pub-3940256099942544~3347511713"), seite, index=None)
    texte = " ".join(t for a, t in release.aab_pruefen(p, 121, "1.6") if a == "FEHLER")
    for stichwort in ("versionCode 120", ".test", "debuggable", "AdMob-App-ID", "ADMOB_TEST", "APP_VERSION",
                      "1 Platzhalter", "Test-Anzeigen-ID", "index.json"):
        assert stichwort in texte, stichwort


def test_tonzahl_passt_nicht_zum_index(tmp_path):
    import release
    p = str(tmp_path / "ton.aab")
    _aab(p, _manifest(), GUTE_SEITE, index='{"version": 1, "toene": [{"n": 1}, {"n": 2}]}')
    ergebnis = release.aab_pruefen(p, 121, "1.6")
    # Seit 28.11.2026 ein FEHLER: ein Paket mit fehlenden Tönen geht nicht raus.
    assert [a for a, _ in ergebnis] == ["FEHLER", "OK"], ergebnis


def test_leere_admob_id_ist_fehler(tmp_path):
    import release
    p = str(tmp_path / "leer.aab")
    _aab(p, _manifest(anzeigen=" "), GUTE_SEITE)
    texte = " ".join(t for a, t in release.aab_pruefen(p, 121, "1.6") if a == "FEHLER")
    assert "AdMob-App-ID fehlt" in texte


def test_abgeschnittenes_protobuf_ist_ein_fehler():
    import release
    with pytest.raises(ValueError):
        release.varint(b"\x80", 0)
    with pytest.raises(ValueError):
        release.felder(_varint(1 << 3 | 2) + _varint(10) + b"abc")


def test_ohne_android_anzeigenblock_ist_fehler(tmp_path):
    import release
    p = str(tmp_path / "ohne.aab")
    _aab(p, _manifest(), GUTE_SEITE.replace("ADMOB_ID_ANDROID", "ADMOB_ID_ANDERS"))
    texte = " ".join(t for a, t in release.aab_pruefen(p, 121, "1.6") if a == "FEHLER")
    assert "ADMOB_ID_ANDROID 0-mal" in texte


# ------------------------------------------------------------ Protokoll ---
def test_protokoll_legt_an_und_haengt_an(tmp_path, monkeypatch):
    import release
    p = tmp_path / "Pakete_Protokoll.md"
    monkeypatch.setattr(release, "PROTOKOLL", str(p))
    release.protokoll_schreiben("Zmaj_1.6_v121.aab", 121, "1.6", 60731986, "ab" * 32, "geprüft, ok")
    release.protokoll_schreiben("Zmaj_1.7_v122.aab", 122, "1.7", 1000, "cd" * 32, "geprüft, ok")
    text = io.open(str(p), encoding="utf-8", newline="").read()
    assert text.count("| Datum | Datei |") == 1
    assert "| Zmaj_1.6_v121.aab | 121 | 1.6 | 60.731.986 |" in text
    assert text.endswith("| geprüft, ok |\n")
    assert text.index("v121") < text.index("v122")
