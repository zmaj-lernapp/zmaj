# -*- coding: utf-8 -*-
r"""release.py – ein Lauf für alles rund um ein Update.

Warum (28.11.2026): Vor jedem Paket liefen bisher zwanzig einzelne Befehle,
jeder für sich im Chat: Stand der vier Repos, Versionsnummern, Suche nach
privaten Namen, Geheimes, Werkzeuge, Emir-Aufnahmen, Laufbuch, nach dem Bau
das AAB auspacken und prüfen. Das kostete jedes Mal Zeit und viel
Kontingent. Dieses Skript macht es in einem Lauf und druckt am Ende eine
kurze Liste: FEHLER, HINWEIS, OK. Ajdin 28.11.2026: „einen skript schreiben
was das kontigent spart und zeit“.

Aufrufe (aus zmaj-v113, mit dem Python von Thonny):

    release.py                     nur prüfen (Standard)
    release.py --tests             dazu die ganze Testsuite
    release.py --testapp           Test-App bauen -> Release\Zmaj_Test_v16.apk
    release.py --testapp --installieren      ... und per adb aufs Handy
    release.py --aab               Store-Paket bauen, nach Release kopieren,
                                   auspacken und prüfen, ins Protokoll
    release.py --ios               Vorschau: nächster Cloud-Lauf, Build, Befehle
    release.py --ios-starten=store --ok="<Ajdins Wortlaut>"
    release.py --ios-starten=pruefung --ok="<Ajdins Wortlaut>"
    release.py --ohne-netz         ohne git fetch (Stand von origin wie zuletzt geholt)

--aab läuft mit der Testsuite davor (--ohne-tests lässt sie weg), weil ein
Store-Paket nur von grünem Code kommen soll. Gebaut wird nur, wenn die
Prüfung keinen FEHLER fand.

Was das Skript nie tut: pushen, mergen, einreichen, etwas an Google oder
Apple schicken, den adb-Server beenden (sonst ist die WLAN-Verbindung zum
Handy weg), eine Test-App über die Play-Installation spielen. Ein
Cloud-Lauf auf macOS kostet Geld; ihn startet nur --ios-starten, und nur
mit Ajdins Freigabe im Wortlaut (--ok), die als Zeile ins Laufbuch kommt,
bevor der Lauf startet. Die Laufbuch-Zeile bleibt lokal, sie geht mit dem
nächsten Commit der Hülle mit.

Private Suchmuster stehen nur in ..\zugaenge\privat_muster.txt, nie in einem
Repo. Das Skript liest sie zur Laufzeit und nennt bei einem Treffer nur die
Nummer des Musters und die Datei, nie das Muster selbst.
"""
import datetime
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import zipfile

HIER = os.path.dirname(os.path.abspath(__file__))
ZEUGS = os.path.dirname(HIER)
RELEASE = os.path.join(ZEUGS, "Release")
MUSTER_DATEI = os.path.join(ZEUGS, "zugaenge", "privat_muster.txt")
PROTOKOLL = os.path.join(RELEASE, "Pakete_Protokoll.md")
PY = sys.executable

# Die Arbeitskopien: zuerst der Ordner, aus dem dieses Skript läuft (daraus
# wird gebaut; bis 24.12.2026 fehlte er, wenn er nicht zmaj-v113 hieß), dann die
# festen vier. Ob eine davon öffentlich ist, sagt die Adresse von origin
# (huelle_oder_oeffentlich), nicht diese Liste.
REPOS = tuple(dict.fromkeys((os.path.basename(HIER),
                             "zmaj-v113", "zmaj-android", "zmaj-huelle-ios", "zmaj-ios-web")))
IOS_HUELLE = os.path.join(ZEUGS, "zmaj-huelle-ios")
IOS_WEB = os.path.join(ZEUGS, "zmaj-ios-web")
LAUFBUCH = os.path.join(IOS_HUELLE, "ios", "ci_laufbuch.md")
PBXPROJ = os.path.join(IOS_HUELLE, "ios", "App", "App.xcodeproj", "project.pbxproj")
WORKFLOWS = {"pruefung": "ios-pruefung.yml", "store": "ios-store.yml"}

ADB = os.path.join(os.environ.get("LOCALAPPDATA", ""), "Android", "Sdk", "platform-tools", "adb.exe")
BUILD_TOOLS = os.path.join(os.environ.get("LOCALAPPDATA", ""), "Android", "Sdk", "build-tools")
GH_ORTE = (r"C:\Program Files\GitHub CLI\gh.exe",)

TEST_PAKET_ENDUNG = ".test"
TEST_ANZEIGEN_ID = "ca-app-pub-3940256099942544"   # Googles öffentliche Test-ID
# Im Android-Paket mit Absicht unersetzt (28.11.2026, Probelauf gegen v119):
# die App-Store-ID setzt erst der iOS-Bau ein, und der iOS-Anzeigenblock
# trägt bis dahin Googles Testblöcke. Beides gilt auf Android nicht.
NUR_IOS_PLATZHALTER = {"__APPLE_ID__"}
NUR_IOS_ANZEIGEN = r"const ADMOB_ID_IOS = \{.*?\};"
ZMAJ_ADRESSE = "zmaj.lernapp@gmail.com"

# Dateien, die nie in ein Repo gehören. In der Hülle (privat) ist
# dauer_pruefwert.txt erlaubt, dort liegt der Prüfwert seit v102 mit Absicht.
GEHEIM_NAMEN = {"tts_zugang.json", "mail_zugang.json", "cloud_zugang.json", "dauer_pruefwert.txt",
                "keystore.properties", "ios_zugang.xcconfig"}
GEHEIM_ENDUNGEN = (".jks", ".keystore")
NUR_IN_DER_HUELLE = {"dauer_pruefwert.txt"}

# Diese Endungen sind nie Text; sie werden bei der Mustersuche übersprungen.
KEIN_TEXT = (".mp3", ".ogg", ".opus", ".m4a", ".wav", ".webp", ".png", ".jpg", ".jpeg", ".gif", ".ico",
             ".jar", ".aab", ".apk", ".ipa", ".zip", ".pdf", ".ttf", ".otf", ".woff", ".woff2", ".mp4",
             ".so", ".keystore", ".jks", ".pyc")
GROESSTE_TEXTDATEI = 50 * 1024 * 1024

AAB_IN_GRADLE = os.path.join("app", "build", "outputs", "bundle", "release", "app-release.aab")
APK_IN_GRADLE = os.path.join("app", "build", "outputs", "apk", "debug", "app-debug.apk")

SCHALTER = ("--tests", "--testapp", "--installieren", "--immer-packen", "--aab", "--ohne-tests",
            "--ios", "--ohne-netz")
WERT_SCHALTER = ("--ios-starten=", "--ok=")


# ------------------------------------------------------------- Bericht ---
class Bericht:
    """Sammelt die Ergebnisse. Jede Zeile wird sofort gedruckt, am Ende kommt
    die Liste der FEHLER und HINWEISE noch einmal gebündelt."""

    def __init__(self, leise=False):
        self.zeilen = []
        self.leise = leise

    def _neu(self, art, text):
        self.zeilen.append((art, text))
        if not self.leise:
            print("%-7s %s" % (art, text), flush=True)

    def fehler(self, text):
        self._neu("FEHLER", text)

    def hinweis(self, text):
        self._neu("HINWEIS", text)

    def ok(self, text):
        self._neu("OK", text)

    def anzahl(self, art):
        return sum(1 for a, _ in self.zeilen if a == art)

    def hat_fehler(self):
        return self.anzahl("FEHLER") > 0

    def code(self):
        return 1 if self.hat_fehler() else 0

    def zusammenfassung(self):
        aus = ["", "=" * 60,
               "Ergebnis: %d FEHLER, %d HINWEIS, %d OK" % (
                   self.anzahl("FEHLER"), self.anzahl("HINWEIS"), self.anzahl("OK"))]
        for art in ("FEHLER", "HINWEIS"):
            for a, t in self.zeilen:
                if a == art:
                    aus.append("  %-7s %s" % (a, t))
        return "\n".join(aus)


# ----------------------------------------------------------- Argumente ---
def argumente_lesen(argv):
    """Gibt ein dict zurück. Ein unbekannter oder unvollständiger Schalter
    bricht ab, bevor irgendetwas läuft."""
    a = {s: False for s in SCHALTER}
    a["ios_starten"] = None
    a["ok"] = None
    for x in argv:
        if x in SCHALTER:
            a[x] = True
        elif x.startswith("--ios-starten="):
            a["ios_starten"] = x.split("=", 1)[1].strip()
        elif x.startswith("--ok="):
            a["ok"] = x.split("=", 1)[1].strip()
        else:
            raise SystemExit("Unbekannter Schalter: %s\nErlaubt: %s, %s" % (
                x, " ".join(SCHALTER), " ".join(s + "..." for s in WERT_SCHALTER)))
    if a["--installieren"] and not a["--testapp"]:
        raise SystemExit("--installieren geht nur zusammen mit --testapp.")
    if a["--immer-packen"] and not a["--testapp"]:
        raise SystemExit("--immer-packen geht hier nur mit --testapp (Store-Pakete packen nicht immer).")
    if a["--testapp"] and a["--aab"]:
        raise SystemExit("--testapp und --aab bitte getrennt aufrufen: beide bauen in dieselbe Hülle.")
    if sum((a["--testapp"], a["--aab"], a["ios_starten"] is not None)) > 1:
        # Ein Lauf, ein Bau: sonst startete ein bezahlter Cloud-Lauf, obwohl
        # der Android-Bau davor gescheitert ist (28.11.2026).
        raise SystemExit("Bitte nur eins: --testapp, --aab oder --ios-starten=.")
    if a["ios_starten"] is not None:
        if a["ios_starten"] not in WORKFLOWS:
            raise SystemExit("--ios-starten= braucht pruefung oder store.")
        if not a["ok"]:
            raise SystemExit("Ein Cloud-Lauf kostet Geld: --ok=\"<Ajdins Freigabe im Wortlaut>\" fehlt.")
    elif a["ok"] is not None:
        raise SystemExit("--ok= gehört zu --ios-starten=.")
    if a["--aab"] and not a["--ohne-tests"]:
        a["--tests"] = True
    return a


# ------------------------------------------------------------- Helfer ---
def ausfuehren(befehl, ordner=None, zeit=120, shell=False):
    """(code, ausgabe, fehler). Ein fehlendes Programm oder eine
    Zeitüberschreitung gibt code None statt einer Ausnahme."""
    try:
        e = subprocess.run(befehl, cwd=ordner, capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=zeit, shell=shell)
    except (OSError, subprocess.TimeoutExpired) as f:
        return None, "", str(f)
    return e.returncode, e.stdout, e.stderr


def git(ordner, *args, zeit=60):
    return ausfuehren(["git", "-C", ordner] + list(args), zeit=zeit)


def sha256(pfad):
    h = hashlib.sha256()
    with open(pfad, "rb") as f:
        for teil in iter(lambda: f.read(1 << 20), b""):
            h.update(teil)
    return h.hexdigest()


def zeilenende(text):
    return "\r\n" if "\r\n" in text[:3000] else "\n"


def heute():
    return datetime.date.today().strftime("%d.%m.%Y")


# ----------------------------------------------------- private Muster ---
def muster_lesen(pfad=MUSTER_DATEI):
    """Liste kompilierter Ausdrücke (Groß/Klein egal). Leere Zeilen und
    #-Zeilen zählen nicht. Ein kaputter Ausdruck bricht ab, ohne ihn zu
    zeigen: die Datei ist privat. utf-8-sig, weil der Windows-Editor gern
    ein BOM davorsetzt; sonst hinge es am ersten Muster (28.11.2026)."""
    with io.open(pfad, encoding="utf-8-sig") as f:
        zeilen = [z.strip() for z in f]
    aus = []
    for z in zeilen:
        if not z or z.startswith("#"):
            continue
        try:
            aus.append(re.compile(z, re.I))
        except re.error:
            raise ValueError("Muster Nr. %d in privat_muster.txt ist kein gültiger Ausdruck." % (len(aus) + 1))
    if not aus:
        raise ValueError("privat_muster.txt enthält kein Muster.")
    return aus


def muster_treffer(text, muster):
    """Nummern (ab 1) der Muster, die im Text vorkommen."""
    return [i + 1 for i, m in enumerate(muster) if m.search(text)]


def pfad_zeigen(pfad, muster):
    """Ein Pfad, der selbst ein Muster enthält, wird nicht ausgegeben."""
    return "(Pfad verdeckt)" if muster and muster_treffer(pfad, muster) else pfad


def letzte_zeile(text, muster=None, leer="ohne Meldung"):
    """Letzte nichtleere Zeile einer Programm-Meldung (git, gh, adb). Eine
    Meldung mit einem Muster darin wird verdeckt: git nennt gern Pfade und
    Zweignamen, gh die Commit-Nachricht."""
    zeilen = [z.strip() for z in (text or "").splitlines() if z.strip()]
    if not zeilen:
        return leer
    return "(Meldung verdeckt)" if muster and muster_treffer(zeilen[-1], muster) else zeilen[-1]


# --------------------------------------------------------------- Repos ---
def ist_huelle(adresse):
    """Die private Hülle liegt in zmaj-lernapp/zmaj-huelle. Alles andere,
    auch eine unbekannte Adresse, wird streng wie öffentlich geprüft."""
    return bool(re.search(r"/zmaj-huelle(\.git)?/?$", (adresse or "").strip()))


def geheim_verboten(pfad, huelle):
    """Ob eine (versionierte oder hinzufügbare) Datei ein Fehler ist.
    Vorlagen mit .beispiel / .BEISPIEL im Namen sind erlaubt."""
    name = os.path.basename(pfad.replace("\\", "/"))
    if "beispiel" in name.lower():
        return False
    if name in GEHEIM_NAMEN:
        return not (huelle and name in NUR_IN_DER_HUELLE)
    return name.lower().endswith(GEHEIM_ENDUNGEN)


def alt_ordner(pfad):
    """Oberster Sicherungsordner (audio_emir/_alt..., _alt_...) im Pfad oder
    None. Solche Ordner gehören nie ins Repo."""
    teile = pfad.replace("\\", "/").split("/")[:-1]
    for i, teil in enumerate(teile):
        if teil.startswith("_alt"):
            return "/".join(teile[:i + 1])
    return None


def ist_alt_ordner(pfad):
    return alt_ordner(pfad) is not None


def git_liste(ordner, *args):
    code, aus, _ = git(ordner, *args)
    if code != 0:
        return None
    return [p for p in aus.split("\0") if p]


def text_lesen(pfad):
    """Inhalt als Text oder None für Binärdateien und Riesen. UTF-16 mit BOM
    (PowerShell 5.1 schreibt mit `>` so) wird gelesen, nicht als binär
    übersprungen: sonst rutschte ein Name in so einer Datei durch."""
    if pfad.lower().endswith(KEIN_TEXT):
        return None
    try:
        if os.path.getsize(pfad) > GROESSTE_TEXTDATEI:
            return None
        with open(pfad, "rb") as f:
            roh = f.read()
    except OSError:
        return None
    if roh[:2] in (b"\xff\xfe", b"\xfe\xff"):
        return roh.decode("utf-16", "replace")
    if b"\0" in roh[:8000]:
        return None
    return roh.decode("utf-8", "replace")


def commits_lesen(ordner):
    """Commits, die noch nicht auf origin sind (Autor, Adresse, Nachricht).
    Ohne Upstream die letzten 30. None, wenn git gar nichts liefert; das
    ist ein FEHLER, keine leere Liste (sonst hieße es „0 Treffer“)."""
    form = "--format=%H%x00%an%x00%ae%x00%cn%x00%ce%x00%B%x1e"
    code, aus, _ = git(ordner, "log", "@{u}..HEAD", form)
    if code != 0:
        code, aus, _ = git(ordner, "log", "-n", "30", form)
        if code != 0:
            return None
    aus_liste = []
    for block in aus.split("\x1e"):
        teile = block.strip("\n").split("\0")
        if len(teile) >= 6:
            aus_liste.append({"sha": teile[0][:7], "autor": teile[1], "adresse": teile[2],
                              "committer": teile[3], "c_adresse": teile[4], "text": teile[5]})
    return aus_liste


def status_pfade(roh):
    """Pfade aus `git status --porcelain -z`. Bei Umbenennen (R) und Kopieren
    (C) folgt der alte Pfad als eigener Eintrag; der wird übersprungen.
    Ohne -z setzte git Pfade mit Umlauten in Anführungszeichen und \\-Folgen,
    dann griff weder die Muster- noch die Geheim-Prüfung (28.11.2026)."""
    teile = (roh or "").split("\0")
    pfade, i = [], 0
    while i < len(teile):
        eintrag = teile[i]
        i += 1
        if len(eintrag) < 4:
            continue
        pfade.append(eintrag[3:])
        if "R" in eintrag[:2] or "C" in eintrag[:2]:
            i += 1
    return pfade


def repo_pruefen(b, name, muster, netz=True):
    """Ein Repo prüfen. Jeder git-Aufruf, der scheitert, ist ein FEHLER:
    ein stilles „0 Treffer“ nach einem kaputten Aufruf wäre schlimmer als
    gar keine Prüfung (Befund des Prüfers, 28.11.2026)."""
    ordner = os.path.join(ZEUGS, name)
    if not os.path.isdir(ordner):
        b.fehler("%s: Ordner fehlt, nicht geprüft." % name)
        return None
    code, adresse, _ = git(ordner, "remote", "get-url", "origin")
    if code != 0:
        b.fehler("%s: kein Git-Repo oder kein origin." % name)
        return None
    huelle = ist_huelle(adresse)
    art = "Hülle, privat" if huelle else "öffentlich"
    frisch = False
    if netz:
        code, _, fehler = git(ordner, "fetch", "--quiet", "origin", zeit=120)
        frisch = code == 0
        if not frisch:
            b.hinweis("%s: git fetch ging nicht (%s); Stand von origin ist der zuletzt geholte."
                      % (name, letzte_zeile(fehler, muster)))
    code1, zweig, _ = git(ordner, "rev-parse", "--abbrev-ref", "HEAD")
    code2, kopf, _ = git(ordner, "rev-parse", "--short", "HEAD")
    if code1 or code2:
        b.fehler("%s: git rev-parse ging nicht (noch kein Commit?)." % name)
        return None
    zweig, kopf = zweig.strip(), kopf.strip()
    zweig_zeigen = pfad_zeigen(zweig, muster)

    # Sauber? Geänderte Dateien nennen (höchstens fünf).
    code, status, _ = git(ordner, "status", "--porcelain", "-z")
    if code != 0:
        b.fehler("%s: git status ging nicht." % name)
        return None
    geaendert = status_pfade(status)
    if geaendert:
        liste = ", ".join(pfad_zeigen(p, muster) for p in geaendert[:5])
        b.hinweis("%s: %d Pfad(e) nicht committet: %s%s" % (
            name, len(geaendert), liste, " ..." if len(geaendert) > 5 else ""))

    # Vor oder hinter origin?
    code, zahlen, _ = git(ordner, "rev-list", "--left-right", "--count", "HEAD...@{u}")
    vor = hinter = 0
    upstream = code == 0 and len(zahlen.split()) == 2
    if upstream:
        vor, hinter = (int(x) for x in zahlen.split())
        if vor:
            b.hinweis("%s: %d Commit(s) noch nicht gepusht." % (name, vor))
        if hinter:
            b.hinweis("%s: origin hat %d Commit(s), die hier fehlen." % (name, hinter))
    else:
        b.hinweis("%s: Zweig %s hat keinen Upstream." % (name, zweig_zeigen))

    # Geheimes und private Muster in allem, was versioniert ist oder mit
    # `git add -A` hinzukäme.
    versioniert = git_liste(ordner, "ls-files", "-z")
    if versioniert is None:
        b.fehler("%s: git ls-files ging nicht, nichts durchsucht." % name)
        return None
    if not versioniert:
        b.fehler("%s: keine einzige versionierte Datei, das ist kein Arbeitsstand." % name)
        return None
    neu = git_liste(ordner, "ls-files", "-z", "--others", "--exclude-standard")
    if neu is None:
        b.fehler("%s: git ls-files --others ging nicht; neue Dateien ungeprüft." % name)
        neu = []
    for p in versioniert + neu:
        if geheim_verboten(p, huelle):
            wo = "versioniert" if p in versioniert else "nicht ignoriert"
            b.fehler("%s: Geheimes %s: %s" % (name, wo, pfad_zeigen(p, muster)))
    alt = sorted({alt_ordner(p) for p in neu if ist_alt_ordner(p)})
    if alt:
        b.hinweis("%s: %d _alt-Ordner nicht ignoriert, nie hinzufügen: %s" % (
            name, len(alt), ", ".join(pfad_zeigen(a, muster) for a in alt[:3])))
    treffer = uebersprungen = 0
    if muster:
        for p in versioniert + neu:
            if muster_treffer(p, muster):
                b.fehler("%s: Muster im Dateinamen einer Datei (Pfad verdeckt)." % name)
                treffer += 1
                continue
            text = text_lesen(os.path.join(ordner, p))
            if text is None:
                uebersprungen += 1
                continue
            for nr in muster_treffer(text, muster):
                b.fehler("%s: Muster Nr. %d: Treffer in Datei %s" % (name, nr, p))
                treffer += 1
        commits = commits_lesen(ordner)
        if commits is None:
            b.fehler("%s: Commits nicht lesbar, Nachrichten ungeprüft." % name)
            commits = []
        for c in commits:
            kopfzeilen = "\n".join((c["autor"], c["adresse"], c["committer"], c["c_adresse"]))
            for nr in muster_treffer(kopfzeilen, muster):
                b.fehler("%s: Muster Nr. %d: Treffer in Autor/Adresse von Commit %s" % (name, nr, c["sha"]))
                treffer += 1
            for nr in muster_treffer(c["text"], muster):
                b.fehler("%s: Muster Nr. %d: Treffer in der Nachricht von Commit %s" % (name, nr, c["sha"]))
                treffer += 1
            if not huelle and ZMAJ_ADRESSE not in (c["adresse"], c["c_adresse"]):
                b.hinweis("%s: Commit %s hat nicht die Zmaj-Adresse als Autor." % (name, c["sha"]))
        code, adresse_jetzt, _ = git(ordner, "config", "user.email")
        for nr in muster_treffer(adresse_jetzt if code == 0 else "", muster):
            b.fehler("%s: Muster Nr. %d: in git config user.email (der nächste Commit trüge es)." % (name, nr))
            treffer += 1
    b.ok("%s (%s): Zweig %s @ %s, %d Dateien durchsucht, %d Treffer%s." % (
        name, art, zweig_zeigen, kopf, len(versioniert) + len(neu), treffer,
        ", %d ohne Text übersprungen" % uebersprungen if uebersprungen else ""))
    return {"name": name, "ordner": ordner, "huelle": huelle, "zweig": zweig, "kopf": kopf,
            "vor": vor, "hinter": hinter, "sauber": not geaendert,
            "frisch": frisch, "upstream": upstream}


# ------------------------------------------------------------ Versionen ---
VERSION_CODE = re.compile(r"\bversionCode\s+(\d+)")
VERSION_NAME = re.compile(r'\bversionName\s+"([^"\r\n]*)"')


def gradle_version(text):
    """(versionCode, versionName) aus build.gradle; ValueError, wenn eins fehlt."""
    c = VERSION_CODE.search(text)
    n = VERSION_NAME.search(text)
    if not c or not n:
        raise ValueError("versionCode oder versionName nicht gefunden")
    return int(c.group(1)), n.group(1)


def ios_versionen(text):
    """(MARKETING_VERSION, CURRENT_PROJECT_VERSION) aus project.pbxproj.
    ValueError, wenn sie fehlen oder Debug und Release verschieden sind."""
    mv = set(re.findall(r"MARKETING_VERSION = ([^;\s]+);", text))
    cv = set(re.findall(r"CURRENT_PROJECT_VERSION = (\d+);", text))
    if len(mv) != 1 or len(cv) != 1:
        raise ValueError("MARKETING_VERSION oder CURRENT_PROJECT_VERSION fehlt oder ist uneinheitlich")
    return mv.pop(), int(cv.pop())


def test_apk_name(versionsname, endung=""):
    """1.6 -> Zmaj_Test_v16.apk (wie Zmaj_Test_v15.apk für 1.5)."""
    return "Zmaj_Test_v%s%s.apk" % (versionsname.replace(".", ""), endung)


def freier_name(ordner, name):
    """Gibt es die Datei schon, kommt b, c, ... dahinter (Zmaj_Test_v15b.apk),
    statt sie zu überschreiben."""
    if not os.path.exists(os.path.join(ordner, name)):
        return name
    stamm, endung = os.path.splitext(name)
    for z in "bcdefghijklmnopqrstuvwxyz":
        neu = "%s%s%s" % (stamm, z, endung)
        if not os.path.exists(os.path.join(ordner, neu)):
            return neu
    raise SystemExit("Zu viele Fassungen von %s in %s." % (name, ordner))


def versionen_pruefen(b, ab):
    """Android und iPhone nebeneinander, mit den nächsten Nummern."""
    info = {}
    try:
        with io.open(ab.BUILD_GRADLE, encoding="utf-8") as f:
            code, name = gradle_version(f.read())
        naechste = ab.naechste_versionsnummer(code)
        info.update(code=code, name=name, naechste=naechste)
        aab = "Zmaj_%s_v%d.aab" % (name, naechste)
        b.ok("Android: versionCode %d, versionName %s. Nächstes AAB: %s, nächste Test-App: %s." % (
            code, name, aab, freier_name(RELEASE, test_apk_name(name))))
        if os.path.exists(os.path.join(RELEASE, aab)):
            b.fehler("Android: %s liegt schon in Release; die Nummer ist verbraucht." % aab)
    except (OSError, ValueError, SystemExit) as f:
        b.fehler("Android: build.gradle nicht lesbar (%s)." % f)
    try:
        with io.open(PBXPROJ, encoding="utf-8") as f:
            mv, cv = ios_versionen(f.read())
        info.update(ios_version=mv, ios_build=cv)
        b.ok("iPhone: MARKETING_VERSION %s, CURRENT_PROJECT_VERSION %d." % (mv, cv))
        if info.get("name") and mv != info["name"]:
            b.hinweis("iPhone steht auf %s, Android auf %s: vor dem nächsten Store-Lauf "
                      "MARKETING_VERSION anheben." % (mv, info["name"]))
    except (OSError, ValueError) as f:
        b.hinweis("iPhone: project.pbxproj nicht lesbar (%s)." % f)
    return info


def ios_web_pruefen(b):
    """Fehlen dem Zweig ios-web Commits vom Sammelzweig? Der Cloud-Bau holt
    die Web-Seite von dort."""
    if not os.path.isdir(IOS_WEB):
        return
    _, sammel, _ = git(HIER, "rev-parse", "--abbrev-ref", "HEAD")
    sammel = sammel.strip()
    code, zahl, _ = git(IOS_WEB, "rev-list", "--count", "HEAD..origin/" + sammel)
    if code != 0:
        b.hinweis("ios-web: Vergleich mit origin/%s ging nicht (noch nicht gepusht?)." % sammel)
    elif int(zahl.strip() or 0):
        b.hinweis("ios-web: %s Commit(s) von origin/%s fehlen dort; vor einem iPhone-Bau nachziehen."
                  % (zahl.strip(), sammel))
    else:
        b.ok("ios-web enthält alles von origin/%s." % sammel)


# ---------------------------------------------------------- Werkzeuge ---
def aapt2_finden():
    if not os.path.isdir(BUILD_TOOLS):
        return None
    def schluessel(v):
        return [int(x) if x.isdigit() else 0 for x in re.split(r"[.\-]", v)]
    for v in sorted(os.listdir(BUILD_TOOLS), key=schluessel, reverse=True):
        p = os.path.join(BUILD_TOOLS, v, "aapt2.exe")
        if os.path.isfile(p):
            return p
    return None


def gh_finden():
    for p in GH_ORTE:
        if os.path.isfile(p):
            return p
    return shutil.which("gh")


def werkzeuge_pruefen(b, ab):
    da = {"Java": ab.java_finden(), "ffmpeg": ab.ffmpeg_finden(),
          "adb": ADB if os.path.isfile(ADB) else shutil.which("adb"),
          "aapt2": aapt2_finden(), "gh": gh_finden()}
    fehlt = [k for k, v in da.items() if not v]
    if fehlt:
        for k in fehlt:
            (b.fehler if k == "Java" else b.hinweis)("Werkzeug fehlt: %s." % k)
    b.ok("Werkzeuge da: %s." % ", ".join(k for k, v in da.items() if v))
    return da


def emir_pruefen(b, ab):
    zahlen = {}
    for name, ordner in (("Android", ab.EMIR),
                         ("iPhone", os.path.join(IOS_HUELLE, "audio_emir"))):
        if os.path.isdir(ordner):
            zahlen[name] = sum(1 for d in os.listdir(ordner) if ab.EMIR_DATEI.fullmatch(d))
    if len(set(zahlen.values())) > 1:
        b.hinweis("Emir-Aufnahmen ungleich: %s." % ", ".join("%s %d" % kv for kv in zahlen.items()))
    elif zahlen:
        b.ok("Emir-Aufnahmen: %s." % ", ".join("%s %d" % kv for kv in zahlen.items()))
    else:
        b.hinweis("Keine Emir-Aufnahmen gefunden.")


def platz_pruefen(b):
    frei = shutil.disk_usage(ZEUGS).free / 1024 ** 3
    if frei < 2:
        b.fehler("Nur %.1f GB frei; ein Bau braucht mehr." % frei)
    elif frei < 5:
        b.hinweis("Nur %.1f GB frei." % frei)
    else:
        b.ok("%.0f GB frei." % frei)


# ----------------------------------------------------------- Laufbuch ---
STORE_UEBERSCHRIFT = "## Store-Lauf"
PRUEF_ZEILE = re.compile(r"^\| (\d+) \|", re.M)
STORE_ZEILE = re.compile(r"^\| S(\d+) \|", re.M)


def laufbuch_teilen(text):
    """(Prüflauf-Teil, Store-Teil). Ohne Store-Überschrift ist der zweite leer."""
    i = text.find(STORE_UEBERSCHRIFT)
    return (text, "") if i < 0 else (text[:i], text[i:])


def naechster_pruef_lauf(text):
    pruef, _ = laufbuch_teilen(text)
    nummern = [int(n) for n in PRUEF_ZEILE.findall(pruef)]
    return max(nummern) + 1 if nummern else 1


def naechster_store(text, projekt_build=0):
    """(nächste S-Nummer, nächster Build). Der Build liegt über dem höchsten
    im Laufbuch und über CURRENT_PROJECT_VERSION, weil Apple keine Nummer
    zweimal annimmt."""
    _, store = laufbuch_teilen(text)
    nummern, builds = [], [projekt_build]
    for zeile in store.splitlines():
        m = STORE_ZEILE.match(zeile)
        if not m:
            continue
        nummern.append(int(m.group(1)))
        zellen = [z.strip() for z in zeile.split("|")]
        if len(zellen) > 5:
            b = re.match(r"\d+", zellen[5])
            if b:
                builds.append(int(b.group(0)))
    return (max(nummern) + 1 if nummern else 1), max(builds) + 1


def zeile_einfuegen(text, zeile, store):
    """Setzt eine Tabellenzeile hinter die letzte der passenden Tabelle und
    behält das Zeilenende der Datei."""
    nl = zeilenende(text)
    pruef, store_teil = laufbuch_teilen(text)
    teil, muster = (store_teil, STORE_ZEILE) if store else (pruef, PRUEF_ZEILE)
    treffer = list(muster.finditer(teil))
    if not treffer:
        raise ValueError("Tabelle im Laufbuch nicht gefunden")
    ende = teil.find("\n", treffer[-1].start())
    if ende < 0:
        # Letzte Tabellenzeile ohne Zeilenende am Dateiende: sonst klebte die
        # neue Zeile hinten an der alten (28.11.2026).
        neu_teil = teil + nl + zeile + nl
    else:
        neu_teil = teil[:ende + 1] + zeile + nl + teil[ende + 1:]
    return (pruef + neu_teil) if store else (neu_teil + store_teil)


def zelle(text):
    return text.replace("|", "/").replace("\r", " ").replace("\n", " ").strip()


def laufbuch_zeile(art, nummer, commit, ok, build=None, datum=None):
    datum = datum or heute()
    if art == "store":
        zweck = "Store-Lauf aus release.py, Build %d (Ajdin: „%s“)" % (build, zelle(ok))
        return "| S%d | %s | %s | %s | %d | – | läuft |" % (nummer, datum, zweck, commit, build)
    zweck = "Prüflauf aus release.py (Ajdin: „%s“)" % zelle(ok)
    return "| %d | %s | release.py | %s | %s | – | läuft |" % (nummer, datum, zweck, commit)


def ios_plan(b, info):
    """Was der nächste Cloud-Lauf wäre. Startet nichts."""
    try:
        with io.open(LAUFBUCH, encoding="utf-8", newline="") as f:
            text = f.read()
    except OSError as f:
        b.fehler("Laufbuch nicht lesbar (%s)." % f)
        return None
    pruef = naechster_pruef_lauf(text)
    store, build = naechster_store(text, info.get("ios_build", 0))
    _, kopf, _ = git(IOS_HUELLE, "rev-parse", "--short", "HEAD")
    plan = {"text": text, "pruef": pruef, "store": store, "build": build, "commit": kopf.strip()}
    b.ok("iPhone-Plan: nächster Prüflauf %d, nächster Store-Lauf S%d mit Build %d (Hülle @ %s)." % (
        pruef, store, build, plan["commit"]))
    print("\n  Prüflauf:  release.py --ios-starten=pruefung --ok=\"<Ajdins Wortlaut>\"")
    print("             = gh workflow run %s --ref ios -f web_zweig=ios-web" % WORKFLOWS["pruefung"])
    print("  Store-Lauf: release.py --ios-starten=store --ok=\"<Ajdins Wortlaut>\"")
    print("             = gh workflow run %s --ref ios -f build_nummer=%d -f web_zweig=ios-web"
          % (WORKFLOWS["store"], build))
    print("  Ergebnis danach im Zweig ios-ci-ergebnisse: neuester/ bzw. store/neuester/zusammenfassung.md\n")
    return plan


def ios_starten(b, art, ok, plan, repos, muster, gh):
    """Schreibt die Laufbuch-Zeile und startet den Cloud-Lauf. Geht das
    Starten schief, kommt die alte Fassung des Laufbuchs zurück."""
    if muster_treffer(ok, muster):
        b.fehler("Der --ok-Text enthält ein privates Muster; so kommt er nicht ins Laufbuch.")
        return
    for name, zweig in (("zmaj-huelle-ios", "ios"), ("zmaj-ios-web", "ios-web")):
        r = repos.get(name)
        if not r:
            b.fehler("%s fehlt; der Cloud-Lauf baut von dort." % name)
            return
        if not (r.get("upstream") and r.get("frisch")):
            # Ohne frisches fetch hieße „0 vor, 0 hinter“ nur: wie beim
            # letzten Holen. Ein bezahlter Lauf baut aber GitHubs Stand.
            b.fehler("%s: Stand von origin unbekannt; ohne frisches fetch (oder mit --ohne-netz) "
                     "wird nichts gestartet." % name)
            return
        if r["zweig"] != zweig or r["vor"] or r["hinter"]:
            b.fehler("%s: Zweig %s muss genau origin/%s sein (der Cloud-Lauf baut, was auf GitHub liegt)."
                     % (name, pfad_zeigen(r["zweig"], muster), zweig))
            return
    if not gh:
        b.fehler("gh fehlt.")
        return
    workflow = os.path.join(IOS_HUELLE, ".github", "workflows", WORKFLOWS[art])
    if not os.path.isfile(workflow):
        b.fehler("Workflow %s fehlt in der Hülle." % WORKFLOWS[art])
        return
    if art == "store":
        nummer, zeile = plan["store"], laufbuch_zeile("store", plan["store"], plan["commit"], ok, plan["build"])
        befehl = [gh, "workflow", "run", WORKFLOWS[art], "--ref", "ios",
                  "-f", "build_nummer=%d" % plan["build"], "-f", "web_zweig=ios-web"]
    else:
        nummer, zeile = plan["pruef"], laufbuch_zeile("pruefung", plan["pruef"], plan["commit"], ok)
        befehl = [gh, "workflow", "run", WORKFLOWS[art], "--ref", "ios", "-f", "web_zweig=ios-web"]
    alt = plan["text"]
    neu = zeile_einfuegen(alt, zeile, art == "store")
    with io.open(LAUFBUCH, "w", encoding="utf-8", newline="") as f:
        f.write(neu)
    code, aus, fehler = ausfuehren(befehl, ordner=IOS_HUELLE, zeit=120)
    if code != 0:
        with io.open(LAUFBUCH, "w", encoding="utf-8", newline="") as f:
            f.write(alt)
        b.fehler("Cloud-Lauf nicht gestartet (%s); Laufbuch wieder wie vorher."
                 % letzte_zeile(fehler or aus, muster))
        return
    b.ok("Cloud-Lauf %s gestartet; Laufbuch-Zeile %s%d steht lokal (mit dem nächsten Hüllen-Commit sichern)."
         % (WORKFLOWS[art], "S" if art == "store" else "", nummer))


# --------------------------------------------------------- AAB lesen ---
# Das Manifest im AAB ist ein Protocol Buffer (aapt2 proto), kein
# Binär-XML wie in der APK. bundletool bräuchte Java und eine Jar-Datei;
# die paar Felder hier liest der kleine Leser unten selbst (28.11.2026,
# vorher Wegwerfskript aab_pruefen.py, mit dem v119 geprüft wurde).
def varint(b, i):
    n = s = 0
    while True:
        if i >= len(b):
            raise ValueError("Varint abgeschnitten")
        c = b[i]
        i += 1
        n |= (c & 0x7F) << s
        s += 7
        if c < 0x80:
            return n, i


def felder(b):
    i, aus = 0, []
    while i < len(b):
        k, i = varint(b, i)
        f, t = k >> 3, k & 7
        if t == 0:
            v, i = varint(b, i)
        elif t == 2:
            n, i = varint(b, i)
            v = b[i:i + n]
            i += n
        elif t == 5:
            v = b[i:i + 4]
            i += 4
        elif t == 1:
            v = b[i:i + 8]
            i += 8
        else:
            raise ValueError("Wire-Typ %d" % t)
        if i > len(b):
            # Ein abgeschnittenes Feld lieferte sonst still ein kürzeres v.
            raise ValueError("Feld %d abgeschnitten" % f)
        aus.append((f, t, v))
    return aus


def element(b):
    """XmlElement -> (name, {attr: wert}, [kinder])"""
    name, attrs, kinder = "", {}, []
    for f, t, v in felder(b):
        if f == 3 and t == 2:
            name = v.decode("utf-8")
        elif f == 4 and t == 2:
            an, aw = "", ""
            for f2, t2, v2 in felder(v):
                if f2 == 2 and t2 == 2:
                    an = v2.decode("utf-8")
                elif f2 == 3 and t2 == 2:
                    aw = v2.decode("utf-8")
            attrs[an] = aw
        elif f == 5 and t == 2:
            for f2, t2, v2 in felder(v):
                if f2 == 1 and t2 == 2:
                    kinder.append(element(v2))
    return name, attrs, kinder


def knoten(b):
    for f, t, v in felder(b):
        if f == 1 and t == 2:
            return element(v)
    raise ValueError("kein Element")


def alle(el, name):
    if el[0] == name:
        yield el
    for k in el[2]:
        yield from alle(k, name)


def aab_pruefen(pfad, code, name):
    """Liste von (art, text) für ein Store-AAB: Nummern, kein Debug, keine
    Testanzeigen, keine Platzhalter, Emir-Ton dabei."""
    aus = []
    with zipfile.ZipFile(pfad) as z:
        namen = z.namelist()
        wurzel = knoten(z.read("base/manifest/AndroidManifest.xml"))
        ma = wurzel[1]
        app_el = next(alle(wurzel, "application"), None)
        if app_el is None:
            aus.append(("FEHLER", "AAB: application-Element fehlt."))
        app = app_el[1] if app_el else {}
        if ma.get("versionCode") != str(code):
            aus.append(("FEHLER", "AAB: versionCode %s statt %d." % (ma.get("versionCode"), code)))
        if ma.get("versionName") != name:
            aus.append(("FEHLER", "AAB: versionName %s statt %s." % (ma.get("versionName"), name)))
        if (ma.get("package") or "").endswith(TEST_PAKET_ENDUNG):
            aus.append(("FEHLER", "AAB: Paketname endet auf .test."))
        for k in ("debuggable", "testOnly"):
            if app.get(k) in ("true", "-1"):
                aus.append(("FEHLER", "AAB: %s ist gesetzt." % k))
        meta = {a.get("name"): a.get("value") for _, a, _ in alle(wurzel, "meta-data")}
        admob = (meta.get("com.google.android.gms.ads.APPLICATION_ID") or "").strip()
        if not admob:
            # Ohne App-ID stürzt das AdMob-SDK beim Start ab.
            aus.append(("FEHLER", "AAB: AdMob-App-ID fehlt."))
        elif TEST_ANZEIGEN_ID in admob:
            aus.append(("FEHLER", "AAB: AdMob-App-ID ist die Test-ID."))
        pub = "base/assets/public/"
        texte = {n[len(pub):]: z.read(n).decode("utf-8", "replace")
                 for n in namen if n.startswith(pub) and n.endswith((".html", ".js"))}
        alles = "\n".join(texte.values())
        test_an = re.findall(r"const ADMOB_TEST = (\w+);", alles)
        if test_an != ["false"]:
            aus.append(("FEHLER", "AAB: ADMOB_TEST ist %s statt genau einmal false." % (test_an or "nicht da")))
        if re.findall(r"const CLOUD_AN = (\w+);", alles) != ["true"]:
            aus.append(("FEHLER", "AAB: CLOUD_AN ist nicht genau einmal true."))
        versionen = re.findall(r"APP_VERSION\s*=\s*['\"]([^'\"]*)['\"]", alles)
        if versionen != [name]:
            aus.append(("FEHLER", "AAB: APP_VERSION %s statt %s." % (versionen, name)))
        platzhalter = sorted(set(re.findall(r"__[A-Z][A-Z_]{3,}__", alles)) - NUR_IOS_PLATZHALTER)
        if platzhalter:
            aus.append(("FEHLER", "AAB: %d Platzhalter nicht ersetzt." % len(platzhalter)))
        android_ids = re.findall(r"const ADMOB_ID_ANDROID = \{.*?\};", alles, re.S)
        if len(android_ids) != 1:
            aus.append(("FEHLER", "AAB: ADMOB_ID_ANDROID %d-mal statt genau einmal." % len(android_ids)))
        test_ids = [n for n, t in texte.items() if TEST_ANZEIGEN_ID in re.sub(NUR_IOS_ANZEIGEN, "", t, flags=re.S)]
        if test_ids:
            aus.append(("FEHLER", "AAB: Test-Anzeigen-ID in %s." % ", ".join(test_ids[:3])))
        ton = [n for n in namen if n.startswith(pub + "audio/") and not n.endswith("/")]
        eintraege = None
        if pub + "audio/index.json" not in namen:
            aus.append(("FEHLER", "AAB: audio/index.json fehlt."))
        else:
            try:
                index = json.loads(z.read(pub + "audio/index.json").decode("utf-8"))
                eintraege = len(index["toene"])
            except (ValueError, TypeError, KeyError):
                aus.append(("FEHLER", "AAB: audio/index.json ist kein gültiges JSON mit „toene“."))
            # Jeder Ton im Index ist eine Datei, dazu kommt index.json selbst
            # (v119: 10.191 Einträge, 10.192 Dateien).
            if eintraege is not None and eintraege + 1 != len(ton):
                aus.append(("FEHLER", "AAB: %d Tondateien, aber %d Einträge im Index." % (len(ton), eintraege)))
        debug = [n for n in namen if re.search(r"(?i)LeakCanary|androidTest|/debug/", n)]
        if debug:
            aus.append(("FEHLER", "AAB: %d Debug-Dateien (%s)." % (len(debug), debug[0])))
        aus.append(("OK", "AAB: %s, versionCode %s, versionName %s, %d Tondateien (Index: %s), %d Seiten-Dateien." % (
            ma.get("package"), ma.get("versionCode"), ma.get("versionName"), len(ton),
            "?" if eintraege is None else eintraege, len(texte))))
    return aus


# ---------------------------------------------------------------- Bauen ---
def tests_laufen(b):
    print("\nTestsuite läuft (gut 5 Minuten) ...", flush=True)
    code, aus, fehler = ausfuehren([PY, "-m", "pytest", "-q", "-p", "no:cacheprovider"],
                                   ordner=HIER, zeit=1800)
    letzte = [z for z in (aus or "").splitlines() if z.strip()][-1:] or ["ohne Ausgabe"]
    if code == 0:
        b.ok("Tests: %s" % letzte[0].strip("= "))
    else:
        b.fehler("Tests: %s (pytest -q zeigt die Einzelheiten)." % letzte[0].strip("= "))


def app_bauen_rufen(*schalter):
    """app_bauen.py mit sichtbarer Ausgabe; True, wenn es geklappt hat."""
    try:
        e = subprocess.run([PY, os.path.join(HIER, "app_bauen.py")] + list(schalter), cwd=HIER)
    except OSError:
        return False
    return e.returncode == 0


def apk_paket(apk, aapt2):
    """(paketname, versionName) aus `aapt2 dump badging` oder (None, None)."""
    if not aapt2:
        return None, None
    code, aus, _ = ausfuehren([aapt2, "dump", "badging", apk], zeit=120)
    if code != 0:
        return None, None
    m = re.search(r"package: name='([^']+)'.*?versionName='([^']*)'", aus)
    return (m.group(1), m.group(2)) if m else (None, None)


def testapp_bauen(b, ab, info, werkzeuge, immer_packen=False, installieren=False):
    beginn = datetime.datetime.now().timestamp()
    schalter = ["--nur-abgleich"] + (["--immer-packen"] if immer_packen else [])
    if not app_bauen_rufen(*schalter):
        b.fehler("Test-App: app_bauen.py %s ging schief (siehe oben)." % " ".join(schalter))
        return
    try:
        if not ab.gradle("assembleDebug", "Test-App bauen"):
            b.fehler("Test-App: kein Java für Gradle.")
            return
    except SystemExit as f:
        b.fehler("Test-App: %s" % f)
        return
    apk = os.path.join(ab.ANDROID, APK_IN_GRADLE)
    if not os.path.isfile(apk) or os.path.getmtime(apk) < beginn:
        b.fehler("Test-App: keine neue app-debug.apk entstanden.")
        return
    paket, version = apk_paket(apk, werkzeuge.get("aapt2"))
    if not paket or not paket.endswith(TEST_PAKET_ENDUNG):
        b.fehler("Test-App: Paketname %s endet nicht auf .test; nicht kopiert." % paket)
        return
    ziel = os.path.join(RELEASE, freier_name(RELEASE, test_apk_name(
        info.get("name", "x"), "_immer_packen" if immer_packen else "")))
    shutil.copy2(apk, ziel)
    b.ok("Test-App: %s (%s, %s, %.1f MB)." % (ziel, paket, version, os.path.getsize(ziel) / 1048576.0))
    if installieren:
        auf_handy(b, ziel, paket, werkzeuge.get("adb"))


def auf_handy(b, apk, paket, adb):
    """adb install -r, nur für das Paket .test. Den adb-Server nie beenden:
    sonst ist die WLAN-Verbindung zum schlafenden Handy weg."""
    if not adb:
        b.fehler("Handy: adb fehlt.")
        return
    if not paket.endswith(TEST_PAKET_ENDUNG):
        b.fehler("Handy: nur die Test-App (.test) wird aufgespielt, nie über die Play-Installation.")
        return
    code, aus, _ = ausfuehren([adb, "devices"], zeit=30)
    geraete = [z.split()[0] for z in aus.splitlines()[1:] if z.strip().endswith("device")]
    if code != 0 or len(geraete) != 1:
        b.fehler("Handy: %d Gerät(e) verbunden, gebraucht wird genau eins (Kopplung siehe TESTAPP_ANLEITUNG.txt)."
                 % len(geraete))
        return
    code, aus, fehler = ausfuehren([adb, "-s", geraete[0], "install", "-r", apk], zeit=600)
    if code == 0 and "Success" in aus:
        b.ok("Handy: Test-App aufgespielt.")
    else:
        b.fehler("Handy: Aufspielen ging nicht (%s)." % letzte_zeile(fehler or aus, leer="?"))


def protokoll_schreiben(datei, code, name, groesse, summe, ergebnis):
    kopf = ("# Pakete-Protokoll\n\nJedes Store-Paket, das release.py baut, mit Größe und SHA-256 "
            "(seit 28.11.2026).\n\n| Datum | Datei | versionCode | versionName | Bytes | SHA-256 | Prüfung |\n"
            "|---|---|---|---|---|---|---|\n")
    neu = not os.path.isfile(PROTOKOLL)
    if not neu:
        with io.open(PROTOKOLL, encoding="utf-8", newline="") as f:
            alt = f.read()
        nl = zeilenende(alt)
    else:
        alt, nl = "", "\n"
    zeile = "| %s | %s | %d | %s | %s | %s | %s |" % (
        heute(), datei, code, name, "{:,}".format(groesse).replace(",", "."), summe, ergebnis)
    text = (kopf if neu else alt.rstrip("\r\n") + nl) + zeile + nl
    with io.open(PROTOKOLL, "w", encoding="utf-8", newline="") as f:
        f.write(text)


def aab_bauen(b, ab, info):
    if "naechste" not in info:
        b.fehler("AAB: Versionsnummer unbekannt, nicht gebaut.")
        return
    if not os.path.isfile(ab.SIGNATUR):
        b.fehler("AAB: keystore.properties fehlt; ohne sie ist das Paket unsigniert.")
        return
    code, name = info["naechste"], info["name"]
    datei = "Zmaj_%s_v%d.aab" % (name, code)
    ziel = os.path.join(RELEASE, datei)
    if os.path.exists(ziel):
        b.fehler("AAB: %s gibt es schon." % datei)
        return
    beginn = datetime.datetime.now().timestamp()
    if not app_bauen_rufen("--aab"):
        b.fehler("AAB: app_bauen.py --aab ging schief (siehe oben).")
        return
    aab = os.path.join(ab.ANDROID, AAB_IN_GRADLE)
    if not os.path.isfile(aab) or os.path.getmtime(aab) < beginn:
        b.fehler("AAB: kein neues app-release.aab entstanden.")
        return
    shutil.copy2(aab, ziel)
    groesse, summe = os.path.getsize(ziel), sha256(ziel)
    if summe != sha256(aab):
        b.fehler("AAB: Kopie weicht vom Original ab.")
        return
    try:
        ergebnisse = aab_pruefen(ziel, code, name)
    except (KeyError, ValueError, IndexError, zipfile.BadZipFile) as f:
        ergebnisse = [("FEHLER", "AAB: nicht lesbar (%s)." % f)]
    for art, text in ergebnisse:
        {"FEHLER": b.fehler, "HINWEIS": b.hinweis, "OK": b.ok}[art](text)
    gut = not any(a == "FEHLER" for a, _ in ergebnisse)
    protokoll_schreiben(datei, code, name, groesse, summe, "geprüft, ok" if gut else "FEHLER, nicht hochladen")
    b.ok("AAB: %s, %s Bytes, SHA-256 %s…%s, im Protokoll." % (
        ziel, "{:,}".format(groesse).replace(",", "."), summe[:8], summe[-4:]))
    try:
        with io.open(ab.BUILD_GRADLE, encoding="utf-8") as f:
            _, danach = gradle_version(f.read())
        b.hinweis("build.gradle steht jetzt auf versionName %s (app_bauen hebt nach dem AAB an)." % danach)
    except (OSError, ValueError):
        pass


# ---------------------------------------------------------------- main ---
def main(argv=None):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    a = argumente_lesen(sys.argv[1:] if argv is None else argv)
    b = Bericht()
    sys.path.insert(0, HIER)
    try:
        import app_bauen as ab
    except (ImportError, SystemExit) as f:
        b.fehler("app_bauen.py lässt sich nicht laden (%s)." % f)
        print(b.zusammenfassung())
        return b.code()
    try:
        muster = muster_lesen()
    except (OSError, ValueError) as f:
        muster = []
        b.fehler("Private Muster: %s" % (f if isinstance(f, ValueError) else "privat_muster.txt fehlt."))

    print("Repos ...", flush=True)
    repos = {}
    for name in REPOS:
        r = repo_pruefen(b, name, muster, netz=not a["--ohne-netz"])
        if r:
            repos[name] = r
    print("\nVersionen, Werkzeuge, Ton, Platz ...", flush=True)
    info = versionen_pruefen(b, ab)
    ios_web_pruefen(b)
    werkzeuge = werkzeuge_pruefen(b, ab)
    emir_pruefen(b, ab)
    platz_pruefen(b)

    if a["--tests"]:
        tests_laufen(b)
    plan = None
    if a["--ios"] or a["ios_starten"]:
        plan = ios_plan(b, info)

    bauen = a["--testapp"] or a["--aab"] or a["ios_starten"]
    if bauen and b.hat_fehler():
        b.fehler("Nicht gebaut und nichts gestartet: erst die FEHLER oben beheben.")
    elif a["--testapp"]:
        testapp_bauen(b, ab, info, werkzeuge, a["--immer-packen"], a["--installieren"])
    elif a["--aab"]:
        aab_bauen(b, ab, info)
    elif a["ios_starten"] and plan:
        ios_starten(b, a["ios_starten"], a["ok"], plan, repos, muster, werkzeuge.get("gh"))

    print(b.zusammenfassung())
    return b.code()


if __name__ == "__main__":
    sys.exit(main())
