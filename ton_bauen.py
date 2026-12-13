# -*- coding: utf-8 -*-
r"""
ton_bauen.py  –  erzeugt die Sprachaufnahmen für die App

Was es tut: Es schickt jedes bosnische Wort an einen Sprachdienst, speichert
die Antwort als MP3 in web/audio und schreibt web/audio/index.json. Die App
liest nur noch diese Datei – sie braucht dafür keinen Server.

ERST HÖREN, DANN BAUEN:

    "C:\Users\Ajdin\AppData\Local\Programs\Thonny\python.exe" ton_bauen.py --probe

Das erzeugt 30 ausgesuchte Wörter (bosnische Spezifika, ijekavische Formen,
die Laute č ć dž đ) mit allen verfügbaren Stimmen nach web/audio/_probe/.
Hör sie selbst durch – achte auf č gegen ć, dž gegen đ, die ijekavischen
Formen (mlijeko, nicht mleko) und das bosnische h (kahva, hljeb, lahko).
Erst wenn eine Stimme richtig klingt, kommt der große Lauf:

    "C:\Users\Ajdin\AppData\Local\Programs\Thonny\python.exe" ton_bauen.py --stimme bs-BA-GoranNeural

Der Lauf ist abbruchsicher und wiederholbar: Was schon in index.json steht und
als Datei vorhanden ist, wird übersprungen. Ein zweiter Aufruf kostet nichts.

ZUGANG: Lege neben diese Datei eine tts_zugang.json nach dem Muster in
tts_zugang.BEISPIEL.json. Diese Datei gehört NICHT in die App, nicht ins APK
und nicht auf GitHub – der Schlüssel wird nur hier am PC gebraucht. Liegt sie
woanders, nennt die Umgebungsvariable ZMAJ_TTS_ZUGANG den Pfad; das gilt auch
für wortzeiten_holen.py.

NUR DIE GESCHICHTEN (seit 16.11.2026): Wörter und Sätze spricht Emir (siehe
NUR EMIR unten), Azure nur noch die Geschichten. Für neue oder geänderte
Geschichten deshalb

    "C:\Users\Ajdin\AppData\Local\Programs\Thonny\python.exe" ton_bauen.py --nur-geschichten

und danach wortzeiten_holen.py --holen. Ohne die Option bekäme jedes neue Wort
ohne Aufnahme eine Azure-Fassung.

WICHTIG ZUR LIZENZ: Bei Azure muss die Ressource im bezahlten Tarif S0 laufen,
nicht im kostenlosen F0. Der kostenlose Tarif trägt die Rechte zur
kommerziellen Verwendung nicht. S0 hat keine Grundgebühr; dieser Lauf kostet
ein paar Cent. Siehe LIESMICH in web/audio.

WORTZEITEN (seit 20.10.2026): Bei jeder Geschichte steht in index.json
zusätzlich "w" – für jedes Wort, das die App in der Geschichte antippbar
anzeigt, ein Paar [start_ms, ende_ms] in der Aufnahme. Damit markiert die App
beim Vorlesen das Wort, das gerade gesprochen wird. Dieses Skript holt sie
NICHT: Der REST-Aufruf unten (cognitiveservices/v1) liefert nur die MP3. Die
Zeiten kommen aus Azures WordBoundary-Ereignissen über das Speech SDK, siehe
wortzeiten_holen.py – das spricht die Geschichte dafür noch einmal mit
derselben Stimme und demselben SSML (ssml_normal) und ersetzt die MP3, damit
Zeiten und Datei sicher zusammengehören.
Dieses Skript lässt "w" stehen, solange Text und Datei bleiben. Erzeugt es
eine Geschichte neu (Datei fehlt) oder hat sich ihr Text geändert, fällt "w"
weg – die App liest dann ohne Markierung vor, bis wortzeiten_holen.py --holen
gelaufen ist.

NUR EMIR (seit 23.10.2026): Was in ton_nur_emir.json steht, spricht nur die
Stimme Emir. Die Aufnahme liegt allein in der privaten Hülle (audio_emir/),
nie in web/audio - warum, steht bei EMIR in app_bauen.py. Ajdin zu den neuen
Verwandtschaftswörtern: „nicht auf azure sondern emir soll sprechen“. Für
diese Texte erzeugt der große Lauf nichts, und ihre Nummern vergibt er nicht
noch einmal. Die Web-Demo hat für sie keinen Ton; app_bauen.py trägt sie in
die Kopie von index.json ein. Siehe nur_emir().
"""
import base64
import io
import json
import os
import re
import sys
import time
import unicodedata
import urllib.error
import urllib.request

ORDNER = os.path.dirname(os.path.abspath(__file__))
AUDIO = os.path.join(ORDNER, "web", "audio")
INDEX = os.path.join(AUDIO, "index.json")
# Die Zugangsdatei kann auch woanders liegen (16.11.2026): ZMAJ_TTS_ZUGANG
# nennt dann den Pfad, die Datei muss nicht in dieses Projekt kopiert werden.
ZUGANG = os.environ.get("ZMAJ_TTS_ZUGANG") or os.path.join(ORDNER, "tts_zugang.json")
# Aufnahmen, die es nur von Emir gibt (23.10.2026), siehe nur_emir().
NUR_EMIR = os.path.join(ORDNER, "ton_nur_emir.json")

# Diese 30 Wörter entscheiden, ob die Stimme taugt. Bosnische Eigenheiten,
# ijekavische Formen und die Laute, die kroatische Stimmen zusammenwerfen.
PROBE = [
    "kahva", "hljeb", "hiljada", "tačno", "babo", "nana", "amidža", "daidža",
    "lahko", "Merhaba",
    "mlijeko", "dijete", "djeca", "lijek", "čovjek", "snijeg", "nedjelja",
    "kuća", "noć", "voće", "čaj", "čaša", "dječak", "prodavač",
    "grad", "luk", "para", "đak", "džamija", "žena",
]


# ---------------------------------------------------------------- Lerninhalt

def _modul(name):
    import importlib.util
    pfad = os.path.join(ORDNER, name + ".py")
    spec = importlib.util.spec_from_file_location(name, pfad)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def schluessel(text):
    """Genau das, wonach audioDatei() in index.html zuerst sucht:
    die erste Hälfte vor ' / ', getrimmt, kleingeschrieben – MIT Satzzeichen.
    Dadurch können 'Molim' und 'Molim?' getrennte Aufnahmen haben."""
    return text.split(" / ")[0].strip().lower()


def schluessel_alle(text):
    """Der Schluessel fuer die Aufnahme mit ALLEN Formen ("moj / moja / moje"):
    der ganze Text, getrimmt und kleingeschrieben. audioDatei() in index.html
    sucht ihn zuerst, sobald ein Text ' / ' enthaelt. Ajdin am 01.10.2026:
    "alle Formen sprechen" - wer zwei Formen sieht und eine hoert, haelt das
    fuer einen Fehler."""
    return text.strip().lower()


def sprechtext_alle(text):
    """Alle Formen hintereinander, mit kurzer Pause: "moj, moja, moje".
    Endet eine Form schon mit einem Satzzeichen ("Gdje si rođen?"), ersetzt
    das das Komma."""
    teile = [sprechtext(t) for t in text.split(" / ") if t.strip()]
    raus = ""
    for i, t in enumerate(teile):
        if i:
            raus += " " if raus[-1:] in ".?!…" else ", "
        raus += t
    return raus


def sprechtext(text):
    """Wie fuerStimme() in index.html: Das bosnische Alphabet kennt kein
    x, q, w, y. Die Stimme verschluckt sie, darum vorher umschreiben."""
    t = text.split(" / ")[0].strip()
    for a, b in (("x", "ks"), ("X", "Ks"), ("q", "k"), ("Q", "K"),
                 ("w", "v"), ("W", "V"), ("y", "j"), ("Y", "J")):
        t = t.replace(a, b)
    return t


_WORT_EXTRA = "'’-"


def _ist_wortzeichen(ch):
    return ch.isalpha() or unicodedata.category(ch).startswith("M") or ch in _WORT_EXTRA


def textwoerter(text):
    """Die einzelnen Wörter eines Geschichtentextes – GENAU die Stücke, die
    index.html als antippbare `.w`-Spans anzeigt.

    Dort steht:
        s.text.split(/([^\\p{L}\\p{M}'’-]+)/u)   und behalten wird, worauf
        /[\\p{L}\\p{M}]/u passt.

    Ein Wort ist also eine zusammenhängende Folge aus Buchstaben,
    kombinierenden Zeichen, Apostroph und Bindestrich, die mindestens einen
    Buchstaben enthält. Weicht das hier auch nur um ein Zeichen ab, entstehen
    Aufnahmen, die die App nie findet – deshalb Zeichen für Zeichen dasselbe.
    """
    raus, jetzt = [], []
    for ch in text:
        if _ist_wortzeichen(ch):
            jetzt.append(ch)
            continue
        if jetzt:
            s = "".join(jetzt)
            if any(c.isalpha() or unicodedata.category(c).startswith("M") for c in s):
                raus.append(s)
            jetzt = []
    if jetzt:
        s = "".join(jetzt)
        if any(c.isalpha() or unicodedata.category(c).startswith("M") for c in s):
            raus.append(s)
    return raus


def wortzeiten_passen(eintrag, text):
    """Gehoeren die Wortzeiten "w" eines Index-Eintrags noch zu `text`?

    Nur wenn der Text derselbe ist, unter dem sie geholt wurden, und es genau
    ein Paar je App-Wort gibt. Sonst markierte die App beim Vorlesen das
    falsche Wort - lieber gar keins. 20.10.2026."""
    w = eintrag.get("w")
    return (isinstance(w, list) and eintrag.get("text") == text
            and len(w) == len(textwoerter(text)))


def dateinummer(datei):
    """Die Nummer einer Tondatei: w0384.mp3 -> 384, w10059.mp3 -> 10059."""
    return int(re.match(r"[wg](\d+)", datei).group(1))


def nur_emir():
    """Die Eintraege aus ton_nur_emir.json als {key: eintrag} (23.10.2026).

    Woerter und Saetze, die nur Emir spricht: ihre Aufnahme liegt allein in
    der privaten Huelle unter audio_emir/, nie in web/audio (ElevenLabs,
    siehe EMIR in app_bauen.py). Jeder Eintrag hat key, datei und text wie
    in index.json, mehr nicht. Die Nummer ist damit vergeben:
    grosser_lauf() zaehlt sie mit und erzeugt fuer diese Texte nichts.
    In web/audio/index.json stehen sie bewusst NICHT - sonst wollte die
    Web-Demo eine Datei laden, die es dort nicht gibt. In die Kopie fuer
    die App traegt sie app_bauen.emir_drueber() ein. Fehlt die Datei,
    gibt es nichts davon."""
    if not os.path.exists(NUR_EMIR):
        return {}
    daten = json.load(io.open(NUR_EMIR, encoding="utf-8"))
    return {e["key"]: e for e in daten.get("toene", [])}


def sammle(mit_zahnarzt=True):
    """Alles, was speak() in der App je zu hören bekommt, in fester
    Reihenfolge – damit die vergebenen Nummern bei jedem Lauf gleich bleiben.
    mit_zahnarzt=False: ohne den versteckten Teil, für den iOS-Bau, der ihn
    nicht mitnimmt (app_bauen.ios_zahnarzt_entfernen, 06.11.2026)."""
    v = _modul("vokabeln")
    g = _modul("geschichten")

    posten, gesehen = [], set()
    for kat in v.KATEGORIEN:
        for w in kat["words"]:
            k = schluessel(w["bs"])
            if k and k not in gesehen:
                gesehen.add(k)
                posten.append({"art": "wort", "key": k, "text": w["bs"]})

    gesch = getattr(g, "GESCHICHTEN", None) or getattr(g, "STORIES", None) or []
    for s in gesch:
        txt = s.get("text") if isinstance(s, dict) else None
        if not txt:
            continue
        k = schluessel(txt)
        if k not in gesehen:
            gesehen.add(k)
            posten.append({"art": "geschichte", "key": k, "text": txt})

    # Die Lückensätze, jeweils mit eingesetzter Lösung. Der Satz MIT Lücke
    # ("Dobar ___") wäre sinnlos zu sprechen – gehört wird der fertige Satz,
    # nachdem man geantwortet hat.
    for s in getattr(v, "SAETZE", []):
        ganz = s["text"].replace("___", s["answer"])
        k = schluessel(ganz)
        if k and k not in gesehen:
            gesehen.add(k)
            posten.append({"art": "wort", "key": k, "text": ganz})

    # Die einzelnen Wörter aus den Geschichten. In der Geschichte kann man
    # jedes Wort antippen; ohne eigene Aufnahme bliebe es stumm, weil die
    # App-Hülle keine Computerstimme hat.
    # Die B2-Lesetexte (13.12.2026) erst ganz am Ende, damit die vergebenen Nummern bleiben.
    for s in gesch:
        txt = s.get("text") if isinstance(s, dict) else None
        if not txt or s.get("stufe") == "B2":
            continue
        for wort in textwoerter(txt):
            k = schluessel(wort)
            if k and k not in gesehen:
                gesehen.add(k)
                posten.append({"art": "wort", "key": k, "text": wort})

    # Der Probesatz aus den Einstellungen, fest in index.html verdrahtet.
    k = schluessel("Dobar dan, kako si?")
    if k not in gesehen:
        gesehen.add(k)
        posten.append({"art": "wort", "key": k, "text": "Dobar dan, kako si?"})

    # Woerter mit mehreren Formen bekommen zusaetzlich eine Aufnahme mit
    # allen Formen (seit 01.10.2026). Die bisherige mit nur der ersten Form
    # bleibt - die braucht z. B. das angetippte Wort in einer Geschichte.
    # Am Ende angehaengt, damit die vergebenen Nummern gleich bleiben.
    for kat in v.KATEGORIEN:
        for w in kat["words"]:
            if " / " not in w["bs"]:
                continue
            k = schluessel_alle(w["bs"])
            if k not in gesehen:
                gesehen.add(k)
                posten.append({"art": "wort", "key": k, "text": w["bs"], "alle": True})

    # Die Satzbau-Saetze (seit 14.10.2026): Nach der Antwort spricht die App
    # den fertigen Satz. Die meisten gibt es schon als Wort oder Lueckensatz;
    # neu dazu kommen nur die selbst geschriebenen. Ganz am Ende, damit die
    # vergebenen Nummern gleich bleiben.
    for s in getattr(v, "SATZBAU", []):
        k = schluessel(s["bs"])
        if k and k not in gesehen:
            gesehen.add(k)
            posten.append({"art": "wort", "key": k, "text": s["bs"]})

    # Zahlen, die wechseln (25.10.2026). Ajdin: „die sätze immer mit der
    # gleichen zahl ist und nicht mal variiert“. Ein Satz mit "zahl" kommt in
    # der App auch mit den anderen Zahlen aus "werte" und wird danach so
    # gesprochen - also braucht jede Fassung ihren Ton. Gebaut von
    # inhalt.zahl_fassung(), derselben Regel wie zahlFassung() in index.html.
    # Die Aufnahmen spricht Emir (ton_nur_emir.json), der große Lauf erzeugt
    # für sie nichts. Ganz am Ende, damit die vergebenen Nummern bleiben.
    import inhalt
    for s in list(getattr(v, "SAETZE", [])) + list(getattr(v, "SATZBAU", [])):
        for _, f in inhalt.zahl_fassungen(s):
            ganz = inhalt.fertiger_satz(f)
            k = schluessel(ganz)
            if k and k not in gesehen:
                gesehen.add(k)
                posten.append({"art": "wort", "key": k, "text": ganz})

    # Der versteckte Teil Beim Zahnarzt (06.11.2026, zahnarzt.py). Spricht nur
    # Emir, der große Lauf erzeugt nichts. Ganz am Ende, damit die vergebenen
    # Nummern bleiben.
    # Nur DIESEN Block auslassen (28.11.2026): Bis dahin stand hier ein frühes
    # "return posten", und sammle(mit_zahnarzt=False) verlor damit auch die
    # Grammatik-Antworten darunter. ios_zahnarzt_entfernen() hielt sie für
    # „nur Zahnarzt“ und löschte 204 statt 127 Aufnahmen aus dem iOS-Bau –
    # auf dem iPhone blieb z. B. „braća“ (w8965) nach der Antwort stumm.
    if mit_zahnarzt:
        for kat in _modul("zahnarzt").KATEGORIEN:
            for w in kat["words"]:
                k = schluessel(w["bs"])
                if k and k not in gesehen:
                    gesehen.add(k)
                    posten.append({"art": "wort", "key": k, "text": w["bs"]})
                k = schluessel_alle(w["bs"])
                if " / " in w["bs"] and k not in gesehen:
                    gesehen.add(k)
                    posten.append({"art": "wort", "key": k, "text": w["bs"], "alle": True})

    # Die Antworten der Grammatik-Uebungen (15.11.2026). Nach der Antwort spricht die App
    # g.richtig, wenn sie bosnisch ist (gramAntwortBosnisch in index.html: keine Klammer
    # "(on)", "(ona)", "(ono)" am Ende). Bis dahin blieben 93 davon auf dem Handy stumm.
    # Spricht nur Emir (ton_nur_emir.json, w8956 bis w9048 seit dem 16.11.2026). Was
    # audioDatei() schon unter einem anderen Schluessel findet (ohne Satzzeichen,
    # audioKey), kommt nicht dazu. Ganz am Ende, damit die vergebenen Nummern bleiben.
    for lektion in _modul("grammatik").GRAMMATIK.values():
        for ue in lektion.get("uebungen", []):
            r = ue.get("richtig", "")
            if re.search(r"\((on|ona|ono)\)\s*$", r):
                continue
            k = schluessel_alle(r) if " / " in r else schluessel(r)
            kurz = re.sub(r"[.!?…]+$", "", r.split(" / ")[0]).strip().lower()
            if k and k not in gesehen and schluessel(r) not in gesehen and kurz not in gesehen:
                gesehen.add(k)
                posten.append({"art": "wort", "key": k, "text": r})

    # Die ganzen Grammatik-Lueckensaetze (28.11.2026). Nach einer Luecke spricht die App den
    # ganzen Satz, wie gramLoesung() in aufgaben.js ihn baut (gramSatz), wenn es dafuer eine
    # Aufnahme gibt, sonst nur g.richtig. Ajdin: „das ist voll komisch manche lueckentexte werden
    # komplett ausgesporchen und manche nicht“. 45 hatten schon eine Aufnahme, die 74 anderen
    # spricht nur Emir (ton_nur_emir.json, w10095 bis w10168). Ganz am Ende wie oben.
    anf = re.compile("^[„“”\"«»‘’'\\s]+")
    end = re.compile("[„“”\"«»‘’'\\s]+$")
    for lektion in _modul("grammatik").GRAMMATIK.values():
        for ue in lektion.get("uebungen", []):
            roh, r = str(ue.get("frage", "")).strip(), ue.get("richtig", "")
            if "___" not in roh or not r or re.search(r"\((on|ona|ono)\)\s*$", r):
                continue
            kl = re.search(r"\(([^()]{2,})\)\s*$", roh)
            satz = end.sub("", anf.sub("", (roh[:kl.start()] if kl else roh).replace("___", r, 1))).strip()
            k = schluessel(satz)
            kurz = re.sub(r"[.!?…]+$", "", k).strip()
            if satz and k not in gesehen and kurz not in gesehen:
                gesehen.add(k)
                posten.append({"art": "satz", "key": k, "text": satz})

    # Die Woerter der B2-Lesetexte (13.12.2026). Spricht Vesna wie die Texte selbst
    # (Ajdin: "fuer die geschichten nur vesna"). Ganz am Ende wie oben.
    for s in gesch:
        txt = s.get("text") if isinstance(s, dict) else None
        if not txt or s.get("stufe") != "B2":
            continue
        for wort in textwoerter(txt):
            k = schluessel(wort)
            if k and k not in gesehen:
                gesehen.add(k)
                posten.append({"art": "wort", "key": k, "text": wort})
    return posten


# -------------------------------------------------------------- Sprachdienst

def lade_zugang():
    if not os.path.exists(ZUGANG):
        raise SystemExit(
            "tts_zugang.json fehlt.\n"
            "Kopiere tts_zugang.BEISPIEL.json nach tts_zugang.json und trage\n"
            "deinen Schlüssel ein. Die Datei bleibt auf diesem Rechner.")
    return json.load(io.open(ZUGANG, encoding="utf-8"))


# Wörter, die anders erzeugt werden müssen als alle übrigen. Ajdin hat am
# 26.09.2026 dreizehn Fassungssätze durchgehört und je eine gewählt; bei zehn
# gewann die kroatische Stimme mit Lautschrift. Grund: <phoneme> ist für die
# bosnischen Stimmen gesperrt (Fußnote 3 in Microsofts Stimmentabelle: „Phonemes,
# custom lexicon, and visemes aren't supported"), für die kroatischen nicht.
# Ohne diese Datei würde ein vollständiger Lauf die Wahl wieder überschreiben.
_AUSNAHMEN = None


def ausnahmen():
    global _AUSNAHMEN
    if _AUSNAHMEN is None:
        pfad = os.path.join(ORDNER, "ton_ausnahmen.json")
        try:
            _AUSNAHMEN = json.load(io.open(pfad, encoding="utf-8"))["ausnahmen"]
        except Exception:
            _AUSNAHMEN = {}
    return _AUSNAHMEN


# Kroatische IPA-Zeichen. Bosnisch wird phonetisch geschrieben, deshalb ist die
# Umschrift fast eins zu eins. Kein Längenzeichen heißt kurzer Vokal - genau das
# war bei bez, kad, kod, kroz, od und zbog die Beschwerde.
_IPA = [("lj", "ʎ"), ("nj", "ɲ"), ("dž", "dʒ"), ("č", "tʃ"), ("ć", "tɕ"),
        ("š", "ʃ"), ("ž", "ʒ"), ("c", "ts"), ("g", "ɡ"), ("v", "ʋ")]


def lautschrift(wort):
    s = wort.lower()
    for a, b in _IPA:
        s = s.replace(a, b)
    return s


def ssml_normal(text, stimme, langsam):
    """Das SSML fuer jede Aufnahme ohne Eintrag in ton_ausnahmen.json - also
    auch fuer die Geschichten.

    Seit 20.10.2026 eine eigene Funktion: wortzeiten_holen.py spricht die
    Geschichten noch einmal ueber das Speech SDK, um die Wortzeiten zu
    bekommen, und muss dafuer GENAU dieses SSML schicken. Eine Kopie dort
    koennte still auseinanderlaufen - dann klaenge die neue Datei anders als
    das, was dieses Skript erzeugt."""
    roh = _xml(text)
    tempo = "<prosody rate='-10%%'>%s</prosody>" % roh if langsam else roh
    return ("<speak version='1.0' xml:lang='bs-BA'><voice name='%s'>%s</voice></speak>"
            % (stimme, tempo))


def azure(zugang, text, stimme, langsam):
    gebiet = zugang["azure"]["region"]
    roh = _xml(text)

    sonder = ausnahmen().get(text)
    if sonder:
        sprache = sonder.get("sprache", "bs-BA")
        stimme = sonder.get("stimme", stimme)
        inhalt = roh
        if sonder.get("lautschrift"):
            # Mehrere Formen ("nju, je"): je Form ein eigenes <phoneme>,
            # dazwischen das Komma als Pause.
            # "ipa" in ton_ausnahmen.json gibt die Lautschrift von Hand vor,
            # z. B. mit Laengenzeichen: skup mit langem u ("skuːp"), Ajdin am
            # 01.10.2026. Bei mehreren Formen durch ", " getrennt.
            teile = text.split(", ")
            ipa = sonder.get("ipa")
            ipa = ipa.split(", ") if ipa else [lautschrift(t) for t in teile]
            inhalt = ", ".join("<phoneme alphabet='ipa' ph='%s'>%s</phoneme>"
                               % (ph, _xml(t)) for ph, t in zip(ipa, teile))
        if sonder.get("rate"):
            inhalt = "<prosody rate='%s'>%s</prosody>" % (sonder["rate"], inhalt)
        ssml = ("<speak version='1.0' xmlns='http://www.w3.org/2001/10/synthesis' "
                "xml:lang='%s'><voice name='%s'>%s</voice></speak>"
                % (sprache, stimme, inhalt))
        anfrage = urllib.request.Request(
            "https://%s.tts.speech.microsoft.com/cognitiveservices/v1" % gebiet,
            data=ssml.encode("utf-8"),
            headers={
                "Ocp-Apim-Subscription-Key": zugang["azure"]["schluessel"],
                "Content-Type": "application/ssml+xml",
                "X-Microsoft-OutputFormat": "audio-24khz-48kbitrate-mono-mp3",
                "User-Agent": "zmaj-lernapp",
            })
        with urllib.request.urlopen(anfrage, timeout=30) as a:
            return a.read()

    ssml = ssml_normal(text, stimme, langsam)
    anfrage = urllib.request.Request(
        "https://%s.tts.speech.microsoft.com/cognitiveservices/v1" % gebiet,
        data=ssml.encode("utf-8"),
        headers={
            "Ocp-Apim-Subscription-Key": zugang["azure"]["schluessel"],
            "Content-Type": "application/ssml+xml",
            "X-Microsoft-OutputFormat": "audio-24khz-48kbitrate-mono-mp3",
            "User-Agent": "zmaj-lernapp",
        })
    with urllib.request.urlopen(anfrage, timeout=30) as a:
        return a.read()


def google(zugang, text, stimme, langsam):
    sprache = "-".join(stimme.split("-")[:2])
    rumpf = json.dumps({
        "input": {"text": text},
        "voice": {"languageCode": sprache, "name": stimme},
        "audioConfig": {"audioEncoding": "MP3",
                        "speakingRate": 0.9 if langsam else 1.0},
    }).encode("utf-8")
    anfrage = urllib.request.Request(
        "https://texttospeech.googleapis.com/v1/text:synthesize?key=" + zugang["google"]["schluessel"],
        data=rumpf, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(anfrage, timeout=30) as a:
        return base64.b64decode(json.load(a)["audioContent"])


def _xml(s):
    return (s.replace("&", "&amp;").replace("<", "&lt;")
             .replace(">", "&gt;").replace('"', "&quot;"))


def hole(dienst, zugang, text, stimme, langsam):
    """Mit Wiederholung: 429 heißt 'zu schnell', dann doppelt so lange warten."""
    warte = 2
    for versuch in range(5):
        try:
            return dienst(zugang, text, stimme, langsam)
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503, 504) and versuch < 4:
                print("   ... %d, warte %ds" % (e.code, warte))
                time.sleep(warte)
                warte *= 2
                continue
            raise SystemExit("ABBRUCH bei '%s': HTTP %d %s\n%s"
                             % (text[:40], e.code, e.reason,
                                e.read()[:400].decode("utf-8", "replace")))
        except urllib.error.URLError as e:
            if versuch < 4:
                time.sleep(warte); warte *= 2; continue
            raise SystemExit("ABBRUCH: keine Verbindung (%s)" % e.reason)


# -------------------------------------------------------------------- Läufe

def probe(dienst, zugang, stimmen):
    ziel = os.path.join(AUDIO, "_probe")
    os.makedirs(ziel, exist_ok=True)
    print("30 Probewörter mit %d Stimme(n) nach web/audio/_probe\n" % len(stimmen))
    for stimme in stimmen:
        kurz = stimme.split("-")[-1].replace("Neural", "")
        for i, wort in enumerate(PROBE, 1):
            datei = os.path.join(ziel, "%s_%02d_%s.mp3"
                                 % (kurz, i, re.sub(r"[^a-z]", "", wort.lower()) or "x"))
            if os.path.exists(datei):
                continue
            ton = hole(dienst, zugang, sprechtext(wort), stimme, True)
            io.open(datei, "wb").write(ton)
            print("  %-14s %-12s %5d Byte" % (kurz, wort, len(ton)))
            time.sleep(0.1)
    print("\nFertig. Anhören: web\\audio\\_probe")
    print("Wenn eine Stimme überzeugt: ton_bauen.py mit  --stimme <name>  starten.")


def grosser_lauf(dienst, zugang, stimme, stimme_gesch, nur_geschichten=False):
    os.makedirs(AUDIO, exist_ok=True)
    alt = {"version": 1, "toene": []}
    if os.path.exists(INDEX):
        alt = json.load(io.open(INDEX, encoding="utf-8"))
    bekannt = {e["key"]: e for e in alt.get("toene", [])}

    posten = sammle()
    # --nur-geschichten (16.11.2026): Woerter und Saetze spricht seit dem
    # 23.10.2026 Emir, Azure (Vesna) nur noch die Geschichten. Ohne die Option
    # erzeugte der Lauf fuer jedes neue Wort ohne Aufnahme eine Azure-Fassung
    # - bei den B1-Lesetexten 838 Woerter mit der falschen Stimme.
    if nur_geschichten:
        posten = [p for p in posten if p["art"] == "geschichte"]
    woerter = [p for p in posten if p["art"] == "wort"]
    print("%d Wörter, %d Geschichten, %d schon vorhanden\n"
          % (len(woerter), len(posten) - len(woerter), len(bekannt)))

    # Die Nummern aus ton_nur_emir.json sind vergeben, auch wenn ihre
    # Dateien nur in der Huelle liegen (23.10.2026). Sonst bekaeme das
    # naechste neue Wort hier eine Nummer, unter der in audio_emir/ schon
    # ein anderes Wort liegt - und spraeche in der App mit dessen Ton.
    emir = nur_emir()
    # Die ganze Nummer, nicht datei[1:5] (21.11.2026): aus w10059.mp3 wurde
    # sonst 1005, und das naechste neue Wort bekaeme eine Nummer, die
    # in ton_nur_emir.json schon vergeben ist (K2 vergibt w10000 und hoeher).
    nr_w = max([dateinummer(e["datei"]) for e in list(bekannt.values()) + list(emir.values())
                if e["datei"].startswith("w")] or [0])
    nr_g = max([int(e["datei"][1:3]) for e in bekannt.values()
                if e["datei"].startswith("g")] or [0])

    neu = fehlt = 0
    for p in posten:
        if p["key"] in emir:
            continue                        # spricht nur Emir, siehe nur_emir()
        vorhanden = bekannt.get(p["key"])
        # Bekannte Eintraege bleiben mit ALLEN Feldern stehen, auch mit den
        # Wortzeiten "w" der Geschichten (seit 20.10.2026) - die holt nur
        # wortzeiten_holen.py, und ein Lauf hier darf sie nicht verlieren.
        # Passt der Text nicht mehr (der Schluessel ist kleingeschrieben,
        # "Rex" und "rex" landen also beim selben Eintrag), fliegt nur "w".
        if vorhanden and "w" in vorhanden and not wortzeiten_passen(vorhanden, p["text"]):
            del vorhanden["w"]
            print("  Wortzeiten verworfen, Text geaendert: %s - danach "
                  "wortzeiten_holen.py --holen" % vorhanden["datei"])
        if vorhanden and os.path.exists(os.path.join(AUDIO, vorhanden["datei"])):
            continue
        if vorhanden:
            datei = vorhanden["datei"]          # Datei verschwunden, Nummer bleibt
        elif p["art"] == "wort":
            nr_w += 1; datei = "w%04d.mp3" % nr_w
        else:
            nr_g += 1; datei = "g%02d.mp3" % nr_g

        lang = p["art"] == "geschichte"
        gesprochen = sprechtext_alle(p["text"]) if p.get("alle") else sprechtext(p["text"])
        ton = hole(dienst, zugang, gesprochen,
                   stimme_gesch if lang else stimme, not lang)
        if len(ton) < 800:
            print("  WARNUNG: %s ist nur %d Byte groß – vermutlich stumm"
                  % (datei, len(ton)))
            fehlt += 1
        io.open(os.path.join(AUDIO, datei), "wb").write(ton)
        # Ein neuer Eintrag ohne "w": Neue Aufnahme heisst neue Zeiten, die
        # alten gehoerten zur alten Datei. 20.10.2026.
        bekannt[p["key"]] = {"key": p["key"], "datei": datei,
                             "text": p["text"], "stimme": stimme_gesch if lang else stimme}
        neu += 1
        if neu % 25 == 0:
            _schreibe_index(bekannt)        # Zwischenstand sichern
            print("  %4d/%d ..." % (neu, len(posten)))
        time.sleep(0.1)

    _schreibe_index(bekannt)
    gesamt = sum(os.path.getsize(os.path.join(AUDIO, e["datei"]))
                 for e in bekannt.values()
                 if os.path.exists(os.path.join(AUDIO, e["datei"])))
    print("\n%d neu erzeugt, %d Töne insgesamt, %.1f MB"
          % (neu, len(bekannt), gesamt / 1048576.0))
    if fehlt:
        print("%d Dateien sind verdächtig klein – bitte anhören." % fehlt)
    print("index.json geschrieben. Jetzt ton_pruefen.py laufen lassen.")


def _schreibe_index(bekannt):
    # Die Wortzeiten "w" stehen je Geschichte in EINER Zeile. Mit indent=1
    # stuende jede Zahl auf einer eigenen Zeile - rund 2.700 Zeilen mehr fuer
    # 666 Wortpaare, und jeder Diff waere unlesbar. Platzhalter statt eigenem
    # Encoder, damit json.dumps fuer alles andere zustaendig bleibt und der
    # Rest der Datei Zeichen fuer Zeichen so aussieht wie bisher. 20.10.2026.
    ersatz, toene = {}, []
    for e in sorted(bekannt.values(), key=lambda e: e["datei"]):
        if "w" in e:
            platz = "\x00wortzeiten%d\x00" % len(ersatz)
            ersatz[json.dumps(platz)] = json.dumps(e["w"], separators=(",", ":"))
            e = dict(e, w=platz)
        toene.append(e)
    text = json.dumps({"version": 1, "toene": toene}, ensure_ascii=False, indent=1)
    for platz, w in ersatz.items():
        text = text.replace(platz, w, 1)
    io.open(INDEX, "w", encoding="utf-8").write(text)


# --------------------------------------------------------------------- Start

def main():
    arg = sys.argv[1:]
    zugang = lade_zugang()
    name = zugang.get("dienst", "azure")
    dienst = {"azure": azure, "google": google}.get(name)
    if not dienst:
        raise SystemExit("Unbekannter Dienst in tts_zugang.json: %s" % name)

    if "--probe" in arg:
        stimmen = zugang.get("probestimmen") or [zugang.get("stimme")]
        return probe(dienst, zugang, [s for s in stimmen if s])

    stimme = zugang.get("stimme")
    if "--stimme" in arg:
        stimme = arg[arg.index("--stimme") + 1]
    if not stimme:
        raise SystemExit("Keine Stimme gewählt. Erst  --probe  laufen lassen,\n"
                         "dann  --stimme <name>  angeben.")
    grosser_lauf(dienst, zugang, stimme,
                 zugang.get("stimme_geschichten") or stimme,
                 nur_geschichten="--nur-geschichten" in arg)


if __name__ == "__main__":
    main()
