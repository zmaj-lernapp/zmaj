# -*- coding: utf-8 -*-
"""Ein nachgestelltes Firebase fuer die Browsertests (19.10.2026, seit
28.10.2026 eine eigene Datei fuer test_cloud.py und test_anmeldung.py).

Die Attrappe beantwortet jede Anfrage an Firebase Auth, den Token-Dienst
und Firestore im Browser selbst (page.route) - kein Byte verlaesst den
Rechner. Sie kann, was die App braucht:
  - anonym und mit E-Mail anlegen (accounts:signUp), dabei EMAIL_EXISTS und
    WEAK_PASSWORD,
  - mit Passwort anmelden (accounts:signInWithPassword), mit dem Schutz vor
    E-Mail-Aufzaehlung: falsche Adresse und falsches Passwort heissen
    beide INVALID_LOGIN_CREDENTIALS,
  - mit Google anmelden (accounts:signInWithIdp, Token "google-probe"),
  - mit Apple anmelden (signInWithIdp, Token "apple-probe", nonce
    "nonce-probe") und Apples Token widerrufen (v2 accounts:revokeToken),
    seit 30.10.2026 fuer die iOS-Fassung,
  - Mails anstossen (accounts:sendOobCode, PASSWORD_RESET und VERIFY_EMAIL;
    der Kopf X-Firebase-Locale wird mitgeschrieben),
  - den Ausweis erneuern (securetoken), auf Wunsch mit TOKEN_EXPIRED oder
    einem 503,
  - je Konto ein Dokument users/{uid} lesen, schreiben, loeschen, beim
    Lesen und Schreiben mit der Antwortmaske mask.fieldPaths und beim
    Schreiben mit updateMask.fieldPaths (nur diese Felder schreiben) - beide
    wie Firestore (20.11.2026), dazu updateTime und die Vorbedingungen
    currentDocument.updateTime und currentDocument.exists (23.12.2026),
  - Konten loeschen, auch mit CREDENTIAL_TOO_OLD_LOGIN_AGAIN,
  - und auf Wunsch jede Anfrage abbrechen wie ohne Netz (abbruch).
Seit 01.11.2026 dazu das Feedback der App ueber das Kontaktformular
(anonym_neu): eine eigene anonyme Anmeldung je Nachricht, nachrichten/{uid}
per documents:commit anlegen - nach denselben Bedingungen wie in
firestore.rules (nur anonym, nur unter der eigenen uid, nur diese Felder,
nur Anlegen) - und die anonyme Anmeldung wieder loeschen.
"""
import json
import os
import re
import urllib.parse

FIREBASE = ("identitytoolkit.googleapis.com", "securetoken.googleapis.com", "firestore.googleapis.com")
PROJEKT = "zmaj-probe"
SCHLUESSEL = "AIza" + "Probe" * 7          # erfunden, nur fuer die Tests
# Aus Stuecken, damit tests/test_cloud.py (kein echter Wert im Repo) ihn
# nicht fuer einen echten haelt.
CLIENT = "1234567" + "89012-" + "probe" * 6 + ".apps." + "googleusercontent.com"
UID = "uidProbe1"


def dok_pfad(uid=UID):
    return "firestore.googleapis.com/v1/projects/%s/databases/(default)/documents/users/%s" % (PROJEKT, uid)


COMMIT = "firestore.googleapis.com/v1/projects/%s/databases/(default)/documents:commit" % PROJEKT
SPRACHEN = ("de", "en", "tr", "sv", "nl", "nb", "da", "fr")


def _regel_adresse():
    """Das Muster fuer antwort, gelesen aus firestore.rules - so prueft die
    Attrappe genau wie die Regel (RE2, mit Pythons re gleich)."""
    pfad = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "firestore.rules")
    with open(pfad, encoding="utf-8") as f:
        return re.search(r'd\.antwort\.matches\("([^"]+)"\)', f.read()).group(1)


ADRESSE = _regel_adresse()


def nachricht_erlaubt(schreiben, uid):
    """Was firestore.rules fuer nachrichten/{uid} verlangt (gueltig() und
    das Anlegen unter der eigenen uid). istAbsender prueft der Aufrufer."""
    try:
        felder = schreiben["update"]["fields"]
        werte = {k: v["stringValue"] for k, v in felder.items() if set(v) == {"stringValue"}}
        return (set(schreiben) == {"update", "updateTransforms", "currentDocument"}
                and schreiben["update"]["name"]
                == "projects/%s/databases/(default)/documents/nachrichten/%s" % (PROJEKT, uid)
                and set(werte) == set(felder) == {"text", "antwort", "sprache"}
                and schreiben["updateTransforms"] == [{"fieldPath": "zeit", "setToServerValue": "REQUEST_TIME"}]
                and schreiben["currentDocument"] == {"exists": False}
                and 0 < len(werte["text"]) <= 5000
                and len(werte["antwort"]) <= 254 and re.fullmatch(ADRESSE, werte["antwort"]) is not None
                and werte["sprache"] in SPRACHEN)
    except (KeyError, TypeError, AttributeError):
        return False


class Attrappe:
    """Beantwortet die Anfragen an Firebase im Browser selbst.

    19.10.2026, fuers Loeschen: alt sind Ausweise, mit denen Firebase das
    Konto nicht mehr loescht (CREDENTIAL_TOO_OLD_LOGIN_AGAIN - die Anmeldung
    liegt zu lange zurueck); google_uid ist das Konto, das Googles Auswahl
    liefert; dok_fehler laesst das Loeschen der Sicherung scheitern.
    28.10.2026: konten (E-Mail -> Passwort, uid) fuer die Anmeldung mit
    E-Mail, mails fuer sendOobCode, token_fehler fuer securetoken
    ("TOKEN_EXPIRED" oder eine Zahl wie 503), abbruch fuer ein Netz, das
    nicht antwortet. anmelde_fehler laesst das Anmelden und Anlegen
    scheitern, wie token_fehler (Pruefbericht vom 28.10.: der Ausweg
    "Erst einmal weiterlernen" auch bei Fehlern von Firebase).
    kontingent_weg: Firestore beantwortet alles mit 429 RESOURCE_EXHAUSTED,
    wie wenn das Tageskontingent des Projekts aufgebraucht ist
    (Gegenpruefung 28.10.: Abmelden sagt dann nicht "brauchst Internet").
    schreib_abbruch (17.11.2026): das Schreiben (PATCH) bricht ab wie in
    einer App, die Android nach dem Wegwischen beendet - "verloren": es kommt
    nie an, "angekommen": Firestore hat es, nur die Antwort fehlt.
    maske_fehler und token_fehler_folge (Pruefbefund 17.11.2026): Statuscodes
    wie 503, mit denen die naechsten Lesevorgaenge mit Feldmaske bzw. die
    naechsten Anfragen an securetoken je einmal scheitern - ein Fehler, der
    vorbeigeht, keine abgelehnte Maske.
    vor_schreiben, schreib_fehler und konflikt_art (23.12.2026): Funktionen,
    die je einmal laufen, bevor das naechste Schreiben (PATCH) geprueft wird -
    so schreibt "im selben Augenblick" ein anderes Geraet dazwischen; Paare
    (Status, Fehlername), mit denen die naechsten Schreiben je einmal
    scheitern; und welche Antwort eine nicht erfuellte Vorbedingung gibt.
    Google nennt den HTTP-Code dafuer nicht, darum probieren die Tests alle
    durch, die in Frage kommen."""

    def __init__(self):
        self.doks = {}
        self.anfragen = []
        self.gueltig = {"id-1", "id-2"}
        self.id_uid = {"id-1": UID, "id-2": UID}
        self.erneuern = {"r-1": UID}
        self.alt = set()
        self.google_uid = UID
        self.google_n = 0
        self.dok_fehler = False
        self.konto_weg = False
        self.geloescht_mit = []
        self.konten = {}
        self.mails = []
        self.token_fehler = None
        self.anmelde_fehler = None
        self.kontingent_weg = False
        self.schreib_abbruch = None
        self.abbruch = False
        self.n = 0
        # Mit Apple anmelden (iOS, 30.10.2026): Token "apple-probe" mit dem
        # rohen nonce "nonce-probe"; widerrufen sammelt accounts:revokeToken.
        self.widerrufen = []
        self.widerruf_fehler = None
        # Feedback ueber das Formular (01.11.2026). Ohne anonym_neu bleibt
        # die anonyme Anmeldung, wie die Tests vom 19.10. sie kennen: das
        # Probekonto UID. Mit anonym_neu bekommt jede eine eigene uid
        # (anonym_ausweis: uid -> Ausweis), anonyme sind die noch nicht
        # geloeschten. nachricht_fehler: Firestore antwortet aufs Anlegen
        # mit diesem Status, wie wenn die Regel ablehnt.
        self.anonym_neu = False
        self.anonym_ausweis = {}
        self.anonyme = set()
        self.nachrichten = {}
        self.nachricht_fehler = None
        # Je Lesen von users/{uid} die Feldmaske oder None (13.11.2026).
        self.masken = []
        # maske_abgelehnt: Firestore nimmt die Feldmaske nicht an (400).
        self.maske_abgelehnt = False
        # Je einmal scheitern, siehe oben (Pruefbefund 17.11.2026).
        self.maske_fehler = []
        self.token_fehler_folge = []
        # Je Schreiben (PATCH) von users/{uid} (20.11.2026, Optimierung
        # Punkt 4): die rohe Query, mask.fieldPaths, updateMask.fieldPaths
        # (je None, wenn nicht gesetzt) und der Koerper der Antwort.
        self.schreiben = []
        # Wann users/{uid} zuletzt geschrieben wurde (updateTime, 23.12.2026):
        # uid -> (Inhalt, Zeit). Auch wenn ein Test das Dokument selbst setzt,
        # gilt es als neu geschrieben, siehe zeit().
        self.zeiten = {}
        self.vor_schreiben = []
        self.schreib_fehler = []
        self.konflikt_art = None

    # Das Dokument des Probekontos UID - so lesen es die Tests vom 19.10.
    @property
    def dok(self):
        return self.doks.get(UID)

    @dok.setter
    def dok(self, wert):
        if wert is None:
            self.doks.pop(UID, None)
        else:
            self.doks[UID] = wert

    def zeit(self, uid=UID):
        """updateTime von users/{uid}: neu bei jeder Aenderung, sonst gleich."""
        inhalt = json.dumps(self.doks[uid], sort_keys=True)
        if self.zeiten.get(uid, ("", ""))[0] != inhalt:
            self.n += 1
            self.zeiten[uid] = (inhalt, "2026-12-23T20:15:01.%06dZ" % self.n)
        return self.zeiten[uid][1]

    def _vorbedingung(self, uid, abfrage):
        """None, wenn currentDocument.* zutrifft (oder fehlt), sonst (Status,
        Fehlername), wie Firestore ablehnt."""
        da = uid in self.doks
        wann, gibt = abfrage.get("currentDocument.updateTime"), abfrage.get("currentDocument.exists")
        if wann is not None and gibt is not None:
            return 400, "INVALID_ARGUMENT"
        if wann is not None:
            if not re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(\.\d{1,9})?Z", wann[0]):
                return 400, "INVALID_ARGUMENT"
            if not da:
                return self.konflikt_art or (404, "NOT_FOUND")
            if wann[0] != self.zeit(uid):
                return self.konflikt_art or (400, "FAILED_PRECONDITION")
        if gibt is not None and gibt[0] not in ("true", "false"):
            return 400, "INVALID_ARGUMENT"
        if gibt == ["false"] and da:
            return self.konflikt_art or (409, "ALREADY_EXISTS")
        if gibt == ["true"] and not da:
            return self.konflikt_art or (404, "NOT_FOUND")
        return None

    def _ausweis(self, uid):
        self.n += 1
        neu = "id-%s-%d" % (uid, self.n)
        self.gueltig.add(neu)
        self.id_uid[neu] = uid
        return neu

    def konto_anlegen(self, email, pw, uid=None):
        uid = uid or "uidMail%d" % (len(self.konten) + 1)
        self.konten[email.lower()] = {"pw": pw, "uid": uid}
        self.erneuern["r-" + uid] = uid
        return uid

    def __call__(self, route, request):
        url, art = request.url, request.method
        kopf = {"Access-Control-Allow-Origin": "*",
                "Access-Control-Allow-Headers": "authorization, content-type, x-firebase-locale",
                "Access-Control-Allow-Methods": "GET, POST, PATCH, DELETE, OPTIONS"}
        if art == "OPTIONS":
            return route.fulfill(status=204, headers=kopf)
        if self.abbruch:
            self.anfragen.append(("ABBRUCH", url, ""))
            return route.abort()
        teile = urllib.parse.urlsplit(url)
        ausweis = request.headers.get("authorization", "")
        self.anfragen.append((art, teile.netloc + urllib.parse.unquote(teile.path), ausweis))

        def antwort(status, daten):
            route.fulfill(status=status, headers=kopf, content_type="application/json", body=json.dumps(daten))

        def fehler(grund, status=400):
            return antwort(status, {"error": {"code": status, "message": grund}})

        schluessel = urllib.parse.parse_qs(teile.query).get("key", [""])[0]
        if teile.netloc != "firestore.googleapis.com" and schluessel != SCHLUESSEL:
            return fehler("API_KEY_INVALID")
        daten = {}
        if teile.netloc == "identitytoolkit.googleapis.com":
            daten = json.loads(request.post_data or "{}")
        if self.anmelde_fehler and teile.path in (
                "/v1/accounts:signUp", "/v1/accounts:signInWithPassword", "/v1/accounts:signInWithIdp"):
            f = self.anmelde_fehler
            return fehler("UNAVAILABLE", f) if isinstance(f, int) else fehler(f)
        if teile.path == "/v1/accounts:signUp":
            if "email" not in daten and self.anonym_neu:
                uid = "uidAnonym%d" % (len(self.anonym_ausweis) + 1)
                self.anonym_ausweis[uid] = self._ausweis(uid)
                self.anonyme.add(uid)
                return antwort(200, {"localId": uid, "idToken": self.anonym_ausweis[uid],
                                     "refreshToken": "r-" + uid, "expiresIn": "3600"})
            if "email" not in daten:
                return antwort(200, {"localId": UID, "idToken": "id-1", "refreshToken": "r-1", "expiresIn": "3600"})
            email, pw = str(daten.get("email", "")), str(daten.get("password", ""))
            if "@" not in email:
                return fehler("INVALID_EMAIL")
            if email.lower() in self.konten:
                return fehler("EMAIL_EXISTS")
            if len(pw) < 6:
                return fehler("WEAK_PASSWORD : Password should be at least 6 characters")
            uid = self.konto_anlegen(email, pw)
            return antwort(200, {"localId": uid, "email": email, "idToken": self._ausweis(uid),
                                 "refreshToken": "r-" + uid, "expiresIn": "3600"})
        if teile.path == "/v1/accounts:signInWithPassword":
            k = self.konten.get(str(daten.get("email", "")).lower())
            if not k or k["pw"] != daten.get("password"):
                return fehler("INVALID_LOGIN_CREDENTIALS")
            return antwort(200, {"localId": k["uid"], "email": daten["email"], "idToken": self._ausweis(k["uid"]),
                                 "refreshToken": "r-" + k["uid"], "expiresIn": "3600", "registered": True})
        if teile.path == "/v1/accounts:sendOobCode":
            self.mails.append({"art": daten.get("requestType"), "email": daten.get("email"),
                               "idToken": daten.get("idToken"),
                               "sprache": request.headers.get("x-firebase-locale")})
            if daten.get("requestType") == "VERIFY_EMAIL" and daten.get("idToken") not in self.gueltig:
                return fehler("INVALID_ID_TOKEN")
            # Mit dem Schutz vor E-Mail-Aufzaehlung auch fuer unbekannte Adressen 200.
            return antwort(200, {"email": daten.get("email") or ""})
        if teile.netloc == "securetoken.googleapis.com":
            if self.token_fehler_folge:
                return fehler("UNAVAILABLE", self.token_fehler_folge.pop(0))
            if isinstance(self.token_fehler, int):
                return fehler("UNAVAILABLE", self.token_fehler)
            if self.token_fehler:
                return fehler(self.token_fehler)
            form = urllib.parse.parse_qs(request.post_data or "")
            uid = self.erneuern.get((form.get("refresh_token") or [""])[0])
            if form.get("grant_type") != ["refresh_token"] or not uid:
                return fehler("INVALID_REFRESH_TOKEN")
            neu = "id-2" if uid == UID else self._ausweis(uid)
            return antwort(200, {"id_token": neu, "refresh_token": form["refresh_token"][0], "expires_in": "3600",
                                 "user_id": uid, "project_id": "1"})
        if teile.path == "/v2/accounts:revokeToken":
            self.widerrufen.append(daten)
            if self.widerruf_fehler:
                return fehler(self.widerruf_fehler)
            if daten.get("idToken") not in self.gueltig:
                return fehler("INVALID_ID_TOKEN")
            return antwort(200, {})
        if teile.path == "/v1/accounts:signInWithIdp":
            if daten.get("postBody") not in ("id_token=google-probe&providerId=google.com",
                                             "id_token=apple-probe&providerId=apple.com&nonce=nonce-probe"):
                return fehler("INVALID_IDP_RESPONSE")
            self.google_n += 1
            neu = "id-g%d" % self.google_n
            self.gueltig.add(neu)
            self.id_uid[neu] = self.google_uid
            self.erneuern["r-1"] = UID
            return antwort(200, {"localId": self.google_uid, "idToken": neu, "refreshToken": "r-1",
                                 "email": "probe@gmail.example", "expiresIn": "3600"})
        if teile.path == "/v1/accounts:delete":
            token = daten.get("idToken")
            self.geloescht_mit.append(token)
            anonym = self.id_uid.get(token)
            if token in self.gueltig and anonym in self.anonym_ausweis:
                # Die anonyme Anmeldung des Feedbacks: nur sie ist weg.
                self.anonyme.discard(anonym)
                self.gueltig.discard(token)
                return antwort(200, {})
            if token not in self.gueltig:
                return fehler("INVALID_ID_TOKEN")
            if token in self.alt:
                return fehler("CREDENTIAL_TOO_OLD_LOGIN_AGAIN")
            if self.konto_weg:
                return fehler("USER_NOT_FOUND")
            self.konto_weg = True
            uid = self.id_uid.get(token)
            for email in [e for e, k in self.konten.items() if k["uid"] == uid]:
                del self.konten[email]
            return antwort(200, {})
        if teile.netloc == "firestore.googleapis.com" and art == "POST" \
                and teile.netloc + urllib.parse.unquote(teile.path) == COMMIT:
            # Nur was firestore.rules erlaubt: anlegen unter der eigenen uid,
            # und nur mit einer anonymen Anmeldung (istAbsender) - mit dem
            # Ausweis des Kontos lehnt die Regel ab.
            if self.nachricht_fehler:
                return antwort(self.nachricht_fehler, {"error": {"code": self.nachricht_fehler,
                                                                 "status": "PERMISSION_DENIED"}})
            token = ausweis[len("Bearer "):] if ausweis.startswith("Bearer ") else ""
            uid = self.id_uid.get(token) if token in self.gueltig else None
            schreiben = json.loads(request.post_data or "{}").get("writes") or []
            if uid not in self.anonyme or len(schreiben) != 1 or not nachricht_erlaubt(schreiben[0], uid):
                return antwort(403, {"error": {"code": 403, "status": "PERMISSION_DENIED"}})
            if uid in self.nachrichten:
                return antwort(400, {"error": {"code": 400, "status": "FAILED_PRECONDITION"}})
            self.nachrichten[uid] = {k: v["stringValue"] for k, v in schreiben[0]["update"]["fields"].items()}
            return antwort(200, {"writeResults": [{"updateTime": "2026-11-01T12:00:00Z"}],
                                 "commitTime": "2026-11-01T12:00:00Z"})
        if teile.netloc == "firestore.googleapis.com":
            vorn = "/v1/projects/%s/databases/(default)/documents/users/" % PROJEKT
            pfad = urllib.parse.unquote(teile.path)
            if not pfad.startswith(vorn):
                return antwort(404, {"error": {"status": "NOT_FOUND"}})
            if self.kontingent_weg:
                return antwort(429, {"error": {"code": 429, "message": "Quota exceeded.",
                                               "status": "RESOURCE_EXHAUSTED"}})
            uid = pfad[len(vorn):]
            token = ausweis[len("Bearer "):] if ausweis.startswith("Bearer ") else ""
            if token not in self.gueltig or self.id_uid.get(token) != uid:
                return antwort(403, {"error": {"status": "PERMISSION_DENIED"}})
            if art == "GET":
                # Mit Feldmaske (13.11.2026, "erst nachsehen"): nur diese Felder,
                # wie Firestore mit mask.fieldPaths.
                maske = urllib.parse.parse_qs(teile.query).get("mask.fieldPaths")
                self.masken.append(maske)
                if maske is not None and self.maske_fehler:
                    status = self.maske_fehler.pop(0)
                    return antwort(status, {"error": {"code": status, "message": "Probe.", "status": "UNAVAILABLE"}})
                if maske is not None and self.maske_abgelehnt:
                    return antwort(400, {"error": {"code": 400, "message": "Invalid mask.",
                                                   "status": "INVALID_ARGUMENT"}})
                if uid not in self.doks:
                    return antwort(404, {"error": {"status": "NOT_FOUND"}})
                felder = self.doks[uid]
                if maske is not None:
                    felder = {k: v for k, v in felder.items() if k in maske}
                kopfdaten = {"updateTime": self.zeit(uid)}
                return antwort(200, dict(kopfdaten, fields=felder) if felder else kopfdaten)
            if art == "PATCH":
                # Zwei aehnliche Parameter wie bei Firestore (20.11.2026,
                # geprueft_netz.md B1): updateMask.fieldPaths schreibt NUR die
                # genannten Felder (fehlt eins im Koerper, ist es weg), alle
                # anderen bleiben, wie sie sind. mask.fieldPaths aendert am
                # Schreiben nichts, es bestimmt nur, welche Felder die
                # Antwort enthaelt. Ohne beide: ganz ersetzen, alles zurueck.
                abfrage = urllib.parse.parse_qs(teile.query)
                maske = abfrage.get("mask.fieldPaths")
                schreibmaske = abfrage.get("updateMask.fieldPaths")
                eintrag = {"query": teile.query, "mask": maske, "updateMask": schreibmaske, "antwort": None,
                           "abgelehnt": None}
                self.schreiben.append(eintrag)
                if self.schreib_abbruch == "verloren":
                    return route.abort()
                if self.vor_schreiben:
                    self.vor_schreiben.pop(0)()
                nein = self.schreib_fehler.pop(0) if self.schreib_fehler else self._vorbedingung(uid, abfrage)
                if nein:
                    eintrag["abgelehnt"] = nein[1]
                    return antwort(nein[0], {"error": {"code": nein[0], "message": "Probe.", "status": nein[1]}})
                neu = json.loads(request.post_data)["fields"]
                if schreibmaske is None:
                    felder = neu
                else:
                    felder = dict(self.doks.get(uid) or {})
                    for feld in schreibmaske:
                        if feld in neu:
                            felder[feld] = neu[feld]
                        else:
                            felder.pop(feld, None)
                self.doks[uid] = felder
                if self.schreib_abbruch == "angekommen":
                    return route.abort()
                if maske is not None:
                    felder = {k: v for k, v in felder.items() if k in maske}
                eintrag["antwort"] = dict({"fields": felder} if felder else {}, updateTime=self.zeit(uid))
                return antwort(200, eintrag["antwort"])
            if art == "DELETE":
                if self.dok_fehler:
                    return antwort(503, {"error": {"code": 503, "status": "UNAVAILABLE"}})
                self.doks.pop(uid, None)
                return antwort(200, {})
        return antwort(404, {"error": {"message": "unbekannt"}})


def wege(attrappe):
    return [(a, p) for a, p, _ in attrappe.anfragen]
