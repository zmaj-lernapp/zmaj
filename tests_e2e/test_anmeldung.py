# -*- coding: utf-8 -*-
"""Die Pflicht-Anmeldung (28.10.2026, v109) - im echten Browser.

Ajdin am 26./27.10.2026: Anmeldung mit Firebase schon in v109, Pflicht,
mit Google und mit E-Mail und Passwort; neue Nutzer machen erst die 1.
Lektion, bestehende melden sich beim naechsten Start an; "anmelden soll nur
einmal passieren wie bei duolingo"; ohne Internet wird trotzdem gelernt.
Plan: Release\\Firebase_Plan_v109.md, Abschnitt 6.2.

Firebase beantwortet firebase_attrappe.py, die Huelle (ZmajAnmeldung)
ersetzt PLUGIN unten - es zaehlt jeden Aufruf in sessionStorage, und die
"native Kopie" der Sitzung liegt dort auch, damit sie ein Leeren von
localStorage uebersteht wie die echte in den SharedPreferences. Kein Byte
verlaesst den Rechner.

Ohne Firebase-Projekt (die Quelle, CLOUD_AN = false) bleibt alles wie vor
v109: test_ohne_projekt_alles_wie_heute.
"""
import datetime
import json

import pytest
from conftest import DURCHSPIELEN
from firebase_attrappe import CLIENT, FIREBASE, UID, Attrappe, dok_pfad, wege
from gepackt import datei_aus, stand_aus

KONTO = "identitytoolkit.googleapis.com/v1/accounts:"

# Die Liste unter dem Passwort beim Anlegen, seit 29.10.2026 (PW_REGELN_CLOUD).
# Gross und klein mit "(A–Z)" und "(a–z)": nur die zaehlen bei Firebase.
REGELN = ("konto.regel_laenge", "konto.regel_gross_az", "konto.regel_klein_az", "konto.regel_zahl", "konto.regel_zeichen")
# Die Sonderzeichen, die Zmajs Firebase-Projekt selbst meldet (GET
# identitytoolkit v2/passwordPolicy, allowedNonAlphanumericCharacters,
# 30.10.2026) - und was NICHT zaehlt. - und ` nannte die Anleitung nicht,
# der Server zaehlt sie aber, also auch die App (PW_ZEICHEN_CLOUD).
FIREBASE_ZEICHEN = "^$*.[]{}()?\"!@#%&/\\,><':;|_~`-"
KEINE_ZEICHEN = ("+", "€", " ", "=", "§", "ß", "Ä", "é")

# Wie DURCHSPIELEN, aber nur bis zum ersten gewussten Wort - eine halb
# gemachte Lektion (Gegenpruefung 28.10.2026).
_SCHLEIFE = "X().i < liste().length;"
assert DURCHSPIELEN.count(_SCHLEIFE) == 1
BIS_ZUM_ERSTEN_WORT = DURCHSPIELEN.replace(_SCHLEIFE, "X().i < liste().length && known.size === 0;")

# Der Ersatz fuer das Plugin der Huelle. sessionStorage ueberlebt Neuladen
# und localStorage.clear() - wie die SharedPreferences "zmaj_konto".
PLUGIN = r"""
(() => {
  const ss = window.sessionStorage;
  const lies = (k, d) => { try{ return JSON.parse(ss.getItem(k) || d); }catch(e){ return JSON.parse(d); } };
  const merk = (name, daten) => { const a = lies('probe_aufrufe', '[]'); a.push([name, daten || null]); ss.setItem('probe_aufrufe', JSON.stringify(a)); };
  window.Capacitor = {Plugins: {ZmajAnmeldung: {
    googleAusweis: async (o) => { merk('googleAusweis', o);
      const f = ss.getItem('probe_google_fehler');
      if(f){ const e = new Error(f); e.code = f; throw e; }
      return {idToken: 'google-probe'}; },
    sitzungMerken: async (o) => { merk('sitzungMerken', o); ss.setItem('probe_nativ', JSON.stringify(o)); return {ok: true}; },
    sitzungHolen: async () => { merk('sitzungHolen'); return lies('probe_nativ', '{}'); },
    restoreSichern: async (o) => { merk('restoreSichern', o); return {ok: true}; },
    restoreHolen: async () => { merk('restoreHolen'); return lies('probe_restore', '{}'); },
    abmelden: async () => { merk('abmelden'); ss.removeItem('probe_nativ'); ss.removeItem('probe_restore'); return {ok: true}; },
  }}};
})();
"""

# Fertig gestartet: wie BEREIT in conftest.py, aber die Anmeldeseite zaehlt
# auch - dort ist der Einstellungsknopf mit Absicht weg.
BEREIT = ("typeof CATEGORIES !== 'undefined' && CATEGORIES && CATEGORIES.length > 0"
          " && typeof standGeladen !== 'undefined' && standGeladen"
          " && (document.getElementById('btnSettings').style.display === 'inline-block'"
          "     || document.getElementById('profileView').style.display === 'block')")

ZUSTAND = """() => ({
  sicht: ['profileView','pfad','levelView','storyView','shopView','einstufungView','kontoView','settingsView']
           .filter(v => sichtbar(v)),
  wahl: !document.getElementById('anmWahl').hidden,
  form: !document.getElementById('kontoForm').hidden,
  titel: document.getElementById('kontoTitel').textContent,
  frage: document.getElementById('kontoFrage').textContent,
  merker: JSON.parse(localStorage.getItem('zmaj_cloud') || 'null'),
  woerter: known.size, tage: days.size,
})"""


def _aufrufe(seite, name=None):
    a = seite.js("() => JSON.parse(sessionStorage.getItem('probe_aufrufe') || '[]')")
    return [d for n, d in a if n == name] if name else [n for n, _ in a]


def _t(seite, schluessel, werte=None):
    return seite.js("([k, w]) => t(k, w || {})", [schluessel, werte])


def _starten(seite, cloud_html, stand=None, attrappe=None, sprache="de", vorbereiten=None, plugin=True):
    """Wie Seite.starten(), aber mit der eingeschalteten Anmeldung und dem
    Plugin-Ersatz, und fertig ist es auch auf der Anmeldeseite."""
    attrappe = attrappe or Attrappe()
    seite.page.route("**/app/index.html", lambda r: r.fulfill(
        status=200, content_type="text/html; charset=utf-8", body=cloud_html))
    for host in FIREBASE:
        seite.page.route("https://%s/**" % host, attrappe)
    if plugin:
        seite.page.add_init_script(PLUGIN)
    seite.page.goto(seite.basis + "/leer")
    seite.js("""([stand, sprache]) => {
        localStorage.clear(); sessionStorage.clear();
        if(stand) localStorage.setItem('zmaj_stand', JSON.stringify(stand));
        localStorage.setItem('zmaj_einwilligung', JSON.stringify({wahl:'nein', stand:1, zeit:new Date().toISOString()}));
        localStorage.setItem('zmaj_sprache', sprache);
    }""", [stand, sprache])
    if vorbereiten:
        seite.js(vorbereiten)
    seite.page.goto(seite.basis + "/app/index.html")
    seite.page.wait_for_function(BEREIT, timeout=30000)
    return attrappe


def _neu_laden(seite):
    seite.page.reload()
    seite.page.wait_for_function(BEREIT, timeout=30000)


def _gelernt(heute_stand, seite=None, tage=1):
    heute = datetime.date.today()
    return heute_stand(gewusst=["probe:geraet"],
                       tage=[(heute - datetime.timedelta(days=i)).isoformat() for i in range(tage)])


def _fertig(seite):
    seite.page.wait_for_function("() => !anmeldungLaeuft && !cloudLaeuft")


def _warte(seite, bedingung):
    for _ in range(200):
        if bedingung():
            return
        seite.page.wait_for_timeout(25)
    raise AssertionError("wartet vergeblich")


def _mail_anmelden(seite, email, pw, neu=False):
    if seite.js("() => !document.getElementById('anmWahl').hidden"):
        seite.page.click("#anmMail")
    if neu:
        seite.page.click("#kontoWechsel")
    seite.page.fill("#kontoMail", email)
    seite.page.fill("#kontoPw", pw)
    if neu:
        seite.page.fill("#kontoPw2", pw)
    seite.page.click("#kontoSenden")
    _fertig(seite)


def _cloud_stand(attrappe, uid, woerter, tage, rev="tablet.1"):
    text = json.dumps({"app": "zmaj", "version": 1, "stand": {"gewusst": woerter, "tage": tage}})
    attrappe.doks[uid] = {"daten": {"stringValue": text}, "rev": {"stringValue": rev}}


# ------------------------------------------------------------ ohne Projekt ---

def test_ohne_projekt_alles_wie_heute(seite, heute_stand):
    """Die Quelle (CLOUD_AN = false), sogar mit dem Plugin der Huelle: nach
    Lektion 1 kein Tor, kein Aufruf des Plugins, kein Netz, kein Merker."""
    seite.page.add_init_script(PLUGIN)
    seite.starten(stand=heute_stand())
    seite.js("() => { openLevel(0); startLesson(); }")
    seite.durchspielen("lBody", "Lx")
    z = seite.js("""() => ({lHome: !!document.getElementById('lHome'), lMore: !!document.getElementById('lMore'),
                            weiter: !!document.getElementById('anmWeiter'), tage: days.size,
                            faellig: anmeldungFaellig(), modus: cloudModus()})""")
    assert z == {"lHome": True, "lMore": True, "weiter": False, "tage": 1, "faellig": False, "modus": False}, z
    seite.js("() => { showHome(); einstufungWahl(); }")
    assert seite.js("() => [sichtbar('pfad'), !!document.getElementById('eKonto')]") == [True, False]
    # Pruefbericht 28.10.2026: kein "Bedingungen geaendert" fuer ein Konto,
    # das es nicht gibt, und die Sicherung sagt weiter "nur auf diesem Geraet".
    seite.js("() => { showSettings(); }")
    assert seite.js("() => [AGB_WESENTLICH, document.getElementById('setSichSub').textContent]") \
        == ["2026-09-19", _t(seite, "set.sicherung_sub")]
    # 01.11.2026: Ohne Cloud bleibt die Sicherung als Datei, mit beiden Knoepfen.
    assert seite.js("() => ['setSichBox', 'sichSpeichern', 'sichLaden']"
                    ".map(id => document.getElementById(id).offsetParent !== null)") == [True, True, True]
    seite.js("() => { showHome(); }")
    seite.neu_laden()
    assert seite.js("() => sichtbar('pfad') && !sichtbar('profileView')")
    assert _aufrufe(seite) == []
    rest = seite.js("() => Object.keys(localStorage).filter(k => /cloud|abgemeldet/i.test(k))")
    assert rest == []
    assert [u for u in seite.fremd if any(h in u for h in FIREBASE)] == []
    assert seite.fehler == []


# ------------------------------------------------------- neu: das Tor ---

def test_neu_erst_lektion_dann_nur_noch_anmeldung(seite, heute_stand, cloud_html):
    attrappe = _starten(seite, cloud_html, stand=heute_stand())
    assert seite.js("() => [sichtbar('pfad'), anmeldungFaellig()]") == [True, False]
    assert _aufrufe(seite) == ["sitzungHolen", "restoreHolen"]
    # Vor der ersten Lektion, noch ohne Konto: der Profilknopf ist da
    # (14.11.2026), das Profil zeigt Erfolge und Lernserie, aber keinen
    # Kasten mit Konto und Abmelden.
    assert seite.js("() => document.getElementById('btnProfil').style.display") == "inline-block"
    seite.js("() => document.getElementById('btnProfil').click()")
    seite.page.wait_for_function("() => sichtbar('kontoView')")
    assert seite.js("""() => ['erfolgLeiste', 'serieKasten', 'kontoKasten']
                               .map(id => !document.getElementById(id).hidden)""") == [True, True, False]
    seite.js("() => showHome()")
    seite.js("() => { openLevel(0); startLesson(); }")
    seite.durchspielen("lBody", "Lx")
    # Auf dem Ergebnisschirm nur noch "Weiter".
    z = seite.js("""() => ({lHome: !!document.getElementById('lHome'), lMore: !!document.getElementById('lMore'),
                            lPfad: !!document.getElementById('lPfad'),
                            weiter: (document.getElementById('anmWeiter') || {}).textContent})""")
    assert z == {"lHome": False, "lMore": False, "lPfad": False, "weiter": _t(seite, "anm.weiter")}, z
    seite.page.click("#anmWeiter")
    z = seite.js(ZUSTAND)
    assert z["sicht"] == ["profileView"] and z["wahl"] and not z["form"]
    assert z["titel"] == _t(seite, "anm.titel_sichern") and z["frage"] == _t(seite, "anm.text_sichern")
    # Der Google-Knopf ist da (Plugin und Client-ID), die Rechtstexte zum Aufklappen.
    assert seite.js("""() => [!document.getElementById('anmGoogle').hidden,
                              document.getElementById('anmGoogleText').textContent,
                              document.getElementById('anmDs').textContent.length > 500,
                              document.getElementById('anmAgb').textContent.length > 500,
                              document.getElementById('anmImpKopf').textContent,
                              document.getElementById('anmImp').textContent.includes(t('set.anbieter').split('<br>')[0]),
                              document.getElementById('btnSettings').style.display]""") \
        == [True, _t(seite, "anm.google"), True, True, _t(seite, "set.impressum"), True, "none"]
    assert seite.js("() => document.getElementById('btnProfil').style.display") == "none"
    # Kein Weg daran vorbei.
    for weg in ("showHome()", "openLevel(0)", "showLaden()", "openStory(0)", "startLesson()",
                "startTest()", "rundeStarten('topf')", "einstufungStarten()", "showView('pfad')"):
        seite.js("() => { %s; }" % weg)
        assert seite.js(ZUSTAND)["sicht"] == ["profileView"], weg
    # Auch nicht nach einem Neustart.
    _neu_laden(seite)
    z = seite.js(ZUSTAND)
    assert z["sicht"] == ["profileView"] and z["tage"] == 1
    assert [a for a in attrappe.anfragen if a[0] != "OPTIONS"] == []      # gefragt wird erst beim Anmelden
    assert seite.fehler == []


def test_einstufung_danach_weiter_zur_anmeldung(seite, heute_stand, cloud_html):
    _starten(seite, cloud_html, stand=heute_stand())
    # Eine Frage beantwortet, dann beendet: das zaehlt wie Lektion 1 (Plan 2.5).
    seite.js("() => { baueEinstufung('gut'); einstufungStarten(); Ex.results.push(true); Ex.i++; einstufungEnde(); }")
    assert seite.js("() => [einstufung.fragen, document.getElementById('eLos').textContent]") \
        == [1, _t(seite, "anm.weiter")]
    seite.page.click("#eLos")
    assert seite.js(ZUSTAND)["sicht"] == ["profileView"]
    assert seite.fehler == []


def test_einstufung_bei_frage_1_beendet_kein_tor(seite, heute_stand, cloud_html):
    """Gegenpruefung 28.10.2026: Wer die Einstufung bei Frage 1 beendet, hat
    nichts gelernt - bis dahin kam trotzdem gleich die Anmeldung."""
    _starten(seite, cloud_html, stand=heute_stand())
    seite.js("() => { baueEinstufung('etwas'); einstufungStarten(); }")
    assert seite.js("() => sichtbar('einstufungView')")
    seite.page.click("#eQuit")
    seite.page.click("#frJa")
    assert seite.js("() => [einstufung.fragen, document.getElementById('eLos').textContent, anmeldungFaellig()]") \
        == [0, _t(seite, "einst.los"), False]
    seite.page.click("#eLos")
    assert seite.js(ZUSTAND)["sicht"] == ["pfad"]
    _neu_laden(seite)
    assert seite.js(ZUSTAND)["sicht"] == ["pfad"]
    assert seite.fehler == []


def test_lektion_halb_gemacht_kein_tor_erst_fertig(seite, heute_stand, cloud_html):
    """Gegenpruefung 28.10.2026: known.add() laeuft mitten in der Lektion.
    Wer Lektion 1 nach dem ersten gewussten Wort verliess, stand schon vor
    der Anmeldung. Jetzt erst nach der fertigen Lektion."""
    _starten(seite, cloud_html, stand=heute_stand())
    seite.js("() => { openLevel(0); startLesson(); }")
    seite.js(BIS_ZUM_ERSTEN_WORT, ["lBody", "Lx"])
    assert seite.js("() => [known.size > 0, days.size, Lx.i < Lx.queue.length]") == [True, 0, True]
    seite.page.click("#lQuit")
    seite.page.click("#frJa")
    assert seite.js("() => [sichtbar('lesson'), sichtbar('profileView'), anmeldungFaellig()]") == [False, False, False]
    seite.js("() => showHome()")
    assert seite.js(ZUSTAND)["sicht"] == ["pfad"]
    # Lektion 1 noch einmal, jetzt bis zum Ende: dann kommt das Tor.
    seite.js("() => { openLevel(0); startLesson(); }")
    assert seite.js("() => sichtbar('lesson')")
    seite.durchspielen("lBody", "Lx")
    assert seite.js("() => [days.size, (document.getElementById('anmWeiter') || {}).textContent]") \
        == [1, _t(seite, "anm.weiter")]
    seite.page.click("#anmWeiter")
    assert seite.js(ZUSTAND)["sicht"] == ["profileView"]
    assert seite.fehler == []


def test_stand_von_v108_gleich_zur_anmeldung(seite, heute_stand, cloud_html):
    """Wer vor v109 gelernt hat, meldet sich beim naechsten Start an - auch
    wenn sein Stand nur gewusste Woerter hat und keinen Lerntag."""
    _starten(seite, cloud_html, stand=heute_stand(gewusst=["probe:alt"]))
    z = seite.js(ZUSTAND)
    assert z["sicht"] == ["profileView"] and z["woerter"] == 1 and z["tage"] == 0
    assert z["titel"] == _t(seite, "anm.titel_sichern")
    assert seite.fehler == []


# ------------------------------------------------------------- E-Mail ---

def test_konto_mit_email_anlegen(seite, heute_stand, cloud_html):
    attrappe = _starten(seite, cloud_html, stand=_gelernt(heute_stand))
    attrappe.konto_anlegen("da@probe.example", "schon-da-123")
    assert seite.js(ZUSTAND)["titel"] == _t(seite, "anm.titel_sichern")
    seite.page.click("#anmMail")
    z = seite.js(ZUSTAND)
    assert z["form"] and not z["wahl"] and z["titel"] == _t(seite, "konto.anmelden_titel")
    seite.page.click("#kontoWechsel")
    assert seite.js("""() => [document.getElementById('kontoTitel').textContent,
                              document.getElementById('kontoPw2').hidden, document.getElementById('kontoRegeln').hidden,
                              document.getElementById('kontoRegeln').textContent]""") \
        == [_t(seite, "konto.anlegen_titel"), False, False,
            _t(seite, "konto.regeln_titel") + "".join(_t(seite, k, {"n": 8}) for k in REGELN)]
    note = "() => document.getElementById('kontoNote').textContent"
    # Zu kurz, ungleich, keine Adresse - die App sagt es, ohne zu fragen.
    # Seit 29.10.2026 mit Gross- und Kleinbuchstabe, Ziffer und Sonderzeichen.
    for email, pw, pw2, soll in (("neu@probe.example", "kurz", "kurz", ("konto.fehler_kurz", {"n": 8})),
                                 ("neu@probe.example", "Geheim#123", "Geheim#124", ("konto.fehler_wdh", None)),
                                 ("keine-adresse", "Geheim#123", "Geheim#123", ("konto.fehler_email", None))):
        seite.page.fill("#kontoMail", email)
        seite.page.fill("#kontoPw", pw)
        seite.page.fill("#kontoPw2", pw2)
        seite.page.click("#kontoSenden")
        assert seite.js(note) == _t(seite, *soll)
    assert attrappe.anfragen == []
    # Die Adresse hat schon ein Konto.
    seite.page.fill("#kontoMail", "da@probe.example")
    seite.page.fill("#kontoPw", "Geheim#123")
    seite.page.fill("#kontoPw2", "Geheim#123")
    seite.page.click("#kontoSenden")
    _fertig(seite)
    assert seite.js(note) == _t(seite, "konto.fehler_email_da")
    assert seite.js(ZUSTAND)["merker"] is None
    # Jetzt richtig.
    attrappe.anfragen.clear()
    seite.page.fill("#kontoMail", "neu@probe.example")
    seite.page.fill("#kontoPw", "Geheim#123")
    seite.page.fill("#kontoPw2", "Geheim#123")
    seite.page.click("#kontoSenden")
    _fertig(seite)
    seite.page.wait_for_function("() => document.querySelector('.nachfrage #anmFertigOk')")
    # "Du bist angemeldet." gibt es nicht mehr (Ajdin am 29.10.2026: "mach
    # das komplett raus") - weder als Ueberschrift der Karte noch oben.
    assert seite.js("() => [!!document.querySelector('.nachfrage h3'), !!document.querySelector('#livesBar .feedback')]") \
        == [False, False]
    # Die Karte sagt, dass die Mail unterwegs ist, und kurz, wo sie landen
    # kann (Ajdin fand sie am 29.10.2026 im Spam-Ordner).
    assert seite.js("""() => [...document.querySelectorAll('.nachfrage .txt, .nachfrage .spamhinweis')]
                                .map(e => e.textContent)""") \
        == [_t(seite, "konto.bestaetigung_raus"), _t(seite, "konto.spam_kurz")]
    uid = attrappe.konten["neu@probe.example"]["uid"]
    z = seite.js(ZUSTAND)
    assert z["sicht"] == ["pfad"]
    m = z["merker"]
    assert m["art"] == "passwort" and m["uid"] == uid and m["email"] == "neu@probe.example" and m["token"] == "r-" + uid
    assert [w for w in wege(attrappe) if w[1] != KONTO + "sendOobCode"] == [
        ("POST", KONTO + "signUp"), ("GET", dok_pfad(uid)), ("PATCH", dok_pfad(uid))]
    assert "probe:geraet" in stand_aus(attrappe.doks[uid]["daten"]["stringValue"])["gewusst"]
    for _ in range(40):
        if attrappe.mails:
            break
        seite.page.wait_for_timeout(50)
    assert [(x["art"], x["sprache"]) for x in attrappe.mails] == [("VERIFY_EMAIL", "de")]
    assert seite.js("() => document.querySelector('.nachfrage .txt').textContent") == _t(seite, "konto.bestaetigung_raus")
    seite.page.click("#anmFertigOk")
    assert _aufrufe(seite, "sitzungMerken")[-1] == {"art": "passwort", "uid": uid, "token": "r-" + uid,
                                                    "email": "neu@probe.example"}
    seite.page.wait_for_function("() => JSON.parse(sessionStorage.getItem('probe_aufrufe')).some(a => a[0] === 'restoreSichern')")
    assert _aufrufe(seite, "restoreSichern") == [{"uid": uid}]
    assert seite.js("() => [document.getElementById('btnProfil').style.display, document.getElementById('btnSettings').style.display]") \
        == ["inline-block", "inline-block"]
    assert seite.fehler == []


# Die Liste unter dem Passwort: was ist abgehakt, was rot, was steht extra da
LISTE = """() => { const k = document.getElementById('kontoRegeln');
  return {ok: [...k.querySelectorAll('span.ok')].map(s => s.textContent),
          fehlt: [...k.querySelectorAll('span.fehlt')].map(s => s.textContent),
          nein: [...k.querySelectorAll('span.nein')].map(s => s.textContent),
          alle: k.querySelectorAll('span').length,
          note: document.getElementById('kontoNote').textContent,
          rot: document.getElementById('kontoNote').classList.contains('no')}; }"""


def test_passwortregeln_beim_anlegen(seite, heute_stand, cloud_html):
    """Ajdin am 29.10.2026: "mindestens ein Sonderzeichen, mindestens eine
    Zahl, Gross- und Kleinschreibung und was noch so wichtig ist". Die Liste
    hakt beim Tippen ab, gezaehlt wie bei Firebase (nur A-Z, a-z, 0-9 und
    die Sonderzeichen der Richtlinie); der Teil der Adresse vor dem @ darf
    nicht im Passwort stehen. "Konto anlegen" sagt, was fehlt, und fragt
    Firebase erst, wenn alles stimmt. Lehnt Firebase trotzdem ab
    (PASSWORD_DOES_NOT_MEET_REQUIREMENTS), steht ein Satz da, den man
    versteht - beim Anlegen und beim Anmelden. Die Anmeldung mit einem
    alten, einfachen Passwort prueft die Regeln nicht."""
    attrappe = _starten(seite, cloud_html, stand=_gelernt(heute_stand))
    attrappe.konto_anlegen("alt@probe.example", "einfach1")
    seite.page.click("#anmMail")
    seite.page.click("#kontoWechsel")
    r = {k: _t(seite, k, {"n": 8}) for k in REGELN}
    mail = _t(seite, "konto.regel_email")
    # Die Liste nennt den Bereich und Beispiele fuer Sonderzeichen
    # (Pruefung 29.10.2026): wer Ö oder - tippt, sieht, warum kein Haken kommt.
    assert "(A–Z)" in r["konto.regel_gross_az"] and "(a–z)" in r["konto.regel_klein_az"]
    assert "(! ? # @)" in r["konto.regel_zeichen"]
    # Ohne Adresse gibt es den Punkt "nicht deine E-Mail" nicht.
    assert seite.js(LISTE)["alle"] == 5
    seite.page.fill("#kontoMail", "ajdin.probe@probe.example")
    z = seite.js(LISTE)
    # Mit Adresse ist er der sechste Punkt, beim leeren Feld ohne Haken.
    assert z["ok"] == [] and z["alle"] == 6 and z["nein"] == [], z
    # Beim Tippen: Haken fuer alles, was erfuellt ist - auch "nicht deine E-Mail".
    for pw, soll in (("abcdefgh", ["konto.regel_laenge", "konto.regel_klein_az"]),
                     ("Abcdefg1", ["konto.regel_laenge", "konto.regel_gross_az", "konto.regel_klein_az", "konto.regel_zahl"]),
                     ("Abcdefg1!", list(REGELN)),
                     # Umlaute, ß und arabische Ziffern zaehlen bei Firebase nicht als Gross,
                     # klein oder Ziffer - erlaubt sind sie trotzdem.
                     ("ÄÖÜäöüß٣!", ["konto.regel_laenge", "konto.regel_zeichen"]),
                     ("Ölbaum2026!", ["konto.regel_laenge", "konto.regel_klein_az", "konto.regel_zahl",
                                      "konto.regel_zeichen"])):
        seite.page.fill("#kontoPw", pw)
        assert seite.js(LISTE)["ok"] == [r[k] for k in soll] + [mail], pw
    # Genau die Sonderzeichen der Richtlinie, sonst keins.
    for zeichen in FIREBASE_ZEICHEN:
        seite.page.fill("#kontoPw", "Abcdefg1" + zeichen)
        assert r["konto.regel_zeichen"] in seite.js(LISTE)["ok"], zeichen
    for zeichen in KEINE_ZEICHEN:
        seite.page.fill("#kontoPw", "Abcdefg1" + zeichen)
        assert r["konto.regel_zeichen"] not in seite.js(LISTE)["ok"], zeichen
    # Konto anlegen sagt, was als Erstes fehlt, und faerbt rot, was noch fehlt.
    seite.page.fill("#kontoPw2", "")
    for pw, soll, rot in (("abcdefgh", ("konto.fehler_gross_az", None), ["konto.regel_gross_az", "konto.regel_zahl", "konto.regel_zeichen"]),
                          ("Ölbaum2026!", ("konto.fehler_gross_az", None), ["konto.regel_gross_az"]),
                          ("ABCDEFG1!", ("konto.fehler_klein_az", None), ["konto.regel_klein_az"]),
                          ("abcdefgH", ("konto.fehler_zahl", None), ["konto.regel_zahl", "konto.regel_zeichen"]),
                          ("Abcdefg1+", ("konto.fehler_zeichen", None), ["konto.regel_zeichen"]),
                          ("Ab1!", ("konto.fehler_kurz", {"n": 8}), ["konto.regel_laenge"])):
        seite.page.fill("#kontoPw", pw)
        seite.page.click("#kontoSenden")
        z = seite.js(LISTE)
        assert z["note"] == _t(seite, *soll) and z["rot"] and z["fehlt"] == [r[k] for k in rot], (pw, z)
    # Das Beispiel nennt nur Zeichen, die Firebase zaehlt (vorher "- oder €").
    assert "#" in _t(seite, "konto.fehler_zeichen") and "€" not in _t(seite, "konto.fehler_zeichen")
    # Weitertippen nimmt das Rot wieder weg, auch die Zeile darunter.
    seite.page.fill("#kontoPw", "abcdefgH1")
    z = seite.js(LISTE)
    assert z["fehlt"] == [] and z["note"] == "" and not z["rot"], z
    # Der Teil vor dem @, gross oder klein: rot mit Kreuz, nur dann.
    seite.page.fill("#kontoPw", "Ajdin.Probe#1")
    z = seite.js(LISTE)
    assert z["ok"] == [r[k] for k in REGELN] and z["nein"] == [_t(seite, "konto.regel_email")], z
    seite.page.fill("#kontoPw2", "Ajdin.Probe#1")
    seite.page.click("#kontoSenden")
    assert seite.js(LISTE)["note"] == _t(seite, "konto.fehler_pw_email")
    # Andere Adresse eingetippt: die Liste folgt sofort, jetzt mit Haken.
    seite.page.fill("#kontoMail", "zmaj@probe.example")
    z = seite.js(LISTE)
    assert z["nein"] == [] and z["ok"] == [r[k] for k in REGELN] + [mail], z
    # Unter 3 Zeichen vor dem @ zaehlt es nicht, der Punkt faellt weg.
    seite.page.fill("#kontoMail", "aj@probe.example")
    seite.page.fill("#kontoPw", "Ajdin#123")
    z = seite.js(LISTE)
    assert z["nein"] == [] and z["alle"] == 5, z
    # Bildschirmleser: die Liste beschreibt das Feld, die Zeile darunter
    # ist live (Pruefung 29.10.2026).
    assert seite.js("""() => [document.getElementById('kontoPw').getAttribute('aria-describedby'),
                              document.getElementById('kontoNote').getAttribute('role')]""") \
        == ["kontoRegeln", "status"]
    assert attrappe.anfragen == []
    # Firebase ist strenger als die App (Richtlinie in der Konsole).
    attrappe.anmelde_fehler = ("PASSWORD_DOES_NOT_MEET_REQUIREMENTS : Missing password requirements: "
                               "[Password must contain at least 10 characters]")
    seite.page.fill("#kontoMail", "neu@probe.example")
    seite.page.fill("#kontoPw", "Geheim#123")
    seite.page.fill("#kontoPw2", "Geheim#123")
    seite.page.click("#kontoSenden")
    _fertig(seite)
    z = seite.js(LISTE)
    assert z["note"] == _t(seite, "konto.fehler_pw_regeln") and z["rot"], z
    # Ein Eingabefehler: kein "Erst einmal weiterlernen".
    assert seite.js("() => document.getElementById('anmOffline').hidden")
    # Beim Anmelden ("Upgrade bei der Anmeldung erzwingen" in der Konsole):
    # dann hilft "Passwort vergessen?".
    seite.page.click("#kontoWechsel")
    assert seite.js("""() => [document.getElementById('kontoRegeln').hidden,
                              document.getElementById('kontoPw').hasAttribute('aria-describedby')]""") == [True, False]
    _mail_anmelden(seite, "alt@probe.example", "einfach1")
    assert seite.js(LISTE)["note"] == _t(seite, "konto.fehler_pw_erneuern")
    assert seite.js("() => document.getElementById('anmOffline').hidden")
    assert seite.js(ZUSTAND)["merker"] is None
    # Ohne Richtlinie: das alte, einfache Passwort geht wie immer.
    attrappe.anmelde_fehler = None
    _mail_anmelden(seite, "alt@probe.example", "einfach1")
    z = seite.js(ZUSTAND)
    assert z["sicht"] == ["pfad"] and z["merker"]["art"] == "passwort", z
    # Kein "Du bist angemeldet." an der Stelle des Herzens.
    assert seite.js("() => [!!document.querySelector('#livesBar .feedback'), !!document.getElementById('livesKnopf')]") \
        == [False, True]
    assert seite.fehler == []


def test_falsches_passwort_und_passwort_vergessen(seite, heute_stand, cloud_html):
    attrappe = _starten(seite, cloud_html, stand=_gelernt(heute_stand), sprache="nb")
    attrappe.konto_anlegen("ich@probe.example", "richtig-123")
    _mail_anmelden(seite, "ich@probe.example", "falsch-123")
    assert seite.js("() => document.getElementById('kontoNote').textContent") == _t(seite, "konto.fehler_mail_pw")
    assert seite.js(ZUSTAND)["merker"] is None and attrappe.doks == {}
    # Passwort vergessen: dieselbe Antwort, ob es die Adresse gibt oder nicht.
    seite.page.click("#kontoVergessen")
    assert seite.js(ZUSTAND)["titel"] == _t(seite, "konto.vergessen_titel")
    assert seite.js("() => document.getElementById('kontoPw').hidden")
    antworten = []
    for email in ("ich@probe.example", "gibt-es-nicht@probe.example"):
        seite.page.fill("#kontoMail", email)
        seite.page.click("#kontoSenden")
        _fertig(seite)
        antworten.append(seite.js("""() => [document.getElementById('kontoNote').textContent,
                                            document.getElementById('kontoSpam').hidden,
                                            document.getElementById('kontoSpam').textContent]"""))
    # Seit 29.10.2026 kurz: "Keine Mail? Schau auch im Spam-Ordner nach."
    assert antworten == [[_t(seite, "konto.vergessen_raus"), False, _t(seite, "konto.spam_kurz")]] * 2
    # Die Mail in der Sprache der App - Norwegisch heisst bei Firebase "no".
    assert [(x["art"], x["email"], x["sprache"]) for x in attrappe.mails] == [
        ("PASSWORD_RESET", "ich@probe.example", "no"), ("PASSWORD_RESET", "gibt-es-nicht@probe.example", "no")]
    # Zurueck: aus dem Formular zur Wahl, aus der Wahl nirgendwohin (dann
    # fragt die Zurueck-Taste wie auf der Startseite, ob Zmaj zugehen soll).
    seite.js("() => zurueckTaste()")
    assert seite.js(ZUSTAND)["wahl"] and seite.js("() => backTarget") is None
    seite.page.click("#anmMail")
    seite.page.click("#kontoWechsel")
    seite.js("() => zurueckTaste()")
    assert seite.js(ZUSTAND)["wahl"]
    # Und richtig angemeldet.
    _mail_anmelden(seite, "ich@probe.example", "richtig-123")
    assert seite.js(ZUSTAND)["merker"]["art"] == "passwort" and attrappe.mails[-1]["art"] == "PASSWORD_RESET"
    assert seite.fehler == []


# ------------------------------------------------------------- Google ---

def test_google(seite, heute_stand, cloud_html):
    attrappe = _starten(seite, cloud_html, stand=_gelernt(heute_stand))
    # Abgebrochen: keine Meldung, keine Anfrage.
    seite.js("() => sessionStorage.setItem('probe_google_fehler', 'abgebrochen')")
    seite.page.click("#anmGoogle")
    _fertig(seite)
    assert seite.js("() => document.getElementById('anmNote').textContent") == ""
    seite.js("() => sessionStorage.setItem('probe_google_fehler', 'kein_konto')")
    seite.page.click("#anmGoogle")
    _fertig(seite)
    assert seite.js("() => document.getElementById('anmNote').textContent") == _t(seite, "konto.fehler_google_keins")
    assert attrappe.anfragen == []
    assert _aufrufe(seite, "googleAusweis") == [{"client": CLIENT}] * 2
    # Geklappt.
    seite.js("() => sessionStorage.removeItem('probe_google_fehler')")
    seite.page.click("#anmGoogle")
    _fertig(seite)
    z = seite.js(ZUSTAND)
    assert z["sicht"] == ["pfad"] and z["merker"]["art"] == "google" and z["merker"]["uid"] == UID
    assert wege(attrappe) == [("POST", KONTO + "signInWithIdp"), ("GET", dok_pfad()), ("PATCH", dok_pfad())]
    assert attrappe.mails == []                     # keine Bestaetigungsmail bei Google
    # Angemeldet liegt eine Kopie im Konto. Bis 01.11.2026 sagte das ein
    # eigener Satz ueber der Sicherung; seitdem gibt es die Sicherung als
    # Datei mit Konto gar nicht mehr (Ajdin: "Ganz raus"), siehe
    # test_mit_cloud_keine_sicherungsdatei_*.
    seite.js("() => { showSettings(); }")
    assert seite.js("() => [AGB_WESENTLICH, document.getElementById('setSichBox').offsetParent === null]") \
        == ["2026-10-28", True]
    assert seite.fehler == []


def test_neues_geraet_anmelden_behaelt_schutz_und_einstieg(seite, cloud_html):
    """Pruefbericht 1.3 (06.11.2026), auf dem echten Weg: frische App, Karte
    "Nein, ich fange neu an", Startseite, dann Google. Vorher kam dabei ein Schutz
    weg und der Einstieg, und beides ging auch in die Cloud."""
    attrappe = _starten(seite, cloud_html)
    kennung = seite.js("() => CATEGORIES[50].id")
    level = seite.js("() => CATEGORIES.slice(50, 56).map(c => c.id)")
    tage = [(datetime.date.today() - datetime.timedelta(days=i)).isoformat() for i in range(3, 0, -1)]
    # reiter: mit den Stufen-Reitern eingestuft (13.11.2026), sonst waeren die zwei
    # Grundwort-Level davor "dran" (firstOpen)
    konto = {"schutz": {"anzahl": 2, "zeit": 0}, "bestanden": level, "gewusst": ["probe:konto"], "tage": tage,
             "einstufung": {"tag": tage[0], "wahl": "gut", "bis": kennung, "richtig": 13, "fragen": 15,
                            "reiter": True}}
    attrappe.doks[UID] = {"daten": {"stringValue": json.dumps({"app": "zmaj", "version": 1, "stand": konto})},
                          "rev": {"stringValue": "altes-handy.1"}}
    seite.js("() => einstufungWahl()")
    seite.page.click('[data-wahl="neu"]')
    assert seite.js("() => einstufung.bis") == ""
    seite.js("() => showHome()")
    frisch = seite.js("() => schutz")
    assert frisch["anzahl"] == 1 and frisch["zeit"] > 0, "Voraussetzung: der Stempel der Startseite"
    seite.js("() => anmeldungZeigen('konto')")
    seite.page.click("#anmGoogle")
    _fertig(seite)
    z = seite.js("""() => ({merker: !!cloudMerker(), schutz, bis: einstufung.bis, dran: CATEGORIES[firstOpen()].id,
                            offen: CATEGORIES.filter((c, i) => isUnlocked(i)).length, woerter: [...known]})""")
    assert z["merker"] and z["schutz"] == konto["schutz"] and z["bis"] == kennung, z
    assert z["dran"] == seite.js("() => CATEGORIES[56].id") and z["offen"] == 57 and "probe:konto" in z["woerter"], z
    oben = stand_aus(attrappe.doks[UID]["daten"]["stringValue"])
    assert oben["schutz"] == konto["schutz"] and oben["einstufung"]["bis"] == kennung
    assert set(level) <= set(oben["bestanden"]) and "probe:konto" in oben["gewusst"]
    assert seite.fehler == []


# 01.11.2026, Ajdin: "Sicherung speichern kann raus weil wir ja jetzt einen
# server haben" - "Ganz raus". In der Handy-App (CLOUD_AN) ist der Block in
# den Einstellungen weg, Speichern und Einlesen, angemeldet oder nicht. Das
# Feedback darunter bleibt. Ohne Cloud: test_ohne_projekt_alles_wie_heute.
SICHERUNG_SICHTBAR = ("() => ['setSichBox', 'sichSpeichern', 'sichLaden', 'sichSuchen', 'fbText', 'fbSend']"
                      ".map(id => document.getElementById(id).offsetParent !== null)")


def test_mit_cloud_keine_sicherungsdatei_vor_der_anmeldung(seite, heute_stand, cloud_html):
    _starten(seite, cloud_html, stand=heute_stand())
    seite.js("() => { showSettings(); }")
    assert seite.js("() => cloudModus() && !cloudMerker()")
    assert seite.js(SICHERUNG_SICHTBAR) == [False, False, False, False, True, True]
    assert seite.fehler == []


def test_mit_cloud_keine_sicherungsdatei_angemeldet(seite, heute_stand, cloud_html):
    attrappe = Attrappe()
    attrappe.konto_anlegen("ich@probe.example", "geheim-123")
    _starten(seite, cloud_html, stand=_gelernt(heute_stand), attrappe=attrappe)
    _mail_anmelden(seite, "ich@probe.example", "geheim-123")
    seite.js("() => { showSettings(); }")
    assert seite.js("() => !!cloudMerker()")
    assert seite.js(SICHERUNG_SICHTBAR) == [False, False, False, False, True, True]
    # Den Satz fuer Angemeldete ueber der Sicherung gibt es nicht mehr.
    assert seite.js("() => t('set.sicherung_sub_konto')") == "set.sicherung_sub_konto"
    assert seite.fehler == []


# ---------------------------------------------- bestehende Nutzer, dauerhaft ---

def test_bestand_wird_vereinigt_und_bleibt_angemeldet(seite, heute_stand, cloud_html):
    heute = datetime.date.today()
    gestern = (heute - datetime.timedelta(days=1)).isoformat()
    attrappe = Attrappe()
    uid = attrappe.konto_anlegen("alt@probe.example", "geheim-123")
    _starten(seite, cloud_html, stand=_gelernt(heute_stand, tage=2), attrappe=attrappe)
    z = seite.js(ZUSTAND)
    assert z["sicht"] == ["profileView"] and z["titel"] == _t(seite, "anm.titel_bestand")
    serie = seite.js("() => streak()")
    _cloud_stand(attrappe, uid, ["probe:tablet"], [gestern])
    _mail_anmelden(seite, "alt@probe.example", "geheim-123")
    z = seite.js("() => ({w: [...known].sort(), t: [...days].sort(), s: streak(), sicht: sichtbar('pfad')})")
    assert z["w"] == ["probe:geraet", "probe:tablet"] and z["s"] == serie and z["sicht"]
    assert gestern in z["t"] and heute.isoformat() in z["t"]
    assert stand_aus(attrappe.doks[uid]["daten"]["stringValue"])["gewusst"] == ["probe:geraet", "probe:tablet"]

    # Neu laden, auch mit einer veraenderten Seite als "Update": angemeldet,
    # ohne Anmeldeseite, und ohne eine einzige Anmeldung bei Firebase.
    attrappe.anfragen.clear()
    seite.page.unroute("**/app/index.html")
    seite.page.route("**/app/index.html", lambda r: r.fulfill(
        status=200, content_type="text/html; charset=utf-8", body=cloud_html + b"\n<!-- update -->\n"))
    _neu_laden(seite)
    assert seite.js(ZUSTAND)["sicht"] == ["pfad"]
    assert [w for w in wege(attrappe) if "accounts:" in w[1]] == []
    # In den Hintergrund mit etwas Neuem: hoechstens ein Schreiben am Tag.
    for _ in range(3):
        seite.js("""() => { known.add('probe:neu' + Math.random());
            Object.defineProperty(document, 'hidden', {configurable: true, get: () => true});
            document.dispatchEvent(new Event('visibilitychange')); delete document.hidden; }""")
        _fertig(seite)
    assert [w for w in wege(attrappe) if w[0] == "PATCH"] == [("PATCH", dok_pfad(uid))]

    # Der Schluessel landet nirgends: nicht in der Sicherungsdatei, nicht in
    # der Cloud, auch nicht die Adresse; rev ohne Geraetekennung.
    dok = attrappe.doks[uid]
    offen = json.dumps(datei_aus(dok["daten"]["stringValue"]), ensure_ascii=False)     # ausgepackt suchen
    for text in (seite.js("() => sicherungInhalt()"), dok["daten"]["stringValue"], offen):
        assert "r-" + uid not in text and "zmaj_cloud" not in text and "alt@probe.example" not in text
    assert seite.js("(rev) => rev.indexOf(geraetId()) < 0", dok["rev"]["stringValue"])
    assert seite.fehler == []


def test_native_kopie_ohne_webview_daten(seite, heute_stand, cloud_html):
    """Handywechsel, bei dem Android die WebView-Daten nicht mitbringt: die
    Kopie in der Huelle meldet an, der Lernstand kommt aus der Cloud."""
    attrappe = Attrappe()
    uid = attrappe.konto_anlegen("weg@probe.example", "geheim-123")
    _cloud_stand(attrappe, uid, ["probe:cloud"], [datetime.date.today().isoformat()])
    kopie = json.dumps({"art": "passwort", "uid": uid, "token": "r-" + uid, "email": "weg@probe.example"})
    _starten(seite, cloud_html, stand=heute_stand(), attrappe=attrappe,
             vorbereiten="() => sessionStorage.setItem('probe_nativ', %s)" % json.dumps(kopie))
    seite.page.wait_for_function("() => known.has('probe:cloud')")
    z = seite.js(ZUSTAND)
    assert z["sicht"] == ["pfad"] and z["merker"]["uid"] == uid and z["merker"]["email"] == "weg@probe.example"
    assert [w for w in wege(attrappe) if "accounts:" in w[1]] == []
    assert seite.fehler == []


def test_restore_schluessel_zeigt_willkommen_zurueck(seite, heute_stand, cloud_html):
    _starten(seite, cloud_html, stand=heute_stand(),
             vorbereiten="() => sessionStorage.setItem('probe_restore', JSON.stringify({uid: 'uidAlt'}))")
    z = seite.js(ZUSTAND)
    assert z["sicht"] == ["profileView"] and z["titel"] == _t(seite, "anm.titel_zurueck")
    assert z["woerter"] == 0
    assert seite.fehler == []


# -------------------------------------------------------------- ohne Netz ---

OFFLINE = "() => { Object.defineProperty(navigator, 'onLine', {configurable: true, get: () => false}); }"
ONLINE = "() => { delete navigator.onLine; window.dispatchEvent(new Event('online')); }"


def test_offline_lernen_dann_anmeldung_aber_nie_mitten_in_der_lektion(seite, heute_stand, cloud_html):
    attrappe = _starten(seite, cloud_html, stand=heute_stand())
    attrappe.abbruch = True
    seite.js(OFFLINE)
    seite.js("() => { openLevel(0); startLesson(); }")
    seite.durchspielen("lBody", "Lx")
    assert seite.js("() => [!!document.getElementById('lHome'), !!document.getElementById('anmWeiter'), days.size]") \
        == [True, False, 1]
    seite.js("() => { openLevel(0); startLesson(); }")
    assert seite.js("() => sichtbar('lesson')")
    # Das Netz kommt zurueck - mitten in der Lektion passiert nichts.
    attrappe.abbruch = False
    seite.js(ONLINE)
    assert seite.js("() => [sichtbar('lesson'), sichtbar('profileView')]") == [True, False]
    # Auf der Startseite kommt die Anmeldung.
    seite.js("() => showHome()")
    z = seite.js(ZUSTAND)
    assert z["sicht"] == ["profileView"] and z["tage"] == 1
    assert seite.fehler == []


def test_netzfehler_beim_anmelden_erst_einmal_weiterlernen(seite, heute_stand, cloud_html):
    attrappe = _starten(seite, cloud_html, stand=_gelernt(heute_stand))
    attrappe.abbruch = True
    _mail_anmelden(seite, "ich@probe.example", "geheim-123")
    assert seite.js("""() => [document.getElementById('kontoNote').textContent,
                              document.getElementById('anmOffline').hidden,
                              document.getElementById('anmOffline').textContent]""") \
        == [_t(seite, "konto.fehler_netz"), False, _t(seite, "anm.weiterlernen")]
    seite.page.click("#anmOffline")
    assert seite.js(ZUSTAND)["sicht"] == ["pfad"]
    seite.js("() => { openLevel(0); showHome(); }")
    assert seite.js(ZUSTAND)["sicht"] == ["pfad"]      # bis zum naechsten 'online'
    attrappe.abbruch = False
    seite.js("() => window.dispatchEvent(new Event('online'))")
    assert seite.js(ZUSTAND)["sicht"] == ["profileView"]
    assert seite.fehler == []


def test_firebase_oder_google_scheitert_auch_erst_einmal_weiterlernen(seite, heute_stand, cloud_html):
    """Pruefbericht 28.10.2026: Den Ausweg gibt es nicht nur ohne Netz,
    sondern auch, wenn Firebase oder Google scheitern - sonst saesse am Tag
    nach dem Update jeder mit Lernstand fest. Bei einem falschen Passwort
    und einer abgebrochenen Google-Auswahl nicht."""
    attrappe = Attrappe()
    attrappe.konto_anlegen("ich@probe.example", "richtig-123")
    _starten(seite, cloud_html, stand=_gelernt(heute_stand), attrappe=attrappe)
    ausweg = "() => !document.getElementById('anmOffline').hidden"
    _mail_anmelden(seite, "ich@probe.example", "falsch-123")
    assert seite.js(ausweg) is False
    for fehler in (503, 429, "OPERATION_NOT_ALLOWED"):
        seite.js("() => anmeldungZeigen(anmAnlass, 'mail_an')")
        assert seite.js(ausweg) is False
        attrappe.anmelde_fehler = fehler
        _mail_anmelden(seite, "ich@probe.example", "richtig-123")
        assert seite.js("() => document.getElementById('kontoNote').textContent") \
            == _t(seite, "konto.fehler_allgemein"), fehler
        assert seite.js(ausweg) is True, fehler
    attrappe.anmelde_fehler = None
    for fehler, erwartet in (("abgebrochen", False), ("fehler", True)):
        seite.js("() => anmeldungZeigen(anmAnlass)")
        seite.js("(f) => sessionStorage.setItem('probe_google_fehler', f)", fehler)
        seite.page.click("#anmGoogle")
        _fertig(seite)
        assert seite.js(ausweg) is erwartet, fehler
    assert seite.js("() => document.getElementById('anmNote').textContent") == _t(seite, "konto.fehler_google")
    seite.page.click("#anmOffline")
    assert seite.js(ZUSTAND)["sicht"] == ["pfad"]
    # Beim naechsten Start ist die Anmeldung wieder da.
    seite.js("() => sessionStorage.removeItem('probe_google_fehler')")
    _neu_laden(seite)
    assert seite.js(ZUSTAND)["sicht"] == ["profileView"]
    assert seite.js(ZUSTAND)["merker"] is None
    assert seite.fehler == []


def test_anmeldung_von_aussen_ungueltig(seite, heute_stand, cloud_html):
    attrappe = Attrappe()
    uid = attrappe.konto_anlegen("ich@probe.example", "geheim-123")
    _starten(seite, cloud_html, stand=_gelernt(heute_stand), attrappe=attrappe)
    _mail_anmelden(seite, "ich@probe.example", "geheim-123")
    alt = "() => { const m = JSON.parse(localStorage.getItem('zmaj_cloud')); m.gelesen = '2026-01-01'; localStorage.setItem('zmaj_cloud', JSON.stringify(m)); }"
    # Netzfehler oder 503: angemeldet bleiben.
    for fehler in (503, None):
        seite.js(alt)
        attrappe.token_fehler = fehler
        attrappe.abbruch = fehler is None
        attrappe.anfragen.clear()
        _neu_laden(seite)
        _warte(seite, lambda: any("securetoken" in a[1] for a in attrappe.anfragen))
        _fertig(seite)
        z = seite.js(ZUSTAND)
        assert z["sicht"] == ["pfad"] and z["merker"]["uid"] == uid, fehler
    attrappe.abbruch = False
    # Firebase sagt: die Anmeldung gilt nicht mehr.
    seite.js(alt)
    attrappe.token_fehler = "TOKEN_EXPIRED"
    _neu_laden(seite)
    seite.page.wait_for_function("() => sichtbar('profileView')")
    z = seite.js(ZUSTAND)
    assert z["merker"] is None and z["woerter"] == 1 and z["titel"] == _t(seite, "konto.anmelden_titel")
    assert "abmelden" in _aufrufe(seite)
    assert seite.js("() => sessionStorage.getItem('probe_nativ')") is None
    assert seite.fehler == []


# --------------------------------------------------- abmelden, loeschen ---

def test_abmelden(seite, heute_stand, cloud_html):
    attrappe = Attrappe()
    uid = attrappe.konto_anlegen("ich@probe.example", "geheim-123")
    _starten(seite, cloud_html, stand=_gelernt(heute_stand), attrappe=attrappe)
    _mail_anmelden(seite, "ich@probe.example", "geheim-123")
    seite.js("() => showKonto()")
    # Seit 14.12.2026 ohne Briefumschlag davor (sah aus wie ein Emoji)
    assert seite.js("""() => [(document.querySelector('#setProfilMail img') ? '✉' : '')
                              + document.getElementById('setProfilMail').textContent,
                              document.getElementById('setGesichert').textContent,
                              document.getElementById('setPwZeile').hidden,
                              document.getElementById('setProfilSub').hidden,
                              document.getElementById('setWegSub').textContent]""") == [
        "ich@probe.example",
        _t(seite, "set.gesichert", {"datum": seite.js("() => new Date().toLocaleDateString(SPRACHE)")}),
        True, True, _t(seite, "set.konto_weg_sub")]
    # Ohne Netz: nein.
    seite.js(OFFLINE)
    seite.page.click("#setLogout")
    assert seite.js("() => document.getElementById('setLogoutNote').textContent") == _t(seite, "set.abmelden_netz")
    assert seite.js(ZUSTAND)["merker"] is not None
    seite.js("() => { delete navigator.onLine; }")
    # Netz ja, aber Firestore lehnt ab (429, Tageskontingent weg): nicht
    # "brauchst Internet", sondern "Hat nicht geklappt" - und angemeldet bleiben.
    attrappe.kontingent_weg = True
    seite.page.click("#setLogout")
    seite.page.click("#frJa")
    seite.page.wait_for_function("(soll) => document.getElementById('setLogoutNote').textContent === soll",
                                 arg=_t(seite, "konto.fehler_allgemein"))
    _fertig(seite)
    z = seite.js(ZUSTAND)
    assert z["merker"] is not None and z["woerter"] == 1 and z["sicht"] == ["kontoView"]
    attrappe.kontingent_weg = False
    # Mit Netz: Rueckfrage, ein letztes Schreiben, dann leer und abgemeldet.
    seite.js("() => known.add('probe:zuletzt')")
    attrappe.anfragen.clear()
    seite.page.click("#setLogout")
    seite.page.click("#frJa")
    seite.page.wait_for_function("() => sichtbar('profileView')")
    assert [w for w in wege(attrappe)] == [("GET", dok_pfad(uid)), ("PATCH", dok_pfad(uid))]
    assert "probe:zuletzt" in stand_aus(attrappe.doks[uid]["daten"]["stringValue"])["gewusst"]
    z = seite.js(ZUSTAND)
    assert z["merker"] is None and z["woerter"] == 0 and z["tage"] == 0
    assert z["titel"] == _t(seite, "konto.anmelden_titel") and z["frage"] == _t(seite, "anm.text_abgemeldet")
    assert "abmelden" in _aufrufe(seite)
    # Auch nach einem Neustart steht die Anmeldung da, obwohl nichts gelernt ist.
    _neu_laden(seite)
    assert seite.js(ZUSTAND)["sicht"] == ["profileView"]
    # Wieder angemeldet: der Stand kommt aus dem Konto zurueck.
    _mail_anmelden(seite, "ich@probe.example", "geheim-123")
    assert seite.js("() => known.has('probe:zuletzt') && known.has('probe:geraet')")
    assert seite.js("() => localStorage.getItem('zmaj_abgemeldet')") is None
    assert seite.fehler == []


# abstand: Luft zwischen Abmelde-Knopf und Meldezeile in px (Handytest 1.5,
# Punkt 19, 28.11.2026: der Kreis klebte am Knopf, weil #setLogoutNote in
# index.html style="margin:-4px 0 10px" traegt).
LADEKREIS = """() => { const n = document.getElementById('setLogoutNote'), k = n.querySelector('.ladekreis');
  const knopf = document.getElementById('setLogout');
  return {kreis: !!k && !!k.offsetWidth, text: n.textContent, gesperrt: knopf.disabled,
          stumm: k ? k.getAttribute('aria-hidden') : null, dreht: k ? getComputedStyle(k).animationName : null,
          rolle: n.getAttribute('role'),
          abstand: Math.round(n.getBoundingClientRect().top - knopf.getBoundingClientRect().bottom)}; }"""
# Haelt das letzte Hochladen an, bis der Test weiter() ruft.
ANHALTEN = """() => { const alt = cloudAbgleich;
  window.weiter = null; const halt = new Promise(r => { window.weiter = r; });
  cloudAbgleich = async (...a) => { if(a[0] === 'abmelden') await halt; return alt(...a); }; }"""


@pytest.mark.parametrize("bewegung", [True, False])
def test_abmelden_zeigt_einen_lade_kreis(seite, heute_stand, cloud_html, bewegung):
    """1.5, K3 (Ajdin im Handytest am 19.11.2026: Abmelden dauert, man sieht
    nichts). Solange die App ein letztes Mal hochlaedt, dreht unter dem Knopf ein
    Kreis neben einem kurzen Text, und der Knopf ist gesperrt. Danach: die
    Anmeldeseite, oder bei einem Fehler die Meldung statt des Kreises und der Knopf
    wieder frei. Ohne Bewegung steht der Kreis still."""
    attrappe = Attrappe()
    attrappe.konto_anlegen("ich@probe.example", "geheim-123")
    _starten(seite, cloud_html, stand=_gelernt(heute_stand), attrappe=attrappe)
    _mail_anmelden(seite, "ich@probe.example", "geheim-123")
    if not bewegung:
        seite.js("() => document.body.classList.add('no-anim')")
    seite.js("() => showKonto()")
    assert seite.js(LADEKREIS)["kreis"] is False
    # Firestore lehnt ab: erst der Kreis, dann die Meldung an seiner Stelle
    attrappe.kontingent_weg = True
    seite.js(ANHALTEN)
    seite.page.click("#setLogout")
    seite.page.click("#frJa")
    seite.page.wait_for_function("() => !!window.weiter && abmeldenLaeuft")
    z = seite.js(LADEKREIS)
    assert z["kreis"] and z["gesperrt"] and z["stumm"] == "true" and z["rolle"] == "status", z
    assert z["text"] == _t(seite, "set.abmelden_laeuft") == "Lernstand wird gesichert …"
    assert z["dreht"] == ("ladekreis" if bewegung else "none"), z
    # Der Kreis steht mit Luft unter dem Knopf (Punkt 19), nicht direkt daran
    assert 14 <= z["abstand"] <= 30, z
    # Ein zweiter Tipp startet nichts: der Knopf ist gesperrt, und es kommt keine Rueckfrage
    seite.page.click("#setLogout", force=True)
    assert seite.page.locator("#frJa").count() == 0
    # Zurueck auf die Kontoseite, waehrend es laeuft: der Kreis bleibt
    seite.js("() => showKonto()")
    assert seite.js(LADEKREIS)["kreis"] is True
    seite.js("() => weiter()")
    seite.page.wait_for_function("(soll) => document.getElementById('setLogoutNote').textContent === soll",
                                 arg=_t(seite, "konto.fehler_allgemein"))
    _fertig(seite)
    z_kreis = z
    z = seite.js(LADEKREIS)
    assert not z["kreis"] and not z["gesperrt"], z
    # Die gewoehnliche Meldung behaelt ihren engen Platz aus index.html
    assert z["abstand"] < z_kreis["abstand"], (z, z_kreis)
    assert seite.js(ZUSTAND)["merker"] is not None, "angemeldet geblieben"
    # Mit Netz: Kreis, dann die Anmeldeseite, und der Knopf ist fuers naechste Mal frei
    attrappe.kontingent_weg = False
    seite.js(ANHALTEN)
    seite.page.click("#setLogout")
    seite.page.click("#frJa")
    seite.page.wait_for_function("() => !!window.weiter && abmeldenLaeuft")
    assert seite.js(LADEKREIS)["kreis"] is True
    seite.js("() => weiter()")
    seite.page.wait_for_function("() => sichtbar('profileView')")
    _fertig(seite)
    assert seite.js(ZUSTAND)["merker"] is None
    z = seite.js(LADEKREIS)
    assert not z["kreis"] and not z["gesperrt"] and z["text"] == "", z
    assert seite.fehler == []


def test_abmelden_text_in_allen_sprachen(seite, heute_stand):
    """Der Text unter dem Kreis steht in jeder Sprache und ist kurz."""
    seite.starten(stand=heute_stand())
    texte = seite.js("""async () => { const aus = {};
        for(const code of SPRACHEN.map(s => s.code)){ await setzeSprache(code); aus[code] = t('set.abmelden_laeuft'); }
        return aus; }""")
    assert len(texte) == 8, texte
    for code, text in texte.items():
        assert text and text != "set.abmelden_laeuft" and len(text) <= 40 and text.endswith(" …"), (code, text)
    assert len(set(texte.values())) == 8, texte
    assert seite.fehler == []


def test_abmelden_bei_ungueltiger_sitzung_bleibt_der_lernstand(seite, heute_stand, cloud_html):
    """Gegenpruefung 28.10.2026: Hat Firebase die Anmeldung schon fuer
    ungueltig erklaert (Passwort auf einem anderen Geraet geaendert), geht
    das letzte Hochladen beim Abmelden nicht mehr. Bis dahin wurde der
    Lernstand trotzdem geleert, und alles seit dem letzten Hochladen war weg.
    Jetzt bleibt er und kommt bei der naechsten Anmeldung ins Konto."""
    attrappe = Attrappe()
    uid = attrappe.konto_anlegen("ich@probe.example", "geheim-123")
    _starten(seite, cloud_html, stand=_gelernt(heute_stand), attrappe=attrappe)
    _mail_anmelden(seite, "ich@probe.example", "geheim-123")
    # Heute schon gelesen und geschrieben, und der Ausweis im Speicher ist
    # nach dem Neuladen weg. Seit 17.11.2026 sieht der Start trotzdem nach
    # und merkte die ungueltige Anmeldung selbst - darum startet das Geraet
    # hier ohne Netz: das Nachsehen scheitert still, man bleibt angemeldet.
    seite.js("""() => { const m = JSON.parse(localStorage.getItem('zmaj_cloud'));
                        m.gelesen = m.tag = today(); localStorage.setItem('zmaj_cloud', JSON.stringify(m)); }""")
    attrappe.token_fehler = "TOKEN_EXPIRED"
    attrappe.abbruch = True
    attrappe.anfragen.clear()
    _neu_laden(seite)
    _warte(seite, lambda: any(a[0] == "ABBRUCH" for a in attrappe.anfragen))
    _fertig(seite)
    attrappe.abbruch = False
    assert seite.js(ZUSTAND)["sicht"] == ["pfad"]
    seite.js("() => { known.add('probe:abends'); showKonto(); }")
    attrappe.anfragen.clear()
    seite.page.click("#setLogout")
    seite.page.click("#frJa")
    seite.page.wait_for_function("() => sichtbar('profileView')")
    _fertig(seite)
    assert wege(attrappe) == [("POST", "securetoken.googleapis.com/v1/token")]
    z = seite.js(ZUSTAND)
    assert z["merker"] is None and z["woerter"] == 2 and z["tage"] == 1
    assert z["titel"] == _t(seite, "konto.anmelden_titel") and z["frage"] == _t(seite, "anm.text_abgemeldet")
    assert seite.js("() => JSON.parse(localStorage.getItem('zmaj_stand')).gewusst.includes('probe:abends')")
    assert "abmelden" in _aufrufe(seite)
    # Nach einem Neustart: Anmeldung, der Stand ist noch da.
    _neu_laden(seite)
    z = seite.js(ZUSTAND)
    assert z["sicht"] == ["profileView"] and z["woerter"] == 2
    # Wieder angemeldet: zusammengefuehrt und hochgeladen.
    attrappe.token_fehler = None
    _mail_anmelden(seite, "ich@probe.example", "geheim-123")
    assert seite.js(ZUSTAND)["sicht"] == ["pfad"]
    gewusst = stand_aus(attrappe.doks[uid]["daten"]["stringValue"])["gewusst"]
    assert "probe:abends" in gewusst and "probe:geraet" in gewusst
    assert seite.fehler == []


def test_konto_loeschen_mit_passwort(seite, heute_stand, cloud_html):
    attrappe = Attrappe()
    uid = attrappe.konto_anlegen("ich@probe.example", "geheim-123")
    _starten(seite, cloud_html, stand=_gelernt(heute_stand), attrappe=attrappe)
    _mail_anmelden(seite, "ich@probe.example", "geheim-123")
    seite.js("() => showKonto()")
    seite.page.click("#setKontoWeg")
    assert seite.js("() => document.getElementById('wegForm').style.display") == "block"
    # Falsches Passwort: nichts ist geloescht. Die Meldung nennt keinen
    # Google-Knopf, den es hier nicht gibt (Gegenpruefung 28.10.2026).
    attrappe.anfragen.clear()
    seite.page.fill("#wegPw", "falsch-123")
    seite.page.click("#wegKnopf")
    seite.page.click("#frJa")
    seite.page.wait_for_function("() => document.getElementById('wegNote').textContent === t('konto.fehler_alt')")
    assert seite.js("() => document.getElementById('wegNote').textContent") == _t(seite, "konto.fehler_alt")
    assert wege(attrappe) == [("POST", KONTO + "signInWithPassword")]
    assert uid in attrappe.doks and "ich@probe.example" in attrappe.konten
    assert seite.js(ZUSTAND)["merker"]["uid"] == uid
    # Richtig: frisch anmelden, Dokument weg, Konto weg, Stand leer.
    attrappe.anfragen.clear()
    seite.page.fill("#wegPw", "geheim-123")
    seite.page.click("#wegKnopf")
    seite.page.click("#frJa")
    seite.page.wait_for_function("() => sichtbar('profileView')")
    assert wege(attrappe) == [("POST", KONTO + "signInWithPassword"), ("DELETE", dok_pfad(uid)),
                              ("POST", KONTO + "delete")]
    assert uid not in attrappe.doks and attrappe.konten == {}
    z = seite.js(ZUSTAND)
    assert z["merker"] is None and z["woerter"] == 0
    assert seite.js("() => document.getElementById('anmNote').textContent") == _t(seite, "set.konto_weg_fertig")
    assert "abmelden" in _aufrufe(seite)
    assert seite.fehler == []


def test_konto_loeschen_mit_google_fragt_zuerst(seite, heute_stand, cloud_html):
    """Pruefbericht 28.10.2026: Google fragt vor dem Loeschen. Wer die
    Auswahl abbricht, behaelt Konto, Sicherung und Lernstand."""
    attrappe = _starten(seite, cloud_html, stand=_gelernt(heute_stand))
    seite.page.click("#anmGoogle")
    _fertig(seite)
    assert seite.js(ZUSTAND)["merker"]["art"] == "google"
    seite.js("() => showKonto()")
    seite.js("() => sessionStorage.setItem('probe_google_fehler', 'abgebrochen')")
    attrappe.anfragen.clear()
    seite.page.click("#setKontoWeg")
    seite.page.click("#frJa")
    _warte(seite, lambda: len(_aufrufe(seite, "googleAusweis")) == 2)
    _fertig(seite)
    z = seite.js(ZUSTAND)
    assert z["merker"]["uid"] == UID and z["woerter"] == 1 and "profileView" not in z["sicht"]
    assert seite.js("() => document.getElementById('wegNote').textContent") == ""
    assert wege(attrappe) == [] and UID in attrappe.doks and not attrappe.konto_weg
    # Mit Auswahl: frisch angemeldet, danach Sicherung und Konto weg.
    seite.js("() => sessionStorage.removeItem('probe_google_fehler')")
    seite.page.click("#setKontoWeg")
    seite.page.click("#frJa")
    seite.page.wait_for_function("() => sichtbar('profileView')")
    assert wege(attrappe) == [("POST", KONTO + "signInWithIdp"), ("DELETE", dok_pfad()),
                              ("POST", KONTO + "delete")]
    assert UID not in attrappe.doks and attrappe.konto_weg
    z = seite.js(ZUSTAND)
    assert z["merker"] is None and z["woerter"] == 0
    assert seite.js("() => document.getElementById('anmNote').textContent") == _t(seite, "set.konto_weg_fertig")
    assert seite.fehler == []


# Pruefbericht 1.4, V6 (14.11.2026): Nach "Konto loeschen" kamen weiter
# Abendnachrichten, darunter "Ima li te? Deine 200 Woerter sind alle noch da."
# Das Plugin der Huelle fuer Benachrichtigungen, nachgestellt. Was geplant
# ist, liegt in sessionStorage - es uebersteht das Neuladen wie bei Android
# die Wecker einen Neustart der App. Nach PLUGIN einhaengen, das setzt
# window.Capacitor neu.
BEN_PLUGIN = r"""
(() => {
  const ss = window.sessionStorage;
  const lies = () => { try{ return JSON.parse(ss.getItem('probe_ben') || '[]'); }catch(e){ return []; } };
  const merk = a => ss.setItem('probe_ben', JSON.stringify(a));
  window.Capacitor = window.Capacitor || {Plugins: {}};
  window.Capacitor.Plugins.LocalNotifications = {
    checkPermissions: async () => ({display: 'granted'}),
    requestPermissions: async () => ({display: 'granted'}),
    getPending: async () => ({notifications: lies().map(n => ({id: n.id}))}),
    cancel: async (o) => { const weg = new Set(o.notifications.map(n => n.id)); merk(lies().filter(n => !weg.has(n.id))); },
    createChannel: async () => {},
    checkExactNotificationSetting: async () => ({exact_alarm: 'denied'}),
    schedule: async (o) => {
      const neu = o.notifications.map(n => ({id: n.id, art: n.extra && n.extra.art, text: n.body}));
      const ids = new Set(neu.map(n => n.id));
      merk(lies().filter(n => !ids.has(n.id)).concat(neu)); },
  };
})();
"""
BEN_AN = """() => localStorage.setItem('zmaj_benachrichtigung',
    JSON.stringify({gefragt: true, erinnerung: true, serie: true, leben: true}))"""
GEPLANT = "() => JSON.parse(sessionStorage.getItem('probe_ben') || '[]')"
BEN_STAND = "() => JSON.parse(localStorage.getItem('zmaj_benachrichtigung') || 'null')"


def _ben_starten(seite, heute_stand, cloud_html):
    """Angemeldet, drei Lerntage, alle drei Schalter an und schon geplant."""
    attrappe = Attrappe()
    attrappe.konto_anlegen("ich@probe.example", "geheim-123")
    seite.page.add_init_script(PLUGIN)
    seite.page.add_init_script(BEN_PLUGIN)
    _starten(seite, cloud_html, stand=_gelernt(heute_stand, tage=3), attrappe=attrappe,
             vorbereiten=BEN_AN, plugin=False)
    _mail_anmelden(seite, "ich@probe.example", "geheim-123")
    seite.js("async () => { await benPlanen(); }")
    vorher = seite.js(GEPLANT)
    arten = [n["art"] for n in vorher]
    assert "rueckhol" in arten and len(arten) >= 5, vorher
    return attrappe


def _ben_fertig(seite):
    seite.page.wait_for_function("() => !benLaeuft")


def test_konto_loeschen_sagt_alle_nachrichten_ab(seite, heute_stand, cloud_html):
    """Die Datenschutzerklaerung (Abschnitt 10) verspricht, dass der Lernstand
    sofort geloescht ist. Bis 1.4 sagte "Konto loeschen" die geplanten
    Nachrichten nicht ab, und der naechste Start plante auf dem leeren Stand
    neu. Jetzt ist alles abgesagt und alle drei Schalter sind aus - auch nach
    einem Neustart kommt nichts."""
    _ben_starten(seite, heute_stand, cloud_html)
    seite.js("() => showKonto()")
    seite.page.click("#setKontoWeg")
    seite.page.fill("#wegPw", "geheim-123")
    seite.page.click("#wegKnopf")
    seite.page.click("#frJa")
    seite.page.wait_for_function("() => sichtbar('profileView')")
    _ben_fertig(seite)
    assert seite.js(GEPLANT) == []
    s = seite.js(BEN_STAND)
    assert (s["erinnerung"], s["serie"], s["leben"], s["geplant"]) == (False, False, False, []), s
    _neu_laden(seite)
    _ben_fertig(seite)
    seite.js("async () => { await benPlanen(); }")
    assert seite.js(GEPLANT) == []
    assert seite.fehler == []


def test_abmelden_behaelt_die_erinnerungen_ohne_rueckhol(seite, heute_stand, cloud_html):
    """Beim Abmelden bleiben die Erinnerungen mit Absicht - sie holen zur
    Anmeldung zurueck. Die Rueckhol-Nachricht ("Deine Woerter sind alle noch
    da") kommt aber nur, wenn es einen Lerntag gibt, nicht auf dem leeren
    Stand nach dem Abmelden."""
    _ben_starten(seite, heute_stand, cloud_html)
    seite.js("() => showKonto()")
    seite.page.click("#setLogout")
    seite.page.click("#frJa")
    seite.page.wait_for_function("() => sichtbar('profileView')")
    _neu_laden(seite)
    _ben_fertig(seite)
    seite.js("async () => { await benPlanen(); }")
    arten = [n["art"] for n in seite.js(GEPLANT)]
    assert arten and "rueckhol" not in arten, arten
    assert set(arten) <= {"erinnerung", "serie"}, arten
    s = seite.js(BEN_STAND)
    assert (s["erinnerung"], s["serie"], s["leben"]) == (True, True, True), s
    assert seite.fehler == []


# ------------------------------------------------ Einstufung, keine Karten ---

def test_ich_habe_schon_ein_konto_und_keine_karten_ueber_der_anmeldung(seite, heute_stand, cloud_html):
    _starten(seite, cloud_html, stand=heute_stand())
    seite.js("() => einstufungWahl()")
    assert seite.js("() => document.getElementById('eKonto').textContent") == _t(seite, "konto.zurueck_anmelden")
    seite.page.click("#eKonto")
    z = seite.js(ZUSTAND)
    assert z["sicht"] == ["profileView"] and z["frage"] == _t(seite, "anm.text_zurueck")
    # Wer noch nicht muss, kommt hier wieder heraus.
    seite.js("() => zurueckTaste()")
    assert seite.js(ZUSTAND)["sicht"] == ["pfad"]
    assert seite.js("() => document.getElementById('btnSettings').style.display") == "inline-block"
    # Mit dem Tor: keine Karte ueber der Anmeldeseite. Ein Lerntag statt
    # eines Wortes - ein Wort zaehlt seit dem 28.10. erst nach dem Laden.
    seite.js("() => { days.add(today()); showHome(); }")
    assert seite.js(ZUSTAND)["sicht"] == ["profileView"]
    seite.js("""() => { geschenkOffen = true; geschenkNachreichen(); einstufungGefragt = false; einstufungBereit = true;
                       einstufungAnbieten(); bewertungDran = true; kartenNachreichen(); }""")
    seite.page.wait_for_timeout(900)
    assert seite.js("() => document.querySelectorAll('.nachfrage').length") == 0
    assert seite.fehler == []
